> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Loading UI and local backend diagnosis — 23 October 2026

## UI changes

- Removed the repeated help-text placeholders from SupportRequestWizard inputs/textareas. Labels and associated help text remain; saved values are unchanged.
- Added reusable `components/Loading.jsx`: branded CampusAid page loader and separate form, table, card, dashboard and conversation skeleton variants. CSS in `index.css` uses the existing teal/ivory palette, theme-aware surfaces and transform/opacity-only animation. Reduced motion disables animation.
- Replaced initial page/content loading indicators in the route guard, support wizard, enquiries, student/donor/admin dashboards, campaigns, donation history, reports, records, user directory, request review/status/checklist, uploads and notifications. Administrator invitation validation uses the page loader. Small action-specific submit/upload indicators remain distinct.
- A failed initial draft fetch now shows a named error/retry screen rather than opening an empty editable form. A failed load never substitutes an empty draft for saved data.

## Verification

- 23 frontend tests passed, including three new loading/guidance regressions.
- Frontend build passed; existing main-chunk size warning remains. Lint completed with warnings, no errors. No dependency installation.
- Actual component previews inspected in the browser: branded loader in both themes, form skeleton light/360px dark, no horizontal overflow at 360px. Browser reduced-motion emulation returned `animationName: none` with the preference enabled.
- Synthetic 503 draft-fetch test displayed only the failure explanation and Try loading again button; retry retained the error rather than displaying an editable empty draft. Reload restored the real synthetic application. No production requests were used for these checks.
- Original campusaid.db hash unchanged: B5E00C4E9E6A7B47ACC4BE5D1D404158A2A83044C040CF95A2FF1997788E5D24. Git whitespace check passed, with existing line-ending warnings. No commit, push, merge or deployment.

## Backend cause: confirmed by the supplied log, not by connecting to production

Uvicorn is running, but `GET /students/support-draft` fails because PostgreSQL reports `UndefinedTable: support_request_drafts`. The application expects revision 20261022_09, which adds the draft/enquiry tables and payment/delivery fields. The table is not available in the database/schema selected by that server. This is not fixed by restarting Uvicorn or setting ENVIRONMENT=development.

The existing database selector uses DATABASE_URL; the environment label does not override its target. A local Python process can therefore operate on a remote live Neon database if supplied that URL. No database connection setting was changed, no remote schema was inspected, and no migration was applied in this pass.

## Supporting both local development and production

Use one codebase and the same reviewed migration chain, but **separate database targets/data**:

1. Local/test: disposable SQLite for isolated rehearsal, or a separate PostgreSQL test database/Neon test branch for PostgreSQL parity. Use synthetic data. Set DATABASE_URL only in that backend process and ensure the frontend's API URL points to that backend.
2. Live: production PostgreSQL/Neon credentials remain server-side. Verify the intended database/schema, current Alembic revision, a recoverable backup and legacy-record compatibility before applying reviewed migrations there.
3. Test the migration against an isolated copy/test PostgreSQL target before approving a live upgrade. SQLite migration success does not certify PostgreSQL execution or lock behavior.

Do not run a bare `alembic upgrade head` while the selected database is unconfirmed. Do not use create_all, drop/recreate tables or automatic startup migrations to bypass reconciliation. A live schema upgrade needs explicit authorization after target/backup verification.

The existing isolated rehearsal at http://127.0.0.1:5178 uses a dedicated synthetic backend on loopback 8018, separate from the user's failing server on port 8000. Its startup and synthetic login instructions are in FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md. This gives a safe review environment; it does **not** mean the failing PostgreSQL target has been repaired.
