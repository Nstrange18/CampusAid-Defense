> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# CampusAid Stage 5 End to End Testing and Defense Readiness

> Follow-up: the three original dashboard badge contrast failures and unnamed campaign back button below were corrected and retested after this audit. See `STAGE5_ACCESSIBILITY_FOLLOWUP.md` and its separate evidence JSON. Historical findings/results below are retained; the three manual-verification items remain unverified, and additional campaign-detail contrast observations are documented in the follow-up.

Date: 22 October 2026  
Branch: `codex/stage1b-db-migrations`  
Decision: **Ready for a controlled, explicitly synthetic local demonstration, subject to the pre-defense checks below. Not an unconditional five-objective PASS or a production clearance.**

Stage 5 reran 74 backend regressions and 13 JavaScript regressions, completed a 91-check live HTTP rehearsal and inspected real browser form, upload, approval, donation and report interactions. Ninety targeted page/viewport/theme executions found no page/main overflow or unnamed controls within their scanned routes, but three executions failed contrast for one funded-state badge. An additional campaign-details back button has no accessible name. CSV generation and content are verified; actual browser file saving is **UNVERIFIED** because the download was canceled. Actual private storage delivery is **UNVERIFIED**; uploads in this rehearsal return synthetic metadata and authorized download attempts deliberately return 503.

Only test helpers, sanitized test evidence and this handoff were added. No application source, configuration, migration, original database or academic Word report was changed in Stage 5. No packages were installed. Earlier uncommitted work was preserved; no commit, push, merge or deployment occurred.

## 1 Baseline and defense requirements

Reviewed: `FINAL_DEFENSE_AUDIT.md`, Stage 1 reconciliation, Stage 1B corrections, Stage 2 financial integrity, Stage 3 verification/privacy/accessibility, Stage 4 objective completion, the corrected Chapter 3 dictionary and the Member 1 guide. Earlier stage documents are historical evidence, not interchangeable current-schema instructions. In particular, the old Member 1 example copy with 148 columns/19 FKs must not be presented as today's schema: this rehearsal verifies **153 columns and 20 FKs**.

The original `2025-2026 BSc Project Defense Guidelines.docx` was re-read directly from its Word XML without editing it. It specifies 5 minutes slides, 10 minutes running the program, and 5 minutes questions/scoring; individual member assessment; and slide order Abstract, Objectives, Level-1 **or** Level-2 DFD, Input/Output Designs. This request also mentions Level-1/Level-2; use an approved appropriate level, or both if already prepared and time permits. Do not replace input/output design diagrams with screenshots. Runtime screenshots may support the practical demonstration separately. This stage does not certify final Word pagination or create the missing approved presentation/DFD designs.

Academic actors remain **Student, Donor and Administrator**. Standard/privileged administrator accounts are permission levels inside Administrator. The physical `administrators.is_super_admin` field and all existing privileged checks remain intact. The software label Platform Administrator does not add an academic actor.

## 2 Verified environment and integrations

| Item | Actual test configuration or result |
| --- | --- |
| Backend | Windows, Python 3.13.1, FastAPI 0.138.0, SQLAlchemy 2.0.51, Alembic 1.19.2, Uvicorn 0.49.0, Pydantic 2.13.4 |
| Frontend | Node 22.13.1, React 19.2.7 declared, Vite 8.1.0; existing installed dependencies only |
| Live API | `http://127.0.0.1:8018`; root HTTP 200; CORS allows the explicit local frontend origin |
| Live frontend | `http://127.0.0.1:5178`; process-local `VITE_API_URL=http://127.0.0.1:8018` |
| Database | Fresh disposable SQLite 3.45.3, not the original `campusaid.db` |
| Successful fixture directory | `C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-1i6i7t5e/` |
| Database file | `synthetic.sqlite3` in that directory; all users, references and evidence are synthetic |
| Backups | `before-schema.sqlite3`, `before-synthetic-data.sqlite3`, `before-stage5.sqlite3`; all created before respective mutations |
| Schema | 15 application tables, 153 columns, 20 FKs; head `20261022_08`; 16 physical non-internal tables including `alembic_version` |
| Integrity | `PRAGMA foreign_key_check` returned zero rows; regression suite confirms application SQLite connections reject FK violations |
| Intended production engine | PostgreSQL; NOT connected to, migrated or certified by this SQLite rehearsal |
| Authentication | Real registration, password hashing, form-encoded login, token authorization and invited-standard-admin onboarding exercised on localhost; no production credentials |
| Notifications | Actual SQL-backed in-app notifications and owner-only read action; no email/SMS service verified |
| File storage | Real provider variables blanked before imports; optional upload mock returns fake private metadata; authorized delivery deliberately 503; no real asset exists behind these keys |
| Payments | External payment recording only; dummy official account `0000000000`; no transfer, gateway or bank settlement performed |
| External institutional integration | None verified; faculty/department are student attributes in the shared backend, not connected external fundraising services |

The repository's normal startup can load a network database from `.env`; do NOT run bare startup/Alembic for this demonstration. The safe fixture sets a new absolute temporary target before imports. The live verifier imports no backend/configuration, accepts no remote base URL, disables proxies/redirects, checks the synthetic fixture identity, backs up the fixture and checks the original DB hash. The regression runner blocks network connections and non-disposable/non-SQLite SQLAlchemy targets. SQLite evidence does not establish PostgreSQL migration, locking or report-snapshot behavior.

Original database SHA-256, unchanged:

`b5e00c4e9e6a7b47acc4be5d1d404158a2a83044c040cf95a2ff1997788e5d24`

## 3 Test results and evidence

Machine-readable expected/observed results are retained in `docs/archive/2026-10/evidence/STAGE5_TEST_EVIDENCE.json`. It contains the 91 live checks, both browser matrices and the complete schema inventory, without session tokens or real personal data. Temporary browser-state JSON files contain synthetic tokens and must NOT be published or included on the submission CDs.

| Verification | Observed outcome |
| --- | --- |
| `python -B tests/run_database_checks.py` | 74 tests, 0 failures, 0 errors; original DB unchanged. Includes migration, existing security, financial/concurrency, Stage 3 and Stage 4 regressions |
| Frontend money, Stage 3 and Stage 4 Node tests | 13 passed, 0 failed |
| `npm run build` | PASS; 220 modules, main JS 691.53 kB; existing >500 kB chunk/plugin timing warnings remain |
| `npm run lint` | Exit 0 with existing unused-variable/hook/Fast Refresh warnings; not a warning-free claim |
| Live HTTP workflow | 91/91 checks passed on the successful fresh fixture |
| Base browser matrix | 66 executions; no overflow/unnamed controls; 3 contrast failures for the same dark funded badge at 360/768/1280 |
| Reporting/history browser matrix | 24 executions; no overflow, unnamed controls or measured text-contrast failures |
| Combined targeted matrix | 87/90 executions clean for measured checks; 3,160 text measurements, 18 skipped image/gradient-background cases; route sets overlap, so not 90 distinct pages |
| Additional real browser actions | Form submission to DB, two synthetic uploads, standard-admin checklist approval, donor receipt submission and subsequent verification, calculated summary/snapshot, keyboard error focus and mobile menu |
| Browser CSV file save | **UNVERIFIED**, tool returned `Download was canceled` |
| Real private-provider delivery | **UNVERIFIED**, intentionally disabled, not a provider success |
| Screen reader | **UNVERIFIED**; no NVDA/Narrator process was observed; none was used. No compatibility claim |
| Timed team rehearsal | Plan prepared; a real three-person timed run was not conducted by this agent |

### Student and administrator scenarios

| Input or scenario | Expected | Observed |
| --- | --- | --- |
| Register two synthetic students and one donor; log in with their new passwords | 201 registration, 200 login; role profiles persist | PASS through live HTTP. Actual browser registration/login form submission was not separately rerun; browser role sessions use synthetic state files |
| Invite another Administrator using privileged account; register/login invited account | Invite-only onboarding, standard privileges by default | 201/201/200; standard account approved applications but could not record payouts |
| Student reads profile and changes level to 400 | Owner-only persisted edit | 200; profile returned 400 |
| Submit disability-support request, target 150, consented anonymous story | Saved submitted/unpublished application | Request 3 created; second open request rejected 400 |
| Approve without checklist | No bypass of verification | 400 |
| Upload student ID plus ONE support-office confirmation | Identity plus accepted support pathway; no photograph | Two validated multipart uploads, mocked private metadata; no photo document required |
| Complete all critical checks; select `student_id_card` and `university_support_office` | Standard Administrator can approve | Request 3 approved/active, notified owner; live HTTP and SQL trace verified |
| All single support pathways, missing A/B, institutional alternatives | OR-based support evidence, separate identity requirement, privileged authorization for new alternatives | Existing isolated regressions passed; do not claim all alternatives were separately clicked in the browser |
| Reject another student's application with no reason, then with reason | First blocked; second saves private outcome | 400 then 200; request 4 rejected/unpublished and owner tracking includes reason |
| Empty browser application submitted by Enter | Linked errors and useful focus | Five alert errors; five `aria-invalid` controls linked by `aria-describedby`; focus moved to title |
| Browser form entered target 200, no bank details/story/consent | Real form creates private SQL record | Request 5, student 3, target 200, submitted/unpublished; checked using read-only DB helper |
| Browser uploads ID and support-office fixture, checks A/B, commits approval | One accepted support pathway sufficient; private remains private | Two document rows, checklist saved, standard-admin approval; request 5 approved/unpublished, not forced public |
| Student notifications and read action | Approval and payout messages, owner-controlled read flag | Messages present; own update 200/read=true; donor attempting same update 404 |
| Authorized administrator opens a private synthetic document | Explicit disabled-provider failure in this fixture | 503. Permission path exercised; actual document viewing **UNVERIFIED** |

### Donor and financial scenarios

| Input or scenario | Expected | Observed |
| --- | --- | --- |
| Anonymous campaign detail | Consented story, anonymous beneficiary, official receiving instructions, no private narrative | 200; private marker absent, dummy account shown |
| Force unfunded campaign to funded; pause campaign then donate | Reject inconsistent funding and paused contributions | 409/409; resume active 200 |
| Create four dummy donations, 100.10, 49.90, 25 and 10 | All initially pending; verified total remains zero | 201 each, pending summary verified 0.00 |
| Retry same amount/reference | Reuse existing record | Same donation ID; no duplicate financial row |
| Upload bad PDF bytes after saving donation | Validation error without losing saved record | 400; verification without proof also 400; valid metadata upload retry reused same ID |
| Reject 10; verify 100.10 and 49.90 | Only two verified donations contribute | Verified 150.00, pending 25.00, rejected 10.00; campaign funded |
| Verify again or reject an already verified record | Controlled conflict, no duplicate credit | 409/409 |
| Standard Administrator records payout | Denied | 403 |
| Privileged Administrator sends unjustified student-exception payload | Validation denied | 422; valid justified exceptions also covered by regression tests |
| Record external school payout 75 | Save a record, not move money | 201; private receipt metadata upload 200; owner notified |
| Reuse payout reference or attempt further payout 100 | Reject duplicate/overspend | 409/409 |
| Close funded campaign with only 75 of 150 disbursed | Reject premature financial completion | 409; campaign 3 remains funded |
| Concurrent decisions and concurrent payouts | One valid result; conflicting operation controlled | SQLite regression tests passed; real PostgreSQL concurrency remains **UNVERIFIED** |
| Real browser donor visits campaign 2 and submits 50 with harmless receipt | Pending record, no immediate increase | Donation 6 created pending with private metadata; browser history showed pending 50 |
| Real browser standard Administrator confirms verification, donor reloads history | Verified once; campaign target reached | History showed VERIFIED 50; SQL showed campaign 2 amount_raised 150/funded (seed 100 + new 50) |

The target-150 main financial example is **campaign/request 3**, not campaign 2. The latter is a separate browser demonstration. Do not compare an all-campaign total with campaign 3's filtered total.

### Reports and archive scenarios

Campaign 3's exact expected and observed totals:

| Metric | Expected NGN | Observed NGN |
| --- | --- | --- |
| Verified | 150.00 | 150.00 |
| Pending | 25.00 | 25.00 |
| Rejected | 10.00 | 10.00 |
| Recorded disbursed | 75.00 | 75.00 |
| Reserved pending payouts | 0.00 | 0.00 |
| Remaining verified | 75.00 | 75.00 |
| Available verified | 75.00 | 75.00 |

Application title + approved-status search, donation-reference search and payout-reference search each returned the intended single row. Saved snapshot POST returned 201; the browser also showed `Calculated snapshot saved as report #3` and the DB contained three legitimate snapshot records after repeated rehearsal clicks. Search/export denials returned 403 for both students and the donor. Regression tests additionally cover dates, pagination, seven archive kinds, privacy projections, formula injection and saved JSON totals.

The CSV endpoint produced a 26-row data file for campaign 3 (excluding header), and Python opened/parses its summary metrics as exactly the seven totals above. Its records match SQL's two verified donations and one payout. This file is named `stage5-api-response.csv` and was saved by the HTTP verifier: **it is NOT evidence of a browser download**. IDs/statuses/amounts are exported, not diagnoses, student identity, references, bank details, private notes or evidence keys.

Browser export was clicked through the actual UI against the first fixture, after filtering campaign 3. Automation returned `Download was canceled`, and no successful browser-saved CSV was observed. The source of cancellation was not conclusively identified. Do not label the save step PASS or present the API-created file as browser output.

Manual gate before defense:

1. In the intended defense browser, use only the verified synthetic frontend/API. Sign in as an Administrator and open Archive & Reports.
2. Set Campaign ID 3, leave dates blank, Calculate summary, confirm the seven totals above.
3. Click Export financial CSV. Check actual Downloads and the filesystem for the new nonempty file; record its path/time, not a production token.
4. Open that actual file in a text editor or spreadsheet. Check `section=summary`, `metric` and `value`, and transaction rows for request 3. Confirm 150.00 verified, 25.00 pending, 10.00 rejected, 75.00 recorded-disbursed and 75.00 available.
5. If it fails, retain the UI/browser error safely and say file saving is unverified. Use the visible summary/snapshot during defense; do not silently change deployment or substitute a fabricated download.

Date filters mean donation-submission/payout-record dates with statuses current at calculation, **not** a reconstructed historical closing bank balance. A saved snapshot is not an immutable bank ledger.

## 4 Privacy accessibility and outstanding defects

Confirmed locally: anonymous evidence access 401; donor access to administrator evidence 403; unrelated student document access 404; all tested non-admin archive/CSV requests 403; another actor's notification update 404. Public story projection omits private narrative and uses the selected anonymous display. Existing tests cover private proof ownership, legacy URL quarantine, institutional alternative authorization and privileged financial boundaries.

Keyboard checks: Enter submitted the empty form and focused its first invalid field; native file selection was exercised; Enter opened mobile navigation, Tab moved within it, Escape closed it and focus returned to Open navigation. Mobile donor history was visually inspected without page overflow. These are targeted checks, not complete keyboard coverage of every dialog or assistive-technology certification.

| Unfixed issue | Evidence | Implication and recommendation |
| --- | --- | --- |
| Dark funded/closed badge contrast | `frontend/src/pages/AdminDashboard.jsx:344`, invalid `dark:bg-blue-955/20`; funded text measured 2.17:1 against required 4.5:1 at all three widths | Three failed matrix executions. Review a focused valid dark background/text correction; not a functional blocker, left unchanged under this testing-only scope |
| Unnamed campaign back control | `frontend/src/pages/CampaignDetails.jsx:55`, icon-only button; browser snapshot shows unnamed button | Add a programmatic accessible name in a separately reviewed small fix. Current route/navigation remains usable; full accessibility PASS is unsafe |
| Status text wraps across letters at 360px | Visually inspected donor history: REJECTED/PENDING badges wrap awkwardly | Cosmetic readability warning, not page overflow; recommend a focused badge sizing review |
| Real private storage/legacy assets | Provider disabled; no existing medical assets accessed | Real authenticated delivery, expiry/revocation and historical public-URL remediation remain separate authorized gates |
| Sessions/operations | Earlier Stage 3/4 limitations remain | No claim that logout revokes every unexpired access token, archives are immutable or retention/restore drills have been completed |

The 66-case matrix was initially described in a progress update as passing contrast before all stored measurements were inspected. The three dark-badge failures above correct that preliminary statement. The 24-case reporting/history matrix is clean for its measured checks. The receipt route in these matrices uses the seeded donor with a different owner's donation ID after the live test; its controlled denied/error state was checked for layout, not counted as proof of a successful donor submission. The separate actual-owner browser workflow and live HTTP test provide that functional evidence.

## 5 Evidence and failure logs

Committed-state provenance is not claimed: results describe the current uncommitted working tree, preserved on the existing branch.

Successful temporary evidence directory: `C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-1i6i7t5e/`.

- `stage5-live-results.json`: 91 named expected/observed live checks.
- `stage5-identifiers.json`: request 3, rejected request 4, donation IDs 2–5, payout 1, initial report 1.
- `stage5-api-response.csv`: verified API content, explicitly not a browser download.
- `browser-review.json`: final 24-case matrix. The earlier 66-case matrix was preserved in the repository's combined evidence JSON before this temporary file was overwritten by the second matrix.
- `stage5-browser-documents.png`, `stage5-reports-desktop.png`, `stage5-donor-mobile.png`: synthetic screenshots, visually inspected. Document/report screenshots are scrolled viewport captures, not complete page-design diagrams.
- Pre-operation database backups listed in section 2. Temporary files can be cleaned by Windows; keep an approved safe demo copy separately before defense. Never publish role-state files.

Failures retained honestly:

1. First live fixture, `campusaid-stage1b-browser-nkgs1vve`, stopped after 71 passes and one failed expectation: a title search returned two records sharing that title. The archive was correct. The test gained an approved-status filter, not a code workaround. A fresh database rerun passed all 91 checks; the first results/DB remain recoverable in TEMP.
2. Initial browser wrapper launches twice reached a local command timeout despite emitting successful navigation JSON. An offline quick diagnostic was run, and reruns completed. No dependency installation, destructive repair or application change was used.
3. Browser export returned cancellation; kept UNVERIFIED.
4. Three contrast failures and the additional unnamed control remain documented, not silently converted to passes.

## 6 Reproducible safe preparation

From `C:/Projects/CampusAid`, start the existing isolated helper:

```powershell
python -B tests/stage3_browser_fixture.py --synthetic-uploads
```

It prints a NEW temporary directory every time and starts the loopback API. In another terminal rooted at `C:/Projects/CampusAid/frontend`:

```powershell
$env:VITE_API_URL = 'http://127.0.0.1:8018'
npm run dev -- --host 127.0.0.1 --port 5178 --strictPort
```

These are process-local rehearsal settings; do not edit `.env`. Ensure the ports are free without killing unknown processes. Use only the new path printed by the helper:

```powershell
python -B tests/stage5_live_rehearsal.py '<NEW synthetic fixture directory>'
python -B tests/stage5_database_review.py '<NEW synthetic fixture directory>' inventory
python -B tests/stage5_database_review.py '<NEW synthetic fixture directory>' trace 3
```

Replace the placeholder; do not type the angle-bracket text literally. The live script requires a fresh fixture and creates its own synthetic student/donor/standard-admin accounts and state files. It is not idempotent: if interrupted after writes, preserve that result and start a fresh fixture instead of rerunning it on the mutated DB. Existing seed accounts use generated token state, not usable login passwords. For manual login, register a fresh synthetic account in the frontend or prepare synthetic-only credentials securely; do not assume the seeded account accepts a demo password. Synthetic state files can be loaded by the testing browser but must not be projected or copied to the submission.

Review all path/target checks before use; never substitute the original database or a production connection. Stop only the identified test servers/browser sessions afterward. No Stage 5 migration is needed; this is a test/documentation stage.

## 7 Member 1 database demonstration

Use about three minutes. Say: “This is a disposable SQLite demonstration of the implemented relational schema. Production is intended to use PostgreSQL and was not accessed.”

1. Show `docs/defense/CHAPTER3_DATABASE_DESIGN.md`, then the `inventory` helper on the printed synthetic directory. Match 15 application tables, 153 fields, 20 FKs and revision `20261022_08`. Alembic's bookkeeping table is not an application entity. `support_category` does not exist; `purpose` and `requested_support_type` are the actual fields. Faculty/department are profile text fields, not separate tables.
2. Show three representative structures: `students`, `fundraising_requests`, `donation_records`. Explain PKs, FKs and Numeric amounts; do not call SQLite's flexible storage PostgreSQL's runtime type enforcement.
3. In the browser as the synthetic student whose request 4 was rejected, create a NEW private application, target 200, with complete support/background/impact fields, no bank details and no public consent. The performed example created request 5. Run `latest`; show the new student FK, target and submitted/unpublished state. If that account already has request 5 open, prepare a fresh fixture before rehearsal or register a new synthetic student; do not edit/delete the old row to bypass the rule.
4. Run `trace 3`; demonstrate request → two evidence metadata records → checklist → four donation records → payout record. It returned one checklist, four donations and one payout, with amounts 100.10/49.90 verified, 25 pending, 10 rejected and 75 paid. Show table structures and separate rows rather than naively summing a multiplied join.
5. Explain `is_super_admin` as an internal permission flag and why token/audit/invitation tables support the three-actor system. Never expand password/token fields or private evidence keys on the projector.

Inventory at the final Stage 5 read-only check (row counts change during rehearsal):

| Table | Fields | Synthetic rows |
| --- | --- | --- |
| users | 10 | 7 |
| students | 7 | 3 |
| donors | 5 | 2 |
| administrators | 5 | 2 |
| fundraising_requests | 27 | 5 |
| verification_documents | 9 | 6 |
| verification_checklists | 20 | 2 |
| donation_accounts | 8 | 1 |
| donation_records | 15 | 6 |
| reports | 5 | 3 |
| notifications | 6 | 18 |
| disbursements | 15 | 1 |
| admin_invite_tokens | 8 | 1 |
| activity_logs | 7 | 16 |
| refresh_tokens | 6 | 4 |

Useful SQL, on the read-only synthetic copy only:

```sql
SELECT name FROM sqlite_master
WHERE type='table' AND name NOT LIKE 'sqlite_%'
  AND name <> 'alembic_version' ORDER BY name;
SELECT version_num FROM alembic_version;
PRAGMA table_info(students);
PRAGMA table_info(fundraising_requests);
PRAGMA table_info(donation_records);
PRAGMA foreign_key_list(donation_records);
PRAGMA foreign_key_list(disbursements);
PRAGMA foreign_key_check;

SELECT request_id, student_id, title, amount_needed,
       application_status, campaign_status
FROM fundraising_requests ORDER BY request_id DESC LIMIT 5;

SELECT checklist_id, request_id, admin_id,
       student_status_pathway, evidence_pathway, decision_recorded
FROM verification_checklists WHERE request_id=3;
SELECT donation_id, request_id, donor_id, amount, verification_status
FROM donation_records WHERE request_id=3;
SELECT disbursement_id, request_id, admin_id,
       amount_disbursed, disbursement_status
FROM disbursements WHERE request_id=3;
```

The provided `stage5_database_review.py` actually ran these equivalent projections with `mode=ro` and `query_only=ON`, without importing application configuration. It rejects non-fixture paths. Use the API/Decimal report for authoritative financial calculations; raw SQLite numeric presentation may show 100.1 rather than 100.10.

## 8 Member 2 five objective demonstrations

Use about four minutes and pre-open the relevant pages. Objective wording is preserved exactly from the approved baseline; do not revise it without supervisor approval.

### Objective 1

“Implement a centralized database that acts as verifiable proof of all collections and disbursements, providing a visible financial trail to ensure transparency.”

Feature/input: Archive & Reports, Campaign ID 3, Calculate summary, expand transaction trail and Save calculated snapshot. Expected: 150 verified, 25 pending, 10 rejected, 75 disbursed, 75 remaining/available. Actual: exact HTTP, browser and SQL-linked outputs above; snapshot saved. Initiate CSV only after manual download rehearsal. Limitation: records of external payments are not independent bank-settlement proof; browser save unverified; no immutable ledger claim. **PARTIAL** under full wording; local recording/calculation demonstration passes.

### Objective 2

“Design an accessible frontend dashboard that allows donors to contribute from any location, removing the constraints of physical solicitation and increasing awareness.”

Feature/input: donor opens active consented campaign 2, reads dummy official instructions and records 50 with harmless receipt; Administrator verifies once; donor history refreshes. Expected: pending first, then verified; campaign 100 → 150. Actual: donation 6 and both browser states observed; DB confirmed funded 150. In a freshly prepared fixture perform it once, not on the already-funded campaign. Limitation: provider metadata is mocked, not an actual transfer; awareness/reach not measured; screen reader not tested and two accessibility defects remain. **PARTIAL**.

### Objective 3

“Develop a unified backend that integrates all departmental and faculty fundraising efforts into a single, coordinated system to prevent the duplication of aid.”

Feature/input: search application/student archive by synthetic faculty/department/matric, open prior assistance and explain one-open-request rule. Attempt another open application. Expected: coordinated internal history and blocked overlap. Actual: live duplicate submission 400; isolated concurrent-open, legacy-overlap and justified-repeat tests passed. Limitation: no external departmental fundraising connection or detection of outside aid. The single-open policy may also prevent legitimate simultaneous distinct needs; changing policy requires approval. **PARTIAL**; supervisor must reconcile the external-integration wording.

### Objective 4

“Digitize administrative filing by replacing paper files with a searchable and secure digital archive, enabling efficient long-term reporting.”

Feature/input: search applications by title/status; donation `SYNTHETIC-STAGE5-FIRST`; payout `SYNTHETIC-STAGE5-PAYOUT`; save snapshot. Expected: intended source rows and saved financial output. Actual: one matching record per filtered live search, snapshot 201 and browser saved message; privacy-minimized API CSV parsed. Limitation: browser save, real storage delivery, retention/restore drills and scale/long-term operational guarantees remain unverified. **PARTIAL**.

### Objective 5

“Design the system architecture for confidential interaction, ensuring the entire process from application to disbursement is discreet and protects the student from the social stigma of campus poverty.”

Feature/input: compare an anonymous consented public campaign with the authorized private application, and demonstrate donor evidence/CSV denial using synthetic data. Select ID plus one support pathway on the checklist. Expected: restricted private evidence, no compulsory photograph, consent respected, privileged payouts remain restricted. Actual: browser private request 5 stayed approved/unpublished; live 401/403/404 privacy denials; standard payout 403; single-pathway approval successful. Limitation: real historical assets/provider/session assurance and stigma outcomes not verified. Poverty/disability terminology needs supervisor confirmation. **PARTIAL**.

Do not claim every scenario above fits four minutes individually. Show the prepared checkpoints and one short interaction per objective; retain the detailed evidence for questions. Actual group timing remains to be rehearsed.

## 9 Member 3 source code demonstration

Use about three minutes. Open the following real files in advance; line numbers were checked against this working tree and may move after future edits.

| File and useful line | Explain with the running example |
| --- | --- |
| `frontend/src/pages/RequestForm.jsx:34` | Form submit maps validated field names to POST `/students/requests`; response ID selects upload page |
| `frontend/src/utils/requestValidation.js:3` | Private fields, exact money string syntax, optional grouped bank fields and publication consent |
| `frontend/src/api/index.js:61` | Authenticated fetch, structured errors and refresh; never put a token in export URLs |
| `backend/routes/auth.py:31`, `:142`, `:210` | Register, hash/login, current profile. Public registration is student/donor; Administrator onboarding is invited |
| `backend/models.py:28`, `:78`, `:184`, `:240` | Student FK, combined private request/public campaign projection, donation and disbursement persistence |
| `backend/database.py:10` | SQLite-only foreign-key connect event; do not apply PRAGMA to PostgreSQL |
| `backend/routes/students.py:68`, `:140` | Transactional request creation and ownership/type-validated private upload metadata |
| `backend/verification.py:17`, `:47`; `backend/routes/admin.py:244` | Record A/B basis, evidence checks and approval; one support pathway plus identity; consent gates publication |
| `backend/auth.py:94`, `:102` | Administrator role versus internal privileged permission; not another UML actor |
| `backend/financial.py:14`, `:51`, `:73`, `:89` | Transaction boundary, campaign lock, Decimal balances and closure rules. PostgreSQL row locks are designed, not production-tested here |
| `backend/routes/admin.py:384`, `:410`, `:693` | Single verify/reject decision, controlled conflicts, privileged external payout; no bank API |
| `frontend/src/pages/UploadDonationProof.jsx:59`; `frontend/src/utils/financialUpload.js:2` | Save record then upload evidence; retain existing ID when upload fails |
| `frontend/src/utils/money.js:2` | Integer-cent parsing/formatting of Decimal strings in UI |
| `backend/coordination.py:36` | Repeat-support review on prior funding and a recorded note, not external fraud detection |
| `backend/reporting.py:16`, `:38`, `:89`, `:107` | Read snapshot, Decimal summary, safe CSV projection, allowlisted archive |
| `backend/routes/records.py:15`, `:39`, `:44` | Registered admin dependency, CSV response and persisted versioned snapshot |
| `frontend/src/pages/AdminRecords.jsx:35` | Authenticated blob export initiated in browser; distinguish preparation from actual filesystem save |

Narration: “The browser validates input, then the API authenticates and validates again. SQLAlchemy writes related records in the selected relational database. Evidence bytes are outside SQL; SQL stores private metadata. An Administrator reviews identity and an accepted support pathway. A donor records an external payment; verification updates the financial state inside a transaction. Privileged administrators record external disbursements. Reporting derives exact totals from those states and exports a minimized projection.”

Do not expand `.env`, user password hashes, token/invitation rows, real evidence URLs or credentials during source/database demonstration.

## 10 Official twenty minute rehearsal plan

| Time | Presenter/activity | Required checkpoint |
| --- | --- | --- |
| 00:00–01:00 | Slides: Abstract | Scope is disability-related student support; payments external |
| 01:00–02:00 | Slides: Objectives | Display five approved sentences without claiming verified social outcomes |
| 02:00–03:30 | Slides: approved Level-1 or Level-2 DFD | Three principal actors, data flows/processes/stores; no imaginary bank-transfer or external department connector |
| 03:30–05:00 | Slides: Input/Output Designs | Design diagrams for application/evidence and report/archive; not screenshots replacing designs |
| 05:00–08:00 | Member 1 | 15/153/20/head, real form-to-table, FK-linked request trace |
| 08:00–12:00 | Member 2 | Five objective checkpoints; prepared browser states; one donor approval and report calculation |
| 12:00–15:00 | Member 3 | Frontend request → API auth/validation → ORM → evidence/financial/report functions |
| 15:00–20:00 | Examiner questions and individual scoring | Each member answers their own demonstrated section |

This is a prepared run sheet, not a claim that the actual group completed a measured twenty-minute rehearsal. Practice once with a stopwatch, then repeat after fixing timing. Keep pre-opened source tabs and synthetic outputs as backup. Do not quietly replace a failed live interaction with a screenshot while calling it live.

Likely questions and accurate answers:

- Why 15 tables? Nine older report entities plus implemented security/verification/audit support; the current dictionary is authoritative.
- Is Platform Administrator a fourth actor? No, an internal permission within Administrator, stored as `is_super_admin`.
- Does verification transfer money? No; it changes the status of a record of an external payment.
- Why does a funded campaign remain open financially? Target reached does not mean all verified funds have been recorded as disbursed.
- Is every medical document compulsory? No; identity requirement plus one acceptable support pathway. No compulsory disability photograph.
- Is duplicate aid eliminated institution-wide? Internal overlaps/history are checked; unconnected external assistance is not detected.
- Does a successful API CSV prove download? No; actual browser file saving remains unverified until the manual check passes.
- Does SQLite testing prove PostgreSQL safety? No; PostgreSQL-specific migration/locking/snapshot verification is outstanding.
- Is confidentiality guaranteed? Access/consent boundaries pass targeted tests, but real storage history, retention and broader session/operational assurance are outstanding.

Administrative readiness remains the team's responsibility: confirm the allotted 28–29 October slot and two supervisor-signed soft-bound copies. The guideline also requires supervisor-guided corrections and final four black hard-bound copies/two CDs by 4 November 2026. Do not include secrets, live databases or medical documents on those CDs.

## 11 Remaining blockers and final recommendation

Before the practical defense:

1. Complete the manual browser download check, or explicitly omit a successful-save claim and show the calculated summary/snapshot instead.
2. Obtain supervisor agreement on Objective 3's internal versus external integration scope and the three-actor terminology. Do not invent a connection or silently rewrite an objective.
3. Prepare approved DFD and input/output design slides; current Stage 5 output is not a replacement slide deck. Confirm the original report uses the 15-table/153-field schema and actual workflow; no Word changes were made here.
4. Agree that file evidence is a synthetic metadata demonstration unless separately authorized test-provider delivery is verified. Never display or reuse actual student records to make the demonstration appear complete.
5. Review the two accessibility defects and mobile badge wrapping. They do not stop the software workflow but prevent a blanket accessibility sign-off. Full screen-reader testing remains required for such a claim.
6. Run an actual timed three-member rehearsal on the intended laptop/browser; preserve an approved synthetic-only backup outside ephemeral TEMP storage.

Production-readiness gates remain separate: PostgreSQL engine/concurrency rehearsal, real private storage delivery/revocation and legacy asset remediation, approved financial reconciliation policies, operational backup/restore/retention and full session/accessibility assurance. None was performed against production.

**Final objective reassessment: all five remain PARTIAL under their complete approved wording, with materially stronger observed local functional evidence.** No objective is marked PASS merely because its endpoint exists. The core local application-to-financial-report workflows are demonstrable. Outstanding external, operational, accessibility and browser-save claims must be qualified rather than concealed.

Stage 5 files added: this handoff, `docs/archive/2026-10/evidence/STAGE5_TEST_EVIDENCE.json`, `tests/stage5_live_rehearsal.py` and `tests/stage5_database_review.py`. The only correction made after testing was the rehearsal script's archive-filter expectation; no application feature or workflow was changed. Earlier implementation changes, the original database and original academic report remain intact.
