"""Internal coordination policy; no external departmental integration implied."""
import json
from decimal import Decimal
from fastapi import HTTPException
from . import models

OPEN_APPLICATIONS = ("submitted", "awaiting_institutional_verification", "under_review", "changes_requested", "approved")
TERMINAL_CAMPAIGNS = ("closed", "cancelled")


def open_requests(db, student_id, exclude=None):
    query = db.query(models.FundraisingRequest).filter(
        models.FundraisingRequest.student_id == student_id,
        models.FundraisingRequest.application_status.in_(OPEN_APPLICATIONS),
        models.FundraisingRequest.campaign_status.notin_(TERMINAL_CAMPAIGNS))
    if exclude is not None:
        query = query.filter(models.FundraisingRequest.request_id != exclude)
    return query


def assistance_history(db, student_id, exclude=None):
    requests = db.query(models.FundraisingRequest).filter_by(student_id=student_id).order_by(models.FundraisingRequest.date_submitted.desc()).all()
    result = []
    for request in requests:
        if request.request_id == exclude:
            continue
        verified = sum((row.amount for row in db.query(models.DonationRecord).filter_by(request_id=request.request_id, verification_status="verified")), Decimal("0.00"))
        paid = sum((row.amount_disbursed for row in db.query(models.Disbursement).filter_by(request_id=request.request_id, disbursement_status="disbursed")), Decimal("0.00"))
        result.append({"request_id": request.request_id, "title": request.title,
                       "amount_needed": format(request.amount_needed, ".2f"),
                       "fulfillment_status": request.fulfillment_status,
                       "fulfilled_at": request.fulfilled_at,
                       "application_status": request.application_status,
                       "campaign_status": request.campaign_status, "purpose": request.purpose,
                       "requested_support_type": request.requested_support_type, "submitted_at": request.date_submitted,
                       "verified": format(verified, ".2f"), "recorded_disbursed": format(paid, ".2f")})
    return result


def review_before_approval(db, request, decision_data, admin_id):
    # Same student lock as submission: serializes approval/submission on PostgreSQL.
    db.query(models.Student).filter_by(student_id=request.student_id).with_for_update().first()
    if open_requests(db, request.student_id, request.request_id).first():
        raise HTTPException(409, "Another open application exists for this student. Review and resolve the overlap before approval.")
    prior = relevant_assistance(db, request)
    if prior:
        note = decision_data.get("duplicate_review_note", "")
        if not isinstance(note, str) or not 20 <= len(note.strip()) <= 500:
            raise HTTPException(400, "Previous assistance exists. Record a 20–500 character duplicate-support review explaining why this is distinct/repeat support; omit medical details.")
        db.add(models.ActivityLog(admin_id=admin_id, action="duplicate_support_review", target_type="fundraising_request",
                                  target_id=request.request_id, details=json.dumps({"policy": "internal-overlap-v1",
                                  "prior_request_ids": [row["request_id"] for row in prior], "review_note": note.strip()})))


def relevant_assistance(db, request):
    """Explainable same-student matching; no external records or AI decisions."""
    def normalized(value):
        return " ".join((value or "").casefold().split())
    return [row for row in assistance_history(db, request.student_id, request.request_id)
            if Decimal(row["verified"]) > 0 or Decimal(row["recorded_disbursed"]) > 0
            or normalized(row["purpose"]) == normalized(request.purpose) != ""
            or normalized(row["requested_support_type"]) == normalized(request.requested_support_type) != ""]
