# System architecture

CampusAid separates a React/Vite browser application from a FastAPI backend. SQLAlchemy models represent PostgreSQL records, Alembic manages schema evolution, and storage adapters provide authorized access to private files.

## Components and responsibilities

| Component | Source | Responsibility |
|---|---|---|
| Browser application | `frontend/src/App.jsx`, `frontend/src/pages/` | Routes, forms, role dashboards, consent controls and workflow presentation |
| API client | `frontend/src/api/index.js` | Backend requests, authentication refresh and private-file opening |
| API service | `backend/main.py`, `backend/routes/` | Authorization, validation, persistence and controlled workflow transitions |
| Domain modules | `backend/verification.py`, `backend/financial.py`, `backend/disbursement_policy.py`, `backend/support_workflow.py` | Verification rules, exact monetary calculations and support/payment policies |
| Reporting | `backend/reporting.py`, `backend/excel_reporting.py` | Calculated summaries, CSV and Excel exports |
| Database | `backend/models.py`, `migrations/` | Relationships, retained historical fields and reviewed schema upgrades |
| Private storage | `backend/local_storage.py`, `backend/cloudinary_helper.py`, `backend/routes/private_files.py` | Storage-provider separation and authorized per-record file access |

The browser API base is `VITE_API_URL`, without an added `/api` suffix. The backend exposes `/auth`, `/students`, `/donors`, `/campaigns`, `/admin`, `/enquiries` and notification routes. `/` is a basic service-status endpoint; `/docs` exposes the generated API documentation. A successful root response alone does not verify the database, storage or full workflows.

## Implemented workflows

1. A student saves a server-side request draft through four steps: support details, verification evidence, public campaign information, and final review/submission. Draft revision checks protect saved progress.
2. Student identity evidence and a valid support-evidence pathway are reviewed privately. A request for institutional verification is not verification itself. Privileged institutional alternatives require recorded authorization.
3. Application approval and campaign publication are separate. Public consent and a separate public story remain publication requirements. Historical/custom support categories are preserved; the donor category filter uses the current category values and historical/custom options.
4. Donors record external contributions and private payment evidence. Only verified contributions add to verified funding. Enquiries do not change donation status or monetary totals.
5. Elevated administrators record external payments to approved institutions/providers. New direct-to-student payments are prohibited. A pending payment reserves funds; receipt retries complete the same payment record rather than creating another payment.
6. Financial closure and support fulfillment are separate. Delivery status is recorded explicitly; financial closure does not prove the student received support.
7. Donors can enquire about owned payment records and students about eligible owned support requests. Saved private threads, replies, status changes, attachments and related notifications are implemented.

## Roles and privacy

Student, Donor and Administrator are the academic actors. `is_super_admin` is an internal elevated Administrator permission. Backend checks remain authoritative even if the interface hides unavailable actions. Public campaign projections exclude private evidence, verification details, contacts, banking and private notes.

## Implemented versus planned

Persistent per-user enquiry read markers, enquiry unread-count APIs and historical read-state backfills are **not implemented**. Notification read flags do not establish enquiry read state. The separate [proposal](plans/enquiry-unread-state.md) must not be treated as a schema or deployment instruction.

CampusAid does not integrate bank settlement, provider-account ownership lookup or automatic transfers. Recorded payment references and uploaded evidence do not constitute independent proof of settlement.

For detailed preserved implementation rationale, see the [final workflow record](archive/2026-10/FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md). For current safeguards and operation, use [security](security.md), [database](database.md) and [testing](testing-and-maintenance.md).
