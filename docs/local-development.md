# Local development and offline defense

The working defense environment uses loopback PostgreSQL, the FastAPI service, the Vite frontend and private local evidence storage. Preserve it as the fallback. Production configuration and hosted databases are separate.

## Existing defense machine

From `C:\Projects\CampusAid`, open two PowerShell terminals:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_backend.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_frontend.ps1
```

The backend uses `127.0.0.1:8019`; the frontend uses `127.0.0.1:5179`. Open `http://127.0.0.1:5179/login` or `http://127.0.0.1:8019/docs`. These launchers do not migrate or seed. If a port is occupied, identify its owner; do not terminate unrelated processes. Stop each launcher with Ctrl+C in its terminal.

Keep PostgreSQL running. The documented local database is `campusaid_dev` on loopback port 5432 using the restricted `campusaid_dev_app` role. Do not rerun provisioning or the initial one-time rehearsal against this populated database.

## Private configuration

| File/setting | Purpose |
|---|---|
| `.env.development.local` | Backend development configuration, including `DEV_DATABASE_URL`, a distinct signing secret and private-storage settings |
| `frontend/.env.development.local` | Local API/frontend URLs and public offline flag only |
| `STORAGE_BACKEND=local` | Local defense storage adapter; production rejects this provider |
| `LOCAL_STORAGE_ROOT` | Existing private evidence directory under `.local-defense`, outside frontend/public files |
| `VITE_OFFLINE_MODE=true` | Disables the optional remote scene in favor of the local emblem |

Use generated local credentials privately from the files referenced by the [dataset guide](defense/UNN_DEMONSTRATION_DATASET.md). Do not paste passwords, environment files, session state or evidence into public documentation. The root production `.env` is not the local application configuration. Process environment variables can override dotenv files; use the documented launchers and check the target before maintenance commands.

## Fresh developer machine

Use Python 3.11+ and a Vite-compatible Node.js version (20.19+ or 22.12+), PostgreSQL and npm. Create a virtual environment, install `backend/requirements.txt`, and run `npm --prefix frontend ci` when dependencies are absent and network access is available. Do not remove installed dependencies from the offline defense machine as cleanup.

The example files contain placeholders, not usable credentials. The interactive `python scripts/setup_local_postgres.py` is a **one-time provisioning operation** for an expressly selected new local environment. It prompts privately, validates the local PostgreSQL server, and refuses existing development files/database/role. It does not itself migrate or seed. Do not use it to reset an existing installation.

After configuration, follow the [reviewed migration procedure](database.md). `python -B scripts/verify_local_postgres.py` is the documented guarded read-only verifier; its `--migrate` option is a separate database-changing operation, not part of routine startup.

## Fictional dataset and recovery tooling

Retain the toolchain at its current paths: `prepare_unn_seed_backup.py`, `seed_unn_demo.py`, `verify_unn_restore.py`, `verify_unn_seed.py`, `setup_local_postgres.py` and the local verification/launch scripts. They import sibling modules and compute the repository root from their current location.

The UNN seeder defaults to plan validation; `--apply` changes records and requires separate target-specific approval, verified recovery and existing safeguards. The completed local seed must not be rerun blindly. `rehearse_local_postgres.py` is an older one-time rehearsal, not a general-purpose reseeder. The legacy backend seeder is [retired source](archive/2026-10/development-tools/backend_seed.py.txt), not an installation step.

Keep `.local-defense/backups`, manifests, generated credentials and evidence. Database dumps do not contain uploaded file bytes. Restore only to an identified isolated recovery database; do not overwrite the working defense target. Do not copy the local dataset, credentials or backups to a hosted database as part of deployment.

## Offline acceptance

Use existing local assets and dependencies. Cold-start/reload while disconnected, then check login, draft recovery, upload/submission, private enquiries, notifications, exports and pgAdmin refresh using fictional accounts and evidence. The user has reported physical offline testing; repeat it after relevant environment changes. Historical automated tests do not by themselves certify a disconnected browser session or screen-reader behavior.

For the demonstration, use the [Member 1 guide](defense/MEMBER1_DATABASE_DEMO.md) and [read-only SQL](defense/MEMBER1_POSTGRES_DEMO.sql). Avoid projecting environment files, credentials, password hashes, private storage keys or medical/financial evidence.
