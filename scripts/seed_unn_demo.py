"""Atomic, local-only fictional UNN demonstration seed. Default: validate plan only.

Uses the existing ASGI API and its authorization/validation. Route commits release
savepoints inside one outer transaction; they cannot commit a partial dataset.
No dependency overrides other than the database session; rate limits stay enabled.
"""
from datetime import datetime, timezone
from decimal import Decimal
from io import BytesIO
import argparse
import asyncio
import hashlib
import json
import os
from pathlib import Path
import secrets
import sys
import time
from urllib.parse import urlencode, urlsplit


class LocalASGIClient:
    """Small in-process HTTP harness, matching the existing backend test pattern."""
    def __init__(self, app):
        self.app = app

    def request(self, method, path, headers=None, data=None, files=None, json=None):
        import json as codec
        target = urlsplit(path)
        assert not target.scheme and not target.netloc, "Only relative local API paths allowed"
        headers = dict(headers or {})
        if files:
            boundary = "CampusAidDemo" + secrets.token_hex(16)
            pieces = []
            for name, value in (data or {}).items():
                pieces.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
            for name, (filename, content, media_type) in files.items():
                pieces.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{filename}"\r\nContent-Type: {media_type}\r\n\r\n'.encode() + content + b"\r\n")
            pieces.append(f"--{boundary}--\r\n".encode())
            body = b"".join(pieces)
            headers["content-type"] = "multipart/form-data; boundary=" + boundary
        elif data is not None:
            body = urlencode(data).encode()
            headers["content-type"] = "application/x-www-form-urlencoded"
        elif json is not None:
            body = codec.dumps(json).encode()
            headers["content-type"] = "application/json"
        else:
            body = b""
        headers["content-length"] = str(len(body))
        messages = []
        sent = False

        async def receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(message):
            messages.append(message)

        scope = {"type": "http", "asgi": {"version": "3.0", "spec_version": "2.4"},
                 "http_version": "1.1", "method": method, "scheme": "http",
                 "path": target.path, "raw_path": target.path.encode(), "query_string": target.query.encode(),
                 "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
                 "client": ("127.0.0.1", 0), "server": ("127.0.0.1", 8019)}
        # Reuse the initialized loop, as the network-blocked regression runner
        # intentionally creates its Windows socketpair before denying sockets.
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        loop.run_until_complete(self.app(scope, receive, send))
        start = next(m for m in messages if m["type"] == "http.response.start")

        class Response:
            status_code = start["status"]
            headers = {k.decode(): v.decode() for k, v in start.get("headers", [])}
            content = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")

            def json(self):
                return codec.loads(self.content)

        return Response()

    def close(self):
        pass

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PRIVATE = ROOT / ".local-defense"
MANIFEST = PRIVATE / "unn-demo-manifest.json"
CREDENTIALS = PRIVATE / "unn-demo-access.txt"
NAMESPACE = "UNN-DEFENSE-2026-V1"
if not __debug__:
    raise RuntimeError("Run without Python optimization flags; safety assertions must remain enabled")

# Faculty/department pairings: https://www.unn.edu.ng/departments/
STUDENTS = [
    ("Chinedu Okafor", "Physical Sciences", "Computer Science"),
    ("Amara Eze", "Engineering", "Civil Engineering"),
    ("Aisha Bello", "Social Sciences", "Economics"),
    ("Tosin Adebayo", "Arts", "English & Literary Studies"),
    ("Ifeoma Nwankwo", "Biological Sciences", "Microbiology"),
    ("Emeka Obi", "Agriculture", "Agricultural Economics"),
    ("Zainab Yusuf", "Education", "Library Science"),
    ("Damilola Adeyemi", "Pharmaceutical Sciences", "Pharmaceutics"),
    ("Ngozi Umeh", "Physical Sciences", "Statistics"),
    ("Ibrahim Musa", "Engineering", "Mechanical Engineering"),
    ("Chiamaka Nnadi", "Social Sciences", "Psychology"),
    ("Olumide Balogun", "Biological Sciences", "Biochemistry"),
    ("Nkiruka Okeke", "Arts", "Mass Communication"),
    ("Hauwa Sani", "Agriculture", "Crop Science"),
    ("Chukwudi Ezeani", "Physical Sciences", "Mathematics"),
    ("Temiloluwa Akinola", "Education", "Computer Education"),
    ("Adaora Onyekwere", "Engineering", "Electrical Engineering"),
    ("Yusuf Abdullahi", "Social Sciences", "Social Work"),
    ("Uchenna Anozie", "Biological Sciences", "Plant Science & Biotechnology"),
    ("Folake Ogunleye", "Arts", "Theatre & Film Studies"),
]
DONORS = ["Victoria Okonkwo", "Tunde Salami", "Halima Garba", "Obinna Nwosu",
          "Funmilayo Alabi", "Abubakar Lawal", "Nneka Ekwueme", "Kelechi Ibe",
          "Bolanle Ajayi", "Fatima Usman"]
ADMINS = ["Chizoba Emenike", "Adekunle Owolabi", "Maryam Danjuma"]
REQUESTS = [
    ("transport", "Accessible transport to practical classes", "180000.00"),
    ("devices", "Adjustable study workstation", "240000.00"),
    ("accommodation", "Accessible room fittings near teaching buildings", "320000.00"),
    ("learning", "Hands-free access to digital course materials", "160000.00"),
    ("transport", "Step-free transport for laboratory sessions", "200000.00"),
    ("devices", "Adapted writing and desk equipment", "280000.00"),
    ("learning", "Accessible library study equipment", "140000.00"),
    ("medical", "Rehabilitation support for campus participation", "360000.00"),
    ("tuition", "Tuition support alongside disability-related access costs", "420000.00"),
    ("other", "Practical-class access support arrangement", "100000.00"),
    ("transport", "Accessible journeys to departmental classes", "220000.00"),
    ("devices", "Portable accessible laboratory workstation", "300000.00"),
    ("accommodation", "Accessible accommodation for the teaching semester", "400000.00"),
    ("learning", "Adapted reading and note-taking tools", "180000.00"),
    ("transport", "Accessible transport for mathematics lectures", "240000.00"),
    ("devices", "Alternative computer input equipment", "320000.00"),
    ("learning", "Accessible electrical engineering study tools", "280000.00"),
    ("medical", "Rehabilitation sessions supporting continued study", "200000.00"),
    ("accommodation", "Step-free accommodation access improvements", "360000.00"),
    ("other", "Accessible theatre practical participation", "260000.00"),
]
PARTIAL = {11, 12, 17}
FUNDED = {13, 14, 15, 16, 18}


def email(name):
    return name.lower().replace(" ", ".") + ".unn-demo@example.com"


def details(index):
    category, title, amount = REQUESTS[index]
    explanation = (
        f"I need {title.lower()} to participate in my department's teaching activities. "
        "Physical access barriers make the standard arrangement difficult to use. "
        "The requested support addresses that access need rather than general financial hardship."
    )
    if category == "tuition":
        explanation += " Disability-related access costs have reduced the funds available for tuition and continued study."
    return dict(title=title, category=category, custom_support="Adapted practical participation arrangement" if category == "other" else "",
                amount=amount, urgency=["medium", "low", "high"][index % 3], explanation=explanation,
                functional_impact="", institutional_verification=index not in {4, 5, 6, 7},
                public_story=f"This support would provide {title.lower()} and help me take part in university learning with greater independence.",
                public_display_preference=["first_name_initial", "anonymous", "full_name"][index % 3],
                public_consent=index != 8)


def donations_plan():
    rows = []
    for group, index in enumerate(sorted(PARTIAL | FUNDED)):
        target = Decimal(REQUESTS[index][2])
        fractions = [Decimal("0.07"), Decimal("0.03")] + (
            [Decimal("0.10"), Decimal("0.15"), Decimal("0.20")] if index in PARTIAL
            else [Decimal("0.20"), Decimal("0.30"), Decimal("0.50")])
        for number, fraction in enumerate(fractions):
            rows.append(dict(student=index, donor=(group * 3 + number) % 10,
                             amount=format(target * fraction, ".2f"),
                             state=["pending", "rejected", "verified", "verified", "verified"][number],
                             reference=f"{NAMESPACE}-D-{index:02}-{number}"))
    return rows


def validate_plan():
    from backend import schemas
    from backend.support_workflow import CompleteDetails
    assert len(STUDENTS) == len(REQUESTS) == 20
    all_names = [r[0] for r in STUDENTS] + DONORS + ADMINS
    assert len({email(n) for n in all_names}) == 33
    for i, (name, faculty, department) in enumerate(STUDENTS):
        schemas.UserCreate(full_name=name, email=email(name), phone_number="00000000000",
                           password="validation-only-not-a-login", role="student",
                           faculty=faculty, department=department, matric_number=f"2026/990{i:03}", level="300")
        CompleteDetails(**details(i))
    rows = donations_plan()
    assert len(rows) == len({r["reference"] for r in rows}) == 40
    for index in PARTIAL | FUNDED:
        verified = sum((Decimal(r["amount"]) for r in rows if r["student"] == index and r["state"] == "verified"), Decimal(0))
        assert verified == Decimal(REQUESTS[index][2]) * (Decimal("0.45") if index in PARTIAL else 1)
    return {"students": 20, "donors": 10, "administrators": 3, "requests": 20,
            "donations": 40, "payments": 6, "enquiries": 6}


def safe_write(path, value):
    from setup_local_postgres import protect
    # The parent is private before anything containing passwords/tokens is written.
    protect(PRIVATE)
    if not path.exists():
        path.touch(exist_ok=False)
        protect(path)
    path.write_text(value, encoding="utf-8")
    protect(path)


def fixture_pdf(label):
    """Small valid PDF, visibly simulation-only; no logos, signatures or diagnoses."""
    lines = ["CAMPUSAID FICTIONAL DEFENSE FIXTURE", "SIMULATION ONLY - NOT VALID EVIDENCE OR PAYMENT",
             label, "No real UNN confirmation, identity document or bank settlement is represented."]
    commands = "BT /F1 10 Tf 40 790 Td " + " ".join(
        ("0 -22 Td " if i else "") + "(" + line.replace("(", "[").replace(")", "]") + ") Tj"
        for i, line in enumerate(lines)) + " ET"
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
               f"<< /Length {len(commands.encode())} >>\nstream\n{commands}\nendstream".encode()]
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, 1):
        offsets.append(len(output)); output.extend(f"{i} 0 obj\n".encode() + obj + b"\nendobj\n")
    start = len(output)
    output.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        output.extend(f"{offset:010} 00000 n \n".encode())
    output.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    return bytes(output)


def existing_rows(connection):
    from sqlalchemy import inspect, text
    inspector = inspect(connection)
    quote = connection.dialect.identifier_preparer.quote
    records = {}
    for table in inspector.get_table_names(schema="public"):
        keys = inspector.get_pk_constraint(table, schema="public")["constrained_columns"]
        assert keys
        key = "json_build_array(" + ",".join("t." + quote(k) for k in keys) + ")::text"
        records[table] = dict(connection.execute(text(
            f"SELECT {key}, md5(row_to_json(t)::text) FROM public.{quote(table)} t"
        )).all())
    return records


def verify_records(connection, manifest):
    from sqlalchemy.orm import Session
    from sqlalchemy import select, func
    from backend import models
    with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
        users = db.scalars(select(models.User).where(models.User.email.in_(manifest["emails"]))).all()
        assert len(users) == 33
        requests = db.scalars(select(models.FundraisingRequest).where(models.FundraisingRequest.request_id.in_(manifest["request_ids"]))).all()
        assert len(requests) == 20
        for request in requests:
            verified = sum((r.amount for r in request.donations if r.verification_status == "verified"), Decimal(0))
            reserved = sum((r.amount_disbursed for r in request.disbursements if r.disbursement_status in {"pending", "disbursed"}), Decimal(0))
            assert request.amount_raised == verified and 0 <= reserved <= verified <= request.amount_needed
            if request.campaign_status in {"active", "funded", "closed"}:
                assert request.application_status == "approved" and request.public_consent and request.public_consent_at and request.public_story
            assert not any((request.student_bank_name, request.student_account_name, request.student_account_number))
            for payment in request.disbursements:
                assert payment.recipient_type != "student_exception" and payment.approved_purpose == request.purpose
                assert "SIMULATION" in payment.payment_reason and "SIMULATION" in payment.recipient_verification
                if payment.disbursement_status == "disbursed":
                    assert payment.evidence_storage_key
        donations = db.scalars(select(models.DonationRecord).where(models.DonationRecord.transaction_reference.like(NAMESPACE + "-D-%"))).all()
        payments = db.scalars(select(models.Disbursement).where(models.Disbursement.payment_reference.like(NAMESPACE + "-P-%"))).all()
        assert len(donations) == 40 and len(payments) == 6
        assert sum(bool(u.admin and u.admin.is_super_admin) for u in users) == 1
        return {
            "verified": str(sum((d.amount for d in donations if d.verification_status == "verified"), Decimal(0))),
            "pending": str(sum((d.amount for d in donations if d.verification_status == "pending"), Decimal(0))),
            "rejected": str(sum((d.amount for d in donations if d.verification_status == "rejected"), Decimal(0))),
            "recorded_disbursed": str(sum((p.amount_disbursed for p in payments if p.disbursement_status == "disbursed"), Decimal(0))),
            "reserved": str(sum((p.amount_disbursed for p in payments if p.disbursement_status == "pending"), Decimal(0))),
        }


def main(apply=False):
    from dotenv import dotenv_values
    from sqlalchemy import create_engine, text, select
    from sqlalchemy.engine import make_url
    from sqlalchemy.orm import Session
    values = dotenv_values(ROOT / ".env.development.local")
    url = make_url(values.get("DEV_DATABASE_URL", ""))
    assert (url.host, url.port or 5432, url.database, url.username) == ("127.0.0.1", 5432, "campusaid_dev", "campusaid_dev_app")
    assert values.get("STORAGE_BACKEND") == "local"
    for key, value in values.items():
        if value is not None:
            os.environ[key] = value
    os.environ["ENVIRONMENT"] = "development"
    from backend import models, auth
    from backend.local_storage import root as storage_root
    assert storage_root().is_relative_to(PRIVATE)
    print("PLAN_VALIDATED", json.dumps(validate_plan()), flush=True)
    engine = create_engine(url, isolation_level="REPEATABLE READ")
    with engine.connect() as connection:
        connection.exec_driver_sql("SET TRANSACTION READ ONLY")
        assert tuple(connection.execute(text("SELECT host(inet_server_addr()),inet_server_port(),current_database()")).one()) == ("127.0.0.1", 5432, "campusaid_dev")
        connection.rollback()
        if MANIFEST.exists():
            manifest = json.loads(MANIFEST.read_text())
            assert manifest["namespace"] == NAMESPACE and manifest["status"] == "committed", "Review incomplete seed manifest before any retry"
            before = existing_rows(connection)
            totals = verify_records(connection, manifest)
            assert before == existing_rows(connection)
            print("IDEMPOTENT_VERIFICATION_ONLY", json.dumps(totals), flush=True)
            print("INSERTED_THIS_RUN 0")
            return
        if not apply:
            print("NO_WRITES_PLAN_ONLY")
            return
        # Verify the restored backup again immediately before any insertion.
        from verify_unn_restore import main as verify_restore
        verified_baseline = verify_restore(allow_added_sessions=True)
        # Include any newly appended local login sessions in a fresh protected
        # pre-seed dump. The original archive's recovery was independently tested.
        from prepare_unn_seed_backup import main as backup_current
        backup = backup_current()
        backup_manifest = backup.with_suffix(".manifest.txt").read_text()
        assert hashlib.sha256(backup.read_bytes()).hexdigest() in backup_manifest
        assert not CREDENTIALS.exists(), "Never overwrite previously generated credentials"
        # All seed writes, including commits inside routes, stay inside this transaction.
        connection.rollback()
        outer = connection.begin()
        try:
            connection.execute(text("SET LOCAL lock_timeout='5s'"))
            assert connection.execute(text("SELECT pg_try_advisory_xact_lock(20261024, 2026)")).scalar_one()
            before = existing_rows(connection)
            all_names = [r[0] for r in STUDENTS] + DONORS + ADMINS
            emails = [email(n) for n in all_names]
            with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
                assert not db.scalar(select(models.User.user_id).where(models.User.email.in_(emails)).limit(1)), "Reserved demo identity collision"
                assert not db.scalar(select(models.Student.student_id).where(models.Student.matric_number.like("2026/990%" )).limit(1)), "Demo matriculation namespace collision"
                bootstrap = db.scalar(select(models.User).join(models.Administrator).where(
                    models.User.account_status == "active", models.Administrator.is_super_admin.is_(True)).order_by(models.User.user_id))
                assert bootstrap and bootstrap.role == "admin", "Existing active privileged administrator required"
                bootstrap_token = auth.create_access_token({"sub": bootstrap.email, "role": "admin"})
            from backend.main import app
            from backend.database import get_db

            class SeedSession(Session):
                def connection(self, bind_arguments=None, execution_options=None):
                    # Reporting requests a repeatable-read snapshot. The enclosing
                    # atomic seed already has that isolation; PostgreSQL cannot
                    # change it midway through an existing outer transaction.
                    if execution_options and "isolation_level" in execution_options:
                        assert execution_options == {"isolation_level": "REPEATABLE READ"}
                        assert connection.get_isolation_level() == "REPEATABLE READ"
                        execution_options = None
                    return super().connection(bind_arguments=bind_arguments, execution_options=execution_options)

            def database_session():
                with SeedSession(bind=connection, join_transaction_mode="create_savepoint") as session:
                    yield session

            assert not app.dependency_overrides
            app.dependency_overrides[get_db] = database_session
            client = LocalASGIClient(app)
            tokens = {"bootstrap": bootstrap_token}
            password = secrets.token_urlsafe(24)
            actors = {}
            request_ids = []
            checks = []

            def api(method, path, actor=None, data=None, upload=None, expected=200):
                headers = {"Authorization": "Bearer " + tokens[actor]} if actor else {}
                options = {"headers": headers}
                if upload is not None:
                    options.update(data=data or {}, files={"file": ("simulation-only.pdf", fixture_pdf(upload), "application/pdf")})
                elif path == "/auth/login":
                    options["data"] = {"username": data["email"], "password": data["password"]}
                elif data is not None:
                    options["json"] = data
                response = client.request(method, path, **options)
                if response.status_code == 429:
                    print("RATE_LIMIT_OBSERVED_WAITING_61_SECONDS", flush=True)
                    # Short sleeps keep this process interruptible and progress observable.
                    for _ in range(61):
                        time.sleep(1)
                    response = client.request(method, path, **options)
                if response.status_code != expected:
                    # Only controlled route/status identifiers: no response bodies or tokens.
                    raise RuntimeError(f"API {method} {path.split('/private-files/')[0]} expected {expected}, got {response.status_code}")
                return response.json() if "application/json" in response.headers.get("content-type", "") else response.content

            try:
                for i, name in enumerate(all_names):
                    role = "student" if i < 20 else "donor" if i < 30 else "admin"
                    payload = dict(full_name=name, email=email(name), phone_number="00000000000", password=password)
                    if role == "student":
                        payload.update(role=role, faculty=STUDENTS[i][1], department=STUDENTS[i][2],
                                       matric_number=f"2026/990{i:03}", level=["200", "300", "400"][i % 3])
                    elif role == "donor":
                        payload.update(role=role, donor_type="individual")
                    else:
                        invite = api("POST", "/admin/invite-links", "bootstrap", expected=201)
                        payload.update(token=invite["token"], staff_id=f"UNN-DEMO/{i-29:03}", position="Fictional defense demonstration reviewer")
                    user = api("POST", "/auth/register/admin-invite" if role == "admin" else "/auth/register", data=payload, expected=201)
                    actor = f"s{i}" if role == "student" else f"d{i-20}" if role == "donor" else f"a{i-30}"
                    # The local fixture harness uses the application's signing utility;
                    # all API role/profile checks still execute. Representative real
                    # password logins are verified below, without a login-throttle storm.
                    tokens[actor] = auth.create_access_token({"sub": email(name), "role": role})
                    actors[actor] = user["user_id"]
                    if actor == "a0":
                        api("PUT", f"/admin/users/{user['user_id']}/promote-superadmin", "bootstrap")
                    print("ACCOUNT_PREPARED", i + 1, "of 33", flush=True)
                for name in (STUDENTS[11][0], DONORS[0], ADMINS[0], ADMINS[1]):
                    assert api("POST", "/auth/login", data={"email": email(name), "password": password})["access_token"]
                checks.append("33 accounts registered; invited administrators and authorized promotion; four representative real password logins")
                for i in range(20):
                    actor = f"s{i}"
                    api("PUT", "/students/support-draft", actor, {"revision": 0, "data": details(i)})
                    prepared = api("POST", "/students/support-draft/prepare", actor, {})
                    rid = prepared["request_id"]
                    request_ids.append(rid)
                    assert api("POST", "/students/support-draft/prepare", actor, {})["request_id"] == rid
                    if i < 2:
                        assert not api("GET", "/students/support-draft", actor)["submitted_at"]
                        continue
                    api("POST", f"/students/requests/{rid}/documents", actor,
                        {"document_type": "student_id_card"}, upload="Fictional student-status scenario; not an institutional identity card.")
                    if i in {4, 5, 6, 7}:
                        api("POST", f"/students/requests/{rid}/documents", actor,
                            {"document_type": "accessibility_assessment"}, upload="Fictional accessibility scenario; not a professional or UNN assessment.")
                    api("POST", "/students/support-draft/submit", actor, {})
                    if i in {6, 7}:
                        # There is no start-review API. Seed this non-privileged intermediate
                        # state on newly created rows only, retaining an explicit activity log.
                        with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
                            row = db.get(models.FundraisingRequest, rid)
                            assert row.application_status == "submitted"
                            row.application_status = "under_review"
                            reviewer = db.scalar(select(models.Administrator).where(models.Administrator.user_id == actors["a1"]))
                            db.add(models.ActivityLog(admin_id=reviewer.admin_id, action="demo_begin_review", target_type="fundraising_request", target_id=rid,
                                                      details="SIMULATION ONLY: new demonstration application placed under review; no eligibility decision."))
                            db.commit()
                    if i == 9:
                        api("PUT", f"/admin/requests/{rid}/reject", "a1", {"reason": "SIMULATION ONLY: proposed practical arrangement needs a clearer disability-related access justification and cost breakdown before approval."})
                    elif i == 8 or i >= 10:
                        checklist = dict(student_identity_confirmed=True, matric_number_confirmed=True,
                                         department_faculty_confirmed=True, documents_reviewed=True,
                                         disability_evidence_confirmed=True, support_need_confirmed=True,
                                         requested_amount_reasonable=True, duplicate_support_checked=True,
                                         student_status_pathway="student_id_card", evidence_pathway="approved_alternative",
                                         alternative_reference=f"SIMULATION ONLY {NAMESPACE}/{i:02}: fictional access-needs review authorized for local defense demonstration, not UNN institutional confirmation.")
                        if i == 8:
                            api("POST", f"/admin/requests/{rid}/verification-checklist", "a1", checklist, expected=403)
                        api("POST", f"/admin/requests/{rid}/verification-checklist", "a0", checklist)
                        approved = api("PUT", f"/admin/requests/{rid}/approve", "a0", {"reason": "SIMULATION ONLY: fictional physical-access need and appropriate support costs reviewed through the authorized demonstration alternative; no genuine institutional attestation."})
                        assert approved["campaign_status"] == ("unpublished" if i == 8 else "active")
                    print("REQUEST_PREPARED", i + 1, "of 20", flush=True)
                checks.append("four-step drafts, prepare retry, submission, evidence OR, pending alternative, consent-blocked publication, authorization")
                donation_ids = []
                for i, row in enumerate(donations_plan()):
                    actor = f"d{row['donor']}"
                    donation = api("POST", "/donors/donations", actor,
                                   {"request_id": request_ids[row["student"]], "amount": row["amount"], "transaction_reference": row["reference"]}, expected=201)
                    did = donation["donation_id"]
                    donation_ids.append(did)
                    api("POST", f"/donors/donations/{did}/proof", actor, upload="Fictional external contribution receipt; no payment occurred.")
                    if row["state"] == "verified":
                        api("PUT", f"/admin/donations/{did}/verify", "a1")
                    elif row["state"] == "rejected":
                        api("PUT", f"/admin/donations/{did}/reject", "a1", {"reason": "SIMULATION ONLY: submitted fixture does not match the fictional payment reference; not verified."})
                    print("DONATION_PREPARED", i + 1, "of 40", flush=True)
                checks.append("40 proof uploads and exact Decimal verified/pending/rejected contributions")
                payouts = [(14, "100000.00", True), (14, "140000.00", True), (15, "320000.00", True),
                           (16, "280000.00", True), (13, "60000.00", False), (18, "120000.00", True)]
                payment_ids = []
                for i, (student, amount, receipt) in enumerate(payouts):
                    category = REQUESTS[student][0]
                    kind = "transport" if category == "transport" else "hostel" if category == "accommodation" else "vendor"
                    recipient = {"transport": "AccessPath Mobility Services", "hostel": "StepFree Living Services", "vendor": "Inclusive Study Equipment Services"}[kind]
                    payload = dict(request_id=request_ids[student], recipient_type=kind, recipient_name=recipient,
                                   amount_disbursed=amount, payment_reference=f"{NAMESPACE}-P-{i+1:02}",
                                   recipient_confirmed=True, recipient_verification="SIMULATION ONLY: fictional provider and purpose-specific service checked in local demonstration; no real recipient confirmation.",
                                   payment_reason="SIMULATION ONLY: institution-managed external payment scenario for " + REQUESTS[student][1] + "; no transfer or bank settlement occurred.",
                                   disbursement_notes="Fictional demonstration record; not a genuine payment.", payment_date=datetime.now(timezone.utc).isoformat())
                    if i == 0:
                        api("POST", "/admin/disbursements", "a1", payload, expected=403)
                        api("POST", "/admin/disbursements", "a0", {**payload, "recipient_type": "student_exception"}, expected=422)
                    payment = api("POST", "/admin/disbursements", "a0", payload, expected=201)
                    payment_ids.append(payment["disbursement_id"])
                    if receipt:
                        api("POST", f"/admin/disbursements/{payment['disbursement_id']}/evidence", "a0", upload="Fictional provider-payment evidence; not genuine bank settlement.")
                for i in (15, 16):
                    api("PUT", f"/admin/requests/{request_ids[i]}/fulfillment", "a0",
                        {"status": "fulfilled", "note": "SIMULATION ONLY: fictional support delivery confirmed in the defense scenario; no real-world delivery is attested."})
                api("PUT", f"/admin/requests/{request_ids[18]}/fulfillment", "a0",
                    {"status": "in_progress", "note": "SIMULATION ONLY: provider work is in progress in this fictional accommodation scenario."})
                checks.append("six purpose-bound provider payments, reservation/evidence distinction, closure and separate fulfillment")
                enquiry_ids = []
                for i in range(6):
                    if i < 3:
                        row = donations_plan()[i]
                        actor, kind, related = f"d{row['donor']}", "donor_payment", donation_ids[i]
                        message = ["Please clarify how the submitted contribution receipt is reviewed.", "Could you explain why this receipt needs a corrected reference?", "Can you confirm where I can track the verified contribution?"][i]
                    else:
                        index = [11, 14, 18][i-3]
                        actor, kind, related = f"s{index}", "support_delivery", request_ids[index]
                        message = ["When will the adapted workstation arrangements be reviewed?", "The transport payment is recorded; how do I track delivery separately?", "Where can I follow the progress of the accessible accommodation work?"][i-3]
                    enquiry = api("POST", "/enquiries", actor, dict(enquiry_type=kind, related_id=related, message=message,
                        client_key=f"{NAMESPACE}-E-{i:02}-initial"), expected=201)
                    eid = enquiry["enquiry_id"]; enquiry_ids.append(eid)
                    api("POST", f"/enquiries/{eid}/messages", "a2", {"message": "This is a saved demonstration enquiry. The financial record and support-delivery status are tracked separately; no genuine transfer is confirmed.", "client_key": f"{NAMESPACE}-E-{i:02}-reply"}, expected=201)
                    state = ["open", "in_review", "resolved"][i % 3]
                    if state != "open":
                        api("PUT", f"/enquiries/{eid}/status", "a2", {"status": state, "resolution": "The fictional clarification has been recorded; review the linked record for its separate current status."})
                    api("GET", f"/enquiries/{eid}", "d9", expected=404)
                checks.append("six private enquiries with replies, independent financial state and generated notifications")
                for actor in ("s0", "s11", "d0", "a0", "a1"):
                    api("GET", "/auth/me", actor)
                    api("GET", "/notifications", actor)
                    api("GET", "/students/requests" if actor.startswith("s") else "/donors/donations" if actor.startswith("d") else "/admin/dashboard", actor)
                doc = api("GET", f"/students/requests/{request_ids[11]}", "s11")["documents"][0]
                ticket = api("GET", f"/students/documents/{doc['document_id']}/access", "s11")
                assert api("GET", ticket["url"], "s11").startswith(b"%PDF-")
                api("GET", ticket["url"], "d9", expected=404)
                api("GET", ticket["url"], expected=401)
                public = api("GET", "/campaigns")
                expected_public = {request_ids[i] for i in {10, 11, 12, 13, 17, 18, 19}}
                assert {r["request_id"] for r in public if r["request_id"] in request_ids} == expected_public
                checks.append("role dashboards/API, private file owner access, outsider/anonymous denial and exact public listing")
                summary = api("GET", "/admin/records/financial-summary", "a0")
                assert not any(r["reconciliation_required"] for r in summary["campaigns"])
                csv_data = api("GET", "/admin/records/financial-summary.csv", "a0")
                xlsx_data = api("GET", "/admin/records/financial-summary.xlsx", "a0")
                from openpyxl import load_workbook
                book = load_workbook(BytesIO(xlsx_data), data_only=True)
                assert book.sheetnames == ["Summary", "Campaigns", "Donations", "Disbursements"]
                assert book["Donations"].max_row - 1 == len(before["donation_records"]) + 40
                assert book["Disbursements"].max_row - 1 == len(before["disbursements"]) + 6
                assert dict(book["Summary"].values)["Verified"] == Decimal(summary["totals"]["verified"])
                assert summary["totals"]["verified"].encode() in csv_data
                filtered = api("GET", f"/admin/records/financial-summary?campaign_id={request_ids[11]}", "a0")
                assert len(filtered["campaigns"]) == 1 and Decimal(filtered["totals"]["verified"]) == Decimal("135000.00")
                api("GET", "/admin/records/financial-summary.xlsx", "s11", expected=403)
                api("GET", "/admin/records/financial-summary.csv", "d0", expected=403)
                api("POST", "/admin/records/financial-reports", "a0", expected=201)
                checks.append("CSV/XLSX content, four worksheets, authoritative totals, campaign filter, authorization and saved snapshot")
                manifest = dict(namespace=NAMESPACE, status="prepared", emails=emails, request_ids=request_ids,
                                donation_ids=donation_ids, payment_ids=payment_ids, enquiry_ids=enquiry_ids,
                                checks=checks, pre_seed_counts={table: len(rows) for table, rows in before.items()}, backup=backup.name,
                                created_at=datetime.now(timezone.utc).isoformat())
                totals = verify_records(connection, manifest)
                after = existing_rows(connection)
                for table, rows in before.items():
                    assert all(after[table].get(key) == fingerprint for key, fingerprint in rows.items()), f"Existing record changed in {table}"
                manifest["inserted_counts"] = {table: len(after[table]) - len(before[table]) for table in before}
                manifest["financial_totals"] = totals
                safe_write(CREDENTIALS, "FICTIONAL LOCAL DEFENSE ACCOUNTS ONLY. NO GENUINE UNN VERIFICATION OR PAYMENTS.\n"
                           "Login: http://127.0.0.1:5179/login\nShared demonstration password: " + password + "\n\n" +
                           "\n".join(f"{'Student' if i < 20 else 'Donor' if i < 30 else 'Platform Administrator' if i == 30 else 'Administrator'}: {name} | {email(name)}" for i, name in enumerate(all_names)) + "\n")
                safe_write(MANIFEST, json.dumps(manifest, indent=2))
                assert outer.is_active
                outer.commit()
                manifest["status"] = "committed"
                safe_write(MANIFEST, json.dumps(manifest, indent=2))
                print("SEED_COMMITTED", json.dumps(manifest["inserted_counts"], sort_keys=True), flush=True)
                print("FINANCIAL_TOTALS_NEW_RECORDS", json.dumps(totals), flush=True)
                print("CREDENTIALS_PROTECTED_FILE", CREDENTIALS.name, flush=True)
            finally:
                app.dependency_overrides.clear()
                client.close()
        except Exception:
            if outer.is_active:
                outer.rollback()
                print("SEED_TRANSACTION_ROLLED_BACK; sequence gaps/private fixture files may remain; no existing rows changed", flush=True)
            raise
    engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        main(args.apply)
    except Exception as error:
        print("SEED_STOPPED", type(error).__name__)
        if type(error) is RuntimeError:
            print(str(error))
        sys.exit(1)
