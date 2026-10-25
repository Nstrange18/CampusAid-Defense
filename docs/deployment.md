# Production deployment

This is the repository-level release procedure. The prepared release candidate is local and uncommitted; these instructions do not assert that hosting runs the latest source. Hosting configuration, cloud database creation, migrations, pushes and deployment require explicit release authorization.

## Release source and isolation

Use the authorized `Nstrange18/CampusAid-Defense` repository and a reviewed release revision. Preserve the complete frontend/backend source, `backend/requirements.txt`, `frontend/package-lock.json`, operational tools, tests, documentation and all migrations. Do not deploy directly from a dirty local directory containing private files.

For defense access, use a separate fictional-only database initialized empty. Prefer a separate demo backend service and separate private-storage space so existing hosted records and the verified local environment remain untouched. Do not populate it by restoring the local defense database or cloning a populated historical database. Review any fictional seed separately; the local-only seeder is not automatically a hosted seeding tool.

## Backend service settings

| Setting | Required value |
|---|---|
| Root directory | Repository root (`.`) |
| Runtime | Python |
| Build command | `pip install -r backend/requirements.txt` |
| Start command | `uvicorn backend.main:app --host 0.0.0.0 --port $PORT` |
| Health path | `/` (supplement with functional checks) |
| Automatic deploys | Disabled during controlled release preparation |
| Automatic pre-deploy migration | Empty; migrations run as a separately reviewed operation |

The previously inspected Render start command included `alembic upgrade head && ...`. Remove automatic migration execution from the start procedure only when hosting changes are authorized. Changing repository settings or committing new migrations while that command remains active can trigger an unreviewed schema change.

Backend environment-variable names, supplied through private hosting settings:

- `ENVIRONMENT=production`
- `DATABASE_URL`: the expressly selected PostgreSQL target, with provider-required TLS
- `JWT_SECRET_KEY`: a distinct strong deployment secret
- `FRONTEND_URL`: the exact approved HTTPS frontend origin
- `STORAGE_BACKEND=cloudinary`
- `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`
- `CLOUDINARY_FOLDER_PREFIX=CampusAid/demo`: server-only namespace for new
  demonstration uploads. It defaults to `CampusAid` when unset and does not
  rewrite previously stored public IDs.

Do not select `DEV_DATABASE_URL` or local storage for production. Confirm the provider account supports the application's authenticated upload/download behavior. Never copy local evidence or place provider secrets in a `VITE_*` variable. Keep `openpyxl>=3.1.5,<4` installed for Excel exports.

## Database release gate

Follow [database migrations](database.md): verify target identity/revision/schema; verify recovery for populated data; rehearse on disposable PostgreSQL; review historical data restrictions; obtain target-specific approval; manually upgrade to `20261022_09`; verify revision and compatibility. Do not migrate the existing hosted historical database as a shortcut to the fictional-only demo. The prior empty SQLite rehearsal does not establish Neon/PostgreSQL migration compatibility.

## Frontend service settings

The root `vercel.json` describes the repository-root deployment:

- Build: `npm --prefix frontend install && npm --prefix frontend run build`
- Output: `frontend/dist`
- SPA rewrite: `/:path*` to `/index.html`
- Framework: Vite

Keep `frontend/vercel.json` until the actual hosting root is confirmed. It supports the alternative frontend-root layout; do not mix its root assumptions with the root build command.

Set `VITE_API_URL` to the approved backend's HTTPS root URL, **without `/api`**, and `VITE_FRONTEND_URL` to the deployed frontend origin. Keep `VITE_OFFLINE_MODE` unset or `false` online. `VITE_SPLINE_PUBLIC_URL` is optional public presentation configuration, never a secret. Build-time environment changes require a new frontend build.

The existing `campus-aid` Vercel project's Git link was reported broken during preflight. Reconnection to the authorized repository, production-branch choice and preservation of the existing domain must be confirmed during an approved hosting operation, not inferred from repository files.

## Ordered release and rollback

1. Review the source diff, ignore protections, secret exclusions and current test results. Resolve release-blocking failures before claiming readiness.
2. Obtain authorization before committing/pushing the reviewed revision and before changing cloud resources or repository connections.
3. Prepare the isolated database, backend environment and authenticated private storage. Run reviewed migrations separately from application startup.
4. Build/deploy the backend, then reconnect/configure the existing frontend project if approved and deploy the matching frontend revision.
5. Create separate fictional team accounts using the reviewed onboarding process. Do not publish shared administrator credentials or reuse local credentials.
6. Test authentication/refresh/logout, role boundaries, draft submission, publication consent, category filters, exact verified totals, payment reservation/receipt retry, fulfillment distinction, enquiries, notifications, CSV/XLSX, CORS and private-file denial/authorized access.
7. Retain the previous successful frontend/backend revisions and configuration privately. Roll back application deployment only to a schema-compatible revision. Later migrations are forward-only; restore a verified backup to an isolated recovery target where needed. Recreate only an identified disposable demo database after approval. Preserve the local fallback throughout.
