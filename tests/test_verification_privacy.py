"""Stage 3 regressions: synthetic SQLite, mocked file provider, no network."""
import asyncio
import json
import unittest
from unittest.mock import patch
from pydantic import ValidationError
from fastapi import FastAPI
from sqlalchemy.orm import Session
import test_financial_integrity as financial
from backend import auth, models, schemas
from backend.database import get_db
from backend.routes import admin, students, donors, records, campaigns, support, enquiries, fulfillment


class VerificationTests(unittest.TestCase):
    setUp = financial.FinancialTests.setUp
    tearDown = financial.FinancialTests.tearDown
    call = financial.FinancialTests.call

    def http(self, method, path, actor=3, payload=None):
        from urllib.parse import urlsplit
        target = urlsplit(path)
        app = FastAPI()
        for router in (admin.router, students.router, donors.router, records.router, campaigns.router, support.router, enquiries.router, fulfillment.router):
            app.include_router(router)
        from backend.main import get_user_notifications, mark_notification_as_read
        app.add_api_route("/notifications", get_user_notifications, methods=["GET"], response_model=list[schemas.NotificationOut])
        app.add_api_route("/notifications/{id}/read", mark_notification_as_read, methods=["PUT"], response_model=schemas.NotificationOut)
        def session():
            with Session(self.engine) as db:
                yield db
        app.dependency_overrides[get_db] = session
        headers = [(b"content-type", b"application/json")]
        if actor:
            token = auth.create_access_token({"sub": f"synthetic{actor}@example.com"})
            headers.append((b"authorization", ("Bearer " + token).encode()))
        body, messages = json.dumps(payload or {}).encode(), []
        async def receive():
            return {"type": "http.request", "body": body, "more_body": False}
        async def send(message):
            messages.append(message)
        scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
                 "method": method, "path": target.path, "raw_path": target.path.encode(), "query_string": target.query.encode(),
                 "scheme": "http", "headers": headers, "client": ("synthetic", 0), "server": ("synthetic", 80)}
        self.fixture.backup()
        asyncio.get_event_loop().run_until_complete(app(scope, receive, send))
        status = next(m["status"] for m in messages if m["type"] == "http.response.start")
        return status, b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")

    def prepare(self):
        self.fixture.execute("UPDATE fundraising_requests SET application_status='submitted',campaign_status='unpublished',public_story='Synthetic public story long enough' WHERE request_id=1")

    def document(self, kind, private=True, request_id=1):
        self.fixture.execute("INSERT INTO verification_documents(request_id,document_type,storage_key,file_path,upload_date) VALUES(?,?,?,?,?)",
                             (request_id, kind, "SYNTHETIC-PRIVATE" if private else None,
                              None if private else "https://example.invalid/legacy-private-file", "2026-01-01 00:00:00"))

    def checklist(self, **changes):
        data = dict(student_identity_confirmed=True, matric_number_confirmed=True,
                    department_faculty_confirmed=True, documents_reviewed=True,
                    disability_evidence_confirmed=True, support_need_confirmed=True,
                    requested_amount_reasonable=True, duplicate_support_checked=True,
                    student_status_pathway="student_id_card", evidence_pathway="medical_professional")
        data.update(changes)
        return data

    def approve(self):
        return self.http("PUT", "/admin/requests/1/approve", payload={"reason": "Synthetic review completed"})

    def test_checkboxes_without_student_evidence_do_not_approve(self):
        self.prepare()
        self.document("medical_professional_report")
        self.assertEqual(self.http("POST", "/admin/requests/1/verification-checklist", payload=self.checklist())[0], 200)
        status, body = self.approve()
        self.assertEqual(status, 400)
        self.assertIn(b"Student-status", body)

    def test_student_evidence_alone_and_quote_do_not_approve(self):
        self.prepare()
        self.document("student_id_card")
        self.document("support_cost_quote")
        self.http("POST", "/admin/requests/1/verification-checklist", payload=self.checklist())
        self.assertEqual(self.approve()[0], 400)

    def test_each_single_support_pathway_suffices_without_photograph(self):
        from backend.verification import SUPPORT_DOCUMENTS
        self.prepare()
        self.document("student_id_card")
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        for pathway, category in SUPPORT_DOCUMENTS.items():
            with self.subTest(pathway=pathway):
                self.fixture.execute("DELETE FROM verification_checklists")
                self.fixture.execute("DELETE FROM verification_documents WHERE document_type!='student_id_card'")
                self.prepare()
                self.document(category)
                self.assertEqual(self.http("POST", "/admin/requests/1/verification-checklist", payload=self.checklist(evidence_pathway=pathway))[0], 200)
                self.assertEqual(self.approve()[0], 200)
                self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM verification_documents"), [(2,)])

    def test_legacy_public_document_cannot_count_as_reviewed_evidence(self):
        self.prepare()
        self.document("student_id_card", private=False)
        self.document("medical_professional_report")
        self.http("POST", "/admin/requests/1/verification-checklist", payload=self.checklist())
        self.assertEqual(self.approve()[0], 400)

    def test_institutional_alternatives_require_authorization_and_references(self):
        self.prepare()
        data = self.checklist(student_status_pathway="previously_verified", evidence_pathway="approved_alternative",
                              student_status_reference="SYNTHETIC-REG-001 checked against registrar record",
                              alternative_reference="SYNTHETIC-SUPPORT-001 confirmed by support office")
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        self.assertEqual(self.http("POST", "/admin/requests/1/verification-checklist", payload={**data, "alternative_authorized_by": 1, "alternative_authorized_at": "2026-01-01T00:00:00"})[0], 403)
        self.fixture.execute("UPDATE administrators SET is_super_admin=1")
        missing = {**data, "alternative_reference": None}
        self.assertEqual(self.http("POST", "/admin/requests/1/verification-checklist", payload=missing)[0], 400)
        self.assertEqual(self.http("POST", "/admin/requests/1/verification-checklist", payload=data)[0], 200)
        self.assertEqual(self.fixture.rows("SELECT alternative_authorized_by FROM verification_checklists"), [(1,)])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM activity_logs WHERE action='authorize_verification_alternative'"), [(1,)])
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        self.assertEqual(self.http("PUT", "/admin/requests/1/verification-checklist", payload=data)[0], 200)
        self.assertEqual(self.http("PUT", "/admin/requests/1/verification-checklist", payload={**data, "alternative_reference": "A different institutional reference requiring approval"})[0], 403)
        self.assertEqual(self.approve()[0], 200)

    def test_approval_without_publication_consent_stays_private(self):
        self.prepare()
        self.fixture.execute("UPDATE fundraising_requests SET public_consent=0, public_story=NULL")
        self.document("student_id_card")
        self.document("medical_professional_report")
        self.http("POST", "/admin/requests/1/verification-checklist", payload=self.checklist())
        self.assertEqual(self.approve()[0], 200)
        self.assertEqual(self.fixture.rows("SELECT application_status,campaign_status FROM fundraising_requests"), [("approved", "unpublished")])
        self.assertEqual(self.http("PUT", "/admin/campaigns/1", payload={"status": "active"})[0], 409)

    def test_roles_owner_and_anonymous_access_enforced(self):
        self.document("student_id_card")
        self.fixture.execute("INSERT INTO users(user_id,full_name,email,phone_number,password_hash,role,account_status,created_at) VALUES(4,'Synthetic other student','synthetic4@example.com','00000000000','NOT-A-LOGIN-HASH','student','active','2026-01-01')")
        self.fixture.execute("INSERT INTO students(student_id,user_id,matric_number,department,faculty,level,student_status) VALUES(2,4,'SYNTHETIC-OTHER','Synthetic','Synthetic','300','active')")
        for actor in (1, 2):
            self.assertEqual(self.http("PUT", "/admin/requests/1/approve", actor, {"reason": "not allowed"})[0], 403)
            self.assertEqual(self.http("GET", "/admin/documents/1/access", actor)[0], 403)
        self.assertEqual(self.http("GET", "/students/documents/1/access", 4)[0], 404)
        self.assertEqual(self.http("GET", "/students/documents/1/access", None)[0], 401)
        with patch.object(students, "create_private_download_url", return_value=("https://example.invalid/temporary-synthetic", 2000000000)), patch.object(admin, "create_private_download_url", return_value=("https://example.invalid/temporary-synthetic", 2000000000)):
            self.assertEqual(self.http("GET", "/students/documents/1/access", 1)[0], 200)
            self.assertEqual(self.http("GET", "/admin/documents/1/access", 3)[0], 200)

    def test_legacy_references_fail_closed_for_all_evidence_types(self):
        self.document("student_id_card", private=False)
        for path, actor in (("/students/documents/1/access", 1), ("/admin/documents/1/access", 3)):
            status, body = self.http("GET", path, actor)
            self.assertEqual(status, 410)
            self.assertNotIn(b"https://", body)
        self.fixture.execute("INSERT INTO donation_records(donation_id,donor_id,request_id,amount,transaction_reference,proof_file,donation_date,verification_status) VALUES(1,1,1,1,'LEGACY-SYNTHETIC','https://example.invalid/private','2026-01-01','pending')")
        self.fixture.execute("INSERT INTO disbursements(disbursement_id,request_id,admin_id,recipient_type,recipient_name,amount_disbursed,payment_reference,evidence_file,disbursed_at) VALUES(1,1,1,'school','Synthetic',1,'LEGACY-PAYOUT','https://example.invalid/private','2026-01-01')")
        for path, actor in (("/donors/donations/1/proof/access", 2), ("/admin/donations/1/proof/access", 3), ("/admin/disbursements/1/evidence/access", 3)):
            status, body = self.http("GET", path, actor)
            self.assertEqual(status, 410)
            self.assertNotIn(b"https://", body)
        self.assertNotIn(b"file_path", self.http("GET", "/students/requests/1", 1)[1])

    def test_request_validation_and_private_submission(self):
        data = dict(title="Synthetic", description="Synthetic private background", amount_needed="100.10", purpose="Synthetic support",
                    reason_for_request="Synthetic support needed for study", urgency_level="medium",
                    supporting_statement="Synthetic support needed for study", support_need_description="Synthetic support needed for study",
                    functional_impact="Synthetic functional learning barrier", requested_support_type="Mobility support", public_consent=False)
        self.assertEqual(schemas.FundraisingRequestCreate(**data).amount_needed.as_tuple().exponent, -2)
        for invalid in ({"amount_needed": "1.001"}, {"amount_needed": "1.000"}, {"amount_needed": "1e2"}, {"amount_needed": "10000000000"}, {"amount_needed": "0"},
                        {"urgency_level": "urgent"}, {"support_need_description": " "}, {"title": "x"*151},
                        {"student_bank_name": "Bank"}, {"public_consent": True}, {"public_story": "short"},
                        {"student_bank_name": "Bank", "student_account_name": "Synthetic", "student_account_number": "abcdefghij"}):
            with self.subTest(invalid=list(invalid)), self.assertRaises(ValidationError):
                schemas.FundraisingRequestCreate(**{**data, **invalid})
        valid_bank = {"student_bank_name": "Bank", "student_account_name": "Synthetic", "student_account_number": "0123456789"}
        schemas.FundraisingRequestCreate(**{**data, **valid_bank})
        self.fixture.execute("UPDATE fundraising_requests SET campaign_status='closed'")
        self.assertEqual(self.http("POST", "/students/requests", 1, data)[0], 201)

    def test_photo_not_an_evidence_requirement_or_conclusive_category(self):
        from backend.verification import DOCUMENT_TYPES
        self.assertFalse(any("photo" in value for value in DOCUMENT_TYPES))
        self.assertIn("admission_registration", DOCUMENT_TYPES)
        self.assertIn("matriculation_evidence", DOCUMENT_TYPES)

    def test_frontend_and_backend_document_categories_agree(self):
        import re
        from pathlib import Path
        from backend.verification import DOCUMENT_TYPES
        source = (Path(__file__).resolve().parents[1] / "frontend/src/pages/UploadDocs.jsx").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r'<option value="([^"]+)">', source)), DOCUMENT_TYPES)

    def test_saving_checklist_cannot_claim_a_final_decision(self):
        self.prepare()
        payload = {**self.checklist(), "decision_recorded": True}
        self.assertEqual(self.http("POST", "/admin/requests/1/verification-checklist", payload=payload)[0], 200)
        self.assertEqual(self.fixture.rows("SELECT decision_recorded FROM verification_checklists"), [(0,)])
        self.assertEqual(self.approve()[0], 400)
        self.assertEqual(self.fixture.rows("SELECT application_status FROM fundraising_requests"), [("submitted",)])

    def test_no_public_local_upload_mount(self):
        from backend.main import app
        self.assertFalse(any(getattr(route, "path", None) == "/uploads" for route in app.routes))

    def test_private_url_responses_are_not_cacheable(self):
        from backend.cloudinary_helper import PrivateAccessResponse
        response = PrivateAccessResponse({"url": "https://example.invalid/synthetic-temporary"})
        self.assertEqual(response.headers["Cache-Control"], "no-store, private")
        for router in (students.router, donors.router, admin.router):
            access_routes = [route for route in router.routes if route.path.endswith("/access")]
            self.assertTrue(access_routes)
            self.assertTrue(all(route.response_class is PrivateAccessResponse for route in access_routes))

    def test_platform_only_account_management_and_admin_invites(self):
        payload = {"bank_name": "Synthetic Bank", "account_name": "Synthetic Trust", "account_number": "0000000000", "payment_instruction": "Synthetic demonstration only"}
        for actor in (1, 2):
            self.assertEqual(self.http("PUT", "/admin/donation-account", actor, payload)[0], 403)
            self.assertEqual(self.http("POST", "/admin/invite-links", actor)[0], 403)
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        self.assertEqual(self.http("PUT", "/admin/donation-account", 3, payload)[0], 403)
        self.assertEqual(self.http("POST", "/admin/invite-links", 3)[0], 403)
        self.fixture.execute("UPDATE administrators SET is_super_admin=1")
        self.assertEqual(self.http("PUT", "/admin/donation-account", 3, payload)[0], 200)
        self.assertEqual(self.http("POST", "/admin/invite-links", 3)[0], 201)
