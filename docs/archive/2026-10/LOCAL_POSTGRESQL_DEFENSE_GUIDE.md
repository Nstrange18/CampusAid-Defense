> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Local PostgreSQL defense setup — verified handoff

## Current status (supersedes the earlier preparation notes below)

Local PostgreSQL 18.6 provisioning and migrations are complete. Verified target: loopback port 5432, database `campusaid_dev`, restricted non-superuser role `campusaid_dev_app`. Actual schema: **18 application tables, 188 fields, 29 foreign keys, 18 primary keys**, Alembic head `20261022_09`, zero model drift. The nineteenth table is Alembic bookkeeping.

Currently running frontend: http://127.0.0.1:5179 ; API: http://127.0.0.1:8019/docs . Existing ports 8000/5174 were left untouched. Do not start duplicate servers.

For future starts, ensure the PostgreSQL Windows service is running. From C:/Projects/CampusAid, open two PowerShell terminals and run respectively:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_backend.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_frontend.ps1
```

Ctrl+C stops each server in its own terminal. Never blindly terminate occupied ports. Startup does not migrate or seed. Backend access logs are disabled to avoid recording temporary private download tickets.

### Credentials and walkthrough

Open `.local-defense/demo-access.txt` privately on your computer for generated synthetic credentials. Do not paste passwords into chat. Sign in as `student.demo@example.com` and continue its partial draft through details, student-status plus one disability-evidence alternative, public story/explicit consent, and final review/submission. Use harmless synthetic PDFs only. Submission does not automatically publish a campaign.

`admin.demo@example.com` has privileged administrator permissions; `reviewer.demo@example.com` is a standard administrator. `support.demo@example.com` demonstrates funded provider-payment/delivery records; `institution.demo@example.com` demonstrates an institutional evidence alternative and consent-blocked publication. `donor.demo@example.com` demonstrates donations/enquiries/notifications. `outsider.demo@example.com` supports access-denial checks. Academic actors remain Student, Donor, Administrator.

### pgAdmin and Member 1

Refresh the existing LOCAL server's Databases → campusaid_dev → Schemas → public → Tables. Open Query Tool on campusaid_dev and load `docs/defense/MEMBER1_POSTGRES_DEMO.sql`. Queries are read-only; schema counts are exact, per-table pg_stat row counts are explicitly estimates. Use SELECT count(*) against a verified table for exact record counts. Refresh View First 100 Rows after submitting a new synthetic request; do not edit rows.

Suggested three-minute demonstration: 30 seconds for identity/schema counts; 45 seconds for columns/foreign keys; one minute continuing a synthetic request and refreshing saved records; 45 seconds explaining verified-only funding and linked institution-managed provider payments. Payment recording is not proof of independent settlement. Avoid projecting hashes, environment files or credentials.

### Tests and storage

Backend isolated regression suite: **102 passed**. Frontend: **23 passed**, build passed, lint warnings/no errors (large bundle warning remains). Actual PostgreSQL/HTTP synthetic rehearsal: **nine groups passed**, covering login/draft recovery, four-step persistence/evidence OR logic, final submission, actual authenticated private-file bytes with outsider/anonymous/expired denial, institutional alternative permissions/consent, exact donation totals/repeated verification, enquiries/notifications, concurrent payouts/overspend/provider restrictions/receipt retry, CSV contents/reports/activity logs.

Private results: `.local-defense/rehearsal-results.json`; complete schema inventory: `.local-defense/postgres-schema-inventory.json`. Fresh PostgreSQL upgrade passed; historical-schema fixtures passed isolated regression tests, not a copied production PostgreSQL database.

Local evidence is implemented in `.local-defense/evidence`, outside public frontend files. Upload validation, opaque names, path checks and authenticated per-record downloads with expiring tickets are enforced. Provider mismatch fails closed. Local storage is rejected in production. Production Cloudinary behavior remains separate.

### Offline/manual acceptance still required

Development frontend/API/database/storage all target local services. Offline mode disables Spline in favor of a local emblem; external Google Fonts links were removed with system-font fallback. Physical disconnected operation has **not** been verified. Disconnect internet yourself, cold-start/reload, sign in, save/resume/upload/submit, exchange enquiries, inspect notifications/reports and refresh pgAdmin. Reconnect afterward. No machine-wide network changes were made.

Browser CSV saving, complete interactive four-step browser testing on this PostgreSQL target, pgAdmin UI inspection, responsive layouts and screen-reader behavior remain manual checks. HTTP CSV contents passed, not the browser download UI. Export CSV manually and compare downloaded headers/totals to the report. Do not describe these outstanding checks as passed.

### Separation, backup and production readiness

Ignored `.env.development.local` uses DEV_DATABASE_URL; ignored frontend development settings use the local API/offline flag. Missing development configuration and remote PostgreSQL hosts fail safely. Production remains explicitly separate. Never copy production credentials into development or rerun provisioning blindly.

Backups exist under `.local-defense/backups`, made before migrations/rehearsal. Preserve evidence/configuration separately: SQL dumps do not contain file bytes. Restore only into a separately verified recovery database, not blindly over working data. `python scripts/verify_local_postgres.py` is a guarded read-only schema check; --migrate is not a startup command.

Production requires separate explicit approval, identity/revision inspection, restorable backup/snapshot, storage inventory, synthetic old-schema PostgreSQL rehearsal, compatibility review, and maintenance/rollback plan. Do not assume downgrade is non-destructive. Production was never accessed; original SQLite hash remains unchanged. No original report edits, commit, push, merge or deployment.

## Historical preparation notes (not current pending tasks)

## Verified installation and existing processes

On 23 October 2026, Windows service `postgresql-x64-18` was Running; local port 5432 accepted connections and the installed psql utility reported PostgreSQL 18.6 at C:/Program Files/PostgreSQL/18/bin. PostgreSQL/pgAdmin were not reinstalled. The user has independently connected in pgAdmin; administrator authentication for automated provisioning is still pending secure local entry.

Existing listeners were identified, not terminated:

| Port | PID | Process | Identification |
|---|---|---|---|
| 8000 | 13596 | Python | CampusAid backend |
| 8000 | 27636 | Node | Separate Delobie project |
| 5174 | 12680 | Node | CampusAid Vite frontend |
| 5432 | 8284 | PostgreSQL | Installed local server |

PIDs are a point-in-time observation, not permanent service identifiers. Recheck before any stop/start. Planned separate defense ports are backend 8019 and frontend 5179, subject to an availability check. No existing listener was stopped.

## Required secure entry step

From your own PowerShell terminal in C:/Projects/CampusAid:

```powershell
python scripts/setup_local_postgres.py
```

Enter the local postgres administrator password at the hidden prompt. Do not send it to chat or put it in command arguments. The helper connects only to 127.0.0.1:5432, checks PostgreSQL 18, refuses pre-existing development files/database/role, creates empty campusaid_dev from template0 and creates campusaid_dev_app with LOGIN but no superuser, role-creation, database-creation, replication or bypass-RLS privilege. The application role owns only the new development database; no existing database permissions are changed. PUBLIC access is revoked only on the newly created database.

The helper generates development credentials, saves the backend environment file with restricted current-user ACLs, and saves a separate frontend development file containing local API addresses only. Generated credentials are not printed. It does not read production configuration, copy data, run migrations, install software or alter the original SQLite database. It creates a protected .local-defense folder for local artifacts/evidence. If it stops after a partial operation, request review instead of dropping/recreating objects or resetting passwords blindly.

Local configuration now rejects remote development PostgreSQL hosts; production remains a separate explicitly selected environment. The temporary SQLite regression-runner exception remains narrowly constrained to its pre-existing disposable folders; it is not a normal development fallback.

## Pending work — do not describe as completed

- Authenticated development target check, backup baseline and Alembic upgrade.
- Actual PostgreSQL verification of the expected source inventory: 18 application tables, 188 fields, 29 FKs and head 20261022_09.
- Synthetic accounts/data, PostgreSQL transaction/concurrency checks and end-to-end application tests.
- Protected local storage implementation and real authorized/unauthorized local upload/download tests. STORAGE_BACKEND=local is configuration preparation only; the existing storage adapter is not yet replaced.
- pgAdmin demonstration queries, populated-record inspection and Member 1 timed script.
- Controlled offline browser/server/database/storage rehearsal and external-dependency inventory.

The complete startup/shutdown, SQL and recovery sections will be filled with verified results after local provisioning. The existing online-production setup and original academic report/diagrams remain unchanged. The older DATABASE_ENVIRONMENT_SETUP.md describes the superseded Neon-development proposal; the approved defense target is now local PostgreSQL, pgAdmin and protected local storage.

## Checks completed in this pass

Seven environment-selection tests passed, including rejection of remote development hosts. The provisioning helper passed Python syntax parsing but has not been run with administrator credentials by the agent. Original campusaid.db SHA256 remained B5E00C4E9E6A7B47ACC4BE5D1D404158A2A83044C040CF95A2FF1997788E5D24. Production Neon was not accessed. No commit, merge, push or deployment.
