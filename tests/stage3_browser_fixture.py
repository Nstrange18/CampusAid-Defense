"""Explicitly isolated browser rehearsal; no credentials or existing DB are read.

Run from the repository root. Only generated temporary synthetic files are used.
The server intentionally rejects real provider uploads; use regression tests for
mocked upload/URL behavior. Stop it after the rehearsal.
"""
import json
import os
import secrets
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
scratch = Path(tempfile.mkdtemp(prefix="campusaid-stage1b-browser-"))
assert scratch.parent.resolve() == Path(tempfile.gettempdir()).resolve()
target = scratch / "synthetic.sqlite3"
assert not target.exists() and target.resolve() != (ROOT / "campusaid.db").resolve()
os.environ.update(DATABASE_URL="sqlite:///" + target.as_posix(), ENVIRONMENT="development",
                  JWT_SECRET_KEY=secrets.token_urlsafe(40), FRONTEND_URL="http://127.0.0.1:5178")
for name in ("CLOUDINARY_CLOUD_NAME", "CLOUDINARY_API_KEY", "CLOUDINARY_API_SECRET"):
    os.environ[name] = ""

from alembic import command
from alembic.config import Config
from sqlalchemy.orm import Session
from backend import models, auth
from backend.database import engine
import sqlite3

# Public, synthetic-only rehearsal login; never used outside this disposable DB.
demo_hash = auth.get_password_hash("SyntheticDemoOnly-2026!") if "--final-workflows" in sys.argv else "NOT-A-LOGIN-HASH"

with sqlite3.connect(target) as initial, sqlite3.connect(scratch / "before-schema.sqlite3") as backup:
    initial.backup(backup)
config = Config(str(ROOT / "alembic.ini"))
command.upgrade(config, "head")
with sqlite3.connect(target) as initial, sqlite3.connect(scratch / "before-synthetic-data.sqlite3") as backup:
    initial.backup(backup)
with Session(engine) as db:
    users = []
    for identifier, role in ((1, "student"), (2, "donor"), (3, "admin")):
        user = models.User(user_id=identifier, role=role, full_name=f"Synthetic {role.title()}",
                           email=f"synthetic{identifier}@example.com", phone_number="00000000000",
                           password_hash=demo_hash, account_status="active")
        db.add(user)
        users.append(user)
    db.flush()
    db.add_all([models.Student(student_id=1, user_id=1, matric_number="20XX/012345", department="Synthetic Department", faculty="Synthetic Faculty", level="300"),
                models.Donor(donor_id=1, user_id=2, donor_type="individual"),
                models.Administrator(admin_id=1, user_id=3, staff_id="SYNTHETIC-001", position="Synthetic Platform Administrator", is_super_admin=True)])
    db.flush()
    for identifier, state in ((1, "submitted"), (2, "approved")):
        req = models.FundraisingRequest(request_id=identifier, student_id=1, title=f"Synthetic mobility support {identifier}",
            description="Synthetic private application background for browser verification. " + "longtext"*40,
            amount_needed="150.00", amount_raised="100.00" if identifier == 2 else "0.00", purpose="Mobility support",
            status="approved" if identifier == 2 else "pending", reason_for_request="Synthetic support needed for study",
            urgency_level="medium", supporting_statement="Synthetic private support statement",
            support_need_description="Synthetic accessible learning support needed", functional_impact="Synthetic campus access barrier affecting study",
            requested_support_type="Mobility support", public_story="Synthetic public story with no medical or identifying information",
            public_consent=True, application_status=state, campaign_status="active" if identifier == 2 else "unpublished")
        db.add(req)
    db.flush()
    for kind in ("student_id_card", "university_support_office"):
        db.add(models.VerificationDocument(request_id=1, document_type=kind, storage_key="SYNTHETIC-NONEXISTENT", storage_resource_type="raw"))
    db.add(models.DonationRecord(donor_id=1, request_id=2, amount="100.00", transaction_reference="SYNTHETIC-VERIFIED", verification_status="verified", proof_storage_key="SYNTHETIC-NONEXISTENT"))
    db.add(models.DonationAccount(admin_id=1, bank_name="Synthetic Bank", account_name="Synthetic Trust", account_number="0000000000", payment_instruction="Demonstration only. Do not send funds.", status="active"))
    db.commit()
    for user in users:
        state = {"cookies": [], "origins": [{"origin": "http://127.0.0.1:5178", "localStorage": [
            {"name": "campusaid_token", "value": auth.create_access_token({"sub": user.email})}]}]}
        (scratch / f"{user.role}-state.json").write_text(json.dumps(state), encoding="utf-8")

if "--final-workflows" in sys.argv:
    with Session(engine) as db:
        user = models.User(user_id=4,role="student",full_name="Synthetic New Student",
            email="synthetic4@example.com",phone_number="00000000000",password_hash=demo_hash,account_status="active")
        db.add(user); db.flush()
        db.add(models.Student(student_id=2,user_id=4,matric_number="SYNTHETIC-NEW-004",department="Synthetic Department",faculty="Synthetic Faculty",level="300"))
        db.commit()
        state = {"cookies":[],"origins":[{"origin":"http://127.0.0.1:5178","localStorage":[{"name":"campusaid_token","value":auth.create_access_token({"sub":user.email})}]}]}
        (scratch/"newstudent-state.json").write_text(json.dumps(state),encoding="utf-8")

from backend.main import app
from fastapi import HTTPException
from backend.routes import students, donors, admin, enquiries

def no_provider(*args, **kwargs):
    raise HTTPException(503, "Synthetic browser rehearsal: provider access is disabled")

def synthetic_upload(*args, **kwargs):
    return {"storage_key": "SYNTHETIC-NONEXISTENT-" + secrets.token_hex(8), "storage_resource_type": "raw", "storage_format": "pdf", "storage_version": 1}

for module in (students, donors, admin, enquiries):
    module.upload_private_document = synthetic_upload if "--synthetic-uploads" in sys.argv else no_provider
    if hasattr(module, "create_private_download_url"):
        module.create_private_download_url = no_provider
    if hasattr(module, "create_private_download_url_from_fields"):
        module.create_private_download_url_from_fields = no_provider

print("SYNTHETIC_BROWSER_DIRECTORY", scratch, flush=True)
(scratch / "synthetic-receipt.pdf").write_bytes(b"%PDF-1.4\\nSynthetic harmless receipt fixture; no real payment or medical data.\\n")
print("Provider access disabled; only disposable synthetic SQLite selected; optional uploads are metadata mocks only", flush=True)
import uvicorn
uvicorn.run(app, host="127.0.0.1", port=8018)
