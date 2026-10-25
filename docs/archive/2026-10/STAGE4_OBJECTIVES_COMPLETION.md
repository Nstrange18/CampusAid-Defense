> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Stage 4 Objectives Completion

Working branch: codex/stage1b-db-migrations. Earlier uncommitted Stages 1B–3 preserved. No production access, original database/report modification, commit, push, merge or deployment authorized.

## Initial objective gap matrix

Section 1.3 of C:/Users/USER/Downloads/PROJECT REPORT.docx was re-read from its OOXML on 22 October 2026; its five objective sentences agree with the audit baseline. No objectives have been shortened or silently rewritten. Page numbering/layout were not reassessed in this code stage.

| Objective as approved | Post Stage 3 evidence | Remaining gap before Stage 4 | Initial status |
| --- | --- | --- | --- |
| 1. Implement a centralized database that acts as verifiable proof of all collections and disbursements, providing a visible financial trail to ensure transparency. | Exact verified balances, decision/payout transactions, references, evidence/retry and history | Reports still store manually entered descriptions; calculated summaries/export absent. Records are not independent proof of bank settlement. | PARTIAL |
| 2. Design an accessible frontend dashboard that allows donors to contribute from any location, removing the constraints of physical solicitation and increasing awareness. | Consented campaigns/instructions, submission/proof/status APIs; Stage 3 responsive/keyboard checks | Complete integrated donor journey needs new evidence; wider assistive technology/reach outcomes unverified. | PARTIAL |
| 3. Develop a unified backend that integrates all departmental and faculty fundraising efforts into a single, coordinated system to prevent the duplication of aid. | Shared student faculty/department/matric fields, one open application guard, manual review | No coordination view, explicit historical overlap policy or race-safe application creation; external departmental integration unavailable. | PARTIAL |
| 4. Digitize administrative filing by replacing paper files with a searchable and secure digital archive, enabling efficient long-term reporting. | Private storage and authorized lists; limited page-specific filters | Unified authorized archive, calculated reporting and safe export absent; operational retention/backups unverified. | PARTIAL |
| 5. Design the system architecture for confidential interaction, ensuring the entire process from application to disbursement is discreet and protects the student from the social stigma of campus poverty. | Owner/role checks, consent, private evidence, quarantined legacy URLs; Stage 3 tests | New search/export boundaries need integration tests; real provider remediation, full production/session assurance remain unverified. | PARTIAL |

Academic actors remain exactly Student, Donor and Administrator. is_super_admin remains an internal permission flag, not an extra UML/DFD actor. Software privilege wording does not change that model. Final terminology/scope decisions belong to the supervisor.

## Implementation progress

The focused changes and verification below follow the initial matrix. The approved objectives are unchanged. Functional local implementation results are distinguished from broader academic/operational claims.

## Features implemented

### Objective 1 Calculated financial reporting

Administrators now have a calculated workbench at /admin/reports (Archive & Reports):

- Verified, pending and rejected donation amounts from actual donation records.
- Per-application/campaign target, lifecycle and donation/disbursement totals.
- Recorded successful disbursements, pending reservations, remaining verified funds and available verified funds.
- A chronological financial transaction trail using internal record IDs.
- Date/campaign filters, a privacy-minimized CSV endpoint and a saved calculated snapshot.
- A reconciliation-required flag for unfiltered cached-versus-source balance drift or negative availability; no automatic repair or alteration of legitimate financial records.
- Existing narrative report notes remain available but are explicitly labelled manual, not calculated financial reports.

Backend monetary sums use Decimal row values, not binary-float SQL aggregates or donation × payout joins. Reports use a read snapshot: explicit SQLite read transaction, PostgreSQL REPEATABLE READ connection setting. The new reporting context refuses to discard pending session writes. PostgreSQL snapshot behavior has not been executed against a PostgreSQL server.

All-time remaining = verified donations minus recorded successful payouts. Available = remaining minus pending payout reservations. Failed payouts do not count as paid or reserved. These figures are recorded balances, not verified bank balances.

Date filters use donation submission dates and payout record dates, with inclusive UTC dates. Verification statuses are those at calculation time, not a reconstructed status ledger for that historical date. A period's verified-minus-paid figure is net recorded activity, not a period closing bank balance. A payout this month against last month's donation can legitimately produce negative period net activity. Missing record dates are displayed as missing in unfiltered history and do not match dated windows.

Saved snapshots reuse reports.report_description for versioned calculated JSON and record an activity-log entry; no schema field/table was invented. The UI projects known monetary fields instead of displaying raw JSON. Later source-record changes do not rewrite an already saved snapshot. This is not an immutable, cryptographically signed or bank-reconciled ledger.

CSV contains currency/scope/calculation/filter metadata, allowlisted numeric summaries, internal IDs, dates and controlled statuses. It excludes names, matric numbers, medical statements, stories, banking details, payment references, evidence links/storage keys and private review notes. CSV cells have a formula-injection guard; valid negative numeric amounts remain numeric. CSV is administrator-only and noncacheable.

### Objective 2 Donor journey and remaining accessibility

The existing campaign/instruction/donation/proof/history workflow was retained, not rebuilt. New integration tests exercise campaign browsing with official donation instructions, donation creation, mocked private receipt upload, pending balance exclusion, administrator verification and the donor's verified status.

The browser rehearsal submitted a harmless synthetic receipt for 50.00 against a synthetic campaign with an earlier verified 100.00, showed PENDING in donor history, verified the new record through the administrator UI, and showed funded/150.00 in calculated reporting. Receipt storage was a metadata mock, not a real provider upload or an independently confirmed transfer.

Donor-history search/status filters now have accessible names. Invalid mobile dark-text classes were corrected. Report/archive fields have labels, helpful announcements, keyboard-focusable table-scroll regions and responsive layouts; the teal theme remains.

No measured awareness increase, production reach, full WCAG conformance, live provider verification or cross-device assistive-technology certification is claimed.

### Objective 3 Internal coordination and duplicate support policy

The archive filters existing student faculty/department/matric and application records. An authorized coordination view exposes the student's recorded assistance history; the approval checklist shows prior verified donations and recorded payouts.

Policy internal-overlap-v1:

1. Preserve the existing conservative limit of one open application per student, across submitted/under_review/changes_requested/approved states while the campaign is not closed/cancelled.
2. Serialize new application creation using the existing transaction guard: SQLite BEGIN IMMEDIATE, PostgreSQL locking on the student row before the open-request check. One transaction inserts the request. Two synthetic simultaneous submissions produce one accepted application and one controlled rejection.
3. Approval also locks the student row and rejects unresolved overlapping legacy applications. Resolve overlap through reviewed decisions, not deletion or silent record merging.
4. Closed/cancelled or rejected previous requests do not permanently disqualify a student. Earlier verified funding or recorded payout requires a 20–500-character administrator justification explaining distinct/repeat assistance before approval. The review is recorded in a restricted activity entry with prior request IDs.
5. A repeated support category is not automatically proof of fraud or duplicate aid: existing data has no approved funding-period/claim-line model. Administrators must establish whether the current cost/item is genuinely duplicated. Do not put diagnoses or bank details in the justification.
6. Matric uniqueness assists identification within CampusAid, but is not external identity verification. Faculty/department filtering uses the current student profile, not an immutable historical departmental affiliation.

This is internal centralization and review of CampusAid records only. No external departmental/faculty fundraising system was connected. Assistance paid outside CampusAid, a person using a different unverified identity, and the authenticity of external evidence cannot be automatically detected.

Supervisor decision: confirm whether Objective 3 requires actual external integration or accepts institution-wide coordination inside CampusAid. Do not rewrite its approved wording without approval. Allowing concurrent independent campaigns would also require a separately approved policy; this stage preserves the existing single-open-request limit rather than silently loosening it.

### Objective 4 Searchable authorized archive

New server-side archive covers students, applications, campaigns, donations, verification outcomes, disbursements and report metadata. It supports literal ID/title/matric/reference search where relevant, exact status, UTC record dates, current faculty/department filters and pagination (default 50; maximum 200).

Unsupported filter combinations return clear errors rather than silently pretending to filter: student profiles have no submission date, and stored reports have no faculty attribution. Reports search their type/ID, not private narrative text. Wildcards are escaped and SQLAlchemy binds search parameters.

Results are allowlisted projections, not unrestricted ORM serialization. Verification returns pathway/decision metadata, not documents or institutional references. Reports return metadata, not descriptions. Sensitive identity/academic search is restricted to administrators; CSV does not reuse those identity results.

The UI offers source IDs and student assistance history without adding roles. It does not invent an external records-management system, scheduled backup/retention service or an immutable long-term archive.

### Objective 5 Confidentiality regression

New records endpoints require both the existing Administrator role and an administrator profile. Standard Administrators can search/generate reports; existing is_super_admin checks remain for privileged financial/account/invitation actions. No fourth academic actor was introduced.

Tests reject student/donor/anonymous access to report, CSV, archive and coordination endpoints. An unrelated donor receives no other donor's donations and cannot retrieve their proof. Public campaign/donor outputs omit private application/bank/evidence data. Stages 1B–3 regressions continue to cover private-evidence owner checks, legacy quarantine and privileged actions.

CSV/formula protections, no-store responses and restricted field projections supplement those checks. Operational browser history/access logs may still contain authorized search terms such as a matric number: restrict logs and confirm the institution's log-retention/redaction policy before deployment. No diagnostic output or export should contain raw credentials or medical evidence.

## Files changed in Stage 4

Earlier dirty files are preserved; the focused Stage 4 delta is:

| File | Change |
| --- | --- |
| backend/reporting.py (new) | Consistent calculated summaries, exact sums, date semantics, safe CSV and allowlisted archive |
| backend/coordination.py (new) | Open-request policy, prior assistance history and recorded repeat-support review |
| backend/routes/records.py (new) | Administrator-only summary/CSV/snapshot/archive/coordination endpoints |
| backend/main.py | Registers the records router |
| backend/routes/students.py | Transactional creation and student-row lock; preserves existing overlap rejection |
| backend/routes/admin.py | Enforces coordination review before approval; existing evidence/financial checks retained |
| frontend/src/pages/AdminRecords.jsx (new) | Calculated report, export, archive and coordination workbench |
| frontend/src/pages/AdminReports.jsx | Integrates workbench; labels manual notes honestly; readable saved snapshot totals |
| frontend/src/pages/AdminChecklist.jsx | Prior assistance display and repeat-support justification |
| frontend/src/pages/DonationHistory.jsx | Named search/status controls and corrected mobile dark text |
| frontend/src/layouts/DashboardLayout.jsx | Archive & Reports navigation wording |
| frontend/src/api/index.js | Authenticated blob response/download support with existing refresh behavior |
| frontend/src/utils/recordFilters.js (new) | Filter serialization and safe saved-snapshot monetary projection |
| tests/test_objective_features.py (new) | Twelve integrated Stage 4 tests |
| tests/test_verification_privacy.py | Shared synthetic HTTP helper supports records/campaign routes and query strings |
| tests/stage3_browser_fixture.py | Optional synthetic upload metadata mocks; real provider calls remain disabled |
| frontend/tests/stage4.test.mjs (new) | Filter, stored-snapshot and accessible UI regressions |
| frontend/tests/stage3-browser-review.mjs | Reusable Stage 4 route matrix |
| docs/defense/CHAPTER3_DATABASE_DESIGN.md | Clarifies manual notes versus versioned calculated snapshots; retains actual schema and three actors |
| docs/archive/2026-10/STAGE4_OBJECTIVES_COMPLETION.md | Baseline matrix, implementation evidence, limits and demonstration/report guidance |

No new dependency, database migration, table, public role or production configuration was introduced. Current schema remains 15 application tables/153 fields/20 FKs, Alembic head 20261022_08.

## Tests executed and evidence

| Check | Result |
| --- | --- |
| Backend regression runner | 74 passed: 20 migrations, 18 financial, 9 original security, 15 Stage 3, 12 Stage 4 |
| Frontend Node regressions | 13 passed: exact money/recovery, Stage 3 validation/a11y and Stage 4 filter/snapshot/UI tests |
| Frontend build | Passed; ~691 kB main minified chunk and plugin timing warnings remain |
| Frontend lint | Exit 0 with 40 pre-existing warnings; the newly introduced hook-dependency warning was corrected |
| Stage 4 browser matrix | 24 combinations: reports, approval checklist, donation upload, donor history × 360/768/1280 × light/dark; no measured overflow, unnamed controls or below-threshold tested text pairs in final run |
| Interactive browser flow | Synthetic donation submission/mock proof, pending history, administrator verification, funded summary, calculated snapshot save and reference search observed |
| CSV API | Authenticated CSV content, exact amounts, privacy omissions and formula guard passed |
| Browser file save | UNVERIFIED: automation reported cancellation; a separate harmless native download probe also failed/timed out. No saved CSV file was fabricated or presented as proof of successful download |
| Original campusaid.db | SHA-256 unchanged; no personal record modification |
| PostgreSQL/provider/production | Not connected; runtime behavior not certified |

Commands:

    python -B tests/run_database_checks.py
    # From frontend:
    node --test tests/financial.test.mjs tests/stage3.test.mjs tests/stage4.test.mjs
    npm run build
    npm run lint

The test runner sets/guards disposable SQLite targets and blocks network connections. Fixture writes and migration scenarios are backed up. The only saved financial records in browser work are synthetic. No real transfer is performed.

New backend tests prove multi-donation/payout totals without join fan-out; pending/rejected exclusion; period/campaign filtering and boundary validation; CSV/snapshot privacy; archive kinds/search/faculty/department/status/date/pagination; literal wildcard handling; role/anonymous denial; concurrent application prevention; legitimate repeat assistance after recorded review; legacy overlap rejection; complete mocked donor journey; and unrelated-donor ownership denial.

The first new Node run exposed an extensionless import unsupported by Node ESM; it was corrected to money.js. Browser checks exposed two unnamed donor-history filters and a mobile dark contrast issue; those were fixed and the matrix rerun. A saved-snapshot parser also now rejects missing/invalid monetary fields rather than rendering malformed notes as financial data.

Temporary browser evidence is under:

C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-fc7yvq90/

It includes a fresh synthetic SQLite database, pre-operation backups, browser-review.json and representative screenshots. Provider uploads are metadata mocks only; synthetic PDF content is harmless test data, not proof of a bank payment. Browser state files contain synthetic session tokens and must not be published. Temporary artifacts may be removed by the operating system. Browser screenshots were visually inspected; automated checks do not constitute complete WCAG certification.

For rehearsal use the explicit isolated fixture, not bare backend startup:

    python -B tests/stage3_browser_fixture.py --synthetic-uploads

It creates a NEW temporary SQLite target, blanks provider credentials before imports, starts loopback port 8018 and never selects the original database. The optional flag mocks metadata only. A separate frontend process can use process-local VITE_API_URL=http://127.0.0.1:8018 on port 5178. Do not persist these rehearsal settings into production configuration. Stop the temporary processes afterwards.

## Remaining limitations and supervisor decisions

- Objective 3's external integration claim is not fulfilled: no departmental API, external assistance register, credentials or institutional data contract was available. Supervisor approval is required for integration scope or any change to objective wording.
- The existing one-open-application policy may block simultaneous legitimate distinct needs. Changing that rule requires an approved overlap/cost/period policy and tests; this stage deliberately does not infer such a policy.
- Stored snapshots are useful calculation records, not immutable accounting evidence. Source statuses are current when calculated; no historical point-in-time verification ledger is reconstructed.
- CSV browser file-save completion needs a manual check in the intended defense browser. The endpoint and content are tested, but client success text now says prepared/check downloads rather than claiming the OS saved the file.
- PostgreSQL locking/snapshot behavior, simultaneous report/financial writes on PostgreSQL and PostgreSQL production migrations remain unverified. SQLite tests do not prove those engine behaviors.
- Reports/history currently scan matching records in memory, and per-student history uses per-request queries. Archive output is paginated; large-report streaming/query optimization and load testing remain future hardening work.
- Missing/invalid historical financial data may require reviewed reconciliation. No real records were repaired, reclassified, rounded or deleted.
- Long-term retention, restore drills, tamper resistance, operational backups and log minimization are not established by adding archive search.
- Stage 3's real historical provider-URL remediation remains a separate privacy gate. No real assets were accessed. External storage delivery/revocation, incident assessment and full screen-reader/zoom/forced-colors review remain unverified.
- Existing refresh/access-token logout limitations remain documented; new report permissions do not cure unexpired access-token behavior.
- Saved snapshot JSON is versioned within the existing report text field; it is not a new normalized report-line schema. Other existing narrative notes remain private administrator data and are not exported.
- Standard administrators remain an internal privilege level, not an additional actor. Confirm final report terminology with the supervisor.

## Objective by objective practical demonstration

### Objective 1

1. Use synthetic student/donor/administrator sessions only. Open Archive & Reports and explain the record-derived, not bank-confirmed, scope.
2. Show two verified contributions totaling 150.00, pending/rejected contributions excluded, and recorded payouts of 75.00 leaving 75.00. The automated fixture proves 100.10 + 49.90 exactly; do not suggest the browser's simpler 100 + 50 scenario alone proves all precision cases.
3. Show per-campaign totals and transaction IDs, plus reserved/available distinctions.
4. Apply campaign/date filters and explain period activity versus an all-time balance.
5. Save a calculated snapshot; reload and compare its saved totals with current calculated totals.
6. Export CSV and inspect only IDs/dates/statuses/amounts. Manually confirm the actual browser file save before defense; do not rely on the canceled automated save.
7. Explain that CampusAid records external payments and cannot prove independent bank settlement.

### Objective 2

1. Browse a consented approved synthetic campaign and view official institution receiving instructions, not a student's private bank details.
2. Submit a synthetic donation and harmless receipt through the isolated metadata mock.
3. Show pending status and unchanged verified balance.
4. As Administrator, verify the dummy record; as Donor, show the verified amount/status.
5. Use keyboard controls and light/dark mobile/tablet layouts. State that increased awareness/reach and full accessibility certification are not measured outcomes here.

### Objective 3

1. Search the students/applications archive by a synthetic matric number and current faculty/department.
2. Open assistance history; show previous request IDs, verified amounts, recorded payouts and lifecycle states.
3. Demonstrate that a second open application is blocked and simultaneous fixture submissions cannot both pass.
4. On a synthetic previously completed assistance case, show that a new request is allowed. Attempt approval without the repeat-support note, then enter a genuine distinct/repeat justification and approve after the existing evidence checks.
5. Explain unresolved legacy overlap rejection and the need for reviewed decisions.
6. Explicitly state that no external departmental fundraising system is connected.

### Objective 4

1. Search applications/campaigns by ID/title or authorized matric number, donations/disbursements by a synthetic reference, verification by outcome/date, and report metadata by ID/type/date.
2. Apply exact status/faculty/department/date filters where supported; show clear unsupported-filter errors.
3. Page results without exporting identity or private evidence.
4. Show a saved calculated snapshot separately from an old manual note.
5. Export only the privacy-minimized financial projection, subject to the manual file-save check.
6. Describe operational backup/retention as remaining work, not a completed feature.

### Objective 5

1. Compare public campaign output with an authorized private student/admin view using dummy data.
2. Show student/donor denial for archive, reporting, CSV and coordination endpoints.
3. Show an unrelated donor cannot retrieve another donor's donations/proof; retain Stage 3 document ownership/quarantine demonstrations.
4. Confirm CSV omits personal/medical/banking/evidence fields and does not accept formulas from user-controlled content.
5. Explain that privileged payout/account/invitation operations remain permission-flag restricted inside the Administrator category.
6. State the real-provider and session limitations; never show real medical records, credentials or bank evidence on the projector.

## Required report corrections Chapters 1 to 5

### Chapter 1

Preserve the approved five objective sentences until the supervisor authorizes revisions. Explain the implemented internal scope and distinguish the three principal actors exactly: Student, Donor, Administrator. Resolve Objective 3's external integration expectation and Objective 5's poverty wording with the supervisor, without introducing a fourth actor. Do not claim measured awareness growth.

### Chapter 2

Align discussion of centralized coordination, digital archives, confidentiality and accounting trails with the features actually implemented. Distinguish record-backed calculations from independent payment settlement, external university integration and immutable ledgers. Do not invent citations or comparative empirical results.

### Chapter 3

Keep the 15-table/153-field Stage 3 dictionary: no Stage 4 migration or new table is required. Document calculated snapshot JSON in reports.report_description, privacy-minimized archive/CSV projections, UTC record-date semantics, transaction/student locking and the explicit internal-overlap-v1 policy.

UML/DFD must use only Student, Donor and Administrator as principal actors. is_super_admin is an internal permission flag. Illustrate the donor submission → separate private evidence upload → administrative verification → calculated reporting chain, plus internal faculty/department filtering. Do not draw a live external departmental interface or an automated bank-transfer connector.

### Chapter 4

Replace unsupported blanket testing claims with actual 74-backend/13-JavaScript results, the 24 targeted browser combinations and observed synthetic scenarios. State the engine/provider mocks and remaining canceled browser file-save test. Include input/output evidence for search, exact totals, overlap/repeat review and privacy denials using synthetic data. Earlier Stage 3 results remain historical evidence, not newly rerun full coverage of every screen.

### Chapter 5

Describe the implemented progress and the remaining limitations honestly: external integration/supervisor policy, browser CSV save, PostgreSQL rehearsal, operational retention and real historical storage remediation. Do not state that all five objectives are unconditionally fulfilled solely because automated tests pass.

The original academic report has not been modified.

## Final objective coverage verdict

These are strict judgments against the approved broad wording, not merely module test results.

| Objective | Final status | Specific evidence and qualification |
| --- | --- | --- |
| 1 Financial transparency | PARTIAL | Calculated summaries, saved snapshots, transaction trail and safe CSV content pass integration tests; browser summary/snapshot observed. Manual records are not independent proof of all bank collections/disbursements; actual browser CSV save remains unverified. |
| 2 Accessible remote fundraising | PARTIAL | Integrated mocked donor flow passes; browser submission/pending/verification observed; targeted responsive/a11y checks pass. Full assistive-technology, real provider/remote production behavior and increased awareness outcomes remain unverified. |
| 3 Centralized coordination and duplicate aid | PARTIAL | Internal faculty/department/matric archive and assistance history implemented; concurrent-open and legitimate-repeat/overlap tests pass. No external fundraising-system integration or outside-aid detection; supervisor scope decision required. |
| 4 Digital archive and long-term reporting | PARTIAL | Seven archive kinds, filters/pagination, calculated snapshots and export content tested; browser search/snapshot demonstrated. Browser file save and operational long-term retention/restore assurances remain unverified. |
| 5 Confidentiality | PARTIAL | New search/export/coordination owner-role privacy boundaries pass with Stages 1–3 regressions. Production/provider history, full session/operational assurance and real-asset remediation remain unverified. |

**Controlled local demonstration of the implemented features is ready, with a manual CSV file-save rehearsal still required. This is not an unconditional five-objective, production, bank-reconciliation or complete-accessibility sign-off.**
