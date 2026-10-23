"""Delivery confirmation is separate from funding and recorded external payment."""
from datetime import datetime
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session
from .. import models, auth
from ..database import get_db
from ..financial import financial_transaction, lock_campaign, balances
from ..cloudinary_helper import PrivateAccessResponse

router = APIRouter(tags=["Support delivery"], default_response_class=PrivateAccessResponse)


class Confirmation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    status: Literal["in_progress", "fulfilled"]
    note: str = Field(..., min_length=20, max_length=1000)


@router.put("/admin/requests/{id}/fulfillment")
@financial_transaction
def confirm(id: int, payload: Confirmation, current_user=Depends(auth.get_current_super_admin), db: Session = Depends(get_db)):
    admin = auth.get_current_super_admin(current_user,db)
    administrator = db.query(models.Administrator).filter_by(user_id=admin.user_id).first()
    request = lock_campaign(db,id)
    if request.application_status != "approved":
        raise HTTPException(409,"Only approved support can be tracked for delivery")
    if request.fulfillment_status == "fulfilled":
        raise HTTPException(409,"Delivery was already confirmed; corrections require reviewed reconciliation")
    raised, paid, reserved = balances(db,request)
    if payload.status == "fulfilled" and (raised < request.amount_needed or paid != raised or reserved != paid):
        raise HTTPException(409,"Full support delivery confirmation requires full verified funding and all funds recorded as disbursed")
    request.fulfillment_status, request.fulfillment_note = payload.status, payload.note.strip()
    request.fulfilled_by = administrator.admin_id
    request.fulfilled_at = datetime.utcnow() if payload.status == "fulfilled" else None
    db.add(models.ActivityLog(admin_id=administrator.admin_id, action="update_support_fulfillment", target_type="fundraising_request",target_id=id,details=payload.status))
    db.add(models.Notification(user_id=request.student.user_id,title="Support Delivery Updated",message=f"Support request #{id}: delivery status is {payload.status}. Open your private request for the recorded update."))
    return {"request_id":id,"fulfillment_status":request.fulfillment_status,"fulfillment_note":request.fulfillment_note,"fulfilled_at":request.fulfilled_at}


@router.get("/students/requests/{id}/delivery")
def student_progress(id: int, current_user=Depends(auth.get_current_student), db: Session = Depends(get_db)):
    student=db.query(models.Student).filter_by(user_id=current_user.user_id).first()
    request=db.query(models.FundraisingRequest).filter_by(request_id=id,student_id=student.student_id if student else -1).first()
    if not request:
        raise HTTPException(404,"Support request not found")
    # Deliberately exclude payment references, recipient verification and institution banking.
    return {"request_id":id,"campaign_status":request.campaign_status,"fulfillment_status":request.fulfillment_status or "historical_unknown",
        "fulfillment_note":request.fulfillment_note,"payments":[{"amount":p.amount_disbursed,"status":p.disbursement_status,"recorded_at":p.disbursed_at,"purpose":p.approved_purpose or request.purpose} for p in request.disbursements]}
