> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# CampusAid: isolated Neon development and production readiness

Status: **development database creation/identity confirmation pending**. No Neon connection, production query, production migration, database provisioning, original-database mutation, deployment or Git publication was performed. User selected a separate empty Neon development project and expressly prohibited inspecting the existing Neon target, including read-only inspection.

## What was selected before this correction

`backend/main.py` called generic `load_dotenv()`, loading the root `.env`. That file selects a remote Neon PostgreSQL target; no DEV_DATABASE_URL is configured. The environment label defaults to development, but that label previously affected CORS/security behavior rather than database selection. Consequently a local server could use the existing remote database. Credentials/connection strings were inspected only internally for configuration classification, never printed; no database connection was made.

The supplied log proves that the selected PostgreSQL schema cannot find `support_request_drafts`. It does not establish that only one table or revision is missing. The exact existing Neon revision/schema gap remains **unverified by instruction**. Do not stamp head or create one table manually to hide that uncertainty.

## Changes made

- `backend/environment.py`: centralized environment/file/URL selection. Local development/test uses the ignored environment-specific file and requires DEV_DATABASE_URL for PostgreSQL. Generic DATABASE_URL cannot silently select live data locally. A narrowly guarded exception preserves the pre-existing disposable SQLite regression/rehearsal runners under temporary `campusaid-stage1b-*` folders; this is not a normal development fallback.
- Production uses explicit ENVIRONMENT=production and DATABASE_URL; DEV_DATABASE_URL is not selected. Local startup never loads root production `.env` into the process. Root DATABASE_URL is read internally only as a comparison reference to reject accidental reuse, including changed credentials and Neon pooled/unpooled hostname aliases.
- `backend/main.py` no longer loads root `.env` before database selection. `backend/database.py` uses the resolver. No startup migration or create_all was added.
- `migrations/env.py` resolves the configured target **for each Alembic invocation**, not a cached first-import URL. Password percent characters are escaped only for ConfigParser, without logging credentials. This fixes the regression found during the first test run.
- `alembic.ini` has no fallback targeting the original campusaid.db. Missing development configuration fails before a database connection.
- Backend `.env.development.example` and frontend `frontend/.env.development.example` are separate templates. Root `.env.example` is clearly labelled a production-server example, not local setup.
- Actual `.env`, frontend `.env.local`, original database and original academic report remain unchanged. No new packages were installed.

## Models and migration inventory

Source metadata has **18 application tables, 188 fields and 29 foreign keys**, excluding Alembic's version table. These counts were verified without connecting to any database. Fresh/legacy disposable SQLite regressions validate the corresponding migrated schema; PostgreSQL execution remains pending.

All nine revision IDs form one continuous chain, one base and one head, no missing parent:

`20260904_01 → 20260904_02 → 20260905_03 → 20260906_04 → 20260906_05 → 20261022_06 → 20261022_07 → 20261022_08 → 20261022_09`.

Relevant forward revisions:

| Revision | Reviewed purpose / compatibility concern |
|---|---|
| 06 | Adds missing users.account_status, suspended_at, suspension_reason and administrators.is_super_admin; preserves modern lifecycles; checks required pre-existing tables/keys and refuses unsupported schemas. |
| 07 | Requires unique disbursement references; refuses duplicate, blank, NULL or padded historical values rather than deleting/renaming financial records. |
| 08 | Adds verification basis/reference and privileged authorization metadata; historical authorization is not invented. |
| 09 | Adds server drafts, private enquiries/messages, notification link and fulfillment/provider-payment fields; historical unknowns remain NULL. |

Revision 09 and current models agree on:

- `support_request_drafts`: student_id, payload, request_id, revision, updated_at, submitted_at.
- `enquiries`: enquiry_id, enquiry_type, donation_id, request_id, owner_id, status, resolution, created_at, updated_at.
- `enquiry_messages`: message_id, enquiry_id, sender_id, message, client_key, created_at, storage_key, storage_resource_type, storage_format, storage_version.
- `fundraising_requests` additions: fulfillment_status, fulfillment_note, fulfilled_at, fulfilled_by.
- `notifications` addition: enquiry_id.
- `disbursements` additions: approved_purpose, payment_reason, recipient_verification, recipient_confirmed_at, policy_version.

The earlier bootstrap migration imports current model metadata; therefore a brand-new head upgrade alone is not proof of an old-schema upgrade. Existing regressions separately exercise frozen old-schema fixtures and forward corrections. PostgreSQL-specific legacy upgrade, locking, constraint/type behavior still require a dedicated development test after provisioning.

## Your next steps: create a genuinely empty development project

Prefer a **new Neon project**, not an ordinary child branch of the existing CampusAid production project. Normal branches include source data; do not clone, restore, import, dump or branch production records. Schema-only branching exists, but the current requirement is complete separation without accessing production, so use a new project.

1. Go to the Neon Console's project list. Do not open the existing CampusAid production database or SQL editor.
2. Select **New Project**. Name it `CampusAid Development` (or another unmistakably development-only name).
3. Choose the intended region and PostgreSQL version. If the production version is already known, match it; do not inspect production on our behalf. Check the resource/plan selection before accepting any paid provision.
4. Keep only Postgres enabled; CampusAid does not require new Neon Auth, object-storage, functions or gateway services for this setup. Create the project without loading a sample dataset or importing anything.
5. Neon normally names a new Console project's initial branch `production` and database `neondb`. This name does **not** make the new isolated project the existing live database. You may rename that new branch `development` for clarity, but never rename or alter the existing production project. Record the new project's name/ID and branch locally for verification.
6. In **this new project only**, open **Connect**. Select its new branch, compute, database and role. Turn **Connection pooling off** for the direct migration connection. Retain SSL parameters. Copy the connection privately; never paste it into chat, screenshots or frontend files. Do not copy a shell command or `psql` wrapper, only the URL into the backend variable.

Official references: [Neon project creation/default resources](https://neon.com/docs/manage/projects), [connection details](https://github.com/neondatabase/website/blob/main/content/faqs/find-database-connection-string-url.md), [branch data behavior](https://neon.com/docs/get-started-with-neon/workflow-primer), [direct connections for migrations](https://github.com/neondatabase/website/blob/main/content/docs/get-started/connect-neon.md).

## Configure the private backend file

In C:/Projects/CampusAid, copy `.env.development.example` to **`.env.development.local`**. This actual file is Git-ignored.

- ENVIRONMENT: development.
- DEV_DATABASE_URL: paste the new development project's **direct** PostgreSQL URL privately. The template contains loopback placeholders; replace the whole placeholder value with the new development connection. Do not use the production URL.
- JWT_SECRET_KEY: use a new random development-only secret; never reuse the production signing key.
- FRONTEND_URL: http://127.0.0.1:5174.
- Keep cloud-storage credentials blank until a separate test-storage environment is explicitly approved. No real medical evidence is needed for synthetic rehearsal.

Leave root `.env` and deployed server settings unchanged. Do not add DATABASE_URL to the new development file. In the local terminal, ensure there is no stale DEV_DATABASE_URL/JWT/FRONTEND_URL overriding the file; process variables take priority. Do not print the environment to diagnose this. Production is a separate deployed server with ENVIRONMENT=production, DATABASE_URL and its own secrets.

## Configure the frontend

Copy `frontend/.env.development.example` to **`frontend/.env.development.local`**. It is Git-ignored and contains only public local addresses:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
VITE_FRONTEND_URL=http://127.0.0.1:5174
```

Never put DEV_DATABASE_URL, DATABASE_URL, signing keys or cloud secrets in a VITE variable or frontend file. Vite's development-specific file overrides a generic `.env.local`, but process-level VITE_API_URL still takes priority; use a clean local terminal. Production Vercel/hosting settings retain the deployed API address and no database credentials. Restart Vite after any environment change.

## Stop here before migrations

Tell the assistant: **“The separate empty Neon development project is created and DEV_DATABASE_URL is configured locally.”** You may provide its non-secret project/branch name to help identify it; do not send the URL/password. No migration command should be run yet.

Next authorized steps, against the development target only:

1. Parse/compare target identities locally without printing secrets or contacting production; confirm the connection belongs to the new project/branch selected above.
2. Connect to development in a read-only, timeout-bounded transaction; inspect only schema metadata, current database/schema, user-table inventory and Alembic revision. Ensure there are no application records/previous tables unexpectedly inherited. If unexpected data/schema appears, stop rather than clear it.
3. Record an empty-state baseline and a development backup/restore point, then apply the reviewed chain to development only. Do not connect to production to compare.
4. Verify 18 application tables, 188 fields, 29 FKs, head 09, exact types/nullability/keys/defaults and no model drift. Test a backed-up isolated PostgreSQL legacy fixture separately rather than destructively changing the working demo DB.
5. Seed synthetic Student, Donor and Administrator accounts; exercise real PostgreSQL donation/payout locking and references, provider-only payments/evidence recovery, four-step draft/submit, institutional verification, consent, private enquiries, notifications and authorization. Private storage remains mocked unless separate test storage is authorized.
6. Restart only the relevant local servers (do not kill unrelated processes). Intended backend command from repo root after verification/migration:

```powershell
$env:ENVIRONMENT = "development"
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

In a separate terminal under frontend, after confirming no stale process-level API override:

```powershell
npm run dev -- --mode development --host 127.0.0.1 --port 5174 --strictPort
```

Planned review URL: **http://127.0.0.1:5174**. This is not yet verified against development PostgreSQL. Do not mistake the earlier SQLite-only rehearsal on 5178/8018 for this new target.

## Production migration readiness — plan only

Production remains untouched; its exact head/table differences are not inspected or certified.

- Obtain explicit production inspection/migration authorization separately. Review the actual deployed commit, migration head, schema/search_path and pending chain; schema absence may reflect missing migration, partial drift or wrong database/schema. Never stamp a missing schema as current.
- Take a recoverable database backup/Neon recovery point before migration and demonstrate restore into a separate secure recovery environment. Include schema, constraints, sequences and financial/verification records; restrict access and protect the backup. Do not copy real records into this synthetic development environment.
- Reconcile duplicate/blank/padded payout references, existing key/FK/orphan issues, unknown lifecycle values, money precision/overflow, NULL/default compatibility and any manually modified schemas. Do not silently alter legitimate records to pass checks.
- Rehearse the same chain/version on approved PostgreSQL test fixtures, including old-stamped databases. Confirm DDL locking/timeouts, pg_dump/server version compatibility, direct migration connection, connection pooling behavior and Neon recovery retention/limits. No production concurrency certification is claimed from SQLite tests.
- Separate schema rollout and app release. Keep old columns and nullable new metadata; do not infer historical institutional verification, consent, recipient checks or delivery. Preserve is_super_admin as an internal Administrator permission flag.
- Revisions 06–09 contain intentional forward-only/data-preservation protections. Do not run destructive downgrade. Prefer a reviewed application rollback retaining additive schema if compatible; otherwise restore the verified backup to a recovery target and account for every post-backup legitimate transaction before switching. Never overwrite live financial history casually.
- After an authorized future rollout, verify schema/head, read/write/authorization smoke tests and funding/payment invariants. No automatic transfers occur.

## Verification status

Configuration selection tests: six passed, including no-secret error messages, production-target rejection, alias handling and explicit production selection. The full isolated backend run passed 94 tests in 209.241 seconds, zero failures/errors (it includes five of those configuration cases; the later pooled-alias case passed in the six-case focused run). Frontend tests: 23 passed. All backend regression connections are network-blocked disposable SQLite, not PostgreSQL or Neon. Original campusaid.db SHA256 remained B5E00C4E9E6A7B47ACC4BE5D1D404158A2A83044C040CF95A2FF1997788E5D24.

Initial corrected-configuration run exposed a cached Alembic target regression; it was fixed by resolving each invocation independently. No failed run touched the original database. Current missing prerequisite: the user-created empty Neon development project and confirmed DEV_DATABASE_URL. PostgreSQL migrations, live development startup and end-to-end PostgreSQL scenarios are pending, not passed.

Frontend build passed (existing approximately 700 kB main-chunk warning); lint completed with warnings and no errors. Git whitespace check passed with existing line-ending normalization warnings. No production access, package installation, commit, merge, push or deployment occurred.
