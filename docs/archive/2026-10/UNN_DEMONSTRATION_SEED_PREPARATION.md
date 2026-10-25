> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# UNN demonstration seeding — preparation checkpoint

Date: 24 October 2026

**Historical preparation checkpoint:** the blocker described below was later
resolved. The restored backup was independently verified and the additive seed
completed. See `docs/defense/UNN_DEMONSTRATION_DATASET.md` for actual counts, financial
reconciliation, credential location and post-seed verification results.

## Result

Seeding is paused before any record insertion. The local target and backup archive
were verified, but recovery has not yet been demonstrated by restoring the archive
into an isolated database. No demonstration credentials have been generated.

## Completed checks

- Target confirmed as `127.0.0.1:5432/campusaid_dev`, using the restricted
  `campusaid_dev_app` role and PostgreSQL 18.6.
- Alembic revision: `20261022_09`.
- Schema inventory: 18 application tables, 188 fields and 29 foreign keys; no model
  drift reported by the local verification script.
- Jeremy Myers exists and request #5 exists; neither was modified.
- Existing initial rehearsal script is unsuitable for this populated database:
  do not rerun it as a general-purpose seeder.
- Latest application defect verification reports 110 backend and 34 frontend
  tests passing. Those suites were not rerun as part of backup preparation.
- Faculty/department combinations were checked against UNN's official directory:
  <https://www.unn.edu.ng/departments/>. These academic names do not imply UNN
  endorsement, verification of fictional people, or genuine institutional evidence.

## Backup

Protected local archive:

`.local-defense/backups/before-unn-seed-20261024-111348.dump`

Companion `.manifest.txt` records the SHA-256 checksum and verification result.
`pg_restore --list` successfully enumerated the archive and required table data.
This checks archive readability, not successful database recovery.

The development role has neither superuser nor database-creation permission.
Keep those restrictions. Do not restore this archive over `campusaid_dev`.

## Required local recovery rehearsal

1. In pgAdmin, connect to the already installed local PostgreSQL server using the
   existing PostgreSQL administrator account. Enter its password only in pgAdmin.
2. Confirm server host `127.0.0.1` and port `5432`.
3. Create a separate empty database named `campusaid_restore_check`, owned by
   `postgres`. Do not rename, drop or modify `campusaid_dev`.
4. Right-click **campusaid_restore_check**, choose **Restore**, select the archive
   above, and leave destructive clean/drop options disabled. Do not select any
   production connection. Keep the original archive.
5. Confirm the restore completes successfully. In this restored database's Query
   Tool, run the following metadata/count-only checks:

```sql
SELECT current_database(), host(inet_server_addr()), inet_server_port();
SELECT version_num FROM alembic_version;
SELECT count(*) AS jeremy_matches FROM users WHERE full_name = 'Jeremy Myers';
SELECT count(*) AS preserved_request_5
FROM fundraising_requests WHERE request_id = 5;
SELECT count(*) AS application_tables
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
  AND table_name <> 'alembic_version';
```

Expected identity: `campusaid_restore_check` on the local server; revision
`20261022_09`; Jeremy and request #5 counts each 1; application-table count 18.
These checks are not a substitute for comparing full per-table source/restore
counts and constraint inventories before approving seed writes.

## Remaining work — not claimed complete

- Verify isolated restore counts and constraints against the source.
- Implement and dry-run the complete idempotent fictional dataset and seeder.
- Validate the full seed plan before writes, then insert through existing
  authorized verification, consent and financial workflows.
- Verify balances, visibility, enquiries, private-file access, roles, exports and
  a no-duplicate rerun.

Inserted records in every application table: **0**.
No schema changes, production access, Git operations or deployment were performed.

## Recovery policy

Keep the pre-seed archive. If later recovery is required, restore into a separate
local database, verify it, and review the target switch explicitly. Do not use a
blind destructive restore or deletion of financial history as rollback.
