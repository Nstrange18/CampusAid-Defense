# Database design and migrations

PostgreSQL is the normal development and production database. `backend/models.py` describes the current application metadata; the complete Alembic history under `migrations/` defines supported upgrades. The documented final schema is **18 application tables, 188 columns and 29 foreign keys**, excluding Alembic's bookkeeping table. These are source/previously verified local inventory figures, not a fresh inspection of a hosted database.

The [academic dictionary](defense/CHAPTER3_DATABASE_DESIGN.md) retains older sections and final-workflow addenda. Use the final definitions together; older 15-table/field-count examples are historical. The [final workflow record](archive/2026-10/FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md) contains the additional draft, enquiry, notification and fulfillment dictionaries.

## Table groups

| Area | Tables |
|---|---|
| Accounts and sessions | `users`, `students`, `donors`, `administrators`, `admin_invite_tokens`, `refresh_tokens` |
| Support and verification | `fundraising_requests`, `verification_documents`, `verification_checklists`, `support_request_drafts` |
| Finance and reporting | `donation_accounts`, `donation_records`, `disbursements`, `reports` |
| Communication and audit | `notifications`, `activity_logs`, `enquiries`, `enquiry_messages` |

Application status, campaign status and fulfillment status have distinct meanings. `purpose` and `requested_support_type` are existing text fields; there is no category lookup table. Compatibility columns and legacy file paths remain for historical records. Do not drop them or relabel historical values during repository cleanup.

Monetary columns use `NUMERIC(12,2)` and backend Decimal calculations. Available funds exclude pending/rejected donations and account for pending/disbursed reservations. Do not repair financial records through arbitrary SQL updates.

## Configuration boundaries

- Development/test configuration selects a separate loopback PostgreSQL target through `DEV_DATABASE_URL`. Normal local startup rejects remote development hosts and generic SQLite files.
- Production explicitly uses `ENVIRONMENT=production` and a PostgreSQL `DATABASE_URL`.
- Guarded regression runners permit only disposable SQLite files beneath their dedicated temporary directories. Their results do not establish PostgreSQL concurrency behavior.
- Alembic resolves the configured target for each invocation. Never print connection strings or assume a local shell is using a local database.

## Complete revision chain

| Revision | Purpose |
|---|---|
| `20260904_01` | Disability-support, consent and lifecycle foundation; bootstraps an empty database using registered metadata |
| `20260904_02` | Private verification-document metadata |
| `20260905_03` | Legacy lifecycle-state backfill |
| `20260906_04` | Monetary precision and donation rejection reasons |
| `20260906_05` | Private financial-document metadata |
| `20261022_06` | Existing account/privacy/lifecycle contract reconciliation |
| `20261022_07` | Unique external payout references |
| `20261022_08` | Nullable verification-basis and authorization metadata |
| `20261022_09` | Drafts, enquiries/messages, linked notifications and explicit provider/fulfillment metadata |

Inspect history without selecting a database connection:

```powershell
python -B -m alembic history
python -B -m alembic heads
```

The expected single head is `20261022_09`. Keep every revision and `migrations/lifecycle.py`; do not squash the chain for release.

## Reviewed migration procedure

1. Identify the exact environment, host, database, role, current revision and schema without exposing credentials. Confirm whether the target is genuinely empty or populated.
2. For populated targets, take and verify a restorable backup and preserve evidence bytes/configuration separately. Rehearse recovery on an isolated target.
3. Rehearse the complete chain on disposable PostgreSQL, including representative historical data where applicable. SQLite regression success is additional evidence, not a replacement.
4. Review precision, uniqueness, orphans and compatibility. Revision 04 refuses unsupported monetary precision; 06 requires expected tables/columns and unique keys; 07 refuses duplicate/blank/padded payout references. Stop on unsupported data rather than inventing replacements.
5. Only after target-specific authorization, run `python -B -m alembic upgrade 20261022_09` in the prepared environment. Then inspect `alembic current`, schema inventory and workflow compatibility.

On an empty database, revision 01 creates registered metadata and the chain completes its guarded upgrades; do not stamp an empty database instead of creating its schema. For a fictional hosted demo, start with an independently empty database and no copied local records.

Revision 06 applies restrictive missing-value defaults to some historical consent/checklist/lifecycle fields. Revisions 08/09 preserve unknown historical verification/fulfillment metadata as NULL. These behaviors require explicit review for populated targets; never represent a default as positive consent, verification or delivered support.

Later migrations refuse destructive downgrades. Roll back using a reviewed compatible application revision and a verified backup/recovery target, not a blind downgrade. For an isolated newly created demo database, recreation is an option only after confirming its identity and approval.

Use the [read-only defense queries](defense/MEMBER1_POSTGRES_DEMO.sql) for the local demonstration and [deployment procedure](deployment.md) for hosted releases. This reference does not authorize migrations.
