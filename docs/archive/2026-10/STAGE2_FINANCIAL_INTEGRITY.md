> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Stage 2 — Financial Accuracy and Integrity

> Historical Stage 2 evidence is preserved below. The final approved institution-only policy supersedes the earlier new student-payment exception: see FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md. Historical records are retained; new payment records require purpose/recipient checks and private evidence, and delivery is tracked separately.

Date: 22 October 2026  
Working branch: codex/stage1b-db-migrations  
Audit baseline: docs/archive/2026-10/FINAL_DEFENSE_AUDIT.md, findings F08, F09, F16, F17 and F29.
Status: implemented and tested using disposable SQLite databases and synthetic records. **Ready for an isolated practical demonstration of the existing financial-recording workflow, subject to browser rehearsal; PostgreSQL concurrency remains unverified.**

All pre-existing Stage 1B work was preserved. No commit, reset, branch switch, merge, push, deployment, production connection, real transfer or original academic-report edit was performed.

## 1. Findings Addressed

| Finding | Correction |
| --- | --- |
| F09 — totals concatenate Decimal strings | Frontend money utility converts decimal text to integer cents using BigInt; exact sum/formatting in student/donor dashboards. Donor total explicitly filters verified records. Monetary displays in the affected admin/history views also format consistently to two places. |
| F08 — financial races | Shared transaction boundary; PostgreSQL campaign-row lock followed by donation-row lock for decisions; SQLite BEGIN IMMEDIATE; locked re-read; single commit for financial state, notifications and audit entries; controlled conflicts and database-enforced payout-reference uniqueness. |
| F16 — payout policy mismatch | Preserve existing approved active/funded backend eligibility, expose the same eligible campaigns/unspent balance in admin UI, retain five categories, enforce documented student-exception justification server-side. |
| F17 — unsupported funded/closed overrides | Require verified target for funded; closure requires fully funded target, all verified funds recorded as disbursed, no pending reserved funds and compliant recipient/exception records. Closed/cancelled campaigns cannot be casually reopened. |
| F29 — saved record followed by failed upload | Explicit saved-record message and upload-only retry; same record ID retained in form. Donors can resume from history after navigation/reload. Admin list already supports evidence upload for existing rows. Ambiguous create responses can recover a matching existing record instead of creating another payment. |

No financial adjustment/refund workflow was invented. A cached balance that disagrees with verified donation records blocks further financial writes and requires reviewed reconciliation.

## 2. Files Changed in Stage 2

Stage 1B changes in other files remain present but are not counted as new Stage 2 work.

| File | Change |
| --- | --- |
| backend/financial.py | Shared atomic operation wrapper, lock order, Decimal ledger/balance checks, closure predicate |
| backend/routes/admin.py | Verify/reject/campaign-state/payout/evidence handlers use transaction rules; roles checked; single commit boundary |
| backend/routes/donors.py | Serialized donation creation; same-payload pending-reference retry; transactional private proof metadata/notification |
| backend/schemas.py | Backend recipient enum, trimmed nonempty references/names, student-exception justification |
| backend/models.py | Payout-reference index becomes unique |
| migrations/versions/20261022_07_unique_disbursement_references.py | Forward uniqueness migration with blocking legacy-data preflight; no automatic record removal/renaming |
| migrations/versions/20261022_06_reconcile_database_contract.py | Accept an already-unique correctly shaped payout index when the mutable initial bootstrap uses current models; wrong-column indexes still block |
| frontend/src/utils/money.js | Exact integer-cent parsing, summation and two-decimal formatting |
| frontend/src/utils/financialUpload.js | Shared saved-record/upload recovery helper |
| frontend/src/pages/StudentDashboard.jsx | Exact raised-total calculation and money formatting |
| frontend/src/pages/DonorDashboard.jsx | Exact verified-only total and formatting |
| frontend/src/pages/DonationHistory.jsx | Pending receipt resume links, desktop/mobile, consistent money formatting |
| frontend/src/pages/UploadDonationProof.jsx | Saved donation state, receipt-only retry, history/query resume, Decimal text submission |
| frontend/src/pages/AdminDashboard.jsx | Payout eligibility/unspent balance, justified exception, saved payout recovery, existing-row evidence retry and record-only wording |
| frontend/src/pages/AdminCampaigns.jsx | Financial status options guarded/qualified; no unfunded override offered; backend remains authoritative |
| frontend/tests/financial.test.mjs | Four exact-money/upload-recovery tests using Node's built-in runner |
| tests/test_financial_integrity.py | Eighteen synthetic financial/transaction/concurrency/recovery/authorization tests |
| tests/test_database_migrations.py | Current head/unique index expectations; Stage 1B's old shared-reference preservation is retained at _06, then _07 must block those duplicates without altering records |
| tests/run_database_checks.py | Initializes only Windows event-loop wakeup machinery before blocking network; still rejects non-disposable/non-SQLite DB connections |
| docs/defense/CHAPTER3_DATABASE_DESIGN.md | Current head, payout-reference unique key and Stage 2 verification qualification |
| docs/defense/MEMBER1_DATABASE_DEMO.md | Separate Stage 2 demo copy, head _07 and seven unique business/security keys |
| docs/archive/2026-10/STAGE1B_MIGRATION_CORRECTIONS.md | Historical-result notice pointing to Stage 2 changes |
| docs/archive/2026-10/STAGE2_FINANCIAL_INTEGRITY.md | This handoff |

No new dependencies were installed. No unrelated design, authentication workflow, payment gateway or two-method payout redesign was introduced.

## 3. Implementation Decisions

### 3.1 Authoritative amounts

Request/donation/disbursement amounts remain NUMERIC(12,2) and Python Decimal. Verified donation rows are summed as Decimal values. This avoids relying on SQLite's binary-float SUM for authoritative arithmetic.

Before verification, donation creation, payout recording or financial campaign-state changes, the handler checks that the cached fundraising_requests.amount_raised equals the total of verified donation records. Pending/rejected donations do not contribute. A mismatch yields HTTP 409; it is not silently repaired or treated as an undocumented adjustment.

Disbursed payout records reduce available funds. Legacy pending payout records reserve funds too, preventing another payout from spending the same money. Failed payout records do not consume the balance. Unknown payout states, invalid historical amounts or overspent balances block for reconciliation.

Frontend monetary totals use integer cents, not Number addition or string concatenation. Decimal text is sent to backend schemas without parseFloat conversion. Percentages remain presentation-only; they are not authoritative monetary calculations.

### 3.2 Transactions and concurrency

The financial wrapper refuses to discard a dirty/pending caller session. It ends only a clean dependency-opened read transaction before starting the financial operation.

- PostgreSQL: the handler locks the campaign row with SELECT FOR UPDATE, then locks/re-reads the donation row for verification/rejection. All competing financial writers use the same campaign lock order. Upload metadata operations lock the affected donation/payout record.
- SQLite: BEGIN IMMEDIATE serializes writers at the database level; this is a database lock, not a process-local Python mutex.
- Successful operations commit financial rows, amount/state changes, notifications and admin audit entries together.
- Failed business checks/unique violations/transaction errors roll back all SQL changes. Known lock/serialization/deadlock conflicts return controlled 409 responses rather than raw database errors.
- There is no automatic retry of a payment-recording operation after an ambiguous commit. The client searches/reuses the existing reference/record instead.
- Proof upload holds the relevant SQL lock while the provider call completes. This favors consistency but may make other SQLite writers wait; busy conflicts are controlled. External cloud storage is not part of the SQL transaction.

The existing test suite proves the SQLite behavior. **No PostgreSQL server was connected, so actual PostgreSQL race, lock-timeout and deployment behavior remains UNVERIFIED.** The PostgreSQL locking design is source-inspected, not claimed as a successful PostgreSQL load/concurrency test.

### 3.3 References and migration compatibility

New head: **20261022_07**.

Disbursements.payment_reference now has a unique index with its existing name ix_disbursements_payment_reference. New API references are trimmed and nonempty. Comparison remains case-sensitive; no undocumented bank-reference case-folding is introduced.

The migration refuses historical duplicates, blank or padded references before changing the index. It does not delete payouts, combine installments, rename bank references or change balances.

If a historical bank reference genuinely covers multiple allocation rows, review options rather than running an automatic cleanup:

1. Correct a proven clerical-reference error through an authorized, recorded reconciliation supported by external evidence.
2. If shared bank references are legitimate, approve a separate allocation/idempotency identifier design that retains the original bank reference. That is a further schema/policy decision, not implemented here.

The old Stage 1B test still proves those records survive through _06. It now also proves _07 stops and leaves those records/revision intact. A backup is required before any separately authorized migration. Production and original local data were not migrated.

The schema still has **15 application tables, 148 fields, 19 FK declarations and 22 explicit indexes**. Seven business/security indexes are unique; no new table/column was added.

### 3.4 Funding and closure

- Donations can be created only for approved, consented active campaigns with remaining verified target.
- Same owner/request/amount/reference for a still-pending donation reuses its existing ID, including receipt recovery after the campaign stops accepting new payments. A mismatch/reviewed reference returns conflict.
- Verification requires a pending donation, proof, an approved active campaign and enough remaining target.
- Verification reaching the target automatically marks funded.
- Rejecting a donation uses the same lock order and only accepts pending state; it never subtracts money from a previously verified donation because that would require a separate reversal workflow.
- Manual funded is allowed only when financial records already support the verified target and funds await payout; there is no top-up/adjustment override.
- Closure requires target reached, all verified funds recorded as paid, no pending reservation, and recipient rules/exception justifications satisfied.
- New payouts that exhaust a fully funded campaign close it automatically.
- A partial payout from an active campaign does not financially complete the campaign.
- Closed/cancelled campaigns cannot be reopened through a simple status toggle. Verified funds prevent cancellation/unpublication without a reviewed reconciliation.
- Pausing remains possible; verifying more donations requires the campaign to be active again. A fully funded paused campaign can return to funded, not active for more donations.

The legacy status='completed' mirror still means the target has been reached; it is retained for compatibility and is **not proof of full disbursement**. Use campaign_status='closed' and reconciled payout records when presenting financial closure.

### 3.5 Payout policy retained, not reinvented

CampusAid records administrator-managed external payments; it executes no bank transfer.

Five categories remain: school, hostel, hospital, vendor, student_exception. Backend Literal validation and the existing frontend options agree. student_exception requires nonblank disbursement_notes explaining the exception. The justification is stored privately on the payout record; privileged operations retain the is_super_admin Platform Administrator guard.

Existing API policy permits approved active OR funded campaigns to disburse available verified funds. The frontend now matches that policy and excludes paused/closed/cancelled/nonapproved campaigns and exhausted balances.

The report's stronger “after target only” wording conflicts with that pre-existing rule. Options requiring supervisor/policy direction:

- Retain partial payouts: update the report to describe staged administrator-managed payments from verified available funds.
- Require full funding first: explicitly approve a funded-only rule, then change both API and UI/tests.

This patch chooses **no new funded-only restriction** and does not switch to the previously discussed two-method model.

Evidence remains optional at payout-record creation, as in the existing form/API. A missing/failed file does not undo a recorded external payment. Making evidence mandatory before financial closure would require an approved additional lifecycle/policy; it is not silently imposed here. Closed means recorded funds are exhausted under the rules, not independently authenticated bank settlement.

### 3.6 Upload recovery

The client keeps a saved record distinct from its file:

1. Create the payment record or recover an exact matching existing reference after an ambiguous response.
2. Save/show the record ID immediately.
3. Upload evidence.
4. If upload fails, clearly say “Record saved” and retry only that existing record's upload.

Donor amount/reference fields are locked after saving; Donation Records provides pending receipt-retry links on desktop/mobile, including after navigation/reload. The backend checks donor ownership and pending status.

Admin saved-payment fields are locked during retry. The list's existing per-record evidence uploader remains available after the modal is closed. A saved disbursement does not spend the funds again on file retry. Platform Administrator authorization remains required for payout creation and evidence updates.

SQL proof metadata and its notification/audit entry commit together. A provider upload that succeeds followed by a SQL failure could leave an orphan provider asset; this patch does not claim distributed storage/SQL atomicity or implement automatic provider deletion.

## 4. Tests and Results

### Executed commands

```powershell
# Repository root: disposable SQLite fixtures, backed up before mutations
python -B tests/run_database_checks.py

# Frontend directory: no package installation
node --test tests/financial.test.mjs
npm run build
npm run lint
```

| Check | Result |
| --- | --- |
| Backend tests | **47 passed, 0 failures, 0 errors**: 20 migration/integrity tests, 18 financial tests, 9 original backend tests |
| Frontend regression tests | **4 passed**: exact multi-value arithmetic/formatting, verified-only filtering, failed-upload retry, ambiguous-create recovery |
| Production frontend build | PASS; existing large-chunk/plugin-timing warnings, no build error |
| Frontend lint | Exit 0 with pre-existing unused-import/hook/Fast Refresh warnings; new unused imports from this patch removed |
| Supported fixture migration/model parity | PASS including server defaults and unique payout index |
| Original campusaid.db | SHA-256 unchanged |
| Backed-up synthetic Stage 2 demo copy | Upgraded to _07, no detected model drift, original closed financial state retained |
| PostgreSQL concurrency | **UNVERIFIED**; no PostgreSQL connection |
| Real browser rehearsal / live provider outage | **UNVERIFIED**; no claim that pure helper/ASGI tests are a browser test |

### Required scenarios covered

1. Exact 100.10 + 49.90 = 150.00; 0.10 + 0.20 = 0.30 without Number addition.
2. Pending/rejected donations do not raise verified balance.
3. Repeated and simultaneous verification of the same donation credits once; loser receives 409.
4. Simultaneous verify/reject leaves status and balance consistent.
5. Simultaneous verification of two payments cannot overfund the target.
6. Concurrent payouts cannot overspend the same available balance.
7. Duplicate payout references rejected by API and database; historical duplicates block migration without deleting records.
8. Matching pending donation retry reuses one row; mismatched reference submission conflicts.
9. Invalid manual funded/closed transitions denied; pause respected; partial versus full payout closure correct.
10. Direct-to-student exception requires justification; unknown recipient category rejected.
11. Standard admin may verify; only Platform Administrator may record payout; donor cannot perform admin financial action.
12. Failed donation/payout evidence upload leaves the existing financial row; successful retry updates that same row.
13. Injected audit failure rolls back amount credit, decision and notifications together.
14. Cached-versus-record balance drift blocks rather than silently changing money.
15. In-process ASGI requests exercise actual FastAPI dependencies/response models without an HTTP server or external network connection.

The extra HTTP check initially exposed a Windows event-loop self-socket conflict in the strict no-network test runner, not a financial assertion failure. The runner now initializes only its internal event-loop machinery first, then blocks external connections. Synthetic HTTP fixtures use reserved example.com addresses and active account flags like valid registered accounts. The complete final suite was rerun successfully.

All SQL tests use disposable targets; fixture writes/upgrades have before-operation backups. Cloud functions are mocked using nonexistent synthetic asset identifiers. No real uploads or transfers occur.

## 5. Demonstration Copy and Objective 1 Practical

Current disposable copy:

C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/fresh_migrated_demo.sqlite3

Before-upgrade backup:

C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/before-stage2.sqlite3

Read-only helper:

C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py

The Stage 1B source copy is unchanged. The copied closed request still shows 150 verified/raised, 150 recorded disbursed and zero recorded balance. No original project DB was written.

### Recommended timed Objective 1 demonstration

Use only dummy accounts and harmless sample receipts in an explicitly isolated environment. Read the updated Member 1 guide before starting either server; its database target is the new copy.

1. Show 15/148 schema and the unique payout-reference index; distinguish Alembic bookkeeping.
2. Use a prepared approved active synthetic campaign with target 150.00.
3. Submit 100.10 and 49.90 payment records. Show pending records and raised=0.00.
4. Demonstrate one rejected dummy record contributing nothing.
5. Standard admin verifies the two supported receipts: show 100.10 then 150.00/funded. Student/donor dashboard totals must agree at 150.00.
6. Repeat a verification: controlled conflict, no added money.
7. Platform Administrator records two external payouts of 75.00 with distinct references. Show remaining balance 75.00 after the first, then zero/closed after the second.
8. Attempt a duplicate payout reference and show the denied result without an extra row; show a standard admin cannot record privileged payout.
9. Use the automated synthetic outage test to explain saved-record/upload recovery. A live provider demonstration requires an approved isolated test-storage setup; do not deliberately disrupt production or show real receipts.

Useful private-data-minimized query for the selected synthetic campaign (run read-only):

```sql
WITH verified AS (
  SELECT request_id, SUM(amount) AS verified_total
  FROM donation_records
  WHERE verification_status = 'verified'
  GROUP BY request_id
), paid AS (
  SELECT request_id, SUM(amount_disbursed) AS paid_total
  FROM disbursements
  WHERE disbursement_status = 'disbursed'
  GROUP BY request_id
)
SELECT r.request_id, r.application_status, r.campaign_status,
       r.amount_needed, r.amount_raised,
       COALESCE(v.verified_total, 0) AS verified_total,
       COALESCE(p.paid_total, 0) AS paid_total,
       r.amount_raised - COALESCE(p.paid_total, 0) AS recorded_balance
FROM fundraising_requests AS r
LEFT JOIN verified AS v ON v.request_id = r.request_id
LEFT JOIN paid AS p ON p.request_id = r.request_id
WHERE r.request_id = 1;
```

This independent aggregate avoids donation/payout join fan-out. On SQLite it is a demonstration query, not the application's exact-money implementation; the backend sums Decimal row values. Do not SELECT personal names, bank details, medical statements, password hashes or tokens on the projector.

## 6. Required Chapter 3–5 Updates

### Chapter 3

- Keep all 15 application tables/148 fields. Mark disbursements.payment_reference unique; index count stays 22 while unique-key count becomes seven.
- Describe Numeric(12,2)/Decimal authoritative amounts and exact display totals.
- Document campaign-first locking, single decision transaction and proof upload as a separate retryable step.
- Distinguish application status, campaign status and the legacy status mirror; funded is not closed.
- State the retained active/funded partial-payout rule and the required student-exception justification. If the supervisor chooses funded-only, approve that change before claiming it.
- Show diagrams saving the financial record before its separately retryable file upload; never imply the application executes a bank transfer.

The corrected data dictionary has been updated. The original Word report has not.

### Chapter 4

- Add concrete test rows with input, expected/actual values, roles and environment from the 47 backend / 4 JavaScript tests.
- Present SQLite simultaneous-writer results accurately, not as PostgreSQL proof.
- Include before/pending/verified/funded/partial-payout/closed results and a recovery example.
- Record the successful build with warning limitations and the current migration head.
- Rehearse real browser form/role flows before claiming browser-tested results. No screenshots were fabricated.

### Chapter 5

- Describe accurate financial recording, validation and consistency safeguards, not guaranteed bank settlement, an immutable ledger or a fully distributed transaction.
- Retain isolated PostgreSQL race testing, historical reconciliation and approved adjustment/refund/mandatory-evidence policies as outstanding work.
- Do not claim other objective gaps (calculated reports, department integration, complete accessibility, etc.) are solved by Stage 2.

## 7. Remaining Limitations / Review Decisions

- Actual PostgreSQL migration and concurrency execution is still required before production use; no production access was made.
- Any deployment requires revision _07 on its separately verified/backed-up target. An existing application DB with unresolved reference collisions must not be forced through migration.
- Unknown historical states, negative/invalid money, pending reserved payouts and cached-balance drift require an authorized reconciliation plan. No refund, reversal, adjustment or pending-payout release UI is silently added.
- Evidence stays optional at payout creation; a closed record is not independent proof of bank settlement. Requiring proof before closure is an explicit policy decision.
- Provider assets are not transactionally rolled back with SQL; retry can leave unused assets, though it must not duplicate financial rows.
- Case-insensitive bank-reference semantics, legitimate shared-reference allocations and a funded-only rule need explicit policy decisions if desired.
- Direct database edits can bypass application-level balance/recipient rules; no claim of an immutable or tamper-proof ledger is made.
- Historical initial migration still imports current model metadata. _06 was made compatible with an already-unique correctly shaped index to preserve fresh upgrades; freezing the entire initial baseline remains a separately documented hardening task.
- UI regression helpers and in-process API tests passed; actual light/dark/mobile/browser rehearsal remains outstanding. No new dependencies/browser tooling installed.
- Stage 1B protections remain; current branch and uncommitted work were preserved. No original campusaid.db, private records or academic report was changed.

## Final Readiness

**Financial workflow: ready for a controlled local practical demonstration of existing recording/verification/payout/recovery behavior, with a final browser rehearsal still needed. Not a production-concurrency sign-off.**

Final evidence: 47 backend tests passed, 4 frontend tests passed, frontend build passed, original DB unchanged, backed-up synthetic head _07 with no detected schema drift. PostgreSQL concurrency explicitly remains UNVERIFIED.

