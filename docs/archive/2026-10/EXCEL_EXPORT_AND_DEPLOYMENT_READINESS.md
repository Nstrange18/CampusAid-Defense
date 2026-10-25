> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Excel export and deployment readiness — 24 October 2026

## Implemented locally

- backend/excel_reporting.py creates Summary, Campaigns, Donations and Disbursements from reporting.financial_summary's existing Decimal snapshot. No additional SQL queries/totals, banking/person/medical fields, formulas or external links. Cells containing text are explicitly typed as strings against formula injection. Typed money/date cells, naira formatting, widths, frozen headers and filters are applied. Source filters/scope and the external-payment-versus-bank-settlement disclaimer are included.
- backend/routes/records.py adds GET /admin/records/financial-summary.xlsx using the existing registered_administrator dependency and campaign/start/end filter dependency, with private/no-store download headers. Current authorized scope is all internal records available to a registered administrator, not a new faculty/department partition. Student/donor roles remain denied.
- frontend/src/pages/AdminRecords.jsx adds Export Excel with the same financial filters. CSV code/format unchanged.
- backend/requirements.txt declares openpyxl>=3.1.5,<4. Dependency download was approved and installed only in ignored .local-defense/xlsx-test-deps for isolated verification, not in global/application Python. Before using the running backend export, install the declared dependency in its actual environment and restart it; the test-only directory is not a production import path.
- tests/test_excel_reporting.py adds three synthetic, configuration-independent workbook tests; tests/test_objective_features.py adds the new route to the existing authorization matrix.

## Test results and qualification

Three pure workbook tests PASSED using openpyxl 3.1.5: saved workbook roundtrip/sheet integrity/Decimal values/dates/formats/filter metadata/frozen panes/unchanged input; formula-injection strings remain non-formula cells; empty sheets and negative remaining balance. No database configuration or real records imported. The workbook is a static authoritative snapshot, not a formula-based recalculating model.

Frontend: 33 tests passed. Build result reported in handoff. Full backend route authorization and real SQL campaign/date-filter regression tests remain blocked by protected configuration imports; adding a route to the authorization matrix does NOT establish that it passed. Filter metadata preservation in pure tests is not proof of filtered DB execution. No browser XLSX download or native Excel visual validation was completed. No production or financial execution occurred.

## Read-only repository findings

Branch: codex/stage1b-db-migrations. Many accepted uncommitted backend/frontend changes and untracked components/tests/docs exist; preserved. Local HEAD: 31c8059715b2a405f0369759017eebbb1f2f8ac0, “feat: preserve current CampusAid defense development”.

Configured origin: https://github.com/Nstrange18/CampusAid-Defense.git. Configured datafactor remote: https://github.com/Nstrange18/CampusAid.git. No remotes were changed. Read-only git ls-remote origin HEAD succeeded under approved network access and reported the same hash. This confirms reachability and matching HEAD, not privacy, deployment authorization, complete remote tree integrity or uncommitted-change availability. Current uncommitted XLSX/UI/privacy changes are not included in that remote HEAD. GitHub CLI is absent; repository visibility and live project settings were not verified.

LEGAL BLOCKER: a retained local copy/new remote does not prove continued deployment rights after transfer/licensing. The DataFactor agreement and any retained-use/hosting/redistribution permissions must be reviewed by the owner/adviser before deployment. No conclusion that deployment is legally authorized is made here.

## Existing hosting configuration: verified versus unknown

Local vercel.json builds with npm --prefix frontend install && npm --prefix frontend run build, publishes frontend/dist, and rewrites SPA paths to index.html. Actual Vercel project/team, repository connection, production branch, environment variables and auto-deploy settings were not accessed/verified. No .vercel binding or render.yaml was found in the inspected root. Actual Render repository, branch, build/start command and auto-deploy state remain unverified; the user's report that services still target the old repository is not an independently confirmed setting.

CRITICAL: treat the reported Render `alembic upgrade head` startup as a live production migration until proven otherwise. Reconnecting Git, changing environment variables, merging or restarting may deploy/run it automatically. Do not reconnect/restart to “test” settings. First inspect dashboard settings read-only and record them. Changes to auto-deploy/startup require a later explicit approved action.

Frontend source defaults production API to https://campusaid-backend-bey9.onrender.com, overridden at build time by VITE_API_URL. Actual deployed bundle/env not inspected. CORS in backend/main.py requires FRONTEND_URL in production, uses that exact origin without trailing slash, allows credentials/methods/headers, and disables the development localhost regex in production. Vercel preview domains are NOT automatically permitted.

Environment NAMES (never values): backend ENVIRONMENT=production, DATABASE_URL, JWT_SECRET_KEY, FRONTEND_URL, STORAGE_BACKEND=cloudinary, CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET. Frontend VITE_API_URL and optional VITE_SPLINE_PUBLIC_URL; inspect uses of VITE_FRONTEND_URL as needed. VITE_OFFLINE_MODE controls the local visual fallback and must not be mistaken for backend configuration. DEV_DATABASE_URL and LOCAL_STORAGE_ROOT are local-only. Never place DB/signing/provider secrets in VITE variables. Live settings/secret presence are unverified.

## Migration readiness

Source chain is linear 20260904_01 through _02, 20260905_03, 20260906_04, _05 and 20261022_06/_07/_08/_09. Last documented local verification: 18 application tables, 188 columns, 29 FKs, head 20261022_09, zero drift. These are recorded earlier results, not a fresh protected-DB inspection in this pass. Alembic bookkeeping is additional. Production Neon identity/revision/schema are UNKNOWN: no access was attempted because a safely authorized production connection was not available. Do not infer its version from source or prior successful deployments.

Rehearsal order:

1. Establish legal right, identify Vercel/Render/Neon resources read-only, and obtain an explicit approved maintenance/migration plan. Freeze auto-deployment only as a separately authorized action, not during this audit.
2. Obtain verified restorable Neon backup/snapshot and evidence-storage backup/inventory, plus current code/environment/version inventory. Test restore to isolated recovery resources. No live credentials in logs.
3. Create an EMPTY Neon development project/branch or disposable local PostgreSQL target. Neon branches may clone production data by default: do not create a data-copying branch casually. If anonymized production-schema rehearsal is needed, approve a schema-only export; never copy student/donor/medical/financial records into a demo environment.
4. Verify host/project/branch/database/role before connecting or upgrading. Build a synthetic old-schema fixture at the inspected production revision, preserving realistic NULLs/legacy statuses/duplicate-reference edge cases. Run the exact reviewed chain there only.
5. Inspect constraints, financial-reference uniqueness, orphan/unknown lifecycle preflights, types/defaults/FKs, existing indexes and post-upgrade model drift. Prove modern statuses and financial totals unchanged; no fabricated eligibility, institutional authority, consent or delivery. Historical nullable values remain unknown.
6. Rehearse old/new API compatibility, private Cloudinary metadata/access, provider-only payments, enquiry/draft/notification features, XLSX/CSV permissions and filters. No demo seeding into production.
7. Only after separate explicit production approval: reviewed migration window, backup checkpoint, controlled application revision and a deliberate migration step. Do not depend on an unreviewed Render boot migration.

Rollback: revision 09 downgrade deliberately raises rather than deleting historical enquiries/evidence. Application rollback alone does not reverse the DB. Prefer forward correction when safe; otherwise restore a verified backup into a separately identified recovery target, explicitly account for post-backup writes/evidence and approve cutover. Never blindly downgrade/drop tables or overwrite production. Recovery time/data-loss tolerance and asset compatibility remain unresolved.

## Request #5 and protected configuration

Request #5's actual local checklist/authorization was not read in this pass, so its blocker remains unconfirmed. Required inspection: selected student/support pathways; matching privately stored document types; nonempty institutional references; authorizer ID/time; actual privileged account; mandatory confirmations; duplicate-assistance justification; tuition decision rationale if relevant. All checked boxes do not substitute for authorized evidence. Do not invent an institutional verification or approve a real request to clear the UI.

Backend test runner explicitly selects a disposable SQLite path and synthetic JWT/provider values. However configured_database() calls load_dotenv(.env.development.local) and reads root .env before reaching its disposable-path return. Under the current sandbox principal, access to protected development configuration fails; even Get-Acl is denied. This is an execution-identity/initialization-order issue, not evidence of schema corruption. No ACLs or credentials were changed/read through a bypass. Safe next options: owner runs tests in their normal authorized terminal, or approve a separately reviewed early-isolated-test selection change that recognizes only the existing verified temporary fixture paths before loading personal configuration. Do not weaken production/development target checks or use production credentials to make tests pass.

## Recommended execution order / release blockers

1. Finish application-environment dependency installation and real route/filter/authorization/browser download tests.
2. Resolve isolated backend test configuration safely; complete request #5 synthetic institutional workflow and notification check.
3. Review DataFactor retained-use rights and verify private repository/service settings read-only.
4. Obtain production revision/backup/storage inventory under explicit safe read-only authorization.
5. Rehearse migration/restore on an isolated synthetic PostgreSQL target.
6. Review results and request explicit approval for any future commit/push, service reconnection, migration or deployment separately.

NOT READY for production deployment. No service reconnections, production migrations/writes, remote changes, commits or pushes were performed.
