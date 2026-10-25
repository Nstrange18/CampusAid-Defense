"""Final workflows: disposable synthetic SQL; provider access mocked only."""
import json
from unittest import TestCase
from unittest.mock import patch
from pydantic import ValidationError
import test_financial_integrity as financial
import test_verification_privacy as verification
from backend import schemas, models
from backend.routes import admin, students, enquiries


class FinalWorkflowTests(TestCase):
    setUp=financial.FinancialTests.setUp
    tearDown=financial.FinancialTests.tearDown
    call=financial.FinancialTests.call
    donation=financial.FinancialTests.donation
    fund=financial.FinancialTests.fund
    payout=financial.FinancialTests.payout
    pdf=financial.FinancialTests.pdf
    complete_payout=financial.FinancialTests.complete_payout
    parallel=financial.FinancialTests.parallel
    http=verification.VerificationTests.http
    checklist=verification.VerificationTests.checklist

    def test_legacy_banking_excluded_from_tracking_and_lists(self):
        self.fixture.execute("UPDATE fundraising_requests SET student_bank_name='SYNTHETIC-BANK',student_account_name='SYNTHETIC-HOLDER',student_account_number='0000000000'")
        for path,actor in [("/students/requests",1),("/students/requests/1",1),("/admin/campaigns",3)]:
            status,body=self.http("GET",path,actor)
            self.assertEqual(status,200)
            for field in (b"student_bank_name",b"student_account_name",b"student_account_number",b"SYNTHETIC-BANK"):
                self.assertNotIn(field,body)
            self.assertIn(b"application_status",body)
        self.assertIn(b"SYNTHETIC-BANK",self.http("GET","/admin/requests/1",3)[1])
        self.assertEqual(self.http("GET","/admin/requests/1",1)[0],403)
        self.assertEqual(self.fixture.rows("SELECT student_account_number FROM fundraising_requests"),[("0000000000",)])

    def test_enquiry_display_projection_and_status_events(self):
        row=self.decoded('POST','/enquiries',1,{'enquiry_type':'support_delivery','related_id':1,'message':'Synthetic support delivery question.','client_key':'synthetic-display-projection-001'},201)
        self.assertIn('request_title',row)
        self.assertIsNone(row['transaction_reference'])
        self.assertFalse(row['messages'][0]['is_status_event'])
        updated=self.decoded('PUT',f"/enquiries/{row['enquiry_id']}/status",3,{'status':'in_review'})
        self.assertTrue(updated['messages'][-1]['is_status_event'])
        replied=self.decoded('POST',f"/enquiries/{row['enquiry_id']}/messages",3,{'message':'Synthetic administrator reply.','client_key':'synthetic-display-projection-002'},201)
        self.assertFalse(replied['messages'][-1]['is_status_event'])
        self.decoded('GET',f"/enquiries/{row['enquiry_id']}",2,expected=404)

    def test_openapi_docs_and_private_response_contract(self):
        from backend.main import app
        from backend.cloudinary_helper import PrivateAccessResponse
        schema=app.openapi()
        self.assertIn('/admin/records/financial-summary.xlsx',schema['paths'])
        status,body=self.http('GET','/openapi.json',None)
        self.assertEqual(status,200)
        self.assertIn(b'openapi',body)
        status,body=self.http('GET','/docs',None)
        self.assertEqual(status,200)
        self.assertIn(b'swagger-ui',body)
        for response in (PrivateAccessResponse({'synthetic':True}),PrivateAccessResponse({'synthetic':True},201,{'X-Synthetic':'preserved'})):
            self.assertEqual(response.headers['Cache-Control'],'no-store, private')
            self.assertEqual(response.headers['Pragma'],'no-cache')
        self.assertEqual(response.status_code,201)
        self.assertEqual(response.headers['X-Synthetic'],'preserved')

    def details(self, **changes):
        return {**dict(title="Synthetic accessible transport",category="transport",amount="150.00",urgency="medium",explanation="Synthetic disability-related campus access barrier requires transport."),**changes}

    def decoded(self,method,path,actor=3,payload=None,expected=200):
        status,body=self.http(method,path,actor,payload)
        self.assertEqual(status,expected,body)
        return json.loads(body)

    def draft(self,**changes):
        self.fixture.execute("UPDATE fundraising_requests SET application_status='rejected',campaign_status='unpublished'")
        data=self.details(**changes)
        saved=self.decoded("PUT","/students/support-draft",1,{"revision":0,"data":data})
        prepared=self.decoded("POST","/students/support-draft/prepare",1)
        return data,prepared

    def test_partial_draft_recovery_and_revision_conflict(self):
        self.fixture.execute("UPDATE fundraising_requests SET application_status='rejected'")
        saved=self.decoded("PUT","/students/support-draft",1,{"revision":0,"data":{"title":"Incomplete synthetic draft"}})
        reread=self.decoded("GET","/students/support-draft",1)
        self.assertEqual(reread["data"]["title"],"Incomplete synthetic draft")
        self.assertIsNone(reread["request_id"])
        self.decoded("PUT","/students/support-draft",1,{"revision":0,"data":{}},409)
        self.decoded("POST","/students/support-draft/prepare",1,expected=422)
        self.assertEqual(saved["revision"],1)

    def test_other_and_money_validated_without_invented_placeholders(self):
        data,draft=self.draft(category="other",custom_support="Adapted laboratory bench")
        identifier=draft["request_id"]
        row=self.fixture.rows(f"SELECT purpose,requested_support_type,description,reason_for_request,supporting_statement,functional_impact,application_status,campaign_status FROM fundraising_requests WHERE request_id={identifier}")[0]
        self.assertEqual(row[:2],("Other disability-related support","Adapted laboratory bench"))
        self.assertEqual(row[2:5],(data["explanation"],)*3)
        self.assertIsNone(row[5]);self.assertEqual(row[6:],("draft","unpublished"))
        revision=draft["revision"]
        self.decoded("PUT","/students/support-draft",1,{"revision":revision,"data":{**data,"amount":"0.001"}})
        self.decoded("POST","/students/support-draft/prepare",1,expected=422)

    def test_prepare_and_submission_retries_do_not_duplicate(self):
        data,draft=self.draft(institutional_verification=True)
        prepared=self.decoded("POST","/students/support-draft/prepare",1)
        self.assertEqual(prepared["request_id"],draft["request_id"])
        submitted=self.decoded("POST","/students/support-draft/submit",1)
        retried=self.decoded("POST","/students/support-draft/submit",1)
        self.assertEqual(submitted["request_id"],retried["request_id"])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM fundraising_requests"),[(2,)])
        self.assertEqual(submitted["application_status"],"awaiting_institutional_verification")
        self.decoded("PUT",f'/admin/requests/{draft["request_id"]}/approve',payload={},expected=400)

    def test_missing_evidence_blocks_without_institutional_request(self):
        data,draft=self.draft()
        self.decoded("POST","/students/support-draft/submit",1,expected=400)
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM fundraising_requests WHERE application_status='submitted'"),[(0,)])

    def test_awaiting_institutional_verification_requires_recorded_authorized_basis(self):
        data,draft=self.draft(institutional_verification=True)
        rid=draft["request_id"]
        self.decoded("POST","/students/support-draft/submit",1)
        checks=self.checklist(student_status_pathway="previously_verified",evidence_pathway="approved_alternative",
            student_status_reference="SYNTHETIC registrar identity record checked",
            alternative_reference="SYNTHETIC support office assessment confirmed")
        self.fixture.execute("UPDATE administrators SET is_super_admin=0")
        self.decoded("POST",f"/admin/requests/{rid}/verification-checklist",3,checks,403)
        self.fixture.execute("UPDATE administrators SET is_super_admin=1")
        self.decoded("POST",f"/admin/requests/{rid}/verification-checklist",3,checks)
        result=self.decoded("PUT",f"/admin/requests/{rid}/approve",3,{"reason":"Synthetic institutional disability support basis confirmed"})
        self.assertEqual(result["application_status"],"approved")
        self.assertEqual(result["campaign_status"],"unpublished")

    def test_one_evidence_pathway_and_no_photo_submits_privately(self):
        data,draft=self.draft()
        rid=draft["request_id"]
        asset={"storage_key":"SYNTHETIC-FINAL","storage_resource_type":"raw","storage_format":"pdf","storage_version":1}
        with patch.object(students,"upload_private_document",return_value=asset):
            for kind in ("student_id_card","university_support_office"):
                self.call(students.upload_request_document,rid,kind,self.pdf(),actor=1)
        result=self.decoded("POST","/students/support-draft/submit",1)
        self.assertEqual(result["application_status"],"submitted")
        checks=self.checklist(evidence_pathway="university_support_office")
        self.decoded("POST",f"/admin/requests/{rid}/verification-checklist",payload=checks)
        approved=self.decoded("PUT",f"/admin/requests/{rid}/approve",payload={"reason":"Synthetic disability-related support confirmed"})
        self.assertEqual(approved["campaign_status"],"unpublished")

    def test_consent_requires_story_and_is_never_automatic(self):
        data,draft=self.draft(public_consent=True,institutional_verification=True)
        self.decoded("POST","/students/support-draft/submit",1,expected=422)
        self.decoded("PUT","/students/support-draft",1,{"revision":draft["revision"],"data":{**data,"public_story":"Synthetic consented public support story."}})
        self.decoded("POST","/students/support-draft/submit",1)
        row=self.fixture.rows(f'SELECT public_consent,public_consent_at,campaign_status FROM fundraising_requests WHERE request_id={draft["request_id"]}')[0]
        self.assertEqual(row[0],1);self.assertIsNotNone(row[1]);self.assertEqual(row[2],"unpublished")

    def test_bank_details_forbidden_in_new_draft_and_legacy_create(self):
        self.decoded("PUT","/students/support-draft",1,{"revision":0,"data":{"student_bank_name":"Synthetic Bank"}},422)
        from test_objective_features import ObjectiveTests
        self.decoded("POST","/students/requests",1,{**ObjectiveTests.payload(self),"student_bank_name":"Synthetic Bank","student_account_name":"Synthetic","student_account_number":"0000000000"},422)

    def test_payment_enquiry_owner_idempotency_and_notifications(self):
        identifier=self.donation("25","ENQUIRY-PENDING")
        payload={"enquiry_type":"donor_payment","related_id":identifier,"message":"Synthetic receipt needs clarification.","client_key":"synthetic-enquiry-create-001"}
        created=self.decoded("POST","/enquiries",2,payload,201)
        retry=self.decoded("POST","/enquiries",2,payload,201)
        self.assertEqual(created["enquiry_id"],retry["enquiry_id"])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM enquiry_messages"),[(1,)])
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM notifications WHERE enquiry_id IS NOT NULL"),[(1,)])
        notice=self.decoded("GET","/notifications",3)[0]
        self.assertEqual(notice["enquiry_id"],created["enquiry_id"])
        self.assertFalse(notice["is_read"])
        self.assertTrue(self.decoded("PUT",f'/notifications/{notice["notification_id"]}/read',3)["is_read"])
        self.decoded("PUT",f'/notifications/{notice["notification_id"]}/read',2,expected=404)
        self.decoded("GET",f'/enquiries/{created["enquiry_id"]}',1,expected=404)
        self.decoded("GET",f'/enquiries/{created["enquiry_id"]}',None,expected=401)
        reply={"message":"Synthetic administrator is investigating the existing receipt.","client_key":"synthetic-admin-reply-0001"}
        self.decoded("POST",f'/enquiries/{created["enquiry_id"]}/messages',3,reply,201)
        self.decoded("POST",f'/enquiries/{created["enquiry_id"]}/messages',3,reply,201)
        self.assertEqual(self.fixture.rows("SELECT verification_status FROM donation_records"),[("pending",)])
        self.assertEqual(self.fixture.rows("SELECT amount_raised FROM fundraising_requests"),[(0,)])

    def test_status_resolution_notifies_once_and_owner_cannot_resolve(self):
        created=self.decoded("POST","/enquiries",1,{"enquiry_type":"support_delivery","related_id":1,"message":"Synthetic support delivery needs an update.","client_key":"synthetic-student-thread-001"},201)
        path=f'/enquiries/{created["enquiry_id"]}/status'
        self.decoded("PUT",path,1,{"status":"resolved","resolution":"Synthetic resolution reason."},403)
        self.decoded("PUT",path,3,{"status":"resolved"},422)
        self.decoded("PUT",path,3,{"status":"resolved","resolution":"Synthetic provider progress confirmed."})
        before=self.fixture.rows("SELECT COUNT(*) FROM notifications")
        self.decoded("PUT",path,3,{"status":"resolved","resolution":"Synthetic provider progress confirmed."})
        self.assertEqual(before,self.fixture.rows("SELECT COUNT(*) FROM notifications"))
        self.decoded("POST",f'/enquiries/{created["enquiry_id"]}/messages',1,{"message":"Synthetic reply on resolved thread.","client_key":"synthetic-resolved-reply-01"},409)

    def test_student_enquiries_require_owned_approved_request(self):
        self.fixture.execute("UPDATE fundraising_requests SET application_status='submitted'")
        self.decoded("POST","/enquiries",1,{"enquiry_type":"support_delivery","related_id":1,"message":"Synthetic unrelated concern.","client_key":"synthetic-not-approved-001"},404)
        self.decoded("POST","/enquiries",2,{"enquiry_type":"support_delivery","related_id":1,"message":"Synthetic donor is not the student.","client_key":"synthetic-wrong-owner-001"},404)

    def test_enquiry_attachment_retry_keeps_saved_message_and_private_access(self):
        created=self.decoded("POST","/enquiries",1,{"enquiry_type":"support_delivery","related_id":1,"message":"Synthetic evidence for delivery clarification.","client_key":"synthetic-attachment-retry-001"},201)
        eid=created["enquiry_id"];mid=created["messages"][0]["message_id"]
        from fastapi import HTTPException
        with patch.object(enquiries,"upload_private_document",side_effect=HTTPException(503,"Synthetic provider unavailable")):
            with self.assertRaises(HTTPException):
                self.call(enquiries.attach,eid,mid,self.pdf(),actor=1)
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM enquiry_messages"),[(1,)])
        asset={"storage_key":"SYNTHETIC-ENQUIRY","storage_resource_type":"raw","storage_format":"pdf","storage_version":1}
        # This route returns a projection rather than a SQLAlchemy instance.
        from sqlalchemy.orm import Session
        with patch.object(enquiries,"upload_private_document",return_value=asset) as upload:
            for _ in range(2):
                self.fixture.backup()
                with Session(self.engine) as db:
                    enquiries.attach(eid,mid,self.pdf(),current_user=db.get(models.User,1),db=db)
            self.assertEqual(upload.call_count,1)
        self.decoded("GET",f"/enquiries/{eid}/messages/{mid}/evidence/access",2,expected=404)
        with patch.object(enquiries,"create_private_download_url_from_fields",return_value=("https://example.invalid/synthetic-private-file",2000000000)):
            result=self.decoded("GET",f"/enquiries/{eid}/messages/{mid}/evidence/access",1)
            self.assertIn("expires_at",result)

    def test_payout_requires_metadata_reserves_funds_until_evidence(self):
        self.fund()
        record=self.call(admin.create_disbursement,self.payout("150","INSTITUTIONAL-FINAL"))
        self.assertEqual(record["disbursement_status"],"pending")
        report=self.decoded("GET","/admin/records/financial-summary")
        self.assertEqual(report["totals"]["reserved"],"150.00")
        self.assertEqual(report["totals"]["recorded_disbursed"],"0.00")
        self.complete_payout(record["disbursement_id"])
        self.assertEqual(self.fixture.rows("SELECT campaign_status,fulfillment_status FROM fundraising_requests"),[("closed",None)])
        self.assertEqual(self.fixture.rows("SELECT approved_purpose FROM disbursements"),self.fixture.rows("SELECT purpose FROM fundraising_requests"))

    def test_no_student_exception_even_with_notes(self):
        with self.assertRaises(ValidationError):
            self.payout(category="student_exception",notes="This note must not bypass institutional policy.")
        invalid=self.payout().model_dump(mode="json")
        invalid["recipient_confirmed"]=False
        self.decoded("POST","/admin/disbursements",3,invalid,422)
        self.fund()
        self.decoded("POST","/admin/disbursements",3,self.payout(category="hospital").model_dump(mode="json"),422)

    def test_fulfillment_is_privileged_and_requires_funding_payment(self):
        self.decoded("PUT","/admin/requests/1/fulfillment",3,{"status":"fulfilled","note":"Synthetic item delivery confirmed by institution."},409)
        self.fund();record=self.call(admin.create_disbursement,self.payout());self.complete_payout(record["disbursement_id"])
        result=self.decoded("PUT","/admin/requests/1/fulfillment",3,{"status":"fulfilled","note":"Synthetic item physically delivered and acknowledged."})
        self.assertEqual(result["fulfillment_status"],"fulfilled")
        student=self.decoded("GET","/students/requests/1/delivery",1)
        self.assertNotIn("payment_reference",json.dumps(student));self.assertNotIn("recipient_verification",json.dumps(student))

    def test_incomplete_checklist_saves_but_names_missing_approval_checks(self):
        self.fixture.execute("UPDATE fundraising_requests SET application_status='submitted',campaign_status='unpublished'")
        checks=self.checklist(student_identity_confirmed=False,matric_number_confirmed=False)
        self.decoded("POST","/admin/requests/1/verification-checklist",payload=checks)
        status,body=self.http("PUT","/admin/requests/1/approve",3,{"reason":"Synthetic verification attempt"})
        self.assertEqual(status,400)
        self.assertIn(b"Student identity",body)
        self.assertIn(b"Matric number",body)
        self.assertEqual(self.fixture.rows("SELECT application_status FROM fundraising_requests"),[("submitted",)])
        self.decoded("PUT","/admin/requests/1/reject",payload={"reason":"Synthetic legitimate rejection"})
        self.assertEqual(self.fixture.rows("SELECT application_status FROM fundraising_requests"),[("rejected",)])

    def test_unfunded_same_category_history_requires_recorded_review(self):
        self.fixture.execute("UPDATE fundraising_requests SET application_status='rejected',campaign_status='unpublished'")
        data,draft=self.draft()
        rid=draft["request_id"]
        self.fixture.execute("UPDATE fundraising_requests SET purpose='Accessible transport',requested_support_type='Accessible transport' WHERE request_id=1")
        self.fixture.execute("UPDATE fundraising_requests SET application_status='submitted' WHERE request_id=?",(rid,))
        from backend.coordination import relevant_assistance
        from sqlalchemy.orm import Session
        with Session(self.engine) as db:
            current=db.get(models.FundraisingRequest,rid)
            previous=db.get(models.FundraisingRequest,1)
            previous.purpose=current.purpose
            previous.requested_support_type=current.requested_support_type
            db.commit()
            self.assertEqual([row["request_id"] for row in relevant_assistance(db,current)],[1])
        for kind in ("student_id_card","medical_professional_report"):
            self.fixture.execute("INSERT INTO verification_documents(request_id,document_type,storage_key,upload_date) VALUES(?,?,?,'2026-01-01')",(rid,kind,"SYNTHETIC-PRIVATE"))
        self.decoded("POST",f"/admin/requests/{rid}/verification-checklist",payload=self.checklist())
        history=self.decoded("GET",f"/admin/records/coordination/1?exclude_request_id={rid}")
        self.assertEqual(history["review_required_ids"],[1])
        self.assertIn("title",history["requests"][0])
        self.assertIn("fulfillment_status",history["requests"][0])
        self.decoded("PUT",f"/admin/requests/{rid}/approve",payload={"reason":"Synthetic"},expected=400)
        self.decoded("PUT",f"/admin/requests/{rid}/approve",payload={"reason":"Synthetic distinct need","duplicate_review_note":"Prior unfunded request was rejected; this is a distinct current support need."})
        self.assertEqual(self.fixture.rows("SELECT COUNT(*) FROM activity_logs WHERE action='duplicate_support_review'"),[(1,)])

