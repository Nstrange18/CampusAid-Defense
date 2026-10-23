"""Two independent evidence groups; no diagnoses or photographs required."""
from datetime import datetime
from fastapi import HTTPException

STUDENT_DOCUMENTS = {"student_id_card", "matriculation_evidence", "admission_registration"}
SUPPORT_DOCUMENTS = {
    "medical_professional": "medical_professional_report",
    "government_certificate": "government_disability_certificate",
    "university_support_office": "university_support_office",
    "accessibility_assessment": "accessibility_assessment",
}
DOCUMENT_TYPES = STUDENT_DOCUMENTS | set(SUPPORT_DOCUMENTS.values()) | {
    "assistive_device_quote", "support_cost_quote", "approved_alternative",
}


def record_basis(checklist, payload, administrator, db):
    """Only a Platform Administrator may attest institutional alternatives.

    References identify the institutional record/check, not medical details.
    Standard reviewers may retain an unchanged authorized basis.
    """
    fields = ("student_status_pathway", "student_status_reference", "alternative_reference", "evidence_pathway")
    values = {name: getattr(payload, name) for name in fields}
    alternative = values["student_status_pathway"] == "previously_verified" or values["evidence_pathway"] == "approved_alternative"
    changed = any(getattr(checklist, name) != value for name, value in values.items())
    if alternative and (changed or not checklist.alternative_authorized_by):
        if not administrator.is_super_admin:
            raise HTTPException(403, "A Platform Administrator must authorize a new or changed institutional verification alternative")
        if values["student_status_pathway"] == "previously_verified" and not values["student_status_reference"]:
            raise HTTPException(400, "Record the prior institutional student verification reference and check performed")
        if values["evidence_pathway"] == "approved_alternative" and not values["alternative_reference"]:
            raise HTTPException(400, "Record the institutional alternative reference and check performed")
        checklist.alternative_authorized_by = administrator.admin_id
        checklist.alternative_authorized_at = datetime.utcnow()
        from .models import ActivityLog
        db.add(ActivityLog(admin_id=administrator.admin_id, action="authorize_verification_alternative",
                           target_type="fundraising_request", target_id=checklist.request_id,
                           details="Institutional verification basis authorized; reference held in restricted checklist"))
    elif not alternative:
        checklist.alternative_authorized_by = None
        checklist.alternative_authorized_at = None
    for name, value in values.items():
        setattr(checklist, name, value)


def require_evidence(request, checklist):
    # Legacy public references are quarantined and cannot count as reviewed proof.
    types = {doc.document_type for doc in request.documents if doc.storage_key}
    authorized = bool(checklist.alternative_authorized_by and checklist.alternative_authorized_at)
    if checklist.student_status_pathway == "previously_verified":
        student_ok = authorized and bool(checklist.student_status_reference)
    else:
        student_ok = checklist.student_status_pathway in STUDENT_DOCUMENTS and checklist.student_status_pathway in types
    if not student_ok:
        raise HTTPException(400, "Student-status verification requires a matching private student ID, matriculation/admission record, or an authorized institutional reference")
    if checklist.evidence_pathway == "approved_alternative":
        support_ok = authorized and bool(checklist.alternative_reference)
    else:
        support_ok = SUPPORT_DOCUMENTS.get(checklist.evidence_pathway) in types
    if not support_ok:
        raise HTTPException(400, "Disability-support verification requires ONE matching private evidence document or a documented authorized institutional alternative; quotes and photographs are not conclusive evidence")
