> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Stage 1 — Database Reconciliation and Defense Preparation

> Historical Stage 1 findings below are preserved as evidence. Stage 1B implemented and tested focused corrections on codex/stage1b-db-migrations; see docs/archive/2026-10/STAGE1B_MIGRATION_CORRECTIONS.md for current status. The original database remains unchanged. The Chapter 3 dictionary and Member 1 guide now describe the corrected schema and a new backed-up synthetic demo copy.

Date: 22 October 2026  
Repository/commit: C:/Projects/CampusAid, main, 9ef53e8ed00001b71ccf14a551c32ac361b66c94  
Baseline: docs/archive/2026-10/FINAL_DEFENSE_AUDIT.md, especially F01–F04.
Decision: **fresh isolated schema and synthetic workflow verified; existing-schema upgrade still needs reviewed migration fixes. No production or existing-data migration was performed.**

## Deliverables

- A — Inventory/schema evidence: sections A1–A5 below and the temporary generated stage1_evidence.json.
- B — Corrected Chapter 3 design: docs/defense/CHAPTER3_DATABASE_DESIGN.md, all 15 tables/148 fields, indexes and 19 FK relationships.
- C — Proposed implementation changes requiring review: section C below.
- D — Member 1 queries and safe demonstration procedure: docs/defense/MEMBER1_DATABASE_DEMO.md.
- E — Executed tests/results: section E below.

These documents supplement rather than overwrite the original audit or Word report.

## A. Full Database Inventory and Verified Schema

### A1. Environment and database selection

| Evidence | Result |
| --- | --- |
| backend/database.py:6 | DATABASE_URL environment value is used; fallback is sqlite:///./campusaid.db, relative to process working directory |
| .env.example and alembic.ini | Documented development/example default is SQLite |
| Actual root .env, read only with values withheld | DATABASE_URL is PostgreSQL, a network database; ENVIRONMENT is not set |
| Process DATABASE_URL override at inspection | None |
| Normal backend.main startup | Calls load_dotenv before database import; therefore the current root .env would select PostgreSQL, not the local campusaid.db |
| Alembic migrations/env.py | Reads process DATABASE_URL or ini setting; does not itself load the .env file |
| Local ports checked | No listeners on 8000, 8001, 5173, 5174 or 5176 at inspection time; this is not a claim about other ports/devices |
| Production intent | PostgreSQL, consistent with repository deployment documentation and report; no production connection/configuration was tested |
| Safe test target | New SQLite files in the verified temporary directory below; process override set before model/database imports |
| Network guard | Socket connections blocked and SQLAlchemy Engine.connect restricted to SQLite files directly inside that temporary directory |

**Do not assume a normal backend start and a bare Alembic command target the same DB.** With this configuration they can select different engines/files. Neither the network PostgreSQL schema nor an active application-selected runtime schema was queried. “Running database” is therefore not remotely verified; the fresh local test database is the schema verified by actual migration/queries in this stage.

No URL, hostname, credential, secret, user record or token value from the existing configuration is reproduced here.

### A2. Verified disposable artifacts

Temporary directory:

C:/Users/USER/AppData/Local/Temp/campusaid-stage1-ktteyfq6

| Artifact | Purpose | Safety |
| --- | --- | --- |
| fresh_migrated_demo.sqlite3 | Empty-file Alembic upgrade, then synthetic accounts/workflow and constraint tests | New local file, 15 application tables/148 columns plus Alembic bookkeeping |
| legacy_shape_synthetic.sqlite3 | Original SQLite schema DDL only, reconstructed in an empty file; four synthetic legacy requests, then migrations | No original personal records copied |
| lifecycle_probe.sqlite3 | Modern-state records created synthetically at revision _02, then remaining migrations | Proves backfill behavior without touching original states |
| verify_stage1.py | Safety-guarded verification harness | Temporary-only; refuses to overwrite the three DB targets and rejects network/other SQLAlchemy targets |
| stage1_evidence.json | Generated model/physical schema snapshots, probes, totals and original-file hash comparison | Synthetic/schema evidence only; no production data |
| read_only_demo.py | Eight repeatable schema/count/numeric query views | Fixed synthetic target, SQLite read-only URI and query-only mode |

Temporary files can be cleaned by the OS. Preserve an approved demo copy separately before defense if required; no copy was made outside this temporary directory in this stage.

Original C:/Projects/CampusAid/campusaid.db was opened through SQLite read-only mode for metadata only. It was never migrated or overwritten. Its SHA-256 before and after was identical:

b5e00c4e9e6a7b47acc4be5d1d404158a2a83044c040cf95a2ff1997788e5d24

### A3. Exact table and field counts

| Schema | Application tables | Application columns | Alembic table | Qualification |
| --- | --- | --- | --- | --- |
| Current SQLAlchemy models | 15 | 148 | Not an ORM application entity | Intended source inventory |
| Fresh migration test | 15 | 148 | 1 table / 1 column | Physical total: 16 tables / 149 columns |
| Original SQLite metadata | 12 | 98 | Absent | Old file, not proof of current remote DB |
| Legacy-shaped synthetic file after upgrade | 15 | 144 | 1 table / 1 column | Head reached despite four missing model columns |
| Old report dictionary | 9 | 61 listed fields | Not documented | 60 names map; support_category is absent from current code |

Per-table verified counts:

| Table | Model fields | Original local fields | Fresh migrated fields | Synthetic legacy-upgraded fields |
| --- | --- | --- | --- | --- |
| users | 10 | 7 | 10 | 7 |
| students | 7 | 7 | 7 | 7 |
| donors | 5 | 5 | 5 | 5 |
| administrators | 5 | 4 | 5 | 4 |
| fundraising_requests | 27 | 18 | 27 | 27 |
| verification_documents | 9 | 5 | 9 | 9 |
| verification_checklists | 15 | 12 | 15 | 15 |
| donation_accounts | 8 | 8 | 8 | 8 |
| donation_records | 15 | 10 | 15 | 15 |
| reports | 5 | 5 | 5 | 5 |
| notifications | 6 | 6 | 6 | 6 |
| disbursements | 15 | 11 | 15 | 15 |
| admin_invite_tokens | 8 | Table absent | 8 | 8 |
| activity_logs | 7 | Table absent | 7 | 7 |
| refresh_tokens | 6 | Table absent | 6 | 6 |

The original report's 9 logical entities are all represented, but none of its 9 table definitions matches completely. Within those mapped entities, 31 current fields are omitted; another 57 fields belong to six undocumented support tables. This is not a reason to delete support tables.

### A4. Exact differences from the original local file

Only metadata was inspected; no claim is made about existing record quality/counts or real-user identity.

| Table | Current fields missing in original local schema |
| --- | --- |
| users | account_status, suspended_at, suspension_reason |
| administrators | is_super_admin |
| fundraising_requests | support_need_description, functional_impact, requested_support_type, public_story, public_display_preference, public_consent, public_consent_at, application_status, campaign_status |
| verification_documents | storage_key, storage_resource_type, storage_format, storage_version |
| verification_checklists | disability_evidence_confirmed, support_need_confirmed, evidence_pathway |
| donation_records | proof_storage_key, proof_storage_resource_type, proof_storage_format, proof_storage_version, rejection_reason |
| disbursements | evidence_storage_key, evidence_storage_resource_type, evidence_storage_format, evidence_storage_version |
| admin_invite_tokens | Entire table absent: token_id, token, created_by_admin_id, is_used, used_by_user_id, revoked_at, expires_at, created_at |
| activity_logs | Entire table absent: log_id, admin_id, action, target_type, target_id, details, created_at |
| refresh_tokens | Entire table absent: token_id, user_id, token_hash, expires_at, revoked_at, created_at |

Additionally, the original file declares FLOAT for monetary fields now modeled as NUMERIC(12,2), verification_documents.file_path is legacy required rather than nullable, and some legacy hardship columns are required rather than nullable. Consult the physical snapshots and the baseline audit for the full prior-field comparison.

The fresh verified database matches all current column names/types/nullability/defaults and FK declarations; Alembic metadata comparison identifies one extra nonunique index, ix_disbursements_payment_reference, that migration _04 creates but the ORM omits. The comparison result is not empty and must not be labeled perfect parity.

### A5. Constraint and relationship findings

- 15 integer primary keys; 19 foreign-key declarations.
- 21 explicit model indexes; the fresh migrated DB has 22 because of the additional nonunique payout-reference index. Counts exclude SQLite internal/primary-key machinery.
- Six unique indexes: users.email, students.matric_number, administrators.staff_id, donation_records.transaction_reference, admin_invite_tokens.token and refresh_tokens.token_hash.
- No uniqueness on role-profile user_id columns, verification_checklists.request_id or disbursements.payment_reference.
- No DB CHECK/ENUM constraints for positive amounts, valid statuses, role/profile coherence, consent/story consistency or payout limits.
- Python defaults are client-side; raw SQL does not automatically get active/submitted/False/current-time defaults on the fresh path.
- SQLite PRAGMA foreign_keys was 0 on the ordinary fresh connection. Declared FK actions exist but are not automatically enforced by the current connection setup. Explicitly enabling the pragma in a test connection correctly rejected a dangling FK.
- ORM delete-orphan/cascade configuration differs from SQL ON DELETE behavior. Financial/privacy retention must be reviewed before any deletion policy change.
- VARCHAR lengths are unspecified in code. Timestamp fields are timezone-naive; current Python defaults are UTC-naive calls, not DB server clock defaults.
- Full FK actions and ORM relationships are reproduced in the Chapter 3 dictionary.

## B. Corrected Chapter 3 Design

Use docs/defense/CHAPTER3_DATABASE_DESIGN.md as the proposed replacement for the database design subsection. It documents the verified model rather than invented academic fields, and explicitly distinguishes PostgreSQL design from SQLite test behavior. All 148 fields have type, NULL rule, key constraints, ORM defaults/update behavior and purpose.

Important explanations for the defense:

1. **is_super_admin is required.** users.role remains admin; administrators.is_super_admin grants the additional server-checked authority. The legacy upgrade missing this column can break authorization/profile queries. A migration must not promote every administrator automatically.
2. **Supporting tables are real application entities.** Checklists, notifications, disbursements, invitations, activity logs and refresh tokens support implemented workflows/security. Alembic's own version table is bookkeeping.
3. **support_category is not implemented.** The report should document purpose and requested_support_type exactly; no new category column was added.
4. **Legacy does not mean safe to delete.** status, reason_for_request, supporting_statement and old file references are still read/written. parent_or_guardian_occupation is no longer a suitable new-input requirement; previous_support_received and financial_need_confirmed need policy/deprecation review.

The original Word report was not modified.

## C. Database Issues Requiring Code or Migration Review

### C1. Migration-by-migration assessment

| Revision | What it does | Verified/remaining limitation |
| --- | --- | --- |
| 20260904_01 | Imports current Base metadata and create_all; adds disability/public/consent/lifecycle fields and checklist flags; relaxes legacy hardship NULL rules | Fresh creation succeeds. Existing users/admin tables are not altered to add account/super-admin fields. History depends on mutable current models rather than an immutable initial schema. Assumes legacy columns exist. |
| 20260904_02 | Adds verification-document storage fields; makes legacy file_path nullable | Both tested paths succeed; metadata-only, not provider-side legacy asset privacy migration |
| 20260905_03 | Unconditionally maps pending/approved/rejected/completed status to two lifecycle columns | Legacy mapping reproduced. Already-modern paused/closed/changes_requested values are overwritten if this revision has not yet been recorded. Unknown/NULL legacy statuses are not comprehensively reconciled. |
| 20260906_04 | Converts monetary types, adds rejection_reason, creates nonunique payout-reference index | Tested on fresh and legacy-shaped SQLite; adds index absent from model. SQLite affinity is not PostgreSQL numeric enforcement. PostgreSQL execution untested. |
| 20260906_05 | Adds private payment/disbursement storage metadata | Tested paths succeed; does not relocate historical provider assets or prove their privacy |

A repeated normal upgrade head was a no-op on the already-current fresh DB. This does not prove every revision is safe to re-run manually or that downgrade is safe. No downgrade was executed.

### C2. Required review list — no fixes applied

| ID / priority | Issue and exact evidence | Proposed change for approval |
| --- | --- | --- |
| DB01 / HIGH, F01 | Legacy-shaped head upgrade leaves users.account_status, users.suspended_at, users.suspension_reason and administrators.is_super_admin absent; 144 rather than 148 fields | Add a forward reconciliation revision with explicit inspected prerequisites, carefully chosen account defaults and least-privilege super-admin mapping. Verify real starting schema read-only before separately authorized use. Never blindly default all admins to super-admin. |
| DB02 / HIGH, F04 | Legacy path adds NOT NULL/server defaults to public_display_preference, public_consent, application_status, campaign_status, disability_evidence_confirmed, support_need_confirmed, while fresh model path leaves them nullable/client-defaulted | Agree intended canonical constraints/defaults, inspect/backfill only in approved target, then align models and migrations. Do not automatically weaken stricter historical constraints. |
| DB03 / HIGH | Synthetic paused became active; closed became funded; changes_requested became submitted when _03 ran | Restrict any future lifecycle reconciliation to truly legacy/uninitialized states, preserve modern values, and require review of ambiguous historical completed records. Do not edit production states during this stage. |
| DB04 / HIGH | SQLite foreign_keys=0 by default; declared FKs are not ordinary runtime protection there | Review a connection-level SQLite FK-enable policy and migration compatibility. Test on new connections and populated isolated DBs before adoption. |
| DB05 / MEDIUM | Scalar profile/checklist relationships lack unique child FKs; duplicate student/checklist inserts accepted and rolled back in probes | Review unique constraints on profile user_id and checklist request_id, plus duplicate-resolution policy. Do not collapse/delete existing records automatically. |
| DB06 / HIGH (financial integrity) | Payout reference nonunique; balance check not serialized. Baseline F08 also identifies verify/reject races | Review payout unique reference constraint and common campaign-row lock/transaction strategy; handle unique conflicts clearly. Requires concurrency tests on isolated PostgreSQL before deployment. |
| DB07 / MEDIUM | Extra ix_disbursements_payment_reference exists physically but is not in ORM; autogenerate proposes remove_index | Declare the approved index in metadata or make an explicit reviewed index plan. Do not blindly apply autogenerate's drop proposal. |
| DB08 / MEDIUM | No amount/state/check constraints; negative donation and arbitrary status accepted by direct SQL in rollback-only probe | Review DB CHECKs and strict API enums/nonempty validation, preserving legitimate legacy states and SQLite/PostgreSQL compatibility. |
| DB09 / MEDIUM | .env-selected startup PostgreSQL differs from bare Alembic's SQLite fallback; relative SQLite paths depend on cwd | Document/verify an explicit environment target for both tools; consider fail-safe environment validation separately. No config edited here. |
| DB10 / MEDIUM | First revision uses current Base.metadata.create_all | Plan an immutable explicit baseline and reviewed forward upgrade strategy, especially before changing future models. Do not rewrite applied migration history casually or stamp an incompatible DB current. |
| DB11 / REVIEW, F02/F03 | Academic dictionary has invented sizes/support_category and omits 6 tables | Adopt the corrected dictionary after supervisor review; no application-column addition is needed merely to match the old prose. |
| DB12 / REVIEW | Naive timestamps, potentially sensitive cascades, legacy poverty/file fields and external-evidence metadata | Document as implemented; review timezone/retention/deprecation/provider migrations as separate controlled work. No automatic deletion. |

### C3. Legacy upgrade results and guardrails

The upgrade of the synthetic old-schema reconstruction **completed without throwing**, yet still lacked required fields. This demonstrates why successful Alembic output or a head version is not sufficient evidence.

Additional drift in that upgraded file:

- fundraising_requests.public_display_preference: NOT NULL, SQL default first_name_initial.
- fundraising_requests.public_consent: NOT NULL, SQL false default.
- fundraising_requests.application_status: NOT NULL, SQL submitted default.
- fundraising_requests.campaign_status: NOT NULL, SQL unpublished default.
- verification_checklists.disability_evidence_confirmed: NOT NULL, SQL false default.
- verification_checklists.support_need_confirmed: NOT NULL, SQL false default.

The corresponding fresh/model columns are nullable with Python defaults, not server defaults. Validate intended policy rather than copying one path unquestioningly.

Do not run current migrations against the original local or production database based on these tests. Any future migration needs target identification, schema preflight, backup/recovery plan, data-quality review, isolated PostgreSQL test and separate authorization.

## D. Defense Preparation Outcome

The fresh synthetic database provides an inspectable 15-table demonstration foundation. Member 1 can show schema metadata and safe numeric/status joins, then register a new synthetic student and submit a request through an explicitly isolated local frontend/backend.

The guide provides exact SQLite queries, PostgreSQL metadata-only equivalents, expected snapshot totals and a timed explanation. It avoids secrets/token/hash/medical/bank-value SELECTs. It must not be used to project private production records.

A browser-based form demonstration was **not executed** during this stage. The tested route calls use real schemas, ORM persistence and business handlers but bypass HTTP transport, FastAPI dependency injection, rate limits and frontend interactions.

## E. Tests Performed and Results

### E1. Safety and limitations

No packages installed. No original application/model/migration/config files edited. No original records copied, updated or deleted. No production connection, Cloudinary upload, real payment, server start, commit, push or deployment.

The temporary harness set DATABASE_URL before imports, restricted SQLAlchemy connections to scratch SQLite files and blocked socket network connections. Existing .env contents were classified without displaying values.

The original SQLite file hash was identical before/after. Existing unit tests ran against the isolated-import environment. No test validates PostgreSQL locks, concurrent financial correctness, live file access, browser accessibility or UI arithmetic.

### E2. Executed check register

“Confirmed gap” means the test successfully reproduced a defect; it is not a PASS for the application's safety. The harness reports 30 successful checks because its assertions include expected-defect characterization and one aggregate existing-suite check.

| No. | Check | Result / interpretation |
| --- | --- | --- |
| 1 | Fresh Alembic upgrade reaches head | PASS |
| 2 | Fresh database has 15 application tables | PASS |
| 3 | Fresh database has 148 application columns | PASS |
| 4 | Repeated Alembic upgrade head is a no-op | PASS |
| 5 | Legacy fixture status mapping | PASS |
| 6 | Legacy upgrade accurately characterized as incomplete | PASS |
| 7 | Unconditional lifecycle overwrite reproduced | PASS |
| 8 | Registration creates linked student and donor profiles | PASS |
| 9 | Request creation populates new privacy/lifecycle columns | PASS |
| 10 | Sequential open request rejected | PASS |
| 11 | Checklist approval activates consented campaign | PASS |
| 12 | Pending donation does not increase funds 100.00 | PASS |
| 13 | Pending donation does not increase funds 50.00 | PASS |
| 14 | Verified donations fund exactly 150.00 | PASS |
| 15 | Repeated verification rejected | PASS |
| 16 | Recorded payout closes funded campaign | PASS |
| 17 | Public serializer excludes private fields | PASS |
| 18 | Unique email enforced | PASS: IntegrityError |
| 19 | Unique matric enforced | PASS: IntegrityError |
| 20 | Unique staff ID enforced | PASS: IntegrityError |
| 21 | Unique donation reference enforced | PASS: IntegrityError |
| 22 | Required request title enforced | PASS: IntegrityError |
| 23 | FK enforced only when SQLite PRAGMA enabled | PASS: IntegrityError |
| 24 | Seeded demo has no foreign-key violations | PASS |
| 25 | Duplicate Student.user_id allowed | PASS: Gap reproduced; transaction rolled back |
| 26 | Duplicate checklist request_id allowed | PASS: Gap reproduced; transaction rolled back |
| 27 | Duplicate disbursement payment reference allowed | PASS: Gap reproduced; transaction rolled back |
| 28 | Negative amount and arbitrary state allowed by DB | PASS: Gap reproduced; transaction rolled back |
| 29 | Existing nine unit tests | PASS |
| 30 | Existing campusaid.db byte-for-byte unchanged | PASS |

Existing unit suite: **9 tests passed, 0 failures, 0 errors**. These are represented as one suite assertion above, not nine additional new integration scenarios. The 30 checks comprise 29 other checks plus that aggregate suite check.

All eight read-only query-helper views (tables, columns, foreignkeys, indexes, counts, financial, latest, links) also executed successfully against the pinned synthetic file. They returned 148 column rows, 19 FK rows and 22 explicit index rows as expected. These are additional query smoke checks, not browser tests.

Additional nonconnecting PostgreSQL compatibility check: SQLAlchemy compiled **15 CREATE TABLE statements and 21 declared-model CREATE INDEX statements** with the PostgreSQL dialect. This proves compilation only, not execution of migrations or production compatibility. The extra migration-created index is outside that 21-model-index count.

Python emitted datetime.utcnow deprecation warnings during synthetic fixture generation. The runs completed; warnings were not migration failures. Current model UTC-naive timestamps are documented rather than silently changed.

### E3. Synthetic financial snapshot

| Measure | Verified value |
| --- | --- |
| Campaign request_id | 1 |
| Target | 150.00 |
| Verified donations | 2: 100.00 and 50.00 |
| Raised total | 150.00 |
| Payout records | 1 |
| Recorded disbursed total | 150.00 |
| Final application/campaign state | approved / closed |
| Real money transferred | None |
| Real cloud evidence uploaded | None; storage keys are synthetic nonexistent references |

The workflow test used an explicitly seeded synthetic super-admin profile. Calling a handler with that object does not itself test server dependency authorization. Role guards are present in source, but a complete HTTP permission matrix remains outstanding.

### E4. Review decision

**Ready:** corrected dictionary, fresh isolated schema inventory and a reproducible synthetic route-to-database demonstration foundation.

**Not yet ready:** unqualified claims that existing migrations fully reconcile every old schema, that SQLite enforces all declared relationships by default, or that production PostgreSQL matches the dictionary.

Review DB01–DB10 before authorizing any implementation changes. Stage 1 changed documentation only within the repository; disposable test artifacts remain outside it.

