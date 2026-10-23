"""Snapshot financial reporting and privacy-minimized administrative archive."""
import csv
import io
import re
from contextlib import contextmanager
from datetime import datetime, time
from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy import or_, String
from . import models

ZERO = Decimal("0.00")


@contextmanager
def read_snapshot(db):
    if db.new or db.dirty or db.deleted:
        raise HTTPException(409, "Finish the current operation before generating a report")
    db.rollback()  # End only the authentication dependency's clean read transaction.
    try:
        if db.get_bind().dialect.name == "postgresql":
            db.connection(execution_options={"isolation_level": "REPEATABLE READ"})
        elif db.get_bind().dialect.name == "sqlite":
            db.connection().exec_driver_sql("BEGIN")
        yield
    finally:
        db.rollback()


def date_filter(query, column, start, end):
    if start:
        query = query.filter(column >= datetime.combine(start, time.min))
    if end:
        query = query.filter(column <= datetime.combine(end, time.max))
    return query


def financial_summary(db, campaign_id=None, start=None, end=None):
    """Amounts are record-derived Decimal sums, never cached sums or float SQL."""
    with read_snapshot(db):
        campaigns = db.query(models.FundraisingRequest).order_by(models.FundraisingRequest.request_id)
        if campaign_id is not None:
            campaigns = campaigns.filter_by(request_id=campaign_id)
        campaigns = campaigns.all()
        if campaign_id is not None and not campaigns:
            raise HTTPException(404, "Campaign not found")
        totals = {key: ZERO for key in ("verified", "pending", "rejected", "recorded_disbursed", "reserved", "remaining_verified", "available_verified")}
        records, rows = [], []
        for campaign in campaigns:
            item = {"request_id": campaign.request_id, "application_status": campaign.application_status,
                    "campaign_status": campaign.campaign_status, "target": format(campaign.amount_needed, ".2f")}
            sums = {key: ZERO for key in totals}
            donations = date_filter(db.query(models.DonationRecord).filter_by(request_id=campaign.request_id), models.DonationRecord.donation_date, start, end).all()
            payouts = date_filter(db.query(models.Disbursement).filter_by(request_id=campaign.request_id), models.Disbursement.disbursed_at, start, end).all()
            for row in donations:
                if row.verification_status in ("verified", "pending", "rejected"):
                    sums[row.verification_status] += row.amount
                records.append({"kind": "donation", "record_id": row.donation_id, "request_id": row.request_id,
                                "status": row.verification_status if row.verification_status in {"pending", "verified", "rejected"} else "unrecognized", "amount": format(row.amount, ".2f"), "recorded_at": row.donation_date.isoformat() if row.donation_date else None})
            for row in payouts:
                if row.disbursement_status == "disbursed":
                    sums["recorded_disbursed"] += row.amount_disbursed
                if row.disbursement_status == "pending":
                    sums["reserved"] += row.amount_disbursed
                records.append({"kind": "disbursement", "record_id": row.disbursement_id, "request_id": row.request_id,
                                "status": row.disbursement_status if row.disbursement_status in {"pending", "disbursed", "failed"} else "unrecognized", "amount": format(row.amount_disbursed, ".2f"), "recorded_at": row.disbursed_at.isoformat() if row.disbursed_at else None})
            sums["remaining_verified"] = sums["verified"] - sums["recorded_disbursed"]
            sums["available_verified"] = sums["remaining_verified"] - sums["reserved"]
            item.update({key: format(value, ".2f") for key, value in sums.items()})
            item["reconciliation_required"] = bool(not start and not end and (campaign.amount_raised != sums["verified"] or sums["available_verified"] < 0))
            rows.append(item)
            for key in totals:
                totals[key] += sums[key]
        return {"schema_version": 1, "currency": "NGN", "calculated_at": datetime.utcnow().isoformat(),
                "filters": {"campaign_id": campaign_id, "start": start.isoformat() if start else None, "end": end.isoformat() if end else None},
                "scope": "period_record_activity" if start or end else "all_time_record_balances",
                "notice": "Recorded external payments, not independent confirmation of bank settlement. Dates select donation submission/payout record dates; statuses are current at calculation. Date-filtered net activity is not the closing bank balance.",
                "totals": {key: format(value, ".2f") for key, value in totals.items()},
                "campaigns": rows, "transactions": sorted(records, key=lambda row: (row["recorded_at"] or "", row["kind"], row["record_id"]))}


def safe_cell(value):
    text = str(value if value is not None else "")
    if re.fullmatch(r"-?[0-9]+(?:[.][0-9]+)?", text):
        return text
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")) else text


def summary_csv(report):
    # Deliberately exclude names, matric numbers, references, stories, notes,
    # banking details, medical evidence and URLs. IDs support authorized tracing.
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["section", "request_id", "record_id", "kind", "status", "recorded_at", "amount", "metric", "value"])
    for key, value in {"currency": report["currency"], "calculated_at": report["calculated_at"], "scope": report["scope"], "notice": report["notice"], **report["filters"]}.items():
        writer.writerow(["metadata", "", "", "", "", "", "", key, safe_cell(value)])
    for key, value in report["totals"].items():
        writer.writerow(["summary", "", "", "", "", "", "", key, safe_cell(value)])
    for campaign in report["campaigns"]:
        for key in report["totals"]:
            writer.writerow(["campaign", campaign["request_id"], "", "", "", "", "", key, safe_cell(campaign[key])])
    for row in report["transactions"]:
        writer.writerow(["transaction", row["request_id"], row["record_id"], row["kind"], safe_cell(row["status"]), safe_cell(row["recorded_at"]), safe_cell(row["amount"]), "", ""])
    return output.getvalue()


def archive(db, kind, q, state, start, end, faculty, department, offset, limit):
    """Allowlisted projections only; never serialize whole ORM/private objects."""
    configurations = {
        "students": (models.Student, "student_id", None),
        "applications": (models.FundraisingRequest, "request_id", "date_submitted"),
        "campaigns": (models.FundraisingRequest, "request_id", "date_submitted"),
        "donations": (models.DonationRecord, "donation_id", "donation_date"),
        "disbursements": (models.Disbursement, "disbursement_id", "disbursed_at"),
        "verification": (models.VerificationChecklist, "checklist_id", "reviewed_at"),
        "reports": (models.Report, "report_id", "date_generated"),
    }
    model, key, date_name = configurations[kind]
    query = db.query(model)
    if model is models.Student:
        student = models.Student
        text_columns = [student.matric_number, student.faculty, student.department]
        state_column = student.student_status
    elif model is models.Report:
        text_columns, state_column = [model.report_type], model.report_type
    else:
        if model is not models.FundraisingRequest:
            query = query.join(models.FundraisingRequest, model.request_id == models.FundraisingRequest.request_id)
        query = query.join(models.Student, models.FundraisingRequest.student_id == models.Student.student_id)
        student = models.Student
        text_columns = [models.FundraisingRequest.title, student.matric_number]
        if model is models.DonationRecord:
            text_columns.append(model.transaction_reference)
        if model is models.Disbursement:
            text_columns.append(model.payment_reference)
        state_column = {"applications": models.FundraisingRequest.application_status, "campaigns": models.FundraisingRequest.campaign_status,
                        "donations": models.DonationRecord.verification_status, "disbursements": models.Disbursement.disbursement_status,
                        "verification": models.FundraisingRequest.application_status}[kind]
    if q:
        # Escape wildcard syntax: the search is literal, not an arbitrary pattern.
        pattern = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        query = query.filter(or_(*[column.ilike(pattern, escape="\\") for column in text_columns], getattr(model, key).cast(String).ilike(pattern, escape="\\")))
    if faculty or department:
        if model is models.Report:
            raise HTTPException(400, "Stored reports have no faculty/department attribution; clear these filters")
        if faculty:
            query = query.filter(student.faculty == faculty)
        if department:
            query = query.filter(student.department == department)
    if state:
        query = query.filter(state_column == state)
    if date_name:
        query = date_filter(query, getattr(model, date_name), start, end)
    elif start or end:
        raise HTTPException(400, "Student profiles have no submission date; use application date filters")
    total = query.count()
    result = []
    for row in query.order_by(getattr(model, key).desc()).offset(offset).limit(limit):
        item = {"kind": kind, "id": getattr(row, key)}
        if model is models.Student:
            item.update(student_id=row.student_id, matric_number=row.matric_number, faculty=row.faculty, department=row.department, status=row.student_status)
        elif model is models.Report:
            item.update(report_type=row.report_type, recorded_at=row.date_generated)
        else:
            item["request_id"] = row.request_id
            item["status"] = getattr(row, state_column.key) if model is not models.VerificationChecklist else row.request.application_status
            if model is models.FundraisingRequest:
                item.update(student_id=row.student_id, application_status=row.application_status, campaign_status=row.campaign_status)
            elif model is models.VerificationChecklist:
                item.update(student_status_pathway=row.student_status_pathway, evidence_pathway=row.evidence_pathway, decision_recorded=row.decision_recorded)
            else:
                item["amount"] = format(row.amount if model is models.DonationRecord else row.amount_disbursed, ".2f")
            item["recorded_at"] = getattr(row, date_name)
        result.append(item)
    return {"kind": kind, "total": total, "offset": offset, "limit": limit, "items": result}
