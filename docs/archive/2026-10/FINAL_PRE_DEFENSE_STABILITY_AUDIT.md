> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Final pre-defense stability audit — 24 October 2026

## Scope / preservation

Verification-only pass on codex/stage1b-db-migrations. All accepted dirty/untracked changes preserved. Only added scripts/final_readonly_audit.py and this report for repeatable local inspection. No application fixes, schema migration, record mutation, production connection, credential display, permission change, commit/push/deployment or process restart.

## Verified local PostgreSQL

Guarded owner-context read-only inspection confirmed PostgreSQL 18.6, loopback campusaid_dev, non-superuser campusaid_dev_app. Schema remains **18 application tables / 188 columns / 29 FKs / 18 PKs**, head 20261022_09; zero model drift. Alembic's bookkeeping table is extra. Read transactions explicitly set READ ONLY.

Aggregate finance checks: zero fundraising cached-total mismatches against verified donation sums; zero campaigns where pending+recorded disbursements exceed verified contributions. FK metadata matches models; no exhaustive financial reconciliation or independent bank-settlement confirmation is implied. Profile counts were 5 students, 3 administrators and 2 donors; counts do not certify every profile is synthetic or complete. No personal fields were printed.

Original SQLite SHA256 unchanged: B5E00C4E9E6A7B47ACC4BE5D1D404158A2A83044C040CF95A2FF1997788E5D24.

## Request #5 — current diagnosis

It is already **approved / active**. All eight mandatory confirmations are true. Student-status pathway is student_id_card with matching private student-ID evidence; admission and matriculation records are also present. Disability-support pathway is approved_alternative, with a nonempty sufficiently long institutional reference, authorizer and authorization timestamp. An institutional student-status reference is absent but is NOT required for an uploaded-ID pathway. One approval activity entry and one matching approval notification exist. No request values, evidence bytes, reference text or personal information were changed/exposed.

There is no current approval blocker for #5. Its previous failed attempt cannot be reconstructed exactly from the present successful state; do not invent its earlier checklist selection. A notification existence check does not establish user receipt/read state.

## Test evidence

- Frontend: **34 passed**, lint completed with existing warnings; build passed, with existing large-bundle warning.
- Pure workbook tests: **3 passed** in the intended C:/Python313/python.exe environment; openpyxl now imports in that environment. Checks cover four-sheet ZIP/workbook roundtrip, snapshot values, dates/naira formats, metadata filters, frozen panes, formula-injection resistance, empty rows and negative balance representation.
- Initial sandbox backend regression attempt: 41 tests discovered, 27 setup errors from protected .env.development.local access. No failed assertions in that attempt; original DB hash unchanged.
- Owner-context network-blocked disposable backend regression rerun: **109 ran; 108 passed, 1 failed, 0 errors**. test_enquiry_display_projection_and_status_events expects 200 when creating an administrator reply; the existing API correctly returns 201 Created with the saved message/status-event projection. Minimal correction is expected=201 in that test, not changing the reply endpoint. Not applied because this pass is an audit. Original DB hash unchanged. The runner uses only temporary SQLite fixtures, not local PostgreSQL records. Distinguish these regressions from live PostgreSQL workflow completion.

Live local authenticated GETs succeeded against port 8019: financial summary 200; CSV 200 (2483 bytes); XLSX 200 and parsed into Summary, Campaigns, Donations, Disbursements using openpyxl. A short-lived local token for an existing active administrator was generated internally; no login/refresh/mark-read/create/update request was made. No JWT or report records were printed. Browser Downloads UI/native Excel appearance remain unverified; HTTP workbook success is not a browser-download check. Actual service Python executable was not independently inspected, but its XLSX response proves that running backend can generate a workbook.

## Discovered failure: OpenAPI

GET /openapi.json returns 500; source app.openapi() also fails with UnboundLocalError in FastAPI 0.138.0 openapi/utils.py get_openapi_path line 353. The generator tries to infer status_code from the custom response constructor. backend/cloudinary_helper.py PrivateAccessResponse overrides __init__ with *args/**kwargs only, so the generator does not find the standard status_code=200 parameter. Normal report endpoints still work. Minimal proposed fix: preserve headers while exposing an explicit standard status_code=200 constructor parameter (or set explicit status codes on affected routes), then add app.openapi() and /docs regression checks. Do not remove private/no-store headers. NOT applied in this audit.

## Protected configuration diagnosis

The sandbox principal differs from the owner principal. Protected development-file reads and ACL inspection fail in the sandbox; the existing guarded schema verifier succeeds in the explicitly approved owner context without changing ACLs. Test configured_database() loads the development file before its isolated-fixture exception, causing import-time failures in the restricted context. Owner-context execution is the current safe workaround. A future test-initialization correction could recognize only the existing tightly checked disposable target before loading owner configuration, but must be separately reviewed; no broad bypass or weakened environment selector was added.

## Workflow coverage / offline readiness

Source and automated regression coverage address student auth/profile, drafts/evidence/consent, privileged institutional alternatives, approval/publication, exact donation accounting, provider payments/receipt recovery, fulfillment, enquiries/notifications, reporting/archive and role restrictions. They do not replace a fresh full interactive PostgreSQL walkthrough. No new applications, donations, transfers, uploads or user changes were performed during this no-record-mutation audit.

Verified local storage backend is local and its configured directory exists. Reviewed startup scripts select loopback frontend 5179/API 8019 and local PostgreSQL; authentication/JWT, notifications/enquiries are backend/database features, not external notification services. Frontend offline flag disables remote Spline and local HTML contains no Google Fonts imports. Private-file validation/access is covered by disposable regression tests where executable. No actual existing medical/evidence bytes were opened. No physical internet-disconnected rehearsal or machine-wide networking change was performed.

## Outstanding risks and minimal next steps

1. Review/fix OpenAPI response-class signature compatibility, retaining privacy headers, then rerun schema generation/API docs test.
2. Correct the new enquiry test's expected creation status to 201 and rerun; do not change correct application response semantics.
3. In authorized local browser, run short/long workflows across Student/Donor/Administrator with NEW synthetic records in a separate approved demo database if writes are needed. This audit intentionally did not populate gaps or infer demonstration completeness.
4. Check actual browser CSV/XLSX saves, private harmless-file upload/download/denial/retry, status and notification transitions, keyboard/screen-reader and responsive themes. Avoid marking current notifications read during a read-only audit.
5. Rehearse with internet disconnected manually, cold-start/reload local services and pgAdmin, and keep a restorable local DB/evidence backup. Owner should perform the disconnect; no automatic adapter changes.
6. Keep online deployment/migration and DataFactor licensing issues separate from local defense. No production readiness claim follows from local test passes.

**Not yet certified defense-ready**: OpenAPI failure and outstanding interactive/offline acceptance remain. Do not add features to clear these risks.
