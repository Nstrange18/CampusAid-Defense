> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Stage 1B — Database Migration Corrections

> Stage 1B results below are retained historically. Stage 2 adds payout-reference uniqueness, transactional financial guards, exact dashboard arithmetic and upload recovery; see docs/archive/2026-10/STAGE2_FINANCIAL_INTEGRITY.md. Current head is 20261022_07. Stage 1B's nonunique payout-reference policy is superseded only by this reviewed Stage 2 change; historical duplicates block rather than being deleted.

Date: 22 October 2026  
Branch: codex/stage1b-db-migrations  
Baseline: docs/archive/2026-10/FINAL_DEFENSE_AUDIT.md (F01–F04), docs/archive/2026-10/STAGE1_DATABASE_RECONCILIATION.md, docs/defense/CHAPTER3_DATABASE_DESIGN.md, docs/defense/MEMBER1_DATABASE_DEMO.md.
Status: **implemented and verified on disposable SQLite databases; no existing user/production database migrated. No commit, merge, push or deployment.**

## 1. Files Changed

| File | Focused change |
| --- | --- |
| backend/database.py | Shared SQLAlchemy connect event enables/verifies SQLite foreign keys; PostgreSQL drivers skipped; Python autocommit mode restored |
| backend/models.py | Six existing privacy/lifecycle fields use consistent NOT NULL/server defaults; payout-reference nonunique index declared; Platform Administrator comment retains is_super_admin name |
| backend/auth.py | Documents existing get_current_super_admin guard as Platform Administrator privilege; authorization/API behavior unchanged |
| migrations/env.py | Dedicated SQLite migration connection uses preflight FK check, explicit transactional DDL, guarded enforcement suspension for batch rebuilds, postflight FK check and mandatory restoration; PostgreSQL path unchanged |
| migrations/lifecycle.py | Frozen, shared missing/legacy-state reconciliation; preserves valid modern values and rejects ambiguous data |
| migrations/versions/20260904_01_disability_support_foundation.py | Unsupported legacy request schema fails clearly; new lifecycle columns on old tables are left missing until backfill rather than filled with misleading modern defaults |
| migrations/versions/20260905_03_backfill_lifecycle_states.py | Replaces unconditional destructive backfill with guarded helper |
| migrations/versions/20260906_04_financial_precision_and_audit.py | Rejects silent rounding/overflow/non-numeric monetary conversions; avoids recreating an existing payout-reference index |
| migrations/versions/20261022_06_reconcile_database_contract.py | Forward reconciliation from old head, adds four missing account/privilege fields, reconciles six-field contract, validates existing required uniqueness, guards payout index definition |
| tests/fixtures/legacy_schema.sql | Frozen 12-table legacy schema metadata only; no original records |
| tests/fixtures/pre_stage1b_schema.sql | Frozen pre-correction 15-table schema metadata only; no original records |
| tests/test_database_migrations.py | 20 migration/integrity/permission regression tests, backed-up synthetic fixtures |
| tests/run_database_checks.py | Repeatable test runner with explicit disposable target, no network, non-SQLite/non-disposable connection rejection and original DB hash check |
| docs/defense/CHAPTER3_DATABASE_DESIGN.md | Updates six defaults/nullability rules, index parity, privilege wording and verification qualification |
| docs/archive/2026-10/STAGE1_DATABASE_RECONCILIATION.md | Adds current-status notice; historical Stage 1 results retained |
| docs/defense/MEMBER1_DATABASE_DEMO.md | New backed-up demo path, current revision/index count, Platform Administrator wording and test instructions |
| docs/archive/2026-10/STAGE1B_MIGRATION_CORRECTIONS.md | This implementation/result/remaining-risk record |

No frontend, API route workflow, package dependency, .env, original Word report or original audit was changed. Pre-existing untracked audit documents were preserved.

## 2. Migration Defects Fixed

### 2.1 Four missing fields

The forward revision **20261022_06**, after **20260906_05**, adds absent:

- users.account_status — String, nullable, existing Python default active.
- users.suspended_at — DateTime, nullable.
- users.suspension_reason — Text, nullable.
- administrators.is_super_admin — Boolean, nullable, existing Python default false.

When account_status itself is newly added, existing suspension timestamps are respected: those rows receive suspended, other legacy accounts receive active. Existing account-status values are not reset.

When is_super_admin itself is newly added, existing admin profiles initialize to false. Existing true/false/NULL values in an already-present privilege column are preserved. The migration does **not** designate/promote an owner by email, clear suspension information or grant all admins privileged access. If an old database never stored a privileged administrator, identifying the authorized Platform Administrator remains a separately approved administrative task.

All four columns are added before their initialization queries run. The first regression run exposed an ordering error here; it was fixed and the full suite rerun successfully.

### 2.2 Lifecycle preservation

Valid application values: submitted, under_review, changes_requested, approved, rejected, withdrawn.

Valid campaign values: unpublished, active, paused, funded, closed, cancelled.

Each dimension is handled independently:

1. Valid modern value: preserve exactly, regardless of compatibility-mirror disagreement.
2. NULL/blank: map from known legacy status.
3. A legacy value in the modern column: map that legacy value.
4. Unknown value or missing value with an unknown legacy mirror: stop for explicit review.

Legacy mapping remains pending → submitted/unpublished; approved → approved/active; rejected → rejected/unpublished; completed → approved/funded. No new inference from financial totals changes already-valid closed/paused/cancelled values.

Revision _03 is corrected for installations that have not yet run it. Revision _06 runs the same guarded logic for databases already stamped at _05. Editing _03 does not cause already-applied revisions to rerun. Data overwritten by a previously applied destructive _03 cannot be reconstructed automatically; use historical backups/audit evidence and reviewed reconciliation.

For a database where the old _01 populated submitted/unpublished defaults over legacy approved/completed rows, those values are now valid modern states and cannot safely be distinguished from intentional states. This patch preserves them; manual review is required rather than guessing or publishing campaigns.

### 2.3 SQLite foreign-key enforcement and safe rebuilds

The Engine connect event applies to SQLite application and SQLAlchemy test connections, including separately created engines after module import. It recognizes sqlite3 connections, enables/verifies PRAGMA foreign_keys=ON outside a DBAPI transaction, and restores Python's prior autocommit setting. Non-SQLite drivers receive no PRAGMA.

SQLite's batch ALTER operation must rebuild tables. Leaving FK actions active during the intermediate DROP could cascade-delete children. Only the dedicated migration connection temporarily disables enforcement:

- check for existing violations before any migrations;
- enter explicit BEGIN IMMEDIATE with transactional DDL;
- run revisions with FK actions suspended on that connection;
- check all FK relationships before commit;
- roll back on failure and restore enforcement in finally.

Tests verify row preservation and rollback of schema/version/data on blocked upgrades. Ordinary app/test connections stay enforced. Standalone SQLite database browsers/read-only helpers have separate connection settings; they do not inherit SQLAlchemy events.

### 2.4 Canonical constraints/defaults

The following **six existing fields** now consistently have NOT NULL and SQL defaults in models, fresh migrations and old-schema upgrades:

| Field | SQL default |
| --- | --- |
| fundraising_requests.public_display_preference | first_name_initial |
| fundraising_requests.public_consent | false |
| fundraising_requests.application_status | submitted |
| fundraising_requests.campaign_status | unpublished |
| verification_checklists.disability_evidence_confirmed | false |
| verification_checklists.support_need_confirmed | false |

This retains the stricter contract already used by the legacy migration path. Existing valid non-NULL values are preserved. NULL display preference becomes first_name_initial; NULL consent/evidence assertions become false, never true. NULL lifecycle values are mapped only from a known legacy mirror; ambiguous ones stop the upgrade. Python defaults remain alongside server defaults.

The payout-reference index is now declared in the model as well as the migrations. It remains **nonunique**. No new one-profile, one-checklist, payout-uniqueness, positive-money or role/status CHECK constraint was introduced. Existing shared payout references and duplicate logical profiles are tested as preserved, not automatically collapsed or deleted.

Six already-intended unique keys are verified in the forward migration. If any is absent, migration stops for duplicate/constraint review rather than silently installing uniqueness over unknown records. A mismatched named payout-reference index also stops for review.

Monetary type conversion refuses values outside NUMERIC(12,2) range or requiring rounding, including nonnumeric/nonfinite data. No financial amount is silently rounded to make a migration pass.

## 3. Tests Executed

Run from repository root:

```powershell
python -B tests/run_database_checks.py
```

No package installation required in the inspected environment. The runner pins DATABASE_URL to a new temporary SQLite target before application imports, blocks socket connections, rejects SQLAlchemy connections outside disposable Stage 1B directories and does not load .env.

**Final result: 29 tests passed; 0 failures; 0 errors.** This comprises **20 new migration/integrity tests and the 9 existing backend tests**.

### New regression coverage

1. Fresh head upgrade: all 15 tables/148 fields; repeat upgrade; zero metadata differences including types/server defaults; 19 FK declarations; six unique business/security keys.
2. Legacy 12-table upgrade adds required columns and preserves donation IDs/references/amounts, payout records, evidence and checklist links.
3. Four legacy mirror statuses map correctly.
4. All 36 valid application/campaign state combinations survive the historical backfill.
5. An old schema already stamped at _05 receives the forward correction.
6. Pre-correction nullable schema normalizes safely while preserving an existing privilege grant and suspension.
7. Paused, closed and changes_requested survive the forward correction.
8. Legacy state words inside modern columns are mapped.
9. Unknown modern state blocks without altering stored states/version.
10. Unknown legacy mirror with missing states blocks and rolls back the whole SQLite upgrade.
11. Monetary precision incompatibility blocks without rounding or leaving partial new columns.
12. Existing FK orphans block before migration; no deletion/cleanup.
13. Multiple new connections enforce FKs; dangling insert, duplicate email and explicit NULL consent are rejected.
14. Non-SQLite driver receives no PRAGMA.
15. Ordinary admin remains admin but fails Platform Administrator guard; authorized test grant works and survives upgrade.
16. Missing account-status field respects an existing suspension marker.
17. Unsupported request schema blocks without deleting/recreating it.
18. Missing unique index blocks for duplicate review, retaining rows and old revision.
19. Shared legitimate legacy payout references/installments and duplicate logical student profiles survive; no incompatible uniqueness introduced.
20. Backfilling one missing lifecycle dimension preserves the other valid dimension.

The 9 existing tests cover currency/schema validation, public-safe serialization, public-role/password validation and file-signature/type checks. No HTTP transport, browser flow or concurrent PostgreSQL financial test is claimed.

Every mutating fixture helper and migration invocation creates a disposable SQLite backup first. Deliberate corruption tests are limited to disposable fixtures and also backed up. Temporary directories/backups are retained; none overwrite existing project databases. The original campusaid.db SHA-256 remained identical throughout:

b5e00c4e9e6a7b47acc4be5d1d404158a2a83044c040cf95a2ff1997788e5d24

## 4. Platform Administrator Compatibility

The business term is **Platform Administrator privilege**. Existing compatibility identifiers stay unchanged:

- administrators.is_super_admin
- get_current_super_admin
- users.role='admin'

Existing authorized profiles still pass the same server guard; ordinary admins still receive 403 for privileged operations. No public admin self-registration or new public role is introduced. No UI wording/workflow was changed in this database-only patch. Suspension/role dependencies remain as before.

## 5. Updated Isolated Demonstration Database

A new copy of the prior fully synthetic Stage 1 demo was created, backed up, then upgraded:

- Current demo: C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-demo-stf9xchl/fresh_migrated_demo.sqlite3
- Before-upgrade backup: C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-demo-stf9xchl/before-stage1b.sqlite3
- Read-only helper: C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-demo-stf9xchl/read_only_demo.py

The source Stage 1 demo file was not modified. Verified new copy:

| Measure | Result |
| --- | --- |
| Alembic revision | 20261022_06 |
| Application inventory | 15 tables / 148 fields |
| FK declarations / explicit indexes | 19 / 22 |
| Alembic model comparison including defaults | No differences |
| Normal SQLAlchemy FK enforcement | ON |
| Foreign-key integrity check | No violations |
| Original closed campaign | Preserved approved/closed |
| Raised / verified / disbursed | 150.00 / 150.00 / 150.00 |
| Recorded remaining balance | 0.00 |
| Real payments or uploads | None |

The Member 1 guide points to this new copy. The database is ready for a **local database/schema practical demonstration**. The full browser form-to-table rehearsal still needs to be performed using the isolated launch instructions; no server was started here. Save an approved durable copy before defense because temporary files may be cleaned.

## 6. Remaining Concerns and Blockers

- PostgreSQL migrations have not been executed against an isolated PostgreSQL server. Production was not contacted. Run a separately authorized PostgreSQL fixture/rehearsal before any production migration.
- Unknown lifecycle values, missing legacy prerequisites, absent required uniqueness, malformed payout index definitions, existing FK violations or monetary precision issues are intentional review blockers. Do not delete or round records just to bypass them.
- Previously overwritten lifecycle history cannot be recovered by inference. Old completed/funded versus genuinely disbursed/closed history may need reviewed evidence.
- The original _01 still bootstraps missing tables through current Base.metadata.create_all. Its mutable-baseline design remains a future migration-history hardening task; the new _06 inventory is frozen. Do not casually rewrite/squash already-applied history.
- Profile/checklist uniqueness, payout-reference uniqueness, financial concurrency protections and broader domain CHECK constraints remain deferred to explicit data-policy review and appropriate tests. This patch does not claim the wider financial/privacy audit is resolved.
- SQLite's typing/locking differs from PostgreSQL. Exact PostgreSQL currency/transaction behavior is not proven by SQLite.
- Normal backend startup and bare Alembic can still choose different targets unless DATABASE_URL is explicitly verified; no .env/URL configuration was changed.
- Revision _06 refuses downgrade rather than dropping account/privacy fields. Rollback requires a verified backup plus an explicitly planned compatible application rollback.
- Corrected historical revisions benefit not-yet-upgraded targets; already-stamped targets use _06. Existing real databases remain untouched and require independent authorization/preflight/backup before use.

## 7. Handoff

Changed: focused database/migration/test code and technical reconciliation documents only, on codex/stage1b-db-migrations.

Tested: 29 automated tests, zero metadata drift on supported fixture paths, copied synthetic demo upgraded with closed financial state preserved, read-only demo inventory/financial queries.

Still needs review: production-engine testing, ambiguous historical data, deferred financial/uniqueness constraints and the browser rehearsal.

No commit, merge, push, deployment, original-report edit, original database write or real-record mutation was performed.

