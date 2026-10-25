"""Stage 4 integrated objective regressions, disposable synthetic data only."""
import io
import json
import unittest
from unittest.mock import patch
from sqlalchemy.orm import Session
from fastapi import UploadFile
from starlette.datastructures import Headers
import test_financial_integrity as financial
import test_verification_privacy as verification
from backend import models, schemas, reporting
from backend.routes import students, donors, admin


class ObjectiveTests(unittest.TestCase):
    setUp = financial.FinancialTests.setUp
    tearDown = financial.FinancialTests.tearDown
    call = financial.FinancialTests.call
    donation = financial.FinancialTests.donation
    fund = financial.FinancialTests.fund
    payout = financial.FinancialTests.payout
    pdf = financial.FinancialTests.pdf
    complete_payout = financial.FinancialTests.complete_payout
    parallel = financial.FinancialTests.parallel
    http = verification.VerificationTests.http
    checklist = verification.VerificationTests.checklist

    def payload(self):
        return dict(title="Synthetic repeat support", description="Synthetic private application background", amount_needed="150.00",
                    purpose="Mobility support", urgency_level="medium", reason_for_request="Synthetic support needed for study",
                    supporting_statement="Synthetic support needed for study", support_need_description="Synthetic support needed for study",
                    functional_impact="Synthetic functional learning barrier", requested_support_type="Mobility support", public_consent=False)

    def test_calculated_finances_exclude_pending_rejected_and_join_fanout(self):
        first = self.donation("100.10", "FIRST")
        second = self.donation("49.90", "SECOND")
        self.donation("25", "PENDING")
        rejected = self.donation("10", "REJECTED")
        self.call(admin.reject_donation, rejected, {"reason": "Synthetic invalid proof"})
        self.call(admin.verify_donation, first)
        self.call(admin.verify_donation, second)
        record = self.call(admin.create_disbursement, self.payout("50", "FIRST-PAYOUT"))
        self.complete_payout(record["disbursement_id"])
        record = self.call(admin.create_disbursement, self.payout("25", "SECOND-PAYOUT"))
        self.complete_payout(record["disbursement_id"])
        status, body = self.http("GET", "/admin/records/financial-summary")
        self.assertEqual(status, 200)
        report = json.loads(body)
        self.assertEqual(report["totals"], dict(verified="150.00", pending="25.00", rejected="10.00", recorded_disbursed="75.00", reserved="0.00", remaining_verified="75.00", available_verified="75.00"))
        self.assertEqual(len(report["transactions"]), 6)
        self.assertEqual(report["campaigns"][0]["verified"], "150.00")

    def test_financial_dates_campaign_filters_and_invalid_ranges(self):
        self.fund()
        self.fixture.execute("UPDATE donation_records SET donation_date='2026-01-31 23:59:59'")
        january = json.loads(self.http("GET", "/admin/records/financial-summary?start=2026-01-01&end=2026-01-31&campaign_id=1")[1])
        february = json.loads(self.http("GET", "/admin/records/financial-summary?start=2026-02-01")[1])
        self.assertEqual(january["totals"]["verified"], "150.00")
        self.assertEqual(february["totals"]["verified"], "0.00")
        self.assertEqual(january["scope"], "period_record_activity")
        self.assertEqual(self.http("GET", "/admin/records/financial-summary?start=2026-02-01&end=2026-01-01")[0], 422)
        self.assertEqual(self.http("GET", "/admin/records/financial-summary?campaign_id=999")[0], 404)
        self.assertEqual(self.http("GET", "/admin/records/financial-summary?end=9999-12-31")[0], 200)

    def test_csv_and_generated_snapshot_do_not_export_identity_or_medical_fields(self):
        self.fund()
        self.fixture.execute("UPDATE fundraising_requests SET title='=HYPERLINK(SYNTHETIC)',description='PRIVATE-MEDICAL-MARKER',student_account_name='PRIVATE-BANK-MARKER',public_story='PUBLIC-STORY-MARKER'")
        status, content = self.http("GET", "/admin/records/financial-summary.csv")
        self.assertEqual(status, 200)
        for forbidden in (b"PRIVATE-MEDICAL", b"PRIVATE-BANK", b"PUBLIC-STORY", b"HYPERLINK", b"@example", b"SYNTHETIC-DONATION", b"storage_key", b"matric_number"):
            self.assertNotIn(forbidden, content)
        self.assertIn(b"150.00", content)
        status, body = self.http("POST", "/admin/records/financial-reports")
        self.assertEqual(status, 201)
        identifier = json.loads(body)["report_id"]
        saved = json.loads(self.fixture.rows("SELECT report_description FROM reports WHERE report_id=" + str(identifier))[0][0])
        self.assertEqual(saved["totals"]["verified"], "150.00")
        self.assertNotIn("PRIVATE-MEDICAL", json.dumps(saved))
        archive = json.loads(self.http("GET", "/admin/records/archive?kind=reports&q=Calculated")[1])
        self.assertEqual(archive["total"], 1)
        self.assertNotIn("report_description", archive["items"][0])

    def test_csv_formula_injection_guard(self):
        for value in ("=SUM(1,2)", " +CMD", "-HYPERLINK(x)", "@SUM(1)", "\t=CMD"):
            self.assertTrue(reporting.safe_cell(value).startswith("'"))
        self.assertEqual(reporting.safe_cell("-75.00"), "-75.00")

    def test_all_archive_kinds_filters_and_privacy_projections(self):
        identifier = self.donation("100", "LOOKUP-REF")
        self.call(admin.verify_donation, identifier)
        self.call(admin.create_disbursement, self.payout("25", "PAYOUT-LOOKUP"))
        self.http("POST", "/admin/requests/1/verification-checklist", payload=self.checklist())
        self.http("POST", "/admin/records/financial-reports")
        for kind in ("students", "applications", "campaigns", "donations", "disbursements", "verification", "reports"):
            status, body = self.http("GET", "/admin/records/archive?kind=" + kind)
            self.assertEqual(status, 200, body)
            result = json.loads(body)
            self.assertGreaterEqual(result["total"], 1)
            for forbidden in (b"password", b"file_path", b"storage_key", b"functional_impact", b"student_account", b"report_description", b"phone_number", b"email"):
                self.assertNotIn(forbidden, body)
        found = json.loads(self.http("GET", "/admin/records/archive?kind=donations&q=LOOKUP-REF&state=verified")[1])
        self.assertEqual(found["total"], 1)
        self.assertEqual(json.loads(self.http("GET", "/admin/records/archive?kind=donations&q=missing")[1])["total"], 0)
        self.assertEqual(json.loads(self.http("GET", "/admin/records/archive?kind=students&faculty=missing")[1])["total"], 0)
        coordinated = json.loads(self.http("GET", "/admin/records/archive?kind=applications&q=DEMO%2F001&faculty=Demo&department=Demo")[1])
        self.assertEqual(coordinated["total"], 1)
        self.assertEqual(json.loads(self.http("GET", "/admin/records/archive?kind=donations&q=%25")[1])["total"], 0)
        self.assertEqual(self.http("GET", "/admin/records/archive?kind=reports&faculty=Any")[0], 400)
        self.assertEqual(self.http("GET", "/admin/records/archive?kind=students&start=2026-01-01")[0], 400)
        self.assertEqual(self.http("GET", "/admin/records/archive?limit=201")[0], 422)

    def test_archive_pagination_and_record_date(self):
        self.donation("1", "FIRST")
        self.donation("2", "SECOND")
        self.fixture.execute("UPDATE donation_records SET donation_date='2026-01-15'")
        first = json.loads(self.http("GET", "/admin/records/archive?kind=donations&limit=1&offset=0&start=2026-01-01&end=2026-01-31")[1])
        second = json.loads(self.http("GET", "/admin/records/archive?kind=donations&limit=1&offset=1")[1])
        self.assertEqual(first["total"], 2)
        self.assertNotEqual(first["items"][0]["id"], second["items"][0]["id"])

    def test_search_export_coordination_and_reports_are_admin_only(self):
        routes = [("GET", "/admin/records/financial-summary"), ("GET", "/admin/records/financial-summary.csv"), ("GET", "/admin/records/financial-summary.xlsx"),
                  ("POST", "/admin/records/financial-reports"), ("GET", "/admin/records/archive?kind=students"),
                  ("GET", "/admin/records/coordination/1")]
        for method, route in routes:
            for actor in (1, 2):
                self.assertEqual(self.http(method, route, actor)[0], 403)
            self.assertEqual(self.http(method, route, None)[0], 401)
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        self.assertEqual(self.http("GET", "/admin/records/financial-summary")[0], 200)
        self.assertEqual(self.http("POST", "/admin/records/financial-reports")[0], 201)

    def test_concurrent_application_submissions_allow_only_one_open_request(self):
        self.fixture.execute("UPDATE fundraising_requests SET campaign_status='closed'")
        request = schemas.FundraisingRequestCreate(**self.payload())
        outcomes = self.parallel([lambda: self.call(students.create_fundraising_request, request, actor=1, backup=False),
                                  lambda: self.call(students.create_fundraising_request, request, actor=1, backup=False)])
        self.assertEqual(sorted(outcomes), [200, 400])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM fundraising_requests WHERE campaign_status='unpublished'"), [(1,)])

    def test_legitimate_repeat_support_requires_review_not_automatic_rejection(self):
        self.fund()
        record = self.call(admin.create_disbursement, self.payout())
        self.complete_payout(record["disbursement_id"])
        status, body = self.http("POST", "/students/requests", 1, self.payload())
        self.assertEqual(status, 201, body)
        identifier = json.loads(body)["request_id"]
        for category in ("student_id_card", "medical_professional_report"):
            self.fixture.execute("INSERT INTO verification_documents(request_id,document_type,storage_key,upload_date) VALUES(?,?,?,?)", (identifier, category, "SYNTHETIC-PRIVATE", "2026-01-01"))
        self.assertEqual(self.http("POST", f"/admin/requests/{identifier}/verification-checklist", payload=self.checklist())[0], 200)
        self.assertEqual(self.http("PUT", f"/admin/requests/{identifier}/approve", payload={"reason": "Synthetic"})[0], 400)
        history = json.loads(self.http("GET", f"/admin/records/coordination/1?exclude_request_id={identifier}")[1])
        self.assertEqual(history["requests"][0]["recorded_disbursed"], "150.00")
        self.assertEqual(self.http("PUT", f"/admin/requests/{identifier}/approve", payload={"reason": "Synthetic distinct repeat support", "duplicate_review_note": "A different learning support item, not the previously completed assistance."})[0], 200)
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM activity_logs WHERE action='duplicate_support_review'"), [(1,)])

    def test_integrated_donor_flow_and_public_privacy(self):
        self.fixture.execute("UPDATE fundraising_requests SET public_story='Consented synthetic campaign story',description='PRIVATE-MEDICAL-MARKER',student_bank_name='PRIVATE-BANK-MARKER'")
        self.fixture.execute("INSERT INTO donation_accounts(admin_id,bank_name,account_name,account_number,payment_instruction,status) VALUES(1,'Synthetic official bank','Synthetic Trust','0000000000','Do not transfer real funds','active')")
        status, body = self.http("GET", "/campaigns/1", 2)
        self.assertEqual(status, 200)
        self.assertIn(b"Synthetic official bank", body)
        self.assertNotIn(b"PRIVATE-", body)
        status, body = self.http("POST", "/donors/donations", 2, {"request_id": 1, "amount": "150.00", "transaction_reference": "SYNTHETIC-FLOW"})
        self.assertEqual(status, 201)
        identifier = json.loads(body)["donation_id"]
        file = UploadFile(filename="synthetic.pdf", file=io.BytesIO(b"%PDF-1.4 synthetic harmless test"), headers=Headers({"content-type": "application/pdf"}))
        asset = {"storage_key": "SYNTHETIC-NOT-A-PROVIDER-ASSET", "storage_resource_type": "raw", "storage_format": "pdf", "storage_version": 1}
        with patch.object(donors, "upload_private_document", return_value=asset):
            self.call(donors.upload_donation_proof, identifier, file, actor=2)
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"), [(0,)])
        self.assertEqual(self.http("PUT", f"/admin/donations/{identifier}/verify")[0], 200)
        history = json.loads(self.http("GET", "/donors/donations", 2)[1])
        self.assertEqual(history[0]["verification_status"], "verified")
        self.assertEqual(history[0]["amount"], "150.00")
        self.assertNotIn("PRIVATE-", json.dumps(history))

    def test_overlapping_legacy_applications_are_blocked_at_approval(self):
        self.fixture.backup()
        with Session(self.engine) as db:
            db.add(models.FundraisingRequest(**self.payload(), request_id=2, student_id=1, amount_raised=0,
                                            application_status="submitted", campaign_status="unpublished", status="pending"))
            db.commit()
        for category in ("student_id_card", "medical_professional_report"):
            self.fixture.execute("INSERT INTO verification_documents(request_id,document_type,storage_key,upload_date) VALUES(2,?,?,?)", (category, "SYNTHETIC-PRIVATE", "2026-01-01"))
        self.http("POST", "/admin/requests/2/verification-checklist", payload=self.checklist())
        status, body = self.http("PUT", "/admin/requests/2/approve", payload={"reason": "Synthetic"})
        self.assertEqual(status, 409, body)
        self.assertEqual(self.fixture.rows("SELECT application_status FROM fundraising_requests WHERE request_id=2"), [("submitted",)])

    def test_other_donor_cannot_retrieve_donation_or_private_proof(self):
        identifier = self.donation("1", "SYNTHETIC-PRIVATE-OWNER")
        self.fixture.execute("INSERT INTO users(user_id,full_name,email,phone_number,password_hash,role,account_status,created_at) VALUES(4,'Synthetic unrelated donor','synthetic4@example.com','00000000000','NOT-A-LOGIN-HASH','donor','active','2026-01-01')")
        self.fixture.execute("INSERT INTO donors(donor_id,user_id,donor_type) VALUES(2,4,'individual')")
        self.assertEqual(json.loads(self.http("GET", "/donors/donations", 4)[1]), [])
        self.assertEqual(self.http("GET", f"/donors/donations/{identifier}/proof/access", 4)[0], 404)
