"""Synthetic route/transaction tests; no uploads, transfers or network calls."""
import io
import asyncio
import json
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from unittest.mock import patch

from fastapi import HTTPException, UploadFile
from starlette.datastructures import Headers
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError
import test_database_migrations as fixtures
from backend import models, schemas, auth
from backend.routes import admin, donors
from backend.database import get_db


class FinancialTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.MigrationTests()
        self.fixture.setUp()
        self.fixture.upgrade()
        self.fixture.seed_accounts()
        self.fixture.execute("UPDATE users SET account_status='active',email=replace(email,'example.invalid','example.com')")
        self.fixture.seed_request(status="approved")
        self.fixture.execute("UPDATE fundraising_requests SET amount_raised=0,application_status='approved',campaign_status='active',public_consent=1,public_story='Synthetic story' WHERE request_id=1")
        self.fixture.execute("UPDATE administrators SET is_super_admin=1")
        self.engine = self.fixture.engine()

    def tearDown(self):
        self.engine.dispose()
        self.fixture.tearDown()

    def call(self, function, *args, actor=3, backup=True):
        if backup:
            self.fixture.backup()
        with Session(self.engine) as db:
            user = db.get(models.User, actor)
            result = function(*args, current_user=user, db=db)
            return {c.name: getattr(result, c.name) for c in result.__table__.columns}

    def donation(self, amount="150.00", reference="SYNTHETIC-DONATION"):
        result = self.call(donors.create_donation, schemas.DonationRecordCreate(request_id=1, amount=amount, transaction_reference=reference), actor=2)
        self.fixture.execute("UPDATE donation_records SET proof_storage_key='SYNTHETIC-NOT-UPLOADED' WHERE donation_id=?", (result["donation_id"],))
        return result["donation_id"]

    def fund(self):
        identifier = self.donation()
        self.call(admin.verify_donation, identifier)

    def payout(self, amount="150.00", reference="SYNTHETIC-PAYOUT", category="vendor", notes=None):
        return schemas.DisbursementCreate(request_id=1, amount_disbursed=amount, payment_reference=reference,
                                         recipient_type=category, recipient_name="Synthetic institution", disbursement_notes=notes,
                                         recipient_confirmed=True, recipient_verification="Synthetic institution identity and invoice checked",
                                         payment_reason="Synthetic payment directly supports the approved request", payment_date="2026-01-01T12:00:00Z")

    def parallel(self, operations):
        self.fixture.backup()
        barrier = threading.Barrier(len(operations))
        def run(operation):
            barrier.wait(timeout=5)
            try:
                operation()
                return 200
            except HTTPException as error:
                return error.status_code
        with ThreadPoolExecutor(max_workers=len(operations)) as pool:
            return list(pool.map(run, operations))

    def test_multiple_verified_amounts_are_exact_and_pending_rejected_excluded(self):
        first = self.donation("100.10", "FIRST")
        second = self.donation("49.90", "SECOND")
        rejected = self.donation("25.00", "REJECTED")
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(0,)])
        self.call(admin.reject_donation, rejected, {"reason": "Synthetic rejection"})
        self.call(admin.verify_donation, first)
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(100.1,)])
        self.call(admin.verify_donation, second)
        self.assertEqual(self.fixture.rows("SELECT amount_raised,campaign_status FROM fundraising_requests"), [(150, "funded")])
        with Session(self.engine) as db:
            self.assertEqual(db.get(models.FundraisingRequest, 1).amount_raised, Decimal("150.00"))

    def test_repeat_verification_is_controlled_and_not_double_credited(self):
        identifier = self.donation()
        self.call(admin.verify_donation, identifier)
        with self.assertRaises(HTTPException) as error:
            self.call(admin.verify_donation, identifier)
        self.assertEqual(error.exception.status_code, 409)
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(150,)])

    def test_simultaneous_verification_and_rejection_agree_with_balance(self):
        identifier = self.donation()
        outcomes = self.parallel([
            lambda: self.call(admin.verify_donation, identifier, backup=False),
            lambda: self.call(admin.reject_donation, identifier, {"reason": "Synthetic rejection"}, backup=False),
        ])
        self.assertEqual(sorted(outcomes), [200, 409])
        state = self.fixture.rows("SELECT verification_status FROM donation_records")[0][0]
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(150 if state == "verified" else 0,)])

    def test_simultaneous_verifications_do_not_overfund(self):
        first, second = self.donation("100", "FIRST"), self.donation("100", "SECOND")
        outcomes = self.parallel([
            lambda: self.call(admin.verify_donation, first, backup=False),
            lambda: self.call(admin.verify_donation, second, backup=False),
        ])
        self.assertEqual(sorted(outcomes), [200, 409])
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(100,)])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM donation_records WHERE verification_status='pending'"), [(1,)])

    def test_concurrent_payouts_cannot_spend_same_balance(self):
        self.fund()
        outcomes = self.parallel([
            lambda: self.call(admin.create_disbursement, self.payout("100", "FIRST-PAYOUT"), backup=False),
            lambda: self.call(admin.create_disbursement, self.payout("100", "SECOND-PAYOUT"), backup=False),
        ])
        self.assertEqual(sorted(outcomes), [200, 409])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*),SUM(amount_disbursed) FROM disbursements"), [(1, 100)])

    def test_duplicate_payout_reference_is_rejected_by_api_and_database(self):
        self.fund()
        self.call(admin.create_disbursement, self.payout("50", "SAME"))
        with self.assertRaises(HTTPException) as error:
            self.call(admin.create_disbursement, self.payout("50", "SAME"))
        self.assertEqual(error.exception.status_code, 409)
        self.fixture.backup()
        with self.engine.connect() as conn:
            with self.assertRaises(IntegrityError):
                conn.execute(models.Disbursement.__table__.insert().values(request_id=1,admin_id=1,recipient_type="school",recipient_name="Dummy",amount_disbursed=Decimal("1"),payment_reference="SAME"))
            conn.rollback()

    def test_donation_retry_reuses_record_and_mismatch_conflicts(self):
        payload = schemas.DonationRecordCreate(request_id=1, amount="100", transaction_reference="RETRY")
        first = self.call(donors.create_donation, payload, actor=2)
        second = self.call(donors.create_donation, payload, actor=2)
        self.assertEqual(first["donation_id"], second["donation_id"])
        with self.assertRaises(HTTPException):
            self.call(donors.create_donation, schemas.DonationRecordCreate(request_id=1,amount="50",transaction_reference="RETRY"),actor=2)
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM donation_records"), [(1,)])

    def test_unfunded_status_overrides_are_rejected_and_pause_is_respected(self):
        for state in ("funded", "closed"):
            with self.assertRaises(HTTPException):
                self.call(admin.update_campaign_status, 1, {"status": state})
        identifier = self.donation()
        self.call(admin.update_campaign_status, 1, {"status": "paused"})
        with self.assertRaises(HTTPException):
            self.call(admin.verify_donation, identifier)
        self.call(admin.update_campaign_status, 1, {"status": "active"})
        self.call(admin.verify_donation, identifier)
        with self.assertRaises(HTTPException):
            self.call(admin.update_campaign_status, 1, {"status": "closed"})

    def test_full_payout_closes_but_partial_payout_does_not(self):
        self.fund()
        first = self.call(admin.create_disbursement, self.payout("75", "PART-ONE"))
        self.complete_payout(first["disbursement_id"])
        self.assertEqual(self.fixture.rows("SELECT campaign_status FROM fundraising_requests"), [("funded",)])
        second = self.call(admin.create_disbursement, self.payout("75", "PART-TWO"))
        self.complete_payout(second["disbursement_id"])
        self.assertEqual(self.fixture.rows("SELECT campaign_status FROM fundraising_requests"), [("closed",)])
        with self.assertRaises(HTTPException):
            self.call(admin.update_campaign_status, 1, {"status": "active"})

    def test_existing_active_partial_payout_policy_is_retained(self):
        identifier = self.donation("100")
        self.call(admin.verify_donation, identifier)
        self.call(admin.create_disbursement, self.payout("50"))
        self.assertEqual(self.fixture.rows("SELECT campaign_status FROM fundraising_requests"), [("active",)])

    def test_recipient_categories_and_student_exception_justification(self):
        for category in ("student_exception", "unknown_category"):
            with self.assertRaises(ValidationError):
                self.payout(category=category)
        self.fund()
        with self.assertRaises(ValidationError):
            self.payout(category="student_exception",notes="Historical exception cannot authorize a new direct student payment.")

    def test_standard_admin_and_donor_cannot_record_payouts(self):
        self.fund()
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        for actor in (2, 3):
            with self.assertRaises(HTTPException) as error:
                self.call(admin.create_disbursement, self.payout(), actor=actor)
            self.assertEqual(error.exception.status_code, 403)
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM disbursements"), [(0,)])

    def test_transaction_failure_rolls_back_credit_and_notifications(self):
        identifier = self.donation()
        with patch.object(admin, "log_admin_activity", side_effect=RuntimeError("Synthetic audit failure")):
            with self.assertRaises(RuntimeError):
                self.call(admin.verify_donation, identifier)
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(0,)])
        self.assertEqual(self.fixture.rows("SELECT verification_status FROM donation_records"), [("pending",)])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM notifications"), [(0,)])

    def complete_payout(self, identifier):
        asset = {"storage_key":"SYNTHETIC-PAYOUT-EVIDENCE","storage_resource_type":"raw","storage_format":"pdf","storage_version":1}
        with patch.object(admin, "upload_private_document", return_value=asset):
            return self.call(admin.upload_disbursement_evidence,identifier,self.pdf())

    def pdf(self):
        return UploadFile(file=io.BytesIO(b"%PDF-1.7\nSynthetic receipt"), filename="synthetic.pdf",headers=Headers({"content-type":"application/pdf"}))

    def test_failed_donation_upload_retries_existing_record(self):
        identifier = self.donation()
        with patch.object(donors,"upload_private_document",side_effect=RuntimeError("Synthetic storage unavailable")):
            with self.assertRaises(RuntimeError):
                self.call(donors.upload_donation_proof, identifier, self.pdf(), actor=2)
        asset = {"storage_key":"SYNTHETIC-RETRY","storage_resource_type":"raw","storage_format":"pdf","storage_version":1}
        with patch.object(donors,"upload_private_document",return_value=asset):
            self.call(donors.upload_donation_proof, identifier, self.pdf(), actor=2)
        self.assertEqual(self.fixture.rows("SELECT COUNT(*),proof_storage_key FROM donation_records"), [(1,"SYNTHETIC-RETRY")])

    def test_failed_payout_upload_retries_without_spending_again(self):
        self.fund()
        record = self.call(admin.create_disbursement, self.payout())
        with patch.object(admin,"upload_private_document",side_effect=RuntimeError("Synthetic storage unavailable")):
            with self.assertRaises(RuntimeError):
                self.call(admin.upload_disbursement_evidence, record["disbursement_id"],self.pdf())
        asset = {"storage_key":"SYNTHETIC-RETRY","storage_resource_type":"raw","storage_format":"pdf","storage_version":1}
        with patch.object(admin,"upload_private_document",return_value=asset):
            self.call(admin.upload_disbursement_evidence,record["disbursement_id"],self.pdf())
        self.assertEqual(self.fixture.rows("SELECT COUNT(*),SUM(amount_disbursed),evidence_storage_key FROM disbursements"), [(1,150,"SYNTHETIC-RETRY")])

    def test_balance_drift_is_blocked_not_silently_adjusted(self):
        self.fixture.execute("UPDATE fundraising_requests SET amount_raised=100")
        with self.assertRaises(HTTPException) as error:
            self.call(admin.create_disbursement,self.payout("50"))
        self.assertEqual(error.exception.status_code,409)
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"),[(100,)])

    def test_concurrent_repeated_verification_credits_once(self):
        identifier = self.donation()
        outcomes = self.parallel([lambda: self.call(admin.verify_donation,identifier,backup=False),
                                  lambda: self.call(admin.verify_donation,identifier,backup=False)])
        self.assertEqual(sorted(outcomes),[200,409])
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"),[(150,)])

    def http(self, method, path, actor, payload=None):
        # In-process ASGI request: tests dependency injection and response models,
        # without a network server or additional HTTP-client dependency.
        from fastapi import FastAPI
        app = FastAPI()
        app.include_router(admin.router)
        app.include_router(donors.router)
        def session():
            with Session(self.engine) as db:
                yield db
        app.dependency_overrides[get_db] = session
        token = auth.create_access_token({"sub":f"synthetic{actor}@example.com"})
        body = json.dumps(payload or {}).encode()
        messages = []
        async def receive():
            return {"type":"http.request","body":body,"more_body":False}
        async def send(message):
            messages.append(message)
        scope = {"type":"http","asgi":{"version":"3.0"},"http_version":"1.1", "method":method,
                 "path":path,"raw_path":path.encode(),"query_string":b"","scheme":"http",
                 "headers":[(b"authorization",("Bearer "+token).encode()),(b"content-type",b"application/json")],
                 "client":("synthetic",0),"server":("synthetic",80)}
        self.fixture.backup()
        asyncio.get_event_loop().run_until_complete(app(scope,receive,send))
        return next(m["status"] for m in messages if m["type"]=="http.response.start"), b"".join(m.get("body",b"") for m in messages if m["type"]=="http.response.body")

    def test_http_dependencies_preserve_admin_platform_and_donor_authorization(self):
        identifier = self.donation()
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        self.assertEqual(self.http("PUT",f"/admin/donations/{identifier}/verify",2)[0],403)
        status, body = self.http("PUT",f"/admin/donations/{identifier}/verify",3)
        self.assertEqual(status,200)
        self.assertEqual(json.loads(body)["amount"],"150.00")
        payout = self.payout().model_dump(mode="json")
        self.assertEqual(self.http("POST","/admin/disbursements",3,payout)[0],403)
        self.fixture.execute("UPDATE administrators SET is_super_admin=1")
        self.assertEqual(self.http("POST","/admin/disbursements",3,payout)[0],201)
