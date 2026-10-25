> Preserved academic/defense material. Use the [current database reference](../database.md) and [local operation guide](../local-development.md) for current counts and commands; older examples and dated results below retain their original scope.

# Chapter 3 — Corrected CampusAid Database Design and Data Dictionary

Updated for final workflows on codex/stage1b-db-migrations. Source: backend/models.py and the nine-revision Alembic chain through 20261022_09. New-field dictionaries and diagram changes are detailed in FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md. This is replacement-ready design material, not an edit to PROJECT REPORT.docx. Renumber the subsection/table captions to fit the approved Chapter 3 structure. Stage 1's historical defects and Stage 1B's corrections are distinguished in the reconciliation documents.

## 3.3.3 Database Design

CampusAid uses a relational database to maintain user accounts, student support applications, consented campaign information, verification records, donations and disbursement records. PostgreSQL is the intended deployed database engine. SQLite is the repository's fallback and the engine used for the isolated Stage 1 verification described here; that verification does not certify a production PostgreSQL schema.

The implemented application comprises **18 application tables, 188 columns and 29 foreign keys**. A database managed by Alembic also contains **alembic_version**, a one-column schema-version bookkeeping table. It is not a nineteenth application entity. The existing original SQLite file contains only 12 application tables and 98 columns and is not the reconciled defense database.

Student, donor and administrator profiles refer to a shared users record. Profiles use composition through foreign keys, not SQL table inheritance. Faculty and department are text attributes of students; there are no faculty, department, support_category or campaigns tables. Public campaigns are a filtered projection of approved fundraising_requests records. Binary evidence is stored outside SQL, while SQL records contain private storage identifiers and metadata.

The following dictionary documents what the current models and freshly migrated isolated database actually contain. It does not invent missing report fields or silently strengthen constraints. Several recommended integrity improvements require separately reviewed implementation changes.

### Inventory

| No. | Application table | Fields | Purpose |
| --- | --- | --- | --- |
| 1 | users | 10 | Shared authentication and contact record for students, donors and administrators. |
| 2 | students | 7 | Academic profile associated with a shared user account. |
| 3 | donors | 5 | Individual or corporate donor profile associated with a user. |
| 4 | administrators | 5 | Administrative staff profile and Platform Administrator privilege flag (is_super_admin). |
| 5 | fundraising_requests | 31 | Private student support application and consented public campaign projection, with separate application/campaign lifecycles. |
| 6 | verification_documents | 9 | Metadata and storage references for private student verification evidence; binary files are not stored in SQL tables. |
| 7 | verification_checklists | 20 | Separate student/support verification pathways, institutional references and Platform Administrator authorization. |
| 8 | donation_accounts | 8 | Official institutional receiving-bank instructions displayed to donors; new direct-to-student payouts are prohibited; legacy student bank columns are historical only. |
| 9 | donation_records | 15 | External-payment donation submission, private proof metadata and administrative verification decision. |
| 10 | reports | 5 | Administrative report metadata, manual notes and versioned calculated financial snapshots stored in the existing description field. |
| 11 | notifications | 7 | Private in-application workflow messages for an individual user. |
| 12 | disbursements | 20 | Administrative record of external payout/purchase; does not execute a bank transfer. |
| 13 | admin_invite_tokens | 8 | Invitation lifecycle for controlled administrator onboarding; raw invitation token is confidential. |
| 14 | activity_logs | 7 | Administrative action history; does not itself guarantee an immutable or comprehensive financial ledger. |
| 15 | refresh_tokens | 6 | Hashed refresh-token lifecycle for session renewal/revocation; token hashes remain confidential. |
| 16 | support_request_drafts | 6 | Owner-only JSON draft, optimistic revision and prepared/submitted link. |
| 17 | enquiries | 9 | Private donor-payment/student-delivery conversation ownership and status. |
| 18 | enquiry_messages | 10 | Saved messages, unique retry key and optional private evidence metadata. |

### Dictionary conventions and physical implementation

- PostgreSQL types are compiled from the actual SQLAlchemy model. INTEGER is the normal 32-bit signed SQL integer, not an 11-character display field. Integer primary keys use SQLAlchemy/dialect-generated identifiers; PostgreSQL DDL normally uses SERIAL, while SQLite uses an INTEGER PRIMARY KEY. SQLite's never-reuse AUTOINCREMENT keyword is not explicitly requested.
- VARCHAR has **no declared length limit** in these models. Do not carry over invented VARCHAR(100), VARCHAR(255) or integer “size 11” from the old report. TEXT is variable-length text.
- NUMERIC(12,2) allows 12 total digits including two decimal places (ten integer digits). Application validation additionally requires positive donation/request/payout amounts. There is currently no DB CHECK enforcing positivity.
- PostgreSQL BOOLEAN is compiled as BOOLEAN; SQLite declares BOOLEAN but stores dynamically typed values. SQLite NUMERIC affinity does not provide PostgreSQL's exact fixed-scale enforcement. Python Decimal and schema validation assist application handling; cross-engine tests are still necessary.
- TIMESTAMP WITHOUT TIME ZONE corresponds to model DateTime and SQLite DATETIME. Python defaults use naive UTC datetime.utcnow; the schema does not store timezone offsets or enforce automatic timezone conversion.
- “NULL allowed: Yes” follows actual model nullability, including nullable flags/states with Python defaults. “Default” is a Python/SQLAlchemy client-side default unless explicitly labeled SQL server default. It is **not** an automatic database DEFAULT for arbitrary raw SQL inserts.
- Six fields now consistently have NOT NULL and SQL server defaults on fresh and upgraded schemas: public_display_preference='first_name_initial', public_consent=false, application_status='submitted', campaign_status='unpublished', disability_evidence_confirmed=false and support_need_confirmed=false. Their Python defaults remain. Other defaults remain Python-side unless explicitly stated.
- PK = primary key. UQ = uniqueness enforced through the named unique index. FK = foreign key. Indexes are listed explicitly after each table; a plain index is not uniqueness.
- FK “NO ACTION (unspecified)” means the model does not declare an ON DELETE action. SQLite application/SQLAlchemy test connections now enable foreign keys through the shared connection event. Only the dedicated migration connection temporarily disables enforcement during transactional table rebuilds, with pre/post foreign-key checks and mandatory restoration; PostgreSQL receives no PRAGMA.
- There are no SQL CHECK constraints/ENUMs defining roles, lifecycle values, evidence paths, positivity or boolean combinations in the current models. The lists in field descriptions are application conventions, not DB guarantees.

## Complete Data Dictionary

### Table 3.1: users (10 fields)

Shared authentication and contact record for students, donors and administrators.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| user_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated user identifier. |
| full_name | VARCHAR / VARCHAR | No | No additional declared key/check | None | Private registered name; public campaign naming is controlled separately. |
| email | VARCHAR / VARCHAR | No | UQ | None | Login email address; unique. |
| phone_number | VARCHAR / VARCHAR | No | No additional declared key/check | None | Contact telephone stored as text to preserve leading zeroes. |
| password_hash | VARCHAR / VARCHAR | No | No additional declared key/check | None | One-way password hash, not plaintext or reversible encryption. |
| role | VARCHAR / VARCHAR | No | No additional declared key/check | None | Application role: student, donor or admin; free-text database column. |
| account_status | VARCHAR / VARCHAR | Yes | No additional declared key/check | active | Account access status, normally active or suspended. |
| suspended_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | None | Time account was suspended, where applicable. |
| suspension_reason | TEXT / TEXT | Yes | No additional declared key/check | None | Private administrative suspension reason. |
| created_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Account creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_users_email | email | Yes |
| ix_users_user_id | user_id | No |

### Table 3.2: students (7 fields)

Academic profile associated with a shared user account.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| student_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated student profile identifier. |
| user_id | INTEGER / INTEGER | No | FK → users.user_id; ON DELETE CASCADE | None | Owner user account; intended one-to-one but not database-unique. |
| matric_number | VARCHAR / VARCHAR | No | UQ | None | Unique institutional registration/matriculation number stored as text. |
| department | VARCHAR / VARCHAR | No | No additional declared key/check | None | Department name stored as text, not a department-table foreign key. |
| faculty | VARCHAR / VARCHAR | No | No additional declared key/check | None | Faculty name stored as text, not a faculty-table foreign key. |
| level | VARCHAR / VARCHAR | No | No additional declared key/check | None | Academic level stored as text. |
| student_status | VARCHAR / VARCHAR | Yes | No additional declared key/check | active | Academic profile status; distinct from users.account_status. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_students_matric_number | matric_number | Yes |
| ix_students_student_id | student_id | No |

### Table 3.3: donors (5 fields)

Individual or corporate donor profile associated with a user.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| donor_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated donor profile identifier. |
| user_id | INTEGER / INTEGER | No | FK → users.user_id; ON DELETE CASCADE | None | Owner user account; intended one-to-one but not database-unique. |
| donor_type | VARCHAR / VARCHAR | Yes | No additional declared key/check | individual | Donor classification, normally individual or corporate. |
| organization_name | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Optional corporate or organizational name. |
| address | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Optional donor contact address. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_donors_donor_id | donor_id | No |

### Table 3.4: administrators (5 fields)

Administrative staff profile and Platform Administrator privilege flag; the existing database name is_super_admin remains for compatibility.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| admin_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated administrator profile identifier. |
| user_id | INTEGER / INTEGER | No | FK → users.user_id; ON DELETE CASCADE | None | Owner user account; intended one-to-one but not database-unique. |
| staff_id | VARCHAR / VARCHAR | No | UQ | None | Unique staff identifier stored as text. |
| position | VARCHAR / VARCHAR | No | No additional declared key/check | None | Administrative/institutional position. |
| is_super_admin | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Platform Administrator privilege; legacy field name retained, not a separate users.role value. Existing grants are preserved; missing legacy columns initialize unprivileged. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_administrators_admin_id | admin_id | No |
| ix_administrators_staff_id | staff_id | Yes |

### Table 3.5: fundraising_requests (27 fields)

Private student support application and consented public campaign projection, with separate application/campaign lifecycles.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| request_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated application/campaign identifier. |
| student_id | INTEGER / INTEGER | No | FK → students.student_id; ON DELETE CASCADE | None | Student who owns the application. |
| title | VARCHAR / VARCHAR | No | No additional declared key/check | None | Support request title, also used in public campaign output. |
| description | TEXT / TEXT | No | No additional declared key/check | None | Private full application description. |
| amount_needed | NUMERIC(12, 2) / NUMERIC(12, 2) | No | No additional declared key/check | None | Requested financial target. |
| amount_raised | NUMERIC(12, 2) / NUMERIC(12, 2) | Yes | No additional declared key/check | 0 | Running total credited through administrative donation verification; not pending submissions. |
| purpose | VARCHAR / VARCHAR | No | No additional declared key/check | None | Purpose/category label used by current application; not support_category. |
| status | VARCHAR / VARCHAR | Yes | No additional declared key/check | pending | Legacy compatibility status mirror: pending/approved/rejected/completed. |
| reason_for_request | TEXT / TEXT | No | No additional declared key/check | None | Private request rationale; current form sends the support-need description here. |
| urgency_level | VARCHAR / VARCHAR | No | No additional declared key/check | None | Urgency label, normally low, medium or high. |
| student_bank_name | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Optional private bank name for student disbursement. |
| student_account_name | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Optional private student receiving-account name. |
| student_account_number | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Optional private account number stored as text. |
| parent_or_guardian_occupation | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Legacy indigence-era field; not collected by the current request form. |
| previous_support_received | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Legacy prior-support response; retained in API/model and displayed in admin review, but not collected by current request form. |
| supporting_statement | TEXT / TEXT | No | No additional declared key/check | None | Legacy required statement; current form sends public story here as well as public_story. |
| support_need_description | TEXT / TEXT | Yes | No additional declared key/check | None | Private explanation of disability-related educational support need. |
| functional_impact | TEXT / TEXT | Yes | No additional declared key/check | None | Private description of functional impact; not a public diagnosis field. |
| requested_support_type | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Requested support type; complements purpose, not a foreign-key category identifier. |
| public_story | TEXT / TEXT | Yes | No additional declared key/check | None | Student-provided story intended for consented public campaign display. |
| public_display_preference | VARCHAR / VARCHAR | No | NOT NULL | Python and SQL default: first_name_initial | Public name format: first_name_initial, full_name or anonymous in current naming logic. |
| public_consent | BOOLEAN / BOOLEAN | No | NOT NULL | Python default False; SQL default false | Flag indicating consent to publishing approved public story/name format. |
| public_consent_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | None | Time consent was recorded at request creation, if given. |
| application_status | VARCHAR / VARCHAR | No | NOT NULL | Python and SQL default: submitted | Application lifecycle: submitted, under_review, changes_requested, approved, rejected or withdrawn; not all transitions implemented. |
| campaign_status | VARCHAR / VARCHAR | No | NOT NULL | Python and SQL default: unpublished | Campaign lifecycle: unpublished, active, paused, funded, closed or cancelled. |
| admin_decision_reason | TEXT / TEXT | Yes | No additional declared key/check | None | Administrative approval/rejection reason. |
| date_submitted | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Application creation/submission time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_fundraising_requests_request_id | request_id | No |

### Table 3.6: verification_documents (9 fields)

Metadata and storage references for private student verification evidence; binary files are not stored in SQL tables.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| document_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated evidence-document identifier. |
| request_id | INTEGER / INTEGER | No | FK → fundraising_requests.request_id; ON DELETE CASCADE | None | Application owning the evidence. |
| document_type | VARCHAR / VARCHAR | No | No additional declared key/check | None | Accepted evidence category, validated by upload route. |
| file_path | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Legacy URL/path retained as access fallback; privacy must be verified for historical assets. |
| storage_key | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Authenticated provider asset identifier for current private storage. |
| storage_resource_type | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Provider resource type, such as raw/image. |
| storage_format | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Stored asset format/extension. |
| storage_version | INTEGER / INTEGER | Yes | No additional declared key/check | None | Provider asset version used in private access generation. |
| upload_date | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Evidence upload-record creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_verification_documents_document_id | document_id | No |

### Table 3.7: verification_checklists (20 fields)

Administrator verification assertions and selected support-evidence pathway for an application.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| checklist_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated checklist identifier. |
| request_id | INTEGER / INTEGER | No | FK → fundraising_requests.request_id; ON DELETE CASCADE | None | Reviewed application; intended one checklist per request, not uniquely enforced by DB. |
| admin_id | INTEGER / INTEGER | Yes | FK → administrators.admin_id; ON DELETE SET NULL | None | Reviewing administrator; nullable to preserve record when administrator is removed. |
| student_identity_confirmed | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Administrator asserts student identity verified. |
| matric_number_confirmed | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Administrator asserts registration number checked. |
| department_faculty_confirmed | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Administrator asserts academic affiliation checked. |
| documents_reviewed | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Administrator asserts supplied/accepted evidence reviewed. |
| financial_need_confirmed | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Legacy financial-hardship assertion; retained but not in current required approval flags. |
| disability_evidence_confirmed | BOOLEAN / BOOLEAN | No | NOT NULL | Python default False; SQL default false | Administrator asserts disability/support eligibility evidence accepted. |
| support_need_confirmed | BOOLEAN / BOOLEAN | No | NOT NULL | Python default False; SQL default false | Administrator asserts requested support need confirmed. |
| evidence_pathway | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Selected OR-based support route. Approval requires a matching private document category on this application or an authorized institutional reference. |
| requested_amount_reasonable | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Administrator asserts amount/cost reasonableness checked. |
| duplicate_support_checked | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Administrator asserts duplicate-support check; not automatic cross-department integration. |
| decision_recorded | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Decision-completion marker; approval sets it true. |
| student_status_pathway | VARCHAR(40) / VARCHAR(40) | Yes | API enum; no SQL CHECK | None | Student ID, matriculation, admission/registration or previously verified institutional route. |
| student_status_reference | VARCHAR(500) / VARCHAR(500) | Yes | API 20–500 characters when supplied | None | Restricted prior institutional verification reference and check performed; not a diagnosis. |
| alternative_reference | VARCHAR(500) / VARCHAR(500) | Yes | API 20–500 characters when supplied | None | Restricted institutional disability-support alternative reference and check performed. |
| alternative_authorized_by | INTEGER / INTEGER | Yes | FK → administrators.admin_id; ON DELETE SET NULL | None | Platform Administrator authorizing the current alternative basis; separate from latest reviewer. |
| alternative_authorized_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | None | Server-recorded authorization time; not accepted from client input. |
| reviewed_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable); on update datetime.datetime.utcnow (Python callable) | Checklist creation/latest ORM update time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_verification_checklists_checklist_id | checklist_id | No |

### Table 3.8: donation_accounts (8 fields)

Official institutional receiving-bank instructions displayed to donors; separate from private student payout accounts.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| account_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated receiving-account identifier. |
| admin_id | INTEGER / INTEGER | No | FK → administrators.admin_id; ON DELETE NO ACTION (unspecified) | None | Administrator responsible for account record. |
| bank_name | VARCHAR / VARCHAR | No | No additional declared key/check | None | Official receiving bank name. |
| account_name | VARCHAR / VARCHAR | No | No additional declared key/check | None | Official receiving account name. |
| account_number | VARCHAR / VARCHAR | No | No additional declared key/check | None | Official receiving account number, stored as text. |
| payment_instruction | TEXT / TEXT | No | No additional declared key/check | None | External payment instructions shown to donors. |
| status | VARCHAR / VARCHAR | Yes | No additional declared key/check | active | Account visibility/status, normally active or inactive. |
| updated_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable); on update datetime.datetime.utcnow (Python callable) | Account creation/latest ORM update time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_donation_accounts_account_id | account_id | No |

### Table 3.9: donation_records (15 fields)

External-payment donation submission, private proof metadata and administrative verification decision.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| donation_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated donation identifier. |
| donor_id | INTEGER / INTEGER | No | FK → donors.donor_id; ON DELETE NO ACTION (unspecified) | None | Donor submitting donation. |
| request_id | INTEGER / INTEGER | No | FK → fundraising_requests.request_id; ON DELETE CASCADE | None | Target application/campaign. |
| amount | NUMERIC(12, 2) / NUMERIC(12, 2) | No | No additional declared key/check | None | Submitted donation amount, credited only after verification. |
| transaction_reference | VARCHAR / VARCHAR | No | UQ | None | Unique external payment reference. |
| proof_file | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Legacy receipt URL/path; private-storage fallback risk. |
| proof_storage_key | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Authenticated private proof asset identifier. |
| proof_storage_resource_type | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Provider resource type for proof. |
| proof_storage_format | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Stored proof asset format. |
| proof_storage_version | INTEGER / INTEGER | Yes | No additional declared key/check | None | Provider version for private proof access. |
| donation_date | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Record creation timestamp; not a donor-entered external bank-payment date. |
| verification_status | VARCHAR / VARCHAR | Yes | No additional declared key/check | pending | Donation state, normally pending, verified or rejected. |
| rejection_reason | TEXT / TEXT | Yes | No additional declared key/check | None | Administrative reason when donation is rejected. |
| verified_by | INTEGER / INTEGER | Yes | FK → administrators.admin_id; ON DELETE NO ACTION (unspecified) | None | Administrator who verified donation. |
| verified_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | None | Recorded verification time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_donation_records_donation_id | donation_id | No |
| ix_donation_records_transaction_reference | transaction_reference | Yes |

### Table 3.10: reports (5 fields)

Administrative report metadata, manual notes and versioned calculated financial snapshots stored in the existing description field.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| report_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated report identifier. |
| admin_id | INTEGER / INTEGER | No | FK → administrators.admin_id; ON DELETE NO ACTION (unspecified) | None | Administrator who created report record. |
| report_type | VARCHAR / VARCHAR | No | No additional declared key/check | None | Report classification/name. |
| report_description | TEXT / TEXT | No | No additional declared key/check | None | Manual report narrative, or schema-versioned JSON for a calculated financial snapshot. |
| date_generated | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Report record creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_reports_report_id | report_id | No |

### Table 3.11: notifications (6 fields)

Private in-application workflow messages for an individual user.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| notification_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated notification identifier. |
| user_id | INTEGER / INTEGER | No | FK → users.user_id; ON DELETE CASCADE | None | Recipient user. |
| title | VARCHAR / VARCHAR | No | No additional declared key/check | None | Notification heading. |
| message | TEXT / TEXT | No | No additional declared key/check | None | Notification content. |
| is_read | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Whether recipient marked message read. |
| created_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Notification creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_notifications_notification_id | notification_id | No |

### Table 3.12: disbursements (15 fields)

Administrative record of external payout/purchase; does not execute a bank transfer.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| disbursement_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated payout record identifier. |
| request_id | INTEGER / INTEGER | No | FK → fundraising_requests.request_id; ON DELETE CASCADE | None | Campaign whose verified funds are being recorded as disbursed. |
| admin_id | INTEGER / INTEGER | Yes | FK → administrators.admin_id; ON DELETE SET NULL | None | Recording Platform Administrator; FK nullable to retain history. |
| recipient_type | VARCHAR / VARCHAR | No | No additional declared key/check | None | Current recipient category: school, hostel, hospital, vendor or student_exception; free text in DB. |
| recipient_name | VARCHAR / VARCHAR | No | No additional declared key/check | None | Institution/vendor/student receiving-payment name. |
| amount_disbursed | NUMERIC(12, 2) / NUMERIC(12, 2) | No | No additional declared key/check | None | Amount recorded as paid externally. |
| payment_reference | VARCHAR / VARCHAR | No | UQ; indexed | None | Unique external payout reference. New inputs are trimmed; historical duplicates/blank/padded references block migration for reviewed reconciliation. |
| evidence_file | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Legacy payout evidence URL/path. |
| evidence_storage_key | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Authenticated private payout-evidence asset identifier. |
| evidence_storage_resource_type | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Provider resource type for evidence. |
| evidence_storage_format | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Stored evidence format. |
| evidence_storage_version | INTEGER / INTEGER | Yes | No additional declared key/check | None | Provider version for evidence access. |
| disbursement_status | VARCHAR / VARCHAR | Yes | No additional declared key/check | disbursed | Payout record state; route currently sets disbursed. |
| disbursement_notes | TEXT / TEXT | Yes | No additional declared key/check | None | Optional private administrative notes/justification. |
| disbursed_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Payout record creation time, not independently verified bank settlement. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_disbursements_disbursement_id | disbursement_id | No |
| ix_disbursements_payment_reference | payment_reference | Yes |

The model and migrations both declare **ix_disbursements_payment_reference**, a **unique** payment_reference index after Stage 2 revision 20261022_07. It is one of 22 explicit indexes in both metadata and the verified schema; no new application field/table was added.

### Table 3.13: admin_invite_tokens (8 fields)

Invitation lifecycle for controlled administrator onboarding; raw invitation token is confidential.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| token_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated invitation identifier. |
| token | VARCHAR / VARCHAR | No | UQ | None | Unique invitation bearer token; must never appear in defense SQL output. |
| created_by_admin_id | INTEGER / INTEGER | Yes | FK → administrators.admin_id; ON DELETE NO ACTION (unspecified) | None | Administrator who issued invitation. |
| is_used | BOOLEAN / BOOLEAN | Yes | No additional declared key/check | False | Whether invitation has been consumed. |
| used_by_user_id | INTEGER / INTEGER | Yes | FK → users.user_id; ON DELETE NO ACTION (unspecified) | None | User who consumed invitation. |
| revoked_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | None | Revocation time where applicable. |
| expires_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | No | No additional declared key/check | None | Invitation expiration time. |
| created_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Invitation creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_admin_invite_tokens_token | token | Yes |
| ix_admin_invite_tokens_token_id | token_id | No |

### Table 3.14: activity_logs (7 fields)

Administrative action history; does not itself guarantee an immutable or comprehensive financial ledger.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| log_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated activity identifier. |
| admin_id | INTEGER / INTEGER | Yes | FK → administrators.admin_id; ON DELETE SET NULL | None | Acting administrator, nullable after administrative deletion. |
| action | VARCHAR / VARCHAR | No | No additional declared key/check | None | Administrative action name. |
| target_type | VARCHAR / VARCHAR | Yes | No additional declared key/check | None | Optional affected entity classification. |
| target_id | INTEGER / INTEGER | Yes | No additional declared key/check | None | Optional affected entity identifier; generic reference, not a declared foreign key. |
| details | TEXT / TEXT | Yes | No additional declared key/check | None | Optional action details; may be confidential and should not be projected indiscriminately. |
| created_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Action record creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_activity_logs_log_id | log_id | No |

### Table 3.15: refresh_tokens (6 fields)

Hashed refresh-token lifecycle for session renewal/revocation; token hashes remain confidential.

| Field | PostgreSQL type / SQLite declaration | NULL allowed | Keys and constraints | ORM default / update | Description |
| --- | --- | --- | --- | --- | --- |
| token_id | INTEGER / INTEGER | No | PK; generated integer | None | Generated refresh record identifier. |
| user_id | INTEGER / INTEGER | No | FK → users.user_id; ON DELETE CASCADE | None | User whose session may be renewed. |
| token_hash | VARCHAR / VARCHAR | No | UQ | None | Unique hash of refresh bearer token; never display in defense output. |
| expires_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | No | No additional declared key/check | None | Refresh-token expiration time. |
| revoked_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | None | Revocation time where applicable. |
| created_at | TIMESTAMP WITHOUT TIME ZONE / DATETIME | Yes | No additional declared key/check | datetime.datetime.utcnow (Python callable) | Refresh record creation time. |

Declared model indexes:

| Index name | Column(s) | Unique |
| --- | --- | --- |
| ix_refresh_tokens_token_hash | token_hash | Yes |
| ix_refresh_tokens_token_id | token_id | No |

## Relationships and Cardinality

All **20 FK relationships** are enumerated below. A child normally references one parent; nullable FK columns permit no parent reference. Parent-to-child cardinality is one-to-many unless a true unique child-FK constraint exists. The current one-profile/one-checklist intent is not such a constraint.

| Child field | Parent field | Child FK nullable | ON DELETE declared |
| --- | --- | --- | --- |
| administrators.user_id | users.user_id | No | CASCADE |
| donors.user_id | users.user_id | No | CASCADE |
| notifications.user_id | users.user_id | No | CASCADE |
| refresh_tokens.user_id | users.user_id | No | CASCADE |
| students.user_id | users.user_id | No | CASCADE |
| activity_logs.admin_id | administrators.admin_id | Yes | SET NULL |
| admin_invite_tokens.created_by_admin_id | administrators.admin_id | Yes | NO ACTION (unspecified) |
| admin_invite_tokens.used_by_user_id | users.user_id | Yes | NO ACTION (unspecified) |
| donation_accounts.admin_id | administrators.admin_id | No | NO ACTION (unspecified) |
| fundraising_requests.student_id | students.student_id | No | CASCADE |
| reports.admin_id | administrators.admin_id | No | NO ACTION (unspecified) |
| disbursements.request_id | fundraising_requests.request_id | No | CASCADE |
| disbursements.admin_id | administrators.admin_id | Yes | SET NULL |
| donation_records.donor_id | donors.donor_id | No | NO ACTION (unspecified) |
| donation_records.request_id | fundraising_requests.request_id | No | CASCADE |
| donation_records.verified_by | administrators.admin_id | Yes | NO ACTION (unspecified) |
| verification_checklists.request_id | fundraising_requests.request_id | No | CASCADE |
| verification_checklists.admin_id | administrators.admin_id | Yes | SET NULL |
| verification_checklists.alternative_authorized_by | administrators.admin_id | Yes | SET NULL |
| verification_documents.request_id | fundraising_requests.request_id | No | CASCADE |

### ORM relationship configuration

The ORM also has in-memory ownership/cascade behavior distinct from SQL FK ON DELETE. A uselist=False relationship is not a UNIQUE constraint. ORM delete-orphan cascade is not proof that financial-record deletion is acceptable; route guards and institutional retention rules must still be respected.

| Parent model table | Relationship attribute → target | ORM collection? | ORM cascade |
| --- | --- | --- | --- |
| users | student → students | No | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| users | donor → donors | No | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| users | admin → administrators | No | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| users | notifications → notifications | Yes | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| users | refresh_tokens → refresh_tokens | Yes | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| administrators | user → users | No | CascadeOptions('merge,save-update') |
| administrators | checklists → verification_checklists | Yes | CascadeOptions('merge,save-update') |
| administrators | donation_accounts → donation_accounts | Yes | CascadeOptions('merge,save-update') |
| administrators | reports → reports | Yes | CascadeOptions('merge,save-update') |
| administrators | verified_donations → donation_records | Yes | CascadeOptions('merge,save-update') |
| administrators | disbursements → disbursements | Yes | CascadeOptions('merge,save-update') |
| administrators | invite_tokens → admin_invite_tokens | Yes | CascadeOptions('merge,save-update') |
| administrators | activity_logs → activity_logs | Yes | CascadeOptions('merge,save-update') |
| donors | user → users | No | CascadeOptions('merge,save-update') |
| donors | donations → donation_records | Yes | CascadeOptions('merge,save-update') |
| notifications | user → users | No | CascadeOptions('merge,save-update') |
| refresh_tokens | user → users | No | CascadeOptions('merge,save-update') |
| students | user → users | No | CascadeOptions('merge,save-update') |
| students | requests → fundraising_requests | Yes | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| activity_logs | admin → administrators | No | CascadeOptions('merge,save-update') |
| admin_invite_tokens | created_by_admin → administrators | No | CascadeOptions('merge,save-update') |
| admin_invite_tokens | used_by_user → users | No | CascadeOptions('merge,save-update') |
| donation_accounts | admin → administrators | No | CascadeOptions('merge,save-update') |
| fundraising_requests | student → students | No | CascadeOptions('merge,save-update') |
| fundraising_requests | documents → verification_documents | Yes | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| fundraising_requests | checklist → verification_checklists | No | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| fundraising_requests | donations → donation_records | Yes | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| fundraising_requests | disbursements → disbursements | Yes | CascadeOptions('delete,delete-orphan,expunge,merge,refresh-expire,save-update') |
| reports | admin → administrators | No | CascadeOptions('merge,save-update') |
| disbursements | request → fundraising_requests | No | CascadeOptions('merge,save-update') |
| disbursements | admin → administrators | No | CascadeOptions('merge,save-update') |
| donation_records | donor → donors | No | CascadeOptions('merge,save-update') |
| donation_records | request → fundraising_requests | No | CascadeOptions('merge,save-update') |
| donation_records | verifier → administrators | No | CascadeOptions('merge,save-update') |
| verification_checklists | request → fundraising_requests | No | CascadeOptions('merge,save-update') |
| verification_checklists | admin → administrators | No | CascadeOptions('merge,save-update') |
| verification_documents | request → fundraising_requests | No | CascadeOptions('merge,save-update') |

### Important integrity boundaries

1. students.user_id, donors.user_id and administrators.user_id are not unique. The application intends one role profile per user, but the database can contain duplicates or multiple profile types for one account.
2. verification_checklists.request_id is not unique despite the scalar request.checklist relationship.
3. Email, matriculation number, staff identifier, donation transaction reference, invitation token and refresh-token hash retain their unique indexes. Stage 2 adds a seventh unique key on disbursements.payment_reference, after a blocking historical-data preflight.
4. No foreign key links activity_logs.target_id to a specific entity: it is a generic identifier paired with target_type.
5. The database does not contain a category lookup entity. requested_support_type and purpose are text fields with different form semantics. A category table would be a future design change, not a factual correction to this dictionary.
6. Reports retain manual narrative metadata and may also store schema-versioned calculated financial snapshots as JSON in report_description. There are no separate report-total columns; do not invent such fields in this dictionary.
7. New private evidence uses storage-key metadata. The dictionary's presence of a legacy URL does not certify that the historical asset is private.
8. Medical/support evidence, student banking, private impact statements, passwords, invitation tokens and refresh-token hashes must not be included in public campaign output or projected SQL results.

## Legacy and Backward-Compatibility Fields

| Field(s) | Current use | Classification / defense wording |
| --- | --- | --- |
| fundraising_requests.status | Routes still update it; dashboard payloads/older consumers still read it | Active compatibility mirror. Keep until all consumers and migrations are reviewed; separate application_status/campaign_status are current authoritative lifecycle dimensions. |
| reason_for_request | Required create schema/model; current form sends support_need_description into it | Still required compatibility/current API field; not obsolete merely because text overlaps. |
| supporting_statement | Required model/API; current form copies public_story; admin review displays it | Still consumed. Explain duplication before any deprecation; do not describe all legacy statement content as safely public. |
| parent_or_guardian_occupation | API/model retained; absent from current form | Obsolete poverty-based collection for the new scope, but stored legacy data/clients may depend on it. Candidate for later deprecation, not automatic deletion. |
| previous_support_received | API/model/admin review retained; absent from current form | Legacy input, potentially still relevant to repeat-assistance assessment. Requires policy decision, not blind deletion. |
| verification_checklists.financial_need_confirmed | Accepted/saved by checklist routes; not a required current approval flag | Legacy hardship assertion; do not mislabel it as mandatory disability proof. Deprecation requires review. |
| verification_documents.file_path | Legacy access fallback | Compatibility field with unresolved historical privacy; replace only through a reviewed storage migration. |
| donation_records.proof_file | Legacy proof access fallback | Compatibility field; keep until old receipts and consumers are reconciled securely. |
| disbursements.evidence_file | Legacy evidence access fallback | Compatibility field; same controlled migration requirement. |
| New public/privacy/lifecycle fields | Used by approval/publication/serialization | Required implemented design, not disposable “extra” fields. |
| administrators.is_super_admin | Used by server authorization, invites, receiving-account management, payouts and account actions | Required privilege flag. Do not replace it with a new public self-registration role or grant it to all admins as a migration default. |
| account_status/suspended_at/suspension_reason | Used by current account authorization/management | Required user-account controls; an upgrade leaving them absent is incomplete. |

The six tables missing from the old nine-table chapter are verification_checklists, notifications, disbursements, admin_invite_tokens, activity_logs and refresh_tokens. Together they contain **62 columns**. They support real workflows/security and must be documented, not removed to force a nine-table presentation.

## Interpretation of the Missing support_category

The old report lists support_category, but **no such column exists in the inspected model or fresh migrated database**. Its old declaration “Integer, size 100” is also unsuitable for a text classification. Correct the dictionary to document actual purpose and requested_support_type, including which form value maps to each. Do not add support_category or rename existing columns just to preserve an inaccurate table.

## Verified Schema Qualification

Stage 2 reran the Stage 1B fresh, legacy and previously stamped _05 schema tests against current metadata through 20261022_07. Supported fixtures contain all 15 application tables/148 columns, 19 FK declarations and 22 explicit indexes. Alembic comparisons including types and server defaults returned no differences. Historical duplicate payout references now block _07 for review without deleting records. The six required privacy/lifecycle fields retain their consistent NOT NULL/server-default contract.

The four formerly missing fields are users.account_status, users.suspended_at, users.suspension_reason and administrators.is_super_admin. The forward reconciliation adds them without granting Platform Administrator privilege to ordinary admins or clearing existing suspension/grant data. Valid modern states and financial rows are preserved; unknown states, orphans, unsupported schemas or missing unique keys require review instead of automatic cleanup.

A separate backed-up Stage 2 demo copy has been upgraded and verified; the Stage 1B copy remains unchanged. The original campusaid.db and production schema remain untouched and are not claimed to be current. PostgreSQL execution and the final browser-based rehearsal remain outstanding. See docs/archive/2026-10/STAGE1B_MIGRATION_CORRECTIONS.md and docs/archive/2026-10/STAGE2_FINANCIAL_INTEGRITY.md.


## Stage 3 verification correction

Revision 20261022_08 adds five nullable checklist fields and one named authorizer FK without inferring authorization for old rows. Current schema: 15 application tables, 153 fields, 20 FKs, 22 explicit indexes; existing seven unique keys retained. Two independent evidence groups are enforced by backend/verification.py. A single accepted support document is sufficient; student-status evidence is a separate requirement. A documented institutional alternative requires Platform Administrator authorization, recorded privately with actor/time and an activity entry. There is no photograph requirement. Application approval may remain unpublished without consent/story. No existing personal database or original Word report was changed. See STAGE3_VERIFICATION_PRIVACY_ACCESSIBILITY.md for tested scope and limitations.


### Stage 4 reporting clarification

Stage 4 adds no tables, columns or migrations. Calculated reports reuse `reports.report_description` for versioned JSON snapshots derived from donation and recorded disbursement records. These are calculation-time snapshots, not an immutable bank ledger or historical cash-closing balance. The academic actor model remains Student, Donor and Administrator; `is_super_admin` remains an internal administrative permission flag, not a fourth actor.


## Final-workflow dictionary addendum (revision 09)

The existing-table dictionaries above retain their original fields. Add these nullable fields: fundraising_requests.fulfillment_status VARCHAR(30), fulfillment_note TEXT, fulfilled_at DATETIME, fulfilled_by INTEGER FK administrators ON DELETE SET NULL; notifications.enquiry_id INTEGER FK enquiries ON DELETE SET NULL; disbursements.approved_purpose VARCHAR, payment_reason TEXT, recipient_verification TEXT, recipient_confirmed_at DATETIME, policy_version VARCHAR(30). Historical NULL means unknown, not verified or fulfilled.

The complete per-field dictionaries for support_request_drafts (6), enquiries (9) and enquiry_messages (10), including nullability, keys, ORM defaults, relationships and API validation, are in section 4 of [Final workflows](../archive/2026-10/FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md). These are supporting entities; they do not add academic actors. The actual schema retains is_super_admin as an internal Administrator permission flag. New student banking collection and new direct student payouts are prohibited, even where earlier dictionary descriptions mention the old exception. Do not copy the earlier 15-table count or old policy into the final report.
