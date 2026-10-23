"""Owner-only server drafts; explicit preparation/submission, never publication."""
import json
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session
from .. import models, auth
from ..database import get_db
from ..financial import financial_transaction
from ..coordination import open_requests
from ..support_workflow import DraftSave, CompleteDetails, request_fields
from ..verification import STUDENT_DOCUMENTS, SUPPORT_DOCUMENTS
from ..cloudinary_helper import PrivateAccessResponse

router = APIRouter(prefix="/students/support-draft", tags=["Support request drafts"], default_response_class=PrivateAccessResponse)


def owner(db, user):
    student = db.query(models.Student).filter_by(user_id=user.user_id).populate_existing().with_for_update().first()
    if not student:
        raise HTTPException(404, "Student profile not found")
    return student


def result(db, draft):
    request = db.get(models.FundraisingRequest, draft.request_id) if draft and draft.request_id else None
    return {"data": json.loads(draft.payload) if draft else {}, "revision": draft.revision if draft else 0,
            "request_id": draft.request_id if draft else None, "submitted_at": draft.submitted_at if draft else None,
            "application_status": request.application_status if request else "draft",
            "documents": [{"document_id": d.document_id, "document_type": d.document_type, "private_access_available": bool(d.storage_key)} for d in request.documents] if request else []}


@router.get("")
def read(current_user=Depends(auth.get_current_student), db: Session = Depends(get_db)):
    student = owner(db, current_user)
    return result(db, db.get(models.SupportDraft, student.student_id))


@router.put("")
@financial_transaction
def save(payload: DraftSave, current_user=Depends(auth.get_current_student), db: Session = Depends(get_db)):
    student = owner(db, current_user)
    draft = db.get(models.SupportDraft, student.student_id)
    if draft and payload.revision != draft.revision:
        raise HTTPException(409, "Draft changed in another tab. Reload before saving; your current text has not been overwritten.")
    if not draft and payload.revision != 0:
        raise HTTPException(409, "Reload the draft before saving")
    if draft and draft.submitted_at:
        if open_requests(db, student.student_id).first():
            raise HTTPException(409, "An existing support request is still open; track it from your dashboard")
        draft.request_id, draft.submitted_at = None, None
    if open_requests(db, student.student_id, draft.request_id if draft else None).first():
        raise HTTPException(409, "An existing support request is still open; track it from your dashboard")
    if not draft:
        draft = models.SupportDraft(student_id=student.student_id, revision=0)
        db.add(draft)
    draft.payload = payload.data.model_dump_json()
    draft.revision += 1
    draft.updated_at = datetime.utcnow()
    if draft.request_id:
        try:
            complete = CompleteDetails(**payload.data.model_dump())
        except ValidationError:
            # Partial draft can be saved, but linked request retains last valid details.
            complete = None
        if complete:
            request = db.get(models.FundraisingRequest, draft.request_id)
            if request.application_status != "draft":
                raise HTTPException(409, "Submitted requests cannot be edited through draft save")
            for field, value in request_fields(complete).items():
                setattr(request, field, value)
            request.public_consent_at = datetime.utcnow() if complete.public_consent else None
    db.flush()
    return result(db, draft)


def complete_draft(db, user):
    student = owner(db, user)
    draft = db.get(models.SupportDraft, student.student_id)
    if not draft:
        raise HTTPException(400, "Save your support request details first")
    try:
        data = CompleteDetails(**json.loads(draft.payload))
    except ValidationError as error:
        raise HTTPException(422, [{"loc": list(e["loc"]), "msg": e["msg"]} for e in error.errors()]) from None
    return student, draft, data


@router.post("/prepare")
@financial_transaction
def prepare(current_user=Depends(auth.get_current_student), db: Session = Depends(get_db)):
    student, draft, data = complete_draft(db, current_user)
    if draft.submitted_at:
        raise HTTPException(409, "This support request is already submitted")
    if open_requests(db, student.student_id, draft.request_id).first():
        raise HTTPException(409, "An existing support request is still open")
    if not draft.request_id:
        request = models.FundraisingRequest(student_id=student.student_id, **request_fields(data),
            amount_raised=0, status="pending", application_status="draft", campaign_status="unpublished")
        db.add(request)
        db.flush()
        draft.request_id = request.request_id
    draft.revision += 1
    db.flush()
    return result(db, draft)


@router.post("/submit")
@financial_transaction
def submit(current_user=Depends(auth.get_current_student), db: Session = Depends(get_db)):
    student, draft, data = complete_draft(db, current_user)
    if draft.submitted_at:
        return result(db, draft)  # Safe retry after an ambiguous success response.
    if not draft.request_id:
        raise HTTPException(400, "Complete the evidence step first")
    if open_requests(db, student.student_id, draft.request_id).first():
        raise HTTPException(409, "Another open support request exists")
    request = db.get(models.FundraisingRequest, draft.request_id)
    types = {d.document_type for d in request.documents if d.storage_key}
    missing = []
    if not types.intersection(STUDENT_DOCUMENTS):
        missing.append("student-status evidence")
    if not types.intersection(SUPPORT_DOCUMENTS.values()):
        missing.append("ONE accepted disability-support evidence document")
    if missing and not data.institutional_verification:
        raise HTTPException(400, "Provide " + " and ".join(missing) + ", or explicitly request institutional verification in Step 2")
    if data.public_consent and not 20 <= len(data.public_story) <= 3000:
        raise HTTPException(422, "Publication consent requires a public story of 20–3000 characters")
    for field, value in request_fields(data).items():
        setattr(request, field, value)
    request.public_consent_at = datetime.utcnow() if data.public_consent else None
    request.application_status = "awaiting_institutional_verification" if missing or data.institutional_verification else "submitted"
    request.campaign_status = "unpublished"
    request.fulfillment_status = "not_started"
    request.date_submitted = draft.submitted_at = datetime.utcnow()
    draft.revision += 1
    db.add(models.Notification(user_id=current_user.user_id, title="Support Request Submitted", message=f"Support request #{request.request_id}: " + ("awaiting institutional verification; this is not successful verification." if missing else "submitted for administrator review.")))
    db.flush()
    return result(db, draft)
