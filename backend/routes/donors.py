import os
import uuid
import shutil
import datetime
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from ..cloudinary_helper import PrivateAccessResponse
from ..database import get_db
from .. import models, schemas, auth
from ..utils import validate_upload_file, rate_limit_upload
from ..financial import financial_transaction, lock_campaign, balances
from ..cloudinary_helper import upload_private_document, create_private_download_url_from_fields


router = APIRouter(prefix="/donors", tags=["Donors"])

# Ensure uploads directory exists
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/donations", response_model=schemas.DonationRecordOut, status_code=status.HTTP_201_CREATED)
@financial_transaction
def create_donation(donation_in: schemas.DonationRecordCreate, current_user: models.User = Depends(auth.get_current_donor), db: Session = Depends(get_db)):
    auth.get_current_donor(current_user)
    donor = db.query(models.Donor).filter_by(user_id=current_user.user_id).first()
    if not donor:
        raise HTTPException(404, "Donor record not found")
    campaign = lock_campaign(db, donation_in.request_id)
    existing = db.query(models.DonationRecord).filter_by(transaction_reference=donation_in.transaction_reference).first()
    if existing:
        if existing.donor_id == donor.donor_id and existing.request_id == donation_in.request_id and existing.amount == donation_in.amount and existing.verification_status == "pending":
            return existing
        raise HTTPException(409, "Payment reference already used; check donation history before retrying")
    if campaign.application_status != "approved" or campaign.campaign_status != "active" or not campaign.public_consent or not campaign.public_story:
        raise HTTPException(409, "Campaign is not currently accepting donations")
    raised, paid, reserved = balances(db, campaign)
    if donation_in.amount > campaign.amount_needed - raised:
        raise HTTPException(409, "Donation exceeds the remaining verified campaign target")
    record = models.DonationRecord(**donation_in.model_dump(), donor_id=donor.donor_id, verification_status="pending")
    db.add(record)
    db.flush()
    return record

@router.post("/donations/{id}/proof", response_model=schemas.DonationRecordOut, dependencies=[Depends(rate_limit_upload)])
@financial_transaction
def upload_donation_proof(id: int, file: UploadFile = File(...), current_user: models.User = Depends(auth.get_current_donor), db: Session = Depends(get_db)):
    auth.get_current_donor(current_user)
    donor = db.query(models.Donor).filter_by(user_id=current_user.user_id).first()
    record = db.query(models.DonationRecord).filter_by(donation_id=id, donor_id=donor.donor_id).populate_existing().with_for_update().first() if donor else None
    if not record:
        raise HTTPException(404, "Donation record not found or not owned by you")
    if record.verification_status != "pending":
        raise HTTPException(409, "Cannot upload proof for an already reviewed donation")
    validate_upload_file(file)
    asset = upload_private_document(file, folder="donation_proofs")
    record.proof_storage_key = asset["storage_key"]
    record.proof_storage_resource_type = asset["storage_resource_type"]
    record.proof_storage_format = asset["storage_format"]
    record.proof_storage_version = asset["storage_version"]
    db.add(models.Notification(user_id=current_user.user_id, title="Donation Proof Uploaded", message=f"Proof for '{record.transaction_reference}' is pending review."))
    return record


@router.get("/donations/{id}/proof/access", response_model=schemas.PrivateDocumentAccessOut, response_class=PrivateAccessResponse)
def access_own_donation_proof(
    id: int,
    current_user: models.User = Depends(auth.get_current_donor),
    db: Session = Depends(get_db),
):
    donor = db.query(models.Donor).filter(models.Donor.user_id == current_user.user_id).first()
    donation = db.query(models.DonationRecord).filter(
        models.DonationRecord.donation_id == id,
        models.DonationRecord.donor_id == donor.donor_id,
    ).first() if donor else None
    if not donation:
        raise HTTPException(status_code=404, detail="Donation record not found")

    if donation.proof_storage_key:
        url, expires_at = create_private_download_url_from_fields(
            donation.proof_storage_key,
            donation.proof_storage_format,
            donation.proof_storage_resource_type,
        )
    elif donation.proof_file:
        raise HTTPException(410, "Legacy receipt is quarantined; arrange secure replacement with an administrator.")
    else:
        raise HTTPException(status_code=404, detail="Donation proof not found")
    return {"url": url, "expires_at": datetime.datetime.fromtimestamp(expires_at, tz=datetime.timezone.utc)}

@router.get("/donations", response_model=list[schemas.DonationRecordOut])
def get_donor_donations(current_user: models.User = Depends(auth.get_current_donor), db: Session = Depends(get_db)):
    donor = db.query(models.Donor).filter(models.Donor.user_id == current_user.user_id).first()
    if not donor:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donor record not found")

    donations = db.query(models.DonationRecord).filter(
        models.DonationRecord.donor_id == donor.donor_id
    ).order_by(models.DonationRecord.donation_date.desc()).all()
    return donations
