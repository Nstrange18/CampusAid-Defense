"""Saved private enquiry threads; never mutates money or verification decisions."""
from datetime import datetime
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session
from .. import models, auth
from ..database import get_db
from ..financial import financial_transaction
from ..cloudinary_helper import upload_private_document, create_private_download_url_from_fields, PrivateAccessResponse
from ..utils import validate_upload_file, rate_limit_upload

router = APIRouter(prefix="/enquiries", tags=["Private enquiries"], default_response_class=PrivateAccessResponse)


class MessageInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    message: str = Field(..., min_length=10, max_length=3000)
    client_key: str = Field(..., min_length=16, max_length=80)


class CreateInput(MessageInput):
    enquiry_type: Literal["donor_payment", "support_delivery"]
    related_id: int = Field(..., gt=0)


class StatusInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    status: Literal["open", "in_review", "waiting_user", "resolved"]
    resolution: str | None = Field(None, min_length=10, max_length=1000)


def administrator(db, user):
    return user.role == "admin" and db.query(models.Administrator).filter_by(user_id=user.user_id).first()


def access(db, user, identifier, lock=False):
    query = db.query(models.Enquiry).filter_by(enquiry_id=identifier).populate_existing()
    row = (query.with_for_update() if lock else query).first()
    if not row or (row.owner_id != user.user_id and not administrator(db, user)):
        raise HTTPException(404, "Enquiry not found")
    return row


def notify(db, row, user, title, to_admins=False):
    recipients = db.query(models.User.user_id).join(models.Administrator).filter(models.User.role == "admin", models.User.account_status == "active").all() if to_admins else [(row.owner_id,)]
    for (uid,) in set(recipients):
        if uid != user.user_id:
            db.add(models.Notification(user_id=uid, enquiry_id=row.enquiry_id, title=title,
                message=f"{'Payment' if row.enquiry_type == 'donor_payment' else 'Support delivery'} enquiry #{row.enquiry_id}, support request #{row.request_id}. Open the private conversation for the update."))


def audit(db, user, row, action):
    admin = administrator(db, user)
    if admin:
        db.add(models.ActivityLog(admin_id=admin.admin_id, action=action, target_type="enquiry", target_id=row.enquiry_id))


def view(db, row):
    messages = db.query(models.EnquiryMessage).filter_by(enquiry_id=row.enquiry_id).order_by(models.EnquiryMessage.message_id).all()
    request = db.get(models.FundraisingRequest, row.request_id)
    donation = db.get(models.DonationRecord, row.donation_id) if row.donation_id else None
    return dict(enquiry_id=row.enquiry_id, enquiry_type=row.enquiry_type, request_id=row.request_id,
        request_title=request.title if request else None,
        transaction_reference=donation.transaction_reference if donation else None,
        donation_id=row.donation_id, status=row.status, resolution=row.resolution, created_at=row.created_at, updated_at=row.updated_at,
        messages=[dict(message_id=m.message_id, sender_id=m.sender_id, sender_role=db.get(models.User,m.sender_id).role,
                       message=m.message, created_at=m.created_at, evidence_available=bool(m.storage_key),
                       is_status_event=m.client_key.startswith('status-') and m.message.startswith('Status changed from ') and db.get(models.User,m.sender_id).role == 'admin') for m in messages])


@router.get("")
def listing(current_user=Depends(auth.get_current_user), db: Session = Depends(get_db), offset: int = 0):
    if offset < 0:
        raise HTTPException(422, "Invalid offset")
    query = db.query(models.Enquiry)
    if not administrator(db, current_user):
        query = query.filter_by(owner_id=current_user.user_id)
    return [view(db,row) for row in query.order_by(models.Enquiry.updated_at.desc()).offset(offset).limit(50)]


@router.get("/{id}")
def read(id: int, current_user=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return view(db, access(db,current_user,id))


@router.post("", status_code=201)
@financial_transaction
def create(payload: CreateInput, current_user=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    # Serialize creation per owner and retry key, without modifying the user.
    db.query(models.User).filter_by(user_id=current_user.user_id).with_for_update().first()
    previous = db.query(models.EnquiryMessage).filter_by(client_key=payload.client_key).first()
    if previous:
        row = access(db,current_user,previous.enquiry_id)
        if previous.sender_id != current_user.user_id or previous.message != payload.message or row.enquiry_type != payload.enquiry_type or (row.donation_id if row.enquiry_type == "donor_payment" else row.request_id) != payload.related_id:
            raise HTTPException(409, "Retry key conflicts with an existing message")
        return view(db,row)
    donation_id = None
    if payload.enquiry_type == "donor_payment":
        donor = db.query(models.Donor).filter_by(user_id=current_user.user_id).first()
        donation = db.get(models.DonationRecord,payload.related_id)
        if current_user.role != "donor" or not donor or not donation or donation.donor_id != donor.donor_id:
            raise HTTPException(404,"Donation not found")
        donation_id, request_id = donation.donation_id, donation.request_id
    else:
        student = db.query(models.Student).filter_by(user_id=current_user.user_id).first()
        request = db.get(models.FundraisingRequest,payload.related_id)
        if current_user.role != "student" or not student or not request or request.student_id != student.student_id or request.application_status != "approved":
            raise HTTPException(404,"Approved support request not found")
        request_id = request.request_id
    existing = db.query(models.Enquiry).filter_by(owner_id=current_user.user_id,enquiry_type=payload.enquiry_type,request_id=request_id).filter(models.Enquiry.status != "resolved")
    if donation_id:
        existing = existing.filter_by(donation_id=donation_id)
    if existing.first():
        raise HTTPException(409,"An open enquiry already exists for this record; reply to its existing thread")
    row = models.Enquiry(enquiry_type=payload.enquiry_type, donation_id=donation_id, request_id=request_id, owner_id=current_user.user_id)
    db.add(row); db.flush()
    db.add(models.EnquiryMessage(enquiry_id=row.enquiry_id,sender_id=current_user.user_id,message=payload.message,client_key=payload.client_key))
    notify(db,row,current_user,"New Private Enquiry",True)
    db.flush()
    return view(db,row)


@router.post("/{id}/messages", status_code=201)
@financial_transaction
def reply(id: int, payload: MessageInput, current_user=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    row = access(db,current_user,id,True)
    existing = db.query(models.EnquiryMessage).filter_by(client_key=payload.client_key).first()
    if existing:
        if existing.enquiry_id != id or existing.sender_id != current_user.user_id or existing.message != payload.message:
            raise HTTPException(409,"Retry key conflicts with an existing message")
        return view(db,row)
    if row.status == "resolved":
        raise HTTPException(409,"This enquiry is resolved; an Administrator must reopen it before replies")
    db.add(models.EnquiryMessage(enquiry_id=id,sender_id=current_user.user_id,message=payload.message,client_key=payload.client_key))
    row.updated_at = datetime.utcnow()
    is_admin = bool(administrator(db,current_user))
    notify(db,row,current_user,"Private Enquiry Reply",not is_admin)
    audit(db,current_user,row,"reply_enquiry")
    db.flush()
    return view(db,row)


@router.put("/{id}/status")
@financial_transaction
def update_status(id: int, payload: StatusInput, current_user=Depends(auth.get_current_admin), db: Session = Depends(get_db)):
    row = access(db,current_user,id,True)
    if not administrator(db,current_user):
        raise HTTPException(403,"Administrator profile required")
    if row.status == payload.status:
        return view(db,row)
    if payload.status == "resolved" and not payload.resolution:
        raise HTTPException(422,"Record a resolution reason (10–1000 characters)")
    previous_status = row.status
    row.status, row.resolution, row.updated_at = payload.status, payload.resolution, datetime.utcnow()
    import uuid
    db.add(models.EnquiryMessage(enquiry_id=id,sender_id=current_user.user_id,
        client_key="status-"+str(uuid.uuid4()),message=f"Status changed from {previous_status} to {payload.status}. " + (payload.resolution or "Administrator review continues.")))
    notify(db,row,current_user,"Private Enquiry Resolved" if payload.status == "resolved" else "Private Enquiry Status Changed")
    audit(db,current_user,row,"update_enquiry_status")
    db.flush()
    return view(db,row)


@router.post("/{id}/messages/{message_id}/evidence", dependencies=[Depends(rate_limit_upload)])
@financial_transaction
def attach(id: int, message_id: int, file: UploadFile = File(...), current_user=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    row = access(db,current_user,id,True)
    message = db.query(models.EnquiryMessage).filter_by(message_id=message_id,enquiry_id=id,sender_id=current_user.user_id).first()
    if not message:
        raise HTTPException(404,"Your message was not found")
    if row.status == "resolved":
        raise HTTPException(409,"Enquiry is resolved")
    if not message.storage_key:
        validate_upload_file(file)
        for key,value in upload_private_document(file,folder="enquiry_evidence").items():
            setattr(message,key,value)
        row.updated_at = datetime.utcnow()
    db.flush()
    return view(db,row)


@router.get("/{id}/messages/{message_id}/evidence/access")
def evidence(id: int, message_id: int, current_user=Depends(auth.get_current_user), db: Session = Depends(get_db)):
    access(db,current_user,id)
    message = db.query(models.EnquiryMessage).filter_by(message_id=message_id,enquiry_id=id).first()
    if not message or not message.storage_key:
        raise HTTPException(404,"Private evidence not found")
    url,expires = create_private_download_url_from_fields(message.storage_key,message.storage_format,message.storage_resource_type)
    return {"url":url,"expires_at":datetime.fromtimestamp(expires).isoformat()+"Z"}
