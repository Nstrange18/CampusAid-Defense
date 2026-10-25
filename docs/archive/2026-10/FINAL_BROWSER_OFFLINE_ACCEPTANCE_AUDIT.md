> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Final browser and offline defense acceptance audit

Date: 24 October 2026 (Africa/Lagos). Assessment: **CONDITIONAL PASS for local demonstration; complete acceptance remains outstanding.**

## Scope and preservation

Inspected the existing `codex/stage1b-db-migrations` checkout and preserved its accepted dirty/untracked work. No application source changes, dependency installation, branch changes, commits, pushes, production access, migrations, deployment, service restarts or system network changes were performed. Only this report and ignored local diagnostic artifacts were added.

Existing processes were reused: Vite PID 21116 on 5179, FastAPI PID 5600 on 8019, PostgreSQL PID 8056 on 5432. PostgreSQL identifies as loopback `campusaid_dev`, restricted `campusaid_dev_app`, version 18.6. Local private storage is configured and its directory exists. Live creation of the audit request in this database and a locally served private PDF corroborate the running application's target/storage. No credential values were printed.

Read-only schema inspection: **18 application tables, 188 columns, 29 foreign keys, 18 primary keys; revision `20261022_09`; zero model drift**. Alembic metadata is an additional table.

A private hash/count baseline was captured after the initial student login and before subsequent audit operations. Final comparison rehashed the original primary-key-ordered row prefixes against those baseline aggregate hashes. All original row hashes matched across all 19 tables. This comparison assumes the observed append-only audit additions; no deletions were performed. `campusaid_restore_check` retained identical full-table hashes. Existing users, seeded requests, Jeremy Myers and request #5 were preserved. Existing backup archives were not changed.

Expected additions after the baseline:

| Table | Added rows |
| --- | ---: |
| users / students | 1 each |
| fundraising_requests / support_request_drafts / verification_documents | 1 each |
| notifications | 2 |
| reports | 1 |
| activity_logs | 1 |
| refresh_tokens | 6 |

The new fictional student is `defense.audit.20261024@example.com`; new request **#59** and calculated report **#4** are audit artifacts, not seeded records. The uploaded PDF explicitly states simulation-only status and makes no genuine identity, institutional or payment claim. Only this new student's notifications were marked read. Credentials and supporting artifacts remain in ignored `.local-defense`; never publish that directory. No cleanup deletion was performed.

Final integrity inspection: **zero foreign-key orphans, zero cached verified-donation-total mismatches, zero overspent/overreserved campaigns**. These are application ledger checks, not evidence of bank settlement.

## Automated verification

| Check | Result |
| --- | --- |
| Backend network-blocked disposable SQLite runner | **115 passed; 0 failures; 0 errors** |
| Original `campusaid.db` hash before/after that runner | Unchanged |
| Frontend Node tests | **38 passed; 0 failed** |
| Frontend production build | Passed; bundle-size warning remains |
| Frontend lint | Completed with warnings, including unused imports and hook dependencies |

The backend suite includes authorization, migration, financial integrity, consent, evidence pathways, enquiries, fulfillment and workbook regressions. Frontend checks are structural tests, not substitutes for rendered browser interactions. No application fix was needed to run these checks.

## Actual browser observations

Used the agent-browser skill with isolated Chromium sessions against loopback services. Its PowerShell wrapper drops piped password input; the direct executable's stdin auth-vault path worked without exposing passwords. Some ordinary automated clicks and native date fills did not trigger the intended application action. Native DOM form submission/button activation and input/change events were used where necessary, then resulting server/UI state was checked. These are tooling qualifications, not independently established application defects.

| Workflow | Observed result and limit |
| --- | --- |
| Student authentication | Fictional student login; normal logout confirmation and return to login; persisted session across full navigation. Token-expiry recovery was not browser-tested. |
| Four-step application | Dedicated new student registration; draft save; dashboard resume; restored title/category; all four steps reached; harmless student-status PDF uploaded; institutional assistance selected; public story blank and consent off. |
| Submission / consent | Request #59 remains `awaiting_institutional_verification`, `unpublished`, consent false. Submission explicitly says it is not approval. |
| Evidence distinction | Student-status document and disability-support pathways are separately described; institutional assistance does not remove student-status requirements or auto-approve. |
| Student tracking | Existing fictional student's funding/delivery information rendered. New request shows pending institutional state. |
| Enquiries | Existing private conversation, opposite-side role-labelled bubbles, summary and composer rendered. Existing messages/statuses were not changed; new reply/status/attachment write cycle remains untested in the browser. |
| Notifications | Existing role counters and navigation rendered. New audit student's two notifications marked read; read controls and unread badge disappeared. Seeded notifications remained unchanged. |
| Ordinary Administrator | Login, dashboard, archive and directory rendered. Official donation-account inputs/save were disabled. Privilege enforcement is additionally covered by backend tests. |
| Platform Administrator | Login; editable account-setting controls; disbursement list/dialog; recipient verification, provider confirmation, actual external payment time, receipt and purpose fields inspected. No payment was recorded. |
| Application review | New request visible in pending list; review and checklist open; incomplete checklist has Commit Approval disabled. No institutional verification was fabricated and no approval was committed. |
| Donor | Login, dashboard, nine visible campaigns, campaign details and official external-payment instructions rendered. History displayed verified, pending and rejected records separately. No seeded donation or proof was altered. |
| Reports | All-time summary, campaign-50 summary, date-filtered summary and saved calculated snapshot #4 exercised. Campaign 50: verified 135,000; pending 21,000; rejected 9,000; recorded disbursed 0 (NGN). Date filtering visibly changed period totals. |
| Payment semantics | External-payment-only wording and provider confirmation present; application does not claim to initiate a bank transfer. No real transfer or independent settlement check occurred. |

### Responsive / visual evidence

Screenshots were captured and selected login/enquiry captures visually inspected. This is a sampled matrix, not a full every-page/every-theme certification.

- 360 x 800: login, student dashboard, enquiry and user directory measured without horizontal document overflow. Enquiry document height equalled 800; its main region owned the longer conversation scroll (685px visible / 1175px content).
- 768 x 1024: dashboard, donor history and report layouts measured without horizontal document overflow. Report note computed as normal-flow `static` at tablet width.
- Desktop 1366 x 900: enquiry, student tracking, campaign detail, administrator dashboard, payment dialog and report layout inspected/captured. Report note computed as `sticky`, height 347px inside an 831px main region. A long-history sticky-scroll exercise is still needed; the sampled final scroll position alone is insufficient proof.
- Light and dark themes were exercised on sampled pages. Native keyboard Tab exposed focus on the theme control; a complete keyboard/screen-reader pass was not performed.
- No uncaught browser error was returned by the inspected error log. This does not certify pages/actions that were not exercised.

## Private evidence and exports

Live local HTTP checks against the new audit PDF:

- Owner access link: 200; authenticated bytes: 200, valid PDF prefix, `Cache-Control` includes `no-store`.
- Another student: 404 for the access endpoint, 404 even with the valid private-file ticket, 404 for request #59.
- Anonymous private-file request: 401.
- Student XLSX export attempt: 403.

These authorization/download-byte checks are HTTP observations, not browser save-dialog or native PDF-viewer acceptance. A donor receipt was requested through the externally blocked browser without a reported page error; its saved file was not independently inspected there.

Live CSV/XLSX API endpoints returned 200. All-time and campaign/date-filtered XLSX files were opened programmatically with openpyxl: Summary, Campaigns, Donations, Disbursements; zero formula cells or external workbook links. Frozen headers, filters and numeric currency formatting were inspected. Filtered campaign 50 output contained one campaign row, five donation rows and no disbursement rows. Existing workbook/privacy tests passed. No native Excel visual review was performed.

**Browser download acceptance unresolved:** both agent-browser `download` attempts reported `Download was canceled`. API generation succeeds; this does not establish whether cancellation comes from automation or normal-browser behavior. Do not claim CSV/XLSX browser saving passed. Do not change export code until reproduced in the user's regular browser.

## Confirmed defect and recommended correction

**Medium priority: donor category filter uses obsolete exact labels.**

`frontend/src/pages/CampaignListing.jsx` offers Tuition Fees, Books & Materials, Accommodation & Hostel, Medical Aid and General Welfare and compares `c.purpose === categoryFilter`. Current wizard/backend categories are Tuition assistance, Medical/rehabilitation support, Assistive devices, Accessible transportation, Accessible accommodation, Specialized academic tools and Other disability-related support. The filter cannot reliably select current-category campaigns and omits several current categories entirely.

Recommended focused follow-up: populate filter options from the current category mapping or actual campaign purpose values; intentionally support any retained legacy values; verify each offered option returns its matching campaigns and that All Categories restores the list. No schema change or stored-record rewrite is needed. No fix was applied during this audit.

No critical financial/privacy defect was found in the exercised checks. Remaining acceptance gaps must not be interpreted as passed workflows.

## Offline assessment

Local database, API, private storage, frontend assets and system-font fallback are present. Runtime browser traffic inspected on sampled pages used localhost; no external resource entries appeared. Offline-mode source disables the optional Spline scene.

A separate browser was launched with a dead external proxy (`127.0.0.1:9`) and explicit loopback bypass. Fictional donor login, nine campaign cards, history and a receipt request operated in that browser. A reserved `.invalid` external probe failed; that probe alone cannot distinguish proxy blocking from DNS failure. This was browser-scoped isolation, not a machine-wide deny rule; the backend process was not network-isolated. The backend regression runner independently blocks network connections but uses disposable test databases, not the live demonstration environment.

**Physical-disconnection readiness remains unconfirmed.** No Wi-Fi or system network setting was changed. This is not a deployable service-worker/PWA claim; the local servers and PostgreSQL must continue running, and private upload bytes must be kept with database backups.

## Exact remaining acceptance checks

Use only dedicated disposable records. Keep the seeded dataset unchanged.

1. In the normal browser at localhost, calculate all-time and campaign/date-filtered summaries; save CSV and XLSX. Open XLSX in actual Excel and inspect all four sheets, NGN formatting, dates, column widths and matching totals. If canceled there too, capture the browser's download reason and failed request before a focused export fix.
2. Correct and retest the donor category filter as described above.
3. With local services already running, manually disconnect Wi-Fi/Ethernet. Refresh login, sign in, resume the new audit account, and use a separate disposable request/account for a fresh submission. Upload/view a simulation PDF; exercise a disposable enquiry reply/status transition, notifications and reports. Reconnect afterward. Record each result; never point to production to make a check pass.
4. Use fresh disposable campaign/donor records for browser donation submission/proof upload/rejection/verification and provider reservation/receipt/fulfillment. Confirm pending/rejected contributions do not enter verified funding and financial closure does not imply delivery. Use simulation-only evidence and references; no real transfers or invented real institutional verification.
5. Exercise ordinary versus Platform Administrator restrictions on disposable records, publication with/without consent, session expiry/recovery and enquiry authorization. Preserve the existing approved requests.
6. Complete 360/768/desktop checks in both themes for every requested page, including long conversations, expanded status management, mobile drawer, upload replace/remove, full keyboard navigation and long-history report scrolling. Check an actual screen reader separately.

The application has a strong passing regression and local integrity baseline, but steps above prevent an unconditional final defense-readiness certification.
