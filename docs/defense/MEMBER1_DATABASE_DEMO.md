> Preserved academic/defense material. Use the [current database reference](../database.md) and [local operation guide](../local-development.md) for current counts and commands; older examples and dated results below retain their original scope.

# Member 1 — Safe Database Demonstration Guide

> Stage 3 supersedes the schema counts below: current migration head is 20261022_08, with 15 application tables, 153 fields and 20 FKs. The Stage 2 copy below remains unchanged and must not be used to start the current application without a separately authorized copied-database upgrade. For a fresh synthetic browser/demo environment use tests/stage3_browser_fixture.py and docs/archive/2026-10/STAGE3_VERIFICATION_PRIVACY_ACCESSIBILITY.md. No existing DB has been upgraded automatically. Read-only historical Stage 2 queries remain useful for its original copy.

Prepared: 22 October 2026  
Updated for Stage 2: financial integrity migration head 20261022_07; use the new backed-up synthetic demo copy below. The original Stage 1/1B artifacts and campusaid.db are unchanged.  
Target: the **synthetic isolated SQLite database**, not C:/Projects/CampusAid/campusaid.db and not PostgreSQL selected by the existing .env.  
Aim: show that Chapter 3 matches the actual database, then show a form submission becoming linked records. Suggested time: three minutes within the team's ten-minute practical demonstration.

## 1. What to say

“CampusAid has 15 application tables and 148 fields. Alembic adds one separate version-tracking table, so a database browser can show 16 physical tables. The deployment design uses PostgreSQL; today's isolated demonstration uses SQLite. Role profiles reference users through foreign keys. Campaigns are approved, consented support requests, not a separate campaigns table. Supporting tables record checklists, notifications, disbursements, administrator invitations, activity and refresh-token lifecycle.”

Do not claim full PostgreSQL equivalence: SQLite's typing, locking and FK-enable behavior differ. Do not call a scalar ORM relationship a uniquely enforced database relationship where no unique constraint exists.

## 2. Verified demonstration files

- Database: C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/fresh_migrated_demo.sqlite3
- Before-upgrade backup: C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/before-stage2.sqlite3
- Read-only query helper: C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py
- Historical Stage 1 evidence (before corrections): C:/Users/USER/AppData/Local/Temp/campusaid-stage1-ktteyfq6/stage1_evidence.json
- Corrected dictionary: C:/Projects/CampusAid/docs/defense/CHAPTER3_DATABASE_DESIGN.md
- Verification harness: C:/Users/USER/AppData/Local/Temp/campusaid-stage1-ktteyfq6/verify_stage1.py

Current automated checks: from the repository root run `python -B tests/run_database_checks.py`. This runner creates new disposable fixtures/backups, blocks external network access and rejects non-disposable SQLAlchemy targets. It does not upgrade your existing database or the saved demo copy. Stage 2's final suite passed 47 backend tests, including the original 9 tests; 4 JavaScript regression tests also passed.

**Do not rerun the harness against existing files.** It intentionally refuses to overwrite its database targets. It is a creation/test harness, not a production migration tool. The read-only helper is safe to repeat and is pinned to the synthetic DB beside it.

No real receipt/medical files exist behind the seeded evidence keys. Do not click those fake evidence references expecting a downloadable file. The seeded financial records represent test-only administrative recording, not money moved.

## 3. Exact counts to present

| Item | Count |
| --- | --- |
| Application tables | 15 |
| Application fields | 148 |
| Alembic bookkeeping table | 1, containing 1 field |
| Physical table count including bookkeeping | 16 |
| Physical field count including bookkeeping | 149 |
| Declared foreign keys | 19 |
| Explicit current-model indexes | 22 |
| Fresh-migration explicit indexes | 22, matching the models; payout-reference index is now unique |
| Unique business/security indexes | 7 |

SQLite internal objects are not application entities. PostgreSQL sequences are not additional application tables. Show the allowlisted table-count query rather than counting every database-browser object.

## 4. Repeatable read-only checks

From a terminal, these commands read only the pinned synthetic file. They do not import the backend, load .env or open a network connection.

```powershell
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" tables
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" columns
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" foreignkeys
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" indexes
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" counts
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" financial
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" latest
python -B "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/read_only_demo.py" links
```

All eight helper views were executed successfully during Stage 1. Expected metadata results: 15 table rows totaling 148 fields, 148 column rows, 19 FK rows and 22 explicit index-column rows. The helper opens SQLite with mode=ro and PRAGMA query_only=ON.

The tables view prints APPLICATION_TABLES 15 APPLICATION_COLUMNS 148. The financial view for seeded request 1 shows approved/closed, target 150, raised 150, verified_total 150, disbursed_total 150 and balance 0.

### Initial synthetic record counts

These are test-fixture record counts, NOT schema/table counts and NOT production statistics. Logging in or using forms will change them.

| Table | Initial rows |
| --- | --- |
| users | 3 |
| students | 1 |
| donors | 1 |
| administrators | 1 |
| fundraising_requests | 1 |
| verification_documents | 1 |
| verification_checklists | 1 |
| donation_accounts | 1 |
| donation_records | 2 |
| reports | 1 |
| notifications | 7 |
| disbursements | 1 |
| admin_invite_tokens | 1 |
| activity_logs | 4 |
| refresh_tokens | 1 |

## 5. Optional isolated local website setup for the rehearsal

These commands are provided for the member to run later. **No server was started in Stage 1.** Existing backend dependencies must already be installed; do not install anything automatically. Use dedicated terminals. The temporary path must still exist.

### Backend terminal

```powershell
Set-Location "C:/Projects/CampusAid"
$demoDatabase = "C:/Users/USER/AppData/Local/Temp/campusaid-stage2-demo-5i9mq_f_/fresh_migrated_demo.sqlite3"
if (-not (Test-Path -LiteralPath $demoDatabase -PathType Leaf)) {
    throw "Synthetic database missing. Stop; do not substitute campusaid.db."
}
if (Get-NetTCPConnection -LocalPort 8017 -State Listen -ErrorAction SilentlyContinue) {
    throw "Port 8017 is in use. Stop and identify the process."
}
$env:DATABASE_URL = "sqlite:///$demoDatabase"
$env:ENVIRONMENT = "development"
$env:FRONTEND_URL = "http://127.0.0.1:5177"
$env:JWT_SECRET_KEY = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
$env:CLOUDINARY_CLOUD_NAME = ""
$env:CLOUDINARY_API_KEY = ""
$env:CLOUDINARY_API_SECRET = ""
python -B -m uvicorn backend.main:app --host 127.0.0.1 --port 8017
```

The explicit DATABASE_URL wins over normal load_dotenv behavior. JWT secret stays in the process and must not be printed. Cloudinary values are blank deliberately: this local schema demo must not upload to a real account. Do not call file-upload features in this setup. Stop with Ctrl+C and close this terminal afterward to discard its environment overrides.

Do not run alembic upgrade head as a casual setup step; the synthetic DB is already migrated. Never remove the override while this server is being used.

### Frontend terminal

```powershell
Set-Location "C:/Projects/CampusAid/frontend"
$env:VITE_API_URL = "http://127.0.0.1:8017"
$env:VITE_FRONTEND_URL = "http://127.0.0.1:5177"
npm run dev -- --host 127.0.0.1 --port 5177 --strictPort
```

Use a separate private browser window at http://127.0.0.1:5177. Confirm the browser's requests go to **127.0.0.1:8017**, never the Render URL. The API root alone does not show the DB target, so retain the verified launch terminal and the helper's pinned path as target evidence. An unavailable local API is a stop condition, not a reason to change to production.

Registration/request form behavior in this exact browser setup still needs rehearsal; it was not browser-tested in Stage 1.

## 6. Safe form-to-table demonstration

1. Run the helper tables view and open the corrected dictionary beside it. Point out the matching count, request fields, Platform Administrator privilege flag (is_super_admin) and support tables.
2. Run counts/latest before the form operation to establish a baseline.
3. Register a **new** clearly synthetic student through the local form. Use a demo email such as member1.demo@example.com, a unique demo matriculation number, dummy telephone and a password chosen privately. Do not reuse a real password or display it.
4. Explain that registration creates users and students. A login also creates refresh-token metadata; do not SELECT the token/hash value.
5. Submit a request titled “SYNTHETIC DEFENSE REQUEST”. Select actual available purpose/support options, use an amount such as 2000.00 and medium urgency. Use clearly dummy explanatory text at least 20 characters long for need, impact and public story. Example: “Synthetic demonstration text only; no real student or medical information is included.”
6. Choose anonymous public display and tick consent for this synthetic story. Leave all optional banking fields blank.
7. After submission, show counts, latest and links again. The new request should be submitted/unpublished with consent recorded, amount_raised still zero and no evidence attached.
8. Explain that the application is saved **before** uploads and approval. Finish & Done is not proof that evidence was checked; do not claim a zero-evidence request is approved.
9. Show the pre-seeded numeric financial view for request 1 only if time allows. It demonstrates linked records and arithmetic, not a live bank payment.

Do not add real medical diagnoses or photographs. Do not alter the original DB to simplify the demo. If a form fails, retain the error for review; do not run unreviewed migration/reset commands.

### Three-minute timing

| Time | Action |
| --- | --- |
| 0:00–0:35 | Show 15/148 inventory and Alembic distinction |
| 0:35–1:05 | Show selected fields/keys, role profiles and privacy-related support tables |
| 1:05–2:15 | Submit prepared synthetic registration/request, with credentials kept private |
| 2:15–2:50 | Refresh read-only linked numeric/status rows and counts |
| 2:50–3:00 | State manual-payment/privacy boundaries and hand over |

Prepare the form in rehearsal rather than typing a long explanation on stage. Do not submit it before the “before” snapshot if claiming to demonstrate an actual new insert.

## 7. Exact SQLite SQL

Use a read-only database-browser connection to the pinned synthetic file, or the provided helper. Confirm target before queries:

```sql
PRAGMA database_list;
PRAGMA query_only = ON;
SELECT version_num FROM alembic_version;
```

Expected revision: 20261022_07. A head revision alone does not prove schema completeness; Stage 1B also compared the physical schema against metadata, including server defaults.

### 7.1 Application tables and field counts

```sql
WITH application_tables(table_name) AS (VALUES
    ('users'),
    ('students'),
    ('donors'),
    ('administrators'),
    ('fundraising_requests'),
    ('verification_documents'),
    ('verification_checklists'),
    ('donation_accounts'),
    ('donation_records'),
    ('reports'),
    ('notifications'),
    ('disbursements'),
    ('admin_invite_tokens'),
    ('activity_logs'),
    ('refresh_tokens')
)
SELECT m.name AS table_name, COUNT(p.cid) AS field_count
FROM sqlite_schema AS m
JOIN application_tables AS a ON a.table_name = m.name
JOIN pragma_table_info(m.name) AS p
WHERE m.type = 'table'
GROUP BY m.name
ORDER BY m.name;
```

Count returned rows = 15; sum field_count = 148. If fewer rows appear, stop and identify the missing tables.

### 7.2 All field types, nullability, SQL defaults and primary keys

```sql
WITH application_tables(table_name) AS (VALUES
    ('users'),
    ('students'),
    ('donors'),
    ('administrators'),
    ('fundraising_requests'),
    ('verification_documents'),
    ('verification_checklists'),
    ('donation_accounts'),
    ('donation_records'),
    ('reports'),
    ('notifications'),
    ('disbursements'),
    ('admin_invite_tokens'),
    ('activity_logs'),
    ('refresh_tokens')
)
SELECT m.name AS table_name, p.cid + 1 AS ordinal_position,
       p.name AS field_name, p.type AS declared_type,
       CASE WHEN p.pk = 1 OR p."notnull" = 1 THEN 'NO' ELSE 'YES' END AS nullable,
       p.dflt_value AS sql_default, p.pk AS primary_key
FROM sqlite_schema AS m
JOIN application_tables AS a ON a.table_name = m.name
JOIN pragma_table_info(m.name) AS p
WHERE m.type = 'table'
ORDER BY m.name, p.cid;
```

SQL defaults here do not show Python-side defaults. Compare the corrected dictionary; do not conclude that a missing SQL DEFAULT means the ORM supplies no default.

### 7.3 Relationship and index inspection

For a focused, readable presentation:

```sql
PRAGMA foreign_key_list(fundraising_requests);
PRAGMA foreign_key_list(donation_records);
PRAGMA foreign_key_list(disbursements);
PRAGMA index_list(users);
PRAGMA index_list(students);
PRAGMA index_list(verification_checklists);
PRAGMA index_list(disbursements);
```

The helper foreignkeys/indexes views expand this to all 15 tables using table-valued PRAGMA queries. The payout-reference index is now unique; conflicting historical references block the migration. Application/SQLAlchemy test connections now enable foreign keys. A standalone SQLite browser or read-only helper has its own connection settings; PRAGMA foreign_keys is connection-specific.

### 7.4 Numeric-only financial reconciliation

The independent aggregates below avoid the fan-out/double-counting caused by directly joining multiple donations to multiple payouts and summing both.

```sql
WITH verified AS (
  SELECT request_id, SUM(amount) AS verified_total
  FROM donation_records WHERE verification_status = 'verified'
  GROUP BY request_id
), paid AS (
  SELECT request_id, SUM(amount_disbursed) AS disbursed_total
  FROM disbursements WHERE disbursement_status = 'disbursed'
  GROUP BY request_id
)
SELECT r.request_id, r.application_status, r.campaign_status,
       r.amount_needed, r.amount_raised,
       COALESCE(v.verified_total, 0) AS verified_total,
       COALESCE(p.disbursed_total, 0) AS disbursed_total,
       r.amount_raised - COALESCE(p.disbursed_total, 0) AS recorded_balance
FROM fundraising_requests AS r
LEFT JOIN verified AS v ON v.request_id = r.request_id
LEFT JOIN paid AS p ON p.request_id = r.request_id
WHERE r.request_id = 1;
```

Initial expected result: request 1, approved/closed, 150 target, 150 raised, 150 verified, 150 paid, 0 recorded balance.

### 7.5 Safe linked records and latest submission

```sql
SELECT r.request_id, s.student_id, u.user_id, r.application_status,
       r.campaign_status, r.amount_needed
FROM fundraising_requests AS r
JOIN students AS s ON s.student_id = r.student_id
JOIN users AS u ON u.user_id = s.user_id
ORDER BY r.request_id;

SELECT r.request_id, r.student_id, r.application_status, r.campaign_status,
       r.amount_needed, r.public_consent, r.date_submitted,
       COUNT(d.document_id) AS attached_document_count
FROM fundraising_requests AS r
LEFT JOIN verification_documents AS d ON d.request_id = r.request_id
WHERE r.request_id = (SELECT MAX(request_id) FROM fundraising_requests)
GROUP BY r.request_id, r.student_id, r.application_status, r.campaign_status,
         r.amount_needed, r.public_consent, r.date_submitted;
```

These do not select personal names, emails, phone numbers, medical statements, bank values, passwords, token strings or token hashes. Do not replace them with SELECT * on users/requests/documents/token tables.

## 8. PostgreSQL Metadata Queries — Only for a Separately Approved Target

These are not run in Stage 1. They are supplied for an isolated/local PostgreSQL rehearsal or a separately authorized schema-only check. Do not connect to production merely to complete the guide. The SQLite demo is not evidence these queries have executed successfully on the deployed system.

```sql
BEGIN TRANSACTION READ ONLY;

WITH application_tables(table_name) AS (
  VALUES
    ('users'),
    ('students'),
    ('donors'),
    ('administrators'),
    ('fundraising_requests'),
    ('verification_documents'),
    ('verification_checklists'),
    ('donation_accounts'),
    ('donation_records'),
    ('reports'),
    ('notifications'),
    ('disbursements'),
    ('admin_invite_tokens'),
    ('activity_logs'),
    ('refresh_tokens')
)
SELECT c.table_name, COUNT(*) AS field_count
FROM information_schema.columns AS c
JOIN application_tables AS a ON a.table_name = c.table_name
WHERE c.table_schema = 'public'
GROUP BY c.table_name
ORDER BY c.table_name;

WITH application_tables(table_name) AS (
  VALUES
    ('users'),
    ('students'),
    ('donors'),
    ('administrators'),
    ('fundraising_requests'),
    ('verification_documents'),
    ('verification_checklists'),
    ('donation_accounts'),
    ('donation_records'),
    ('reports'),
    ('notifications'),
    ('disbursements'),
    ('admin_invite_tokens'),
    ('activity_logs'),
    ('refresh_tokens')
)
SELECT c.table_name, c.column_name, c.data_type, c.udt_name,
       c.character_maximum_length, c.numeric_precision, c.numeric_scale,
       c.is_nullable, c.column_default
FROM information_schema.columns AS c
JOIN application_tables AS a ON a.table_name = c.table_name
WHERE c.table_schema = 'public'
ORDER BY c.table_name, c.ordinal_position;

WITH application_tables(table_name) AS (
  VALUES
    ('users'),
    ('students'),
    ('donors'),
    ('administrators'),
    ('fundraising_requests'),
    ('verification_documents'),
    ('verification_checklists'),
    ('donation_accounts'),
    ('donation_records'),
    ('reports'),
    ('notifications'),
    ('disbursements'),
    ('admin_invite_tokens'),
    ('activity_logs'),
    ('refresh_tokens')
)
SELECT tc.table_name, tc.constraint_name, pg_get_constraintdef(pc.oid) AS definition
FROM information_schema.table_constraints AS tc
JOIN application_tables AS a ON a.table_name = tc.table_name
JOIN pg_namespace AS ns ON ns.nspname = tc.constraint_schema
JOIN pg_class AS rel ON rel.relname = tc.table_name AND rel.relnamespace = ns.oid
JOIN pg_constraint AS pc
  ON pc.conname = tc.constraint_name AND pc.conrelid = rel.oid
WHERE tc.table_schema = 'public'
  AND tc.constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY', 'UNIQUE')
ORDER BY tc.table_name, tc.constraint_type, tc.constraint_name;

WITH application_tables(table_name) AS (
  VALUES
    ('users'),
    ('students'),
    ('donors'),
    ('administrators'),
    ('fundraising_requests'),
    ('verification_documents'),
    ('verification_checklists'),
    ('donation_accounts'),
    ('donation_records'),
    ('reports'),
    ('notifications'),
    ('disbursements'),
    ('admin_invite_tokens'),
    ('activity_logs'),
    ('refresh_tokens')
)
SELECT i.tablename, i.indexname, i.indexdef
FROM pg_indexes AS i
JOIN application_tables AS a ON a.table_name = i.tablename
WHERE i.schemaname = 'public'
ORDER BY i.tablename, i.indexname;

ROLLBACK;
```

PostgreSQL includes primary-key indexes in pg_indexes, whereas the 22 explicit-index counts above exclude implicit PK machinery. Do not compare those totals without classifying them. If the application uses a different schema, replace public only after verifying that isolated target, not by guessing.

## 9. Questions the examiner may ask

- **Why 15 instead of 9?** The old report omitted six implemented support/security entities. The corrected dictionary now includes them; removing tables would break legitimate workflows.
- **Why no support_category?** It is not in code. purpose and requested_support_type are the actual current fields; no category lookup table is implemented.
- **What makes someone a Platform Administrator?** An admin profile's existing is_super_admin flag checked on the server; its name remains for compatibility. It is not a self-selected public role.
- **Does a verified donation mean the app moved money?** No. Payment is external; an admin verifies evidence and the application records amounts/statuses.
- **Are all constraints enforced?** No. Payout-reference uniqueness and SQLite application FK enforcement now work, but profile/checklist uniqueness and broader domain CHECKs remain deferred.
- **Does “Alembic head” prove correctness?** No. Stage 1 exposed that defect; Stage 1B now tests both the revision and the full schema/constraints.
- **Are the files in the SQL database?** No. SQL stores provider references/metadata. The demo references are fake and no medical file was uploaded.
- **Does this prove production matches?** No. Production was deliberately not accessed.
- **Why do some SQL defaults look blank?** Most defaults remain Python-side. Six privacy/lifecycle fields now consistently have explicit SQL defaults and NOT NULL on fresh and upgraded schemas.

## 10. Before defense

Obtain approval for the remaining migration/integrity fixes, reconcile the final chosen DB against the dictionary again, and rehearse the actual browser form path. Confirm the approved database engine disclosure with the supervisor. Preserve safe demo artifacts because temporary directories may be cleaned. Close demo servers afterward; do not commit database files, credentials or test tokens.

