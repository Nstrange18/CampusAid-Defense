> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Final support, institutional payment and enquiry workflows

## Scope and safety

Implemented on `codex/stage1b-db-migrations`, preserving the existing uncommitted Stages 1B–5 work. No production connection, original-database migration, real payment, original academic report edit, commit, merge, push or deployment was performed. Tests use backed-up disposable SQLite fixtures; browser rehearsal uses temporary synthetic users/files and mocked upload metadata. This document supersedes earlier proposals allowing exceptional new direct-to-student payments. It does not retroactively invalidate legitimate historical transactions.

Academic actors remain **Student, Donor and Administrator**. `administrators.is_super_admin` remains an internal elevated permission flag; software may label it Platform Administrator. No fourth academic actor is required.

## 1. Implemented financial/disbursement policy

- CampusAid records an institution's external payments. It does not execute bank transfers, verify bank settlement independently, or redirect money automatically.
- New applications collect no student bank information. The legacy create API rejects supplied student banking details. Historical columns/values remain intact.
- New payout input accepts only `school`, `hostel`, `hospital`, `vendor`, `transport`, `institutional_service`. `student_exception` is no longer accepted, even with a justification. Historical output still reads older recipient types.
- The elevated Administrator chooses a named institutional/provider recipient, explicitly confirms verification, records a 20–1000 character verification statement and payment reason, amount, unique external reference and non-future payment date. A private receipt is required to complete the new payment record. The recipient name must not equal the beneficiary student's name.
- The backend copies the approved request's `purpose` into `approved_purpose`; the client cannot choose another purpose. Known categories restrict clearly mismatched provider categories. School departments/institutional services remain available for institution-managed purchasing. Unknown historical/custom purposes require the same documented purpose/recipient review rather than an invented automated disability assessment.
- Recipient categories are a guardrail, **not proof that an invoice is genuinely related**. The institution must check the actual recipient and service/invoice. There is no independent provider registry, bank-account ownership lookup or settlement integration. A deliberately mislabelled recipient cannot be independently detected by CampusAid.
- Creation reserves available verified funds in a `pending` record (`policy_version=institutional-v1`). Failed receipt upload leaves that existing reservation visible and retryable. Uploading valid private evidence promotes the same record to `disbursed`; it does not initiate a payment. Duplicate reference and overspend protections remain server-side and transactional.
- Available balance = verified donation records minus pending/disbursed reservations. Pending/rejected donations do not add available funds. Campaign locks, Decimal calculations, unique payment references, controlled conflict errors and activity logs are retained.
- New-policy financial closure requires full verified funding, all verified funds recorded paid, no remaining pending reservation and purpose/recipient/evidence metadata. Historical NULL-policy payments are not silently reclassified. Financial closure does not imply delivered support.
- Students receive progress/amount/purpose/status information through an owner-only projection, not payment references, recipient verification text, private receipt storage identifiers or institutional banking details. Delivery notes are explicitly student-visible; administrators must not place confidential bank information in them.
- Standard Administrators retain review/report access; privileged financial creation/evidence/delivery operations retain `is_super_admin` checks. Enquiries cannot change these permissions or any monetary total.

## 2. Four-step support request

1. **Support Request Details:** title, one of seven support categories, positive Naira amount (up to ten integer digits/two decimal places), low/medium/high urgency, one private explanation (20–5000 characters), optional genuinely different practical functional impact. “Other” requires 3–100 characters specifying the support.
2. **Verification Evidence:** student-status evidence plus ONE support-evidence pathway, not all documents. Accepted support alternatives include professional report, government certificate, support-office confirmation or accessibility assessment. Cost quotes are supplementary, not disability proof. Photographs are not required. A student who lacks documents must explicitly request institutional verification; this is not verification itself.
3. **Public Campaign Information:** separate public story, name preference, unchecked explicit publication consent. A student can decline and retain private review. Consenting requires a 20–3000 character public story at final submission. Consent and timestamp are saved by the backend, not inferred from moving steps.
4. **Review & Submit:** readable summary, previous-step correction, explicit final submission. Missing evidence without the institutional option gives a precise error. The institutional option produces `awaiting_institutional_verification`, not a misleading verified state. Normal complete evidence produces `submitted`. Both remain unpublished.

Drafts are saved on the server, not browser localStorage. One current draft per student, revision conflict checks and serialized student locking avoid duplicate internal request creation. Partial save is allowed before required details exist. After valid Step 1, `/prepare` creates one internal request in `draft/unpublished` state for uploads. Retry reuses its ID. Final submission is idempotent. Submitted drafts cannot be edited as drafts; a new application remains subject to the existing one-open-request rule. Save is explicit; unsaved typing is not guaranteed after leaving.

### Institutional verification and tuition

Awaiting requests appear in administrator review queues. Existing Stage 3 checklist requirements remain mandatory: matching student evidence or privileged recorded prior-institutional reference, AND one accepted support document or privileged recorded institutional alternative. A checkbox from the student is not sufficient for approval. Tuition needs an administrator-reviewed disability-related connection; approval requires a meaningful recorded reason. General financial hardship alone is not automatically treated as disability eligibility.

## 3. Field mappings and historical compatibility

| Student input | Stored mapping |
|---|---|
| Request Title | `fundraising_requests.title` |
| Main category | Canonical label in `purpose`; label in `requested_support_type` except Other |
| Other specification | Custom answer in `requested_support_type`; category remains Other in `purpose` |
| Explain why | Authoritative `support_need_description`; same actual answer mirrored into required legacy `description`, `reason_for_request`, `supporting_statement` |
| Optional practical impact | `functional_impact` or NULL; no fabricated answer |
| Amount / urgency | Decimal `amount_needed` / `urgency_level` |
| Story/name/consent | `public_story`, `public_display_preference`, `public_consent`, `public_consent_at` |
| Incomplete details/institutional request option | Versioned draft JSON; final waiting state and administrator checklist are separate records |
| Evidence | Existing private `verification_documents` linked to internal request ID |

No historical purpose/support-type/private statement is bulk rewritten. Existing review/status screens continue reading legacy fields. The old `/students/requests` API is retained for compatibility and still uses its older creation semantics (with new bank collection forbidden); the new wizard exclusively uses the draft/prepare/submit endpoints. Administrator verification and publication gates protect both paths. This transitional API should be formally versioned/deprecated before removing old clients, not silently broken.

## 4. Enquiry models and schema changes

New Alembic head: `20261022_09`, predecessor `20261022_08`. Fresh and legacy disposable upgrades yield **18 application tables, 188 columns and 29 foreign keys**, excluding `alembic_version`. Earlier 15-table/153-column designs are now historical, not the current dictionary. Existing 15 tables are retained, plus three supporting tables.

`support_request_drafts`:

| Field | Type / constraints / meaning |
|---|---|
| student_id | INTEGER PK, FK students, CASCADE; one current draft per student |
| payload | TEXT NOT NULL, validated JSON; ORM default `{}` |
| request_id | nullable INTEGER FK fundraising_requests; set after preparation |
| revision | INTEGER NOT NULL; ORM default 1, increments per save/prepare/submit |
| updated_at | DATETIME NOT NULL; ORM UTC default |
| submitted_at | nullable DATETIME; final submission timestamp |

`enquiries`:

| Field | Type / constraints / meaning |
|---|---|
| enquiry_id | INTEGER PK |
| enquiry_type | VARCHAR(30) NOT NULL; API donor_payment/support_delivery |
| donation_id | nullable INTEGER FK donation_records; required by donor creation logic |
| request_id | INTEGER NOT NULL FK fundraising_requests |
| owner_id | INTEGER NOT NULL FK users; server-derived owner |
| status | VARCHAR(20) NOT NULL; ORM open; API open/in_review/waiting_user/resolved |
| resolution | nullable TEXT; required by API for resolution |
| created_at / updated_at | DATETIME NOT NULL, ORM UTC defaults |

`enquiry_messages`:

| Field | Type / constraints / meaning |
|---|---|
| message_id | INTEGER PK |
| enquiry_id | INTEGER NOT NULL FK enquiries |
| sender_id | INTEGER NOT NULL FK users |
| message | TEXT NOT NULL; API 10–3000 characters |
| client_key | VARCHAR(80) NOT NULL UNIQUE; retry deduplication |
| created_at | DATETIME NOT NULL, ORM UTC default |
| storage_key / storage_resource_type / storage_format | nullable VARCHAR private provider metadata |
| storage_version | nullable INTEGER |

Additions to existing tables (nullable for historical compatibility):

- `fundraising_requests`: `fulfillment_status VARCHAR(30)`, `fulfillment_note TEXT`, `fulfilled_at DATETIME`, `fulfilled_by INTEGER FK administrators ON DELETE SET NULL`.
- `notifications`: `enquiry_id INTEGER FK enquiries ON DELETE SET NULL`.
- `disbursements`: `approved_purpose VARCHAR`, `payment_reason TEXT`, `recipient_verification TEXT`, `recipient_confirmed_at DATETIME`, `policy_version VARCHAR(30)`.

String lengths/enums/message semantics are enforced by API models; no unreviewed DB enum/check constraints were added that could invalidate historical rows. SQL NULL is retained for unknown historical policy/delivery metadata. ORM defaults are not server SQL defaults: direct SQL inserts must supply required fields. No student_bank columns or other legacy fields were dropped. Revision 09 uses frozen schema definitions and tolerates an already-current fresh bootstrap. Downgrade intentionally refuses destructive loss of enquiries/delivery/evidence; use a reviewed backup rollback plan. No production migration was run.

## 5. Donor payment enquiry

Donation History → Report a Payment Issue → linked donation → saved message, optional private attachment. Backend checks the authenticated donor owns the donation and derives the linked request. Existing verified payments can also be queried for clarification. One open thread per owner/related donation; reuse the existing thread. Repeat same retry key/message returns the saved thread without duplicate notifications.

The administrator reads/replies through Private Enquiries, changes status or resolves with a 10–1000 character reason. Status changes are saved as conversation messages as well as activity logs/current status. Resolved threads require administrator reopening before further replies. An enquiry never verifies/rejects a donation, changes its amount, issues a refund or changes financial totals.

## 6. Student support-delivery enquiry

Approved request → Ask About My Support → saved conversation linked to that owned approved request. Students cannot open delivery enquiries against someone else's request or against an unapproved request. Administrator replies/status changes follow the same rules. An enquiry cannot mark delivery complete or trigger a payment.

Optional evidence is attached to the existing saved message. If the provider upload fails, the UI says the message was saved and offers Retry saved message attachment, preserving the message ID. Evidence access remains owner/authorized-administrator only, via expiring private links. No public storage key/URL is returned in thread listings.

## 7. Notifications and permissions

| Event | In-app recipient / behavior |
|---|---|
| New enquiry | Active Administrators except actor; one notification each |
| Donor/student reply | Active Administrators except actor |
| Administrator reply | Thread owner |
| Meaningful status change/resolution | Thread owner; same-status retry is a no-op |
| Final support submission | Student; explicitly distinguishes awaiting verification |
| Provider record awaiting receipt / evidence recorded | Student; no claim of transfer/settlement/delivery |
| Explicit delivery update | Student |

Enquiry notifications hold `enquiry_id` and link to `/enquiries/{id}`. Existing owner-only notification read/unread behavior remains. Opening a thread is not financial verification. This is saved messaging with refresh/navigation, not live chat, email or push delivery.

Thread reads, replies and private evidence access permit only the owner or an active authenticated Administrator with an administrator profile. Wrong-owner/nonexistent records return 404. Anonymous access is denied. Only the message author can attach to that message. Administrative status/reply actions are logged. User deletion is blocked where enquiry history would be orphaned; suspension remains preferable. Private workflow responses use no-store headers.

## 8. Three separate lifecycles

- Application: draft → submitted OR awaiting_institutional_verification → normal reviewed approval/rejection/changes-required states. No automatic publication.
- Campaign funding: unpublished → active → funded → financially closed under existing financial gates. Funds are verified contributions, not pending records.
- External payment: pending reservation awaiting receipt → recorded disbursed after evidence; no independently confirmed settlement state is asserted.
- Support delivery: not_started → in_progress → fulfilled, explicitly recorded by an elevated Administrator with a student-visible note. Full completion currently requires full funding and all verified funds recorded disbursed. A paid/closed historical campaign with NULL delivery stays `historical_unknown` until reviewed confirmation; it is not inferred fulfilled.

## 9. Files implementing this change

Backend: `support_workflow.py`, `disbursement_policy.py`, `routes/support.py`, `routes/enquiries.py`, `routes/fulfillment.py`, plus focused changes to `models.py`, `schemas.py`, `main.py`, `coordination.py`, `financial.py`, `routes/students.py`, `routes/admin.py`.

Frontend: `SupportRequestWizard.jsx`, stable `RequestForm.jsx` wrapper, `utils/supportRequest.js`, `Enquiries.jsx`, `SupportDelivery.jsx`; integration in App, DashboardLayout, StudentDashboard, DonationHistory, NotificationsPage, AdminDashboard, AdminRequestReview and RequestStatus.

Schema/tests: revision 09, migration inventory expectations, focused final-workflow tests, financial/objective test input and receipt updates, isolated verification HTTP fixture and browser fixture. Prior dirty Stage 1–5 changes must not be mistaken for changes solely belonging to this pass.

## 10. Tests, evidence and limitations

Automated verification uses `python -B tests/run_database_checks.py` (network connections blocked, disposable SQLite target enforced, backups before destructive cases, original DB hash checked), and `node --test tests/*.test.mjs`, `npm run build`, `npm run lint` in frontend.

Final refined version: **89 backend tests passed** in 212.329 seconds, zero failures/errors; original DB unchanged. **20 frontend tests passed**, build passed; lint completed with warnings, not errors. The build retains a roughly 702 kB minified main-chunk warning. The added institutional-verification regression proves a standard Administrator cannot authorize the alternative, while a privileged recorded basis can lead to approval without publication. Coverage includes fresh/legacy schema, financial concurrency and references, permissions, publication, draft revisions, evidence OR logic, saved attachment recovery, enquiry ownership/idempotency/notification read state, payout reservations and explicit fulfillment. Frontend tests include pure validation and source-level integration checks; they are not all browser component interaction tests.

Browser rehearsal: temporary fixture `campusaid-stage1b-browser-g8plydzr`, loopback frontend 5178/backend 8018. Partial title-only save/reload passed; Other field appeared; valid Step 1 reused request ID 3; harmless synthetic student evidence metadata uploaded; explicit institutional option selected; separate story/unchecked consent reviewed and explicit consent selected; final submit returned awaiting institutional verification, not approval/publication. Review screen had no horizontal document overflow at 360 and 768 pixels; mobile screenshot inspected. Browser upload success here is mocked metadata, **not a real private-storage test**.

Outstanding limitations: production PostgreSQL row-lock/concurrency behavior and migration execution have not been exercised; no real cloud upload/download/unauthorized-expired-link validation; no actual NVDA/VoiceOver test; previous browser CSV save/content verification remains outstanding. No automatic reservation cancellation/reconciliation UI was added; failed receipts must be recovered against existing records, not replaced by new references. Responsive/keyboard browser checks were targeted checks, not a full accessibility certification or every possible viewport/state. Enquiry listing is capped at 50 by API (offset supported; pagination controls not yet exposed). Provider category/attestation cannot independently establish recipient identity or invoice validity. Auth/landing Framer Motion work was not included: latest brief prioritizes these workflows and avoiding unnecessary animation; no dependency was installed.

## 11. Project-report corrections and detailed diagram-impact checklist

### Chapter 3 input/output and database design

- Replace old long fundraising form with four-step Support Request input design, category/Other conditional, one explanation, optional impact, draft save/resume, two evidence groups, institutional waiting choice, separate story/name/explicit consent and review/final submit.
- Remove student bank collection and exceptional student payout option from new-workflow designs, retaining legacy fields in the actual dictionary as historical only.
- Add institutional provider verification/reason/date/private receipt input; distinguish reserved record, recorded payment and actual external settlement.
- Add private enquiry creation/reply/status/resolution/evidence forms; notifications linked to saved threads; no live chat/bank transfer claims.
- Add safe student progress output (no institutional banking/ref/verification), explicit delivery status and admin financial/report views. Add all three supporting tables and ten existing-table additions above. Update counts to 18/188/29, not 15 tables, and retain old source fields accurately.

### Use Case Diagram

- Keep only Student, Donor, Administrator actors.
- Student: Save/Resume Support Draft, Submit Support Request, Provide Evidence OR Request Institutional Verification, Choose Publication/Consent, Track Support Delivery, Ask About My Support, Read/Reply Private Enquiry, Read Notification.
- Donor: Report Payment Issue linked to own donation, Read/Reply Enquiry, Read Notification.
- Administrator: Review Evidence/Recorded Institutional Alternative, Approve Eligible Support, Publish Only With Consent, Verify Donations, Record Purpose-Bound External Provider Payment, Attach Receipt/Recover Upload, Confirm Delivery, Read/Reply/Resolve/Reopen Enquiry, View Financial Reports/Audit.
- Annotate privileged operations as internal Administrator permissions, not a new actor. External institutional payment is outside CampusAid's execution boundary. Include/extend institutional alternative and Other category conditions rather than requiring every evidence type.

### Activity Diagram

- Add save-incomplete branch, optimistic revision-conflict reload, prepare/reuse internal ID, upload-success/retry same ID and explicit final submission.
- Add decision: student evidence AND one support pathway present? If no, institutional request selected? Yes → awaiting verification; no → precise correction. Both require administrator gates later.
- Add tuition disability-connection review and publication story+explicit consent gate; no create/submit-to-public shortcut.
- Payment activity: approved campaign → privilege/purpose/recipient/amount/reference/date validation → reserve under lock → receipt upload failure/retry same record → recorded payment → separately reviewed fulfillment. Reject student recipient and insufficient available funds branches.
- Enquiry activity: ownership → existing-open-thread decision → save message/notify → optional evidence retry → administrator reply/status/resolution → requester notification → resolved/reopen decision. No branch updates money.

### Class Diagram

- Add SupportDraft, Enquiry and EnquiryMessage with every attribute and FK above; Notification.enquiry_id; Request fulfillment fields; Disbursement policy fields.
- Student 1 → 0..1 current SupportDraft; draft 0..1 → one prepared Request. User 1 → many owned Enquiries and sent EnquiryMessages. Request 1 → many Enquiries; Donation 1 → many historical Enquiries (at most one open per owner checked in service); Enquiry 1 → many Messages/Notifications. Administrator 1 → many fulfillment confirmations via nullable Request FK.
- Keep existing Donation/Disbursement/VerificationChecklist/private-document relationships; do not replace them with enquiry or bank-transfer classes. Mark JSON payload TEXT and legacy student-bank fields accurately. `is_super_admin` is an attribute/permission, not subclass/actor.

### Sequence Diagram

- Student → React → draft GET/PUT(revision) → owner lock/database → prepared ID → authenticated private upload → final submit/evidence check → application+notification transaction. Show conflict/retry and unpublished result.
- Administrator verification → checklist references/documents → privileged alternative authorization where needed → approve; publication remains separate consent gate.
- Administrator external-payment recording → privilege/campaign lock → verified balance/reference/purpose checks → pending record+audit+notification commit → private evidence route → same payment promoted → commit. Institution executes actual transfer externally; CampusAid cannot return bank-settlement confirmation.
- Donor/student → create enquiry(client_key) → ownership/related-record check → message+thread+admin notifications commit; upload attachment separately with retry. Administrator reply/status → message/history/audit+owner notification commit; owner notification read and navigation → access-checked thread. Enquiry never calls verify/payout endpoints implicitly.
- Delivery confirmation → existing privilege → funding/payment prerequisites → request delivery fields+audit+student notification.

### Level-1 DFD

- Keep Student, Donor, Administrator as principal external entities.
- Add/modify processes: Manage Private Draft/Submission, Validate Two Evidence Groups/Institutional Alternative, Review Eligibility, Manage Consent/Publication, Verify Donation, Record Institutional Provider Payment/Evidence, Track Delivery, Manage Saved Enquiries, Manage In-App Notifications, Authorized Reporting/Audit.
- Add stores Support Drafts, Enquiries, Enquiry Messages; augment Request, Disbursement, Notification stores with new fields. Keep existing User/Student/Donor/Admin, Donation, Checklist, Private Evidence and Activity Log stores.
- Explicit flows: private explanation vs public story; owner-authorized evidence links vs public campaign output; external reference/date/purpose/recipient confirmation into payment record; safe progress out to student; enquiry message/resolution to owner/admin; notification carries thread link, not sensitive attachment contents.
- Show institution's external payment as outside-system action, not CampusAid-to-bank transfer flow. No medical/private/bank details flow to donors. No enquiry-to-fund-balance update flow.

### Chapters 4–5

Replace screenshots of old form/bank inputs and student-exception payment controls. Add four steps, awaiting verification, consent blocked publication, provider receipt recovery, enquiry threads/notifications and distinct delivery status. Describe actual synthetic test results and unverified integrations; do not claim end-to-end real bank transfer, independent settlement, medical diagnosis, production PostgreSQL testing or screen-reader certification.

## 12. Manual local review

Use only the disposable rehearsal at `http://127.0.0.1:5178` while its isolated servers are running. The fixture disables real storage credentials and uses synthetic token-state files in its temporary folder; do not send money or upload real evidence. Restart with `python -B tests/stage3_browser_fixture.py --synthetic-uploads --final-workflows` only for a fresh isolated fixture; configure the separate frontend process API to loopback 8018, not production. Do not run bare migrations against the default environment.

1. As the fresh synthetic Student, open `/student/requests/new`. Save title only, reload, confirm recovery. Choose Other, confirm custom answer required. Enter amount/explanation; leave optional impact empty. Continue.
2. Upload harmless student ID and ONE support pathway (metadata mock), or explicitly choose institutional verification. Retry a failed upload against the same request. Continue.
3. Test no consent: private review allowed, publication blocked. Test consent without story: final error. Enter a safe public story and explicitly consent; review all values and submit. Confirm unpublished submitted/waiting state and admin approval still blocked until verification.
4. As synthetic Donor, open Donation History → Report a Payment Issue. Send a harmless message, note thread ID. Retry optional failed attachment without re-posting. As Administrator, open Notifications → linked thread, reply and set in_review/resolved with reason. As Donor, open Notifications, mark read, follow link; verify reply/history/status and unchanged donation amount/status.
5. As synthetic Student owning approved request 2, choose Ask About My Support. Ask a delivery question. Administrator receives linked notification, replies and records status. Student receives reply/resolution notification and safe support progress. Verify no bank details and no automatic fulfillment/payment.
6. Standard Administrator must not record/confirm privileged financial delivery actions. Elevated Administrator must reject new student recipients, unrelated provider categories, duplicate refs and overspend. Record a synthetic eligible provider payment then attach harmless mock receipt; verify reserved-to-recorded transition, logs/report visibility, delivery remains separate.
7. Repeat keyboard-only at 360/768/1280 widths in both themes. Check visible focus, labels/errors, step announcements and no horizontal overflow. Use NVDA/VoiceOver for actual screen-reader reading/order/errors (not yet verified). Verify actual authenticated cloud storage only with safe synthetic files in an explicitly approved test storage environment; test owner/admin allowed, other user/anonymous denied, expiring links and no public URL. Separately save a CSV in a real browser and inspect header/rows/totals/formula escaping before marking that outstanding check passed.


## Completion evidence and local handoff (23 October 2026)

- Donor browser scenario: enquiry 1 created against synthetic verified donation 1; admin notification opened the thread, reply and recorded resolution succeeded; donor received both notifications, marked resolution read and followed its thread link. Saved history contained the requester message, Administrator reply and status-change message.
- Student browser scenario: enquiry 2 against owned approved request 2; admin notification/reply/in_review status succeeded; student received both notifications, marked status read and opened the thread. No delivery completion or transfer was inferred.
- Read-only check of the rehearsal DB after both scenarios: the sole donation remained 100.00/verified; request 2 remained 100.00 raised/active/unknown historical delivery; there were zero disbursements. New request 3 remained awaiting_institutional_verification/unpublished with explicit consent recorded. Enquiries did not alter financial or fulfillment records.
- Targeted UI checks: no horizontal document overflow at 360/768 for the review screen, Step 1 and enquiry screen; desktop 1280 checked. Light and dark layouts inspected, zero unnamed buttons on checked new screens. Keyboard Tab moved request title → category and message → optional evidence, with visible focus. Actual screen-reader output remains unverified.
- Final schema was independently counted read-only in the fresh disposable DB: 18 application tables / 188 columns / 29 foreign keys, head 20261022_09.
- Updated the old student status banner so financially closed never says support delivered; awaiting institutional verification has a precise banner and dashboard evidence-completion link. New-payment receipt label says Required. Administrator review shows one main explanation and only distinct historical statements. Historical account panels explicitly say unavailable for new payments.
- Original campusaid.db SHA256 remains B5E00C4E9E6A7B47ACC4BE5D1D404158A2A83044C040CF95A2FF1997788E5D24. Git whitespace check passed (existing CRLF normalization warnings only).

The earlier rehearsal data/screenshots remain under C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-g8plydzr. Useful screenshots: step2.png, step3.png, step4-mobile.png, admin-enquiry.png, student-enquiry-dark.png, student-enquiry-mobile-dark.png, notifications.png. They contain synthetic data only.

A **fresh latest-code** fixture is running at loopback 8018 and the frontend at **http://127.0.0.1:5178** for personal review. Fresh DB/backups are under C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-n2i16ck0. Earlier enquiry threads are not in this fresh fixture; repeat the walkthrough to create them. This reset created a separate disposable DB; it did not overwrite the earlier rehearsal or original DB.

Public synthetic-only rehearsal logins (not real credentials; valid only in the disposable fixture):

| Account | Email |
|---|---|
| Fresh Student, empty application | synthetic4@example.com |
| Student with approved support request 2 | synthetic1@example.com |
| Donor with donation 1 | synthetic2@example.com |
| Elevated Administrator | synthetic3@example.com |

Shared demonstration password: SyntheticDemoOnly-2026! . Browser sign-in for the fresh Student was actually verified. Use /login, then /student/requests/new. Provider uploads remain metadata mocks and private file opening deliberately fails in this rehearsal; do not treat it as a real storage environment. Stop the dedicated local servers when finished. No packages were installed and nothing was committed, pushed or deployed.

