# CampusAid

CampusAid is an academic disability-support fundraising and management application. Students submit private support requests, administrators verify eligibility and control publication, and donors record contributions to approved public campaigns. CampusAid records external institutional/provider payments; it does not execute bank transfers or independently confirm settlement.

The academic actors are Student, Donor and Administrator. Platform Administrator is an elevated Administrator permission (`is_super_admin`), not an additional academic actor.

## Architecture

- **Frontend:** React 19, Vite 8, React Router, Tailwind CSS 4, React Hook Form and Zod.
- **Backend:** FastAPI, Pydantic, SQLAlchemy and JWT authentication.
- **Database:** PostgreSQL with the complete Alembic chain through `20261022_09`.
- **Files:** authenticated Cloudinary storage for production; protected local storage for the offline defense environment.
- **Exports:** CSV and Excel; the backend requires `openpyxl` for Excel workbooks.

The frontend calls the FastAPI service over HTTP. The backend owns database access, authorization, verification, financial calculations and private-file delivery. Browsers never connect directly to PostgreSQL or receive storage credentials.

## Installation and local operation

Use Python 3.11 or newer and Node.js 20.19+ or 22.12+ (the installed Vite version's engine requirement). From the repository root, create a Python virtual environment, install `backend/requirements.txt`, and install the frontend's locked dependencies with `npm --prefix frontend ci`.

**For the existing defense machine, preserve its installed dependencies, local database and private configuration.** Follow [Local development and offline defense](docs/local-development.md) before starting services or provisioning anything.

Normal development uses a separate loopback PostgreSQL database selected by `DEV_DATABASE_URL` in ignored `.env.development.local`. Generic SQLite URLs and root production `.env` values are not a development fallback. Disposable SQLite is reserved for the guarded regression/rehearsal runners.

The existing defense launchers are:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_backend.ps1
powershell -ExecutionPolicy Bypass -File scripts/start_local_frontend.ps1
```

Run them in separate terminals. The local frontend is `http://127.0.0.1:5179`; the API documentation is `http://127.0.0.1:8019/docs`. Startup does not migrate or seed the database.

## Current references

- [System architecture](docs/architecture.md)
- [Database design and migrations](docs/database.md)
- [Local development and offline defense](docs/local-development.md)
- [Production deployment](docs/deployment.md)
- [Security and private files](docs/security.md)
- [Testing and maintenance](docs/testing-and-maintenance.md)

Run the guarded backend regression suite with `python -B tests/run_database_checks.py`. Frontend test and build commands are in the testing reference. Test results must be reported with their date and scope; historical PASS reports do not establish current release readiness.

## Academic defense and history

- [Chapter 3 database material](docs/defense/CHAPTER3_DATABASE_DESIGN.md)
- [Member 1 database walkthrough](docs/defense/MEMBER1_DATABASE_DEMO.md)
- [Read-only PostgreSQL demonstration queries](docs/defense/MEMBER1_POSTGRES_DEMO.sql)
- [Fictional UNN demonstration dataset](docs/defense/UNN_DEMONSTRATION_DATASET.md)
- [Preserved development reports and evidence](docs/archive/2026-10/README.md)

The [enquiry unread-state proposal](docs/plans/enquiry-unread-state.md) is not implemented. Enquiry messages and notifications are implemented; per-user persistent enquiry read markers are not part of the current schema.

## Repository layout

`backend/` contains the API and domain modules; `frontend/` contains the React application and frontend tests; `migrations/` contains the full Alembic history; `scripts/` contains guarded local tooling; `tests/` contains backend regressions and schema fixtures; `docs/` contains current references, academic sources, proposals and preserved historical evidence.

Private configuration, `.local-defense/`, uploads, database backups, dependencies and generated builds must stay outside Git. Do not run historical seeders or source generators as installation steps. Deployment, cloud database creation, hosted migrations, commits and pushes require the separate release authorization described in the deployment reference.
