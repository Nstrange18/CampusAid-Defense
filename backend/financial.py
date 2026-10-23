"""Shared transaction and balance rules for recorded external payments."""
from decimal import Decimal
from functools import wraps
from inspect import signature

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, OperationalError
from . import models

ZERO = Decimal("0.00")
RECIPIENT_TYPES = {"school", "hostel", "hospital", "vendor", "transport", "institutional_service"}


def financial_transaction(function):
    """One commit for money, lifecycle, notifications and audit records.

    Auth dependencies may have opened a read transaction already. End only that
    clean read transaction before SQLite's BEGIN IMMEDIATE. PostgreSQL handlers
    serialize on the campaign row, then (when needed) the donation row.
    """
    @wraps(function)
    def wrapped(*args, **kwargs):
        db = signature(function).bind(*args, **kwargs).arguments["db"]
        if db.new or db.dirty or db.deleted:
            raise HTTPException(409, "Finish the existing database operation before changing finances")
        db.rollback()
        try:
            if db.get_bind().dialect.name == "sqlite":
                db.connection().exec_driver_sql("BEGIN IMMEDIATE")
            result = function(*args, **kwargs)
            db.commit()
            return result
        except HTTPException:
            db.rollback()
            raise
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, "Payment reference already used or financial record changed; refresh before retrying") from None
        except OperationalError as error:
            db.rollback()
            code = getattr(error.orig, "pgcode", None)
            if code in {"40001", "40P01", "55P03"} or "locked" in str(error.orig).lower() or "busy" in str(error.orig).lower():
                raise HTTPException(409, "Another financial operation is in progress; refresh and retry") from None
            raise
        except Exception:
            db.rollback()
            raise
    return wrapped


def lock_campaign(db, request_id):
    request = db.query(models.FundraisingRequest).filter_by(request_id=request_id).populate_existing().with_for_update().first()
    if not request:
        raise HTTPException(404, "Campaign not found")
    return request


def lock_donation(db, donation_id):
    # The first lookup supplies the immutable campaign FK. Always acquire the
    # campaign lock first, so verification/rejection use the same lock order.
    row = db.query(models.DonationRecord.request_id).filter_by(donation_id=donation_id).first()
    if not row:
        raise HTTPException(404, "Donation record not found")
    request = lock_campaign(db, row.request_id)
    donation = db.query(models.DonationRecord).filter_by(donation_id=donation_id).populate_existing().with_for_update().first()
    if not donation or donation.request_id != request.request_id:
        raise HTTPException(409, "Donation changed; refresh before retrying")
    if donation.verification_status != "pending":
        raise HTTPException(409, "Donation has already been processed")
    return request, donation


def balances(db, request):
    # Sum Decimal row values, not binary-float aggregates on SQLite.
    donations = db.query(models.DonationRecord).filter_by(request_id=request.request_id, verification_status="verified").all()
    payouts = db.query(models.Disbursement).filter_by(request_id=request.request_id).all()
    if any(d.amount <= ZERO for d in donations) or any(p.amount_disbursed <= ZERO for p in payouts):
        raise HTTPException(409, "Historical financial amounts require reconciliation")
    if any(p.disbursement_status not in {"pending", "disbursed", "failed"} for p in payouts):
        raise HTTPException(409, "Historical payout states require reconciliation")
    raised = sum((d.amount for d in donations), ZERO)
    paid = sum((p.amount_disbursed for p in payouts if p.disbursement_status == "disbursed"), ZERO)
    reserved = sum((p.amount_disbursed for p in payouts if p.disbursement_status in {"pending", "disbursed"}), ZERO)
    if request.amount_raised != raised or reserved > raised:
        raise HTTPException(409, "Campaign balance does not match financial records; administrator reconciliation required")
    return raised, paid, reserved


def closure_ready(db, request, raised, paid, reserved):
    if raised < request.amount_needed or raised <= ZERO or paid != raised or reserved != paid:
        return False
    payouts = db.query(models.Disbursement).filter_by(request_id=request.request_id, disbursement_status="disbursed").all()
    return all((not p.policy_version) or (p.recipient_type in RECIPIENT_TYPES and p.evidence_storage_key and p.payment_reason and p.recipient_verification and p.approved_purpose == request.purpose) for p in payouts)
