"""Calculated reports, internal coordination and authorized archive."""
import json
from datetime import date
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session
from .. import models, auth, reporting, coordination
from ..database import get_db
from ..cloudinary_helper import PrivateAccessResponse

router = APIRouter(prefix="/admin/records", tags=["Administrative records"], default_response_class=PrivateAccessResponse)


def registered_administrator(current_user=Depends(auth.get_current_admin), db: Session = Depends(get_db)):
    if not db.query(models.Administrator).filter_by(user_id=current_user.user_id).first():
        raise HTTPException(403, "Administrator profile required")
    return current_user


def filters(campaign_id: int | None = Query(None, ge=1), start: date | None = None, end: date | None = None):
    if start and end and start > end:
        raise HTTPException(422, "Start date must not follow end date")
    return {"campaign_id": campaign_id, "start": start, "end": end}


def private_response(content, filename):
    return Response(content, media_type="text/csv; charset=utf-8", headers={
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Cache-Control": "no-store, private", "X-Content-Type-Options": "nosniff"})


@router.get("/financial-summary")
def summary(options: dict = Depends(filters), current_user=Depends(registered_administrator), db: Session = Depends(get_db)):
    return reporting.financial_summary(db, **options)


@router.get("/financial-summary.csv")
def export_summary(options: dict = Depends(filters), current_user=Depends(registered_administrator), db: Session = Depends(get_db)):
    return private_response(reporting.summary_csv(reporting.financial_summary(db, **options)), "campusaid-recorded-finances.csv")


@router.post("/financial-reports", status_code=201)
def save_report(options: dict = Depends(filters), current_user=Depends(registered_administrator), db: Session = Depends(get_db)):
    snapshot = reporting.financial_summary(db, **options)
    administrator = db.query(models.Administrator).filter_by(user_id=current_user.user_id).first()
    if not administrator:
        raise HTTPException(403, "Administrator profile required")
    record = models.Report(admin_id=administrator.admin_id, report_type="Calculated financial snapshot v1", report_description=json.dumps(snapshot))
    db.add(record)
    db.flush()
    db.add(models.ActivityLog(admin_id=administrator.admin_id, action="generate_financial_snapshot", target_type="report", target_id=record.report_id,
                              details="Privacy-minimized record-derived snapshot; not bank settlement confirmation"))
    db.commit()
    return {"report_id": record.report_id, "calculated_at": snapshot["calculated_at"], "totals": snapshot["totals"]}


@router.get('/financial-summary.xlsx')
def export_excel(options: dict = Depends(filters), current_user=Depends(registered_administrator), db: Session = Depends(get_db)):
    from ..excel_reporting import workbook_bytes
    return Response(workbook_bytes(reporting.financial_summary(db, **options)),
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition':'attachment; filename="campusaid-recorded-finances.xlsx"',
                 'Cache-Control':'no-store, private','X-Content-Type-Options':'nosniff'})


@router.get("/archive")
def archive(kind: Literal["students", "applications", "campaigns", "donations", "verification", "disbursements", "reports"] = "applications",
            q: str = Query("", max_length=100), state: str = Query("", max_length=80), start: date | None = None, end: date | None = None,
            faculty: str = Query("", max_length=150), department: str = Query("", max_length=150),
            offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=200),
            current_user=Depends(registered_administrator), db: Session = Depends(get_db)):
    if start and end and start > end:
        raise HTTPException(422, "Start date must not follow end date")
    return reporting.archive(db, kind, q.strip(), state.strip(), start, end, faculty, department, offset, limit)


@router.get("/coordination/{student_id}")
def history(student_id: int, exclude_request_id: int | None = None, current_user=Depends(registered_administrator), db: Session = Depends(get_db)):
    student = db.get(models.Student, student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    current = db.get(models.FundraisingRequest, exclude_request_id) if exclude_request_id else None
    return {"student_id": student_id, "matric_number": student.matric_number, "faculty": student.faculty, "department": student.department,
            "policy": "One open application per student. Previous assistance requires documented review, not automatic rejection. No external university integration.",
            "requests": coordination.assistance_history(db, student_id, exclude_request_id),
            "review_required_ids": [row["request_id"] for row in coordination.relevant_assistance(db, current)]
                if current is not None
                and current.student_id == student_id else []}
