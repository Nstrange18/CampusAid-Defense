# Testing and maintenance

Run checks from the repository root and record the date, revision/working-tree scope, command, result and limits. Preserve all regression tests and fixtures, including Stage-labelled tests. A dated historical PASS does not certify the current release.

## Backend regression suite

```powershell
python -B tests/run_database_checks.py
```

The project's runner uses standard-library `unittest`, selects disposable temporary SQLite databases, blocks network/non-SQLite database connections, blanks provider credentials and verifies that the original `campusaid.db` hash is unchanged. It covers migrations, environment selection, security, verification, finance, private storage, final workflows, Excel and fictional seed-plan checks. `pytest` is not a prerequisite for this documented runner. Install only the existing backend requirements if needed; do not bypass the runner by pointing tests at local PostgreSQL or Neon.

Keep `tests/fixtures/legacy_schema.sql` and `pre_stage1b_schema.sql`. Backend tests reuse fixtures and helper classes across files. `test_local_postgres_setup.py` imports `scripts/setup_local_postgres.py`; `test_unn_seed_plan.py` imports the retained UNN seeder. Do not move or drop these dependencies independently.

## Frontend tests, lint and build

PowerShell expands the explicit test list for Node:

```powershell
$testFiles = (Get-ChildItem frontend/tests -Filter '*.test.mjs' -File).FullName
node --test $testFiles
npm --prefix frontend run lint
npm --prefix frontend run build
```

Use the matching locked dependencies and a supported Node version. The test files include behavior/unit checks and source-text assertions. Copy/markup changes can fail source assertions; review the mismatch against intended behavior rather than deleting the test or automatically updating expectations. Keep failures visible until reviewed. A successful Vite build does not establish interactive workflow or accessibility success.

The browser harnesses `frontend/tests/stage3-browser-review.mjs` and `stage5-accessibility-browser.mjs` are separate from the `*.test.mjs` suite. Stage 5 reuses the Stage 3 scanner. They require an explicitly isolated synthetic fixture and controlled browser state; do not run them against production or substitute the working defense database without a reviewed procedure. Their historical invocation/setup and limitations remain in [Stage 3](archive/2026-10/STAGE3_VERIFICATION_PRIVACY_ACCESSIBILITY.md) and [Stage 5](archive/2026-10/STAGE5_ACCESSIBILITY_FOLLOWUP.md).

## Database and release checks

```powershell
python -B -m alembic history
python -B -m alembic heads
git diff --check
git diff --cached --check
```

Expect one linear nine-revision chain with head `20261022_09`. These history commands do not certify any database's applied revision. `alembic current` connects to the configured database and needs an identified target. Use [database procedures](database.md) for schema changes, PostgreSQL rehearsal, backup verification and rollback; do not infer PostgreSQL concurrency behavior from SQLite.

Check Markdown links after moving documentation, imports after moving executable files, the root/alternative frontend deployment paths, `openpyxl` availability, and staged-file exclusions. Do not delete dependencies, evidence or backup archives to obtain a clean Git status.

## Manual and offline checks

Using fictional accounts/files, verify four-step draft recovery/submission, institution-assisted evidence permissions, approval/publication consent, historical/custom campaign filtering, verified funding, payout reservation/evidence retry, delivery distinction, private enquiries/notifications, CSV/XLSX download contents and unauthorized private-file denial.

Include mobile/desktop light/dark layouts, keyboard focus, overflow and accessible names. Browser save dialogs and screen readers require direct checks. Repeat a disconnected cold-start/reload after relevant environment changes using the protected local setup; do not alter machine-wide networking or production services through a test harness.

## History, tools and outstanding work

[Archived reports and sanitized evidence](archive/2026-10/README.md) retain earlier scope-specific results. Their schema counts, PIDs, deployment observations and pending-task lists can be obsolete. Current source and dated validation results take precedence; do not rewrite earlier findings as though they occurred on today's schema.

The [UNN dataset guide](defense/UNN_DEMONSTRATION_DATASET.md) covers local fictional data and recovery. The [unread-state proposal](plans/enquiry-unread-state.md) is unfinished and adds no current migration/API. Retired source and one-time generators are not maintenance entry points.

During repository cleanup, compare pre/post test failures and built application assets so existing failures are distinguishable from cleanup regressions. A release must not be described as fully verified while its current tests remain failing.
