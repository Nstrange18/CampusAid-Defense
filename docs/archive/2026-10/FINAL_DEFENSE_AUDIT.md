> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# CampusAid Final Defense Readiness Audit

Audit date: 22 October 2026
Repository: C:\Projects\CampusAid
Reviewed branch and commit: main, 9ef53e8ed00001b71ccf14a551c32ac361b66c94
Scope: supplied project report, official defense guidelines, current source, five migration files, existing tests and read-only metadata of the local SQLite file. No production data or configuration values were accessed.

## 1 Executive Summary

**Overall readiness: PARTIAL. The core application exists, but the report and current implementation are not yet sufficiently aligned for an unqualified final-defense demonstration.** The immediate task is to reconcile the report, select and prepare a safe demonstration database, and rehearse the five objectives. This audit does not authorize or apply fixes.

The supplied report is more extensive than the pasted prompt anticipates: it contains Chapters 1–5, references, source listings and sample-output captions. Chapters 4–5 and both sets of duplicated appendices were included in this review. “Campus Gate” in the spoken note has been treated as a reference to CampusAid, matching the repository, report and project title.

### Findings at a glance

| Measure | Result |
| --- | --- |
| Objectives fully supported as written | 0 of 5 |
| Objectives partially supported | 5 of 5 |
| Objectives entirely absent | 0 of 5; all have some implemented foundation |
| Distinct absent or unsupported report capabilities | 8; defined below, not an exhaustive count of bugs |
| Logical report tables represented in current models | 9 of 9 |
| Report table designs matching completely | 0 of 9 |
| Report table designs with discrepancies | 9 of 9 |
| Current model application tables | 15 |
| Current model columns | 148 |
| Report tables and listed fields | 9 tables, 61 fields |
| Report fields matching a current column name | 60; support_category has no matching column |
| Undocumented columns within the nine mapped tables | 31 |
| Additional undocumented supporting tables | 6, containing 57 columns |
| Local SQLite file application tables | 12, with an older schema; no alembic_version |
| Existing unit tests executed | 9 passed, 0 failures, 0 errors |
| Critical findings | 0 |
| High-priority findings | 13 |
| Medium-priority findings | 15 |
| Low-priority findings | 1 |

The eight absent/unsupported report capabilities counted above are: (1) calculated stored financial reports; (2) report export advertised in the class diagram; (3) actual integration with departmental/faculty fundraising systems; (4) automatic historical/cross-department duplicate-aid prevention beyond the existing sequential open-request check; (5) a comprehensive searchable administrative archive; (6) donor entry of the external payment date; (7) administrator entry of a different verified amount/verification comment; and (8) an enforced link between approval and acceptable evidence or a recorded institutional-verification alternative. These are capability gaps, not eight entirely missing objectives. Missing diagrams, format errors and runtime verification limits are counted separately in the discrepancy register.

**Do not reduce the implementation to nine tables to match the report.** The extra supporting tables are legitimate and necessary. Update the design documentation to describe the complete inventory and distinguish application tables from Alembic's bookkeeping table.

### What the official guidelines actually require

The guideline document requires a 20-minute defense: 5 minutes of slides, 10 minutes running the program and 5 minutes for questions/scoring. Slides must cover abstract, objectives, Level-1 or Level-2 DFD, and sample input/output **designs**; it explicitly says not to substitute screenshots for those design slides. Screenshots are mentioned separately in the practical objective demonstration and final deliverables.

Member 1 must show that documented database design agrees with actual tables/structures and demonstrate form input populating database tables. Member 2 must show each objective working, with corresponding input/output. Member 3 must explain unit functions and integrated modules. Marks are individual. Two supervisor-signed soft-bound copies are required to defend. The guidelines list 28–29 October 2026 as the defense dates; the team's exact slot must be confirmed from its grouping. Four black hard-bound copies, two CDs and final submission by 4 November 2026 are also specified. These administrative requirements were read, not verified as completed.

### Evidence and status rules

- PASS: inspected implementation supports the stated behavior in the indicated scope; it is not a claim that an end-to-end browser test passed.
- PARTIAL: a foundation exists but some scope, enforcement, reporting or verification is missing.
- FAIL: an inspected claim is contradicted or a required artifact/feature is absent.
- UNVERIFIED: runtime, deployed schema, accessibility behavior or external service state was not safely established.
- NOT APPLICABLE: theoretical/future material or behavior outside the intended manual-payment design.
- Evidence is labeled as document extraction, visual diagram inspection, source inspection, local database metadata, isolated unit test or synthetic probe.

No application source, original Word file, environment file or database was changed. Tests were isolated from database access. Temporary image previews outside the repository were authorized explicitly. The only project file created is this audit report.

### Document locators and page-number limitation

Exact final rendered page numbers are **UNVERIFIED**. No LibreOffice renderer is available on this Windows host and no packages were installed. The Word package contains cached contents/list fields and 17 lastRenderedPageBreak markers; these are not sufficient to establish reliable pagination for the entire report. The contents already disagree with the figure/table lists and omit later chapters.

Accordingly, this audit cites section numbers, table/figure labels and, for ambiguous duplicated content, zero-based body-block indices from word/document.xml. Cached TOC pages are only navigation clues: §1.3 is listed at page 11; §3.3.3 at page 31; §3.3.4 at page 38; §3.3.5 at page 41. These are **not certified page references**. Add verified PDF page numbers after the report has been repaired and exported.

The four actual embedded UML image files were extracted to a temporary directory and visually inspected. That confirms their content but not their final printed size, clipping or placement.

## 2 Extracted Project Objectives

The following five objectives are quoted exactly from §1.3, body blocks 80–84. They were not rewritten before assessment.

1. “Implement a centralized database that acts as verifiable proof of all collections and disbursements, providing a visible financial trail to ensure transparency.”
2. “Design an accessible frontend dashboard that allows donors to contribute from any location, removing the constraints of physical solicitation and increasing awareness.”
3. “Develop a unified backend that integrates all departmental and faculty fundraising efforts into a single, coordinated system to prevent the duplication of aid.”
4. “Digitize administrative filing by replacing paper files with a searchable and secure digital archive, enabling efficient long-term reporting.”
5. “Design the system architecture for confidential interaction, ensuring the entire process from application to disbursement is discreet and protects the student from the social stigma of campus poverty.”

The target in the formal title is students with physical disabilities. Objective 5's poverty wording and the declaration's older terminology should be aligned with that scope. The cover/declaration also contain “Design an Implementation,” which should be checked against the approved title.

### Project claim inventory

| Report location | Significant claim | Type | Evidence and assessment |
| --- | --- | --- | --- |
| Abstract; §1.1–1.5 | CampusAid supports students with physical disabilities at UNN | Implemented scope/intended benefit | Disability support fields and review pathways exist. Institution-specific matric/department verification is manual, not integrated. Outcomes such as increased participation are UNVERIFIED. |
| §1.2 | Manual approaches have physical, trust, reach and recordkeeping problems | Problem/theoretical background | Not a software test result. Do not claim field research was performed merely because these statements appear. |
| §1.3–1.4 | Five objectives eliminate fragmentation, provide trails and confidentiality | Implementation goals | All PARTIAL under strict wording; see matrix. |
| §1.6 | Limited data, time, internet access and large-scale testing | Study limitations | Consistent with the need to qualify performance and adoption claims. |
| §1.7; §2.1.1 | Definitions of fundraising, disability, support and transparency | Theory | Not a requirement for implementing separate software modules. Definition of disability is broader than mobility; confirm inclusion scope with supervisor. |
| §2.1.2 | React, FastAPI/Python, PostgreSQL; asynchronous processing “without lagging”; secure ACID storage | Technology plus performance guarantee | Frameworks are present. Local fallback is SQLite; PostgreSQL deployment is UNVERIFIED. Most database routes are synchronous def handlers. ACID does not guarantee absence of application bugs or all corruption. |
| §2.2–2.3 | Reviewed literature lacks integrated campus support workflow | Literature/research gap | Not independently re-researched in this audit; inconsistent Adekoya years and repeated text found. |
| §3.1 | OOADM/UML is the adopted modeling approach | Methodological description | UML images exist. Rejecting Agile because it “does not provide proper material” for UML is an overstatement; UML can be used alongside iterative development. |
| §3.2.1 | Existing campus fundraising is manual/informal | Existing-system description | Cannot be verified from repository; avoid claiming institution-wide empirical validation. |
| §3.2.2 | Three principal roles; external payments and admin verification | Implemented architecture/workflow | Supported, with super-administrator permissions as an admin subtype. Payments are not executed by CampusAid. |
| §3.2.2.2 | Approval, manual payment, proof review, progress, disbursement | Implemented workflow | Core steps exist; important evidence/transaction/state gaps remain. |
| §3.2.3 | Three tiers, Cloudinary storage, donor-supplied payment date | Architecture/input | Tiers and private-upload code supported; payment-date entry absent. |
| §3.3.1–3.3.2 | Class and sequence figures reflect implementation | Design artifact | Partial; relationships, methods, privacy/upload/disbursement steps differ. |
| §3.3.3 | Nine database table designs | Design artifact | All nine logical entities exist; all nine have field/constraint discrepancies. Six supporting tables omitted. |
| §3.3.4–3.3.5 | Inputs, outputs, reports, validation and role limits | Implemented claims | Itemized in section 9; some financial fields/reports do not exist as described. |
| §4.1–4.2 | Windows/VS Code/hardware; Vercel/Render/Neon/Cloudinary deployment | Environment/history | Application stack supported in source; hardware and current cloud configuration UNVERIFIED. Architecture/DFD captions lack corresponding images. |
| §4.3 | All endpoints tested and practical local testing performed | Historical testing claim | Nine limited automated unit tests exist; “all endpoints tested” cannot be established from supplied evidence. Two testing figure images absent. |
| §4.4.1 | Start backend inside backend directory with uvicorn main:app | Operational instruction | FAIL for package-relative imports; use repository-root package path in the corrected manual. |
| §5.1–5.2 | Improved equity, reduced stigma, adoption recommended | Claimed outcome/recommendation | Intended benefits and adoption recommendations; not demonstrated user-study results. |
| §5.3 | Payment gateway, stronger accessibility and institutional API integration | Future work | Do not score these as implemented. WCAG does not require building a screen reader into the app; it requires compatibility with assistive technologies. |
| Appendix A/B | Complete source listing and sample outputs | Submission artifact | Duplicate listings, mismatch with current App.jsx additions, broken/missing output images. |

## 3 Objective Compliance Matrix

| Objective | Report Reference | Frontend | Backend | Database | Evidence | Status | Gap | Defense Demo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Central database and visible collection/disbursement trail | §1.3 objective 1 | AdminDashboard overview/disbursements, DonationHistory, RequestStatus | POST /donors/donations; PUT /admin/donations/{id}/verify; POST /admin/disbursements; GET /admin/dashboard | donation_records, fundraising_requests, disbursements, activity_logs, users/profiles | Source; unit currency/privacy tests; decimal-string probe | PARTIAL | Stored records are manual evidence, not bank reconciliation; dashboard sum bug; disbursement race and report generator gaps; donor access to disbursement detail is absent | Record a dummy contribution, show pending does not count, verify once, show numeric total, record disbursement with synthetic receipt and trace IDs. Do not claim money actually moved. |
| 2 Accessible donor dashboard and remote participation | §1.3 objective 2 | LandingPage, CampaignListing/Details, DonorDashboard, UploadDonationProof | GET /campaigns and /campaigns/{id}; POST /donors/donations; proof upload | donors, users, fundraising_requests, donation_accounts, donation_records | Source layout/forms and contrast calculation; no browser accessibility test | PARTIAL | Donor workflow exists and CSS is responsive; inaccessible names/errors and failing contrast pairs; no measured awareness/reach outcome | Use keyboard to browse a consented campaign, read official payment instructions and submit only a dummy receipt on an isolated environment. |
| 3 Unified backend and prevention of duplicated aid | §1.3 objective 3 | StudentDashboard active-request guard, AdminChecklist duplicate review | POST /students/requests sequential open-request check; review checklist and approval | students.matric_number unique; fundraising_requests; verification_checklists | Source constraints/queries; no concurrency integration tests | PARTIAL | No connection to departmental fundraising systems or historical category/period aid matching; simultaneous submission bypass remains possible | Demonstrate one pending request blocks a second ordinary submission; explain manual review and the limits honestly. |
| 4 Searchable secure digital archive and long-term reporting | §1.3 objective 4 | AdminCampaigns/AdminUsers search, donor history filtering, AdminReports | Administrative lists, reports GET/POST; own donation history | reports, requests, documents, donations, logs, notifications | Source search filters, report generator and model | PARTIAL | Only list-specific search; no comprehensive archive; reports are typed descriptions rather than computed summaries; retention/backups unverified | Search synthetic campaign/user/reference and trace the same record to DB; show actual report-note behavior without pretending a financial export exists. |
| 5 Confidential application-to-disbursement interaction | §1.3 objective 5 | Separate private/public fields, consent and name choice, authorized document buttons | Role dependencies, owner filters, public serializers, private signed access, super-admin financial writes | public_consent/story/name fields; storage metadata; role/super-admin, audit and token tables | Passing privacy tests and code review | PARTIAL | New-document privacy supported; legacy public URLs and local uploads remain risks; no end-to-end access tests; JWT logout limits; private disbursement privacy is admin-scoped rather than public transparency | Compare synthetic anonymous public JSON with admin view; reject donor/student access to admin/evidence endpoints; show short-lived link only for dummy evidence. |

### Data flow for demonstrating each objective

Registration: React form → POST /auth/register → users + students/donors → automatic login → /auth/me.
Application: RequestForm → POST /students/requests → fundraising_requests submitted/unpublished → separate document upload → verification_documents metadata and Cloudinary authenticated asset.
Review: admin request/evidence → checklist save → approval/rejection → request lifecycle + notification + activity_log. Approval currently activates the campaign in the same operation; there is not a mandatory separate “publish after approval” stage.
Donation: donor external transfer outside application → donation record pending → separate receipt upload → admin manual receipt check → locked verification updates amount_raised and notifications/logs.
Disbursement: super-admin records an external payment → disbursements + student notification/log → optional separate evidence upload → fully funded campaign closes when recorded cumulative disbursements reach raised amount.
Reporting: dashboard calculates selected live metrics; report form saves a type and description. It does not calculate the report metrics itself.

## 4 Database Audit

### 4.1 Actual database engines and evidence boundaries

backend/database.py:6 defaults to sqlite:///./campusaid.db, but DATABASE_URL can select PostgreSQL. backend/main.py loads dotenv before importing the database. This audit did not inspect secret connection values or access production.

The local campusaid.db was opened read-only with sqlite URI mode=ro and PRAGMA query_only=ON. Only table/column/FK/index metadata was read. It contains 12 application tables and no Alembic version table. It is an older file, not proof of the schema currently used by a running server. In particular, it lacks three entire current model tables (admin_invite_tokens, activity_logs and refresh_tokens), user account-status columns, the super-admin flag, new request lifecycle/privacy columns and private-storage fields. Money columns remain FLOAT.

The current models define 15 application tables. A migrated database normally also includes alembic_version, giving 16 user-schema tables if that bookkeeping table is included. Do not state “exactly fifteen total tables” without saying whether migration metadata is excluded.

The migration chain is 20260904_01 → 20260904_02 → 20260905_03 → 20260906_04 → 20260906_05. Reading it is not equivalent to checking the deployed migration version. The first revision imports current Base metadata and calls create_all for missing tables, which does not add columns to already existing tables. None of these revisions explicitly adds account_status/suspension fields or is_super_admin to an old users/administrators table; existing old databases need a complete diff before any separately authorized migration plan.

### 4.2 Table-by-table comparison

| Report Table | Actual Table | Columns Match? | Constraints Match? | Relationships Match? | Status | Corrections Needed |
| --- | --- | --- | --- | --- | --- | --- |
| Table 1 Users | users | 7 report vs 10 model; 3 omitted | No: phone NULL, lengths, timestamps/defaults | User/profile associations exist; enforcement of one profile row per user needs unique FK | PARTIAL | Include status/suspension; correct nullable/size/default and password-hash terminology |
| Table 2 Students | students | All 7 names match | No: string lengths and student_status null/default semantics | FK users.user_id exists; user_id not unique | PARTIAL | Correct data dictionary; distinguish ORM uselist=False from DB uniqueness |
| Table 3 Donors | donors | All 5 names match | No: lengths, nullable donor_type/default | FK users.user_id exists; user_id not unique | PARTIAL | Document individual default and nullable donor_type |
| Table 4 Administrators | administrators | is_super_admin missing | No: staff_id/position required in model; lengths | FK users.user_id exists; user_id not unique | PARTIAL | Add super-admin authority and actual constraints |
| Table 5 Support Requests | fundraising_requests | support_category absent; 18 actual fields omitted | No: status/defaults/nulls and lengths | Student FK, documents, donations, checklist and disbursement relations exist | PARTIAL | Use actual table/field names and distinct application/campaign states |
| Table 6 Verification Documents | verification_documents | 4 storage columns omitted | No: file_path now optional; lengths/date default | Request FK exists | PARTIAL | Describe authenticated asset metadata and authorized access, not mandatory permanent path |
| Table 7 Donation Accounts | donation_accounts | All 8 names match | No: payment_instruction NULL claim, lengths/status/timestamps | Administrator FK exists | PARTIAL | Correct required instruction and super-admin mutation permissions |
| Table 8 Donation Records | donation_records | 5 metadata/rejection fields omitted | No: proof optional, donation_date DateTime, lengths/status | Donor/request/verifier FKs exist | PARTIAL | Document two-step proof flow, timestamps and rejection metadata |
| Table 9 Reports | reports | All 5 names match | No: description required, lengths/date default | Administrator FK exists | PARTIAL | Correct schema and describe report notes rather than calculated snapshots |

Additional legitimate entities: verification_checklists, notifications, disbursements, admin_invite_tokens, activity_logs and refresh_tokens. Their full fields appear in section 5 and should be in the database chapter or a clearly cross-referenced technical appendix.

### 4.3 Relationship and constraint interpretation

users → students/donors/administrators is represented by a non-null user_id FK in each profile table. ORM uselist=False expresses application navigation, not a database UNIQUE constraint on the FK. The three user_id FKs have no such uniqueness constraints. Likewise, verification_checklists.request_id is not unique despite the request-side uselist=False; a read-before-create check is not concurrency-safe uniqueness.

students → fundraising_requests is one-to-many. Requests have one-to-many documents, donations and disbursements; a checklist is intended as one-to-one. Donations reference donor, request and optional verifying admin. Donation accounts/reports reference an administrator. Notifications and refresh tokens reference a user. Disbursements and activity logs retain nullable admin relationships using SET NULL; most request-child FKs use CASCADE. Several role-profile/user-child ORM cascades also delete orphans.

Runtime account deletion is guarded by financial/history checks in backend/routes/admin.py:665–709 and recommends suspension when linked history exists. This is a useful safeguard; it is not a universal immutable audit-log or legal-retention guarantee.

Other index facts:
- email, matric_number, staff_id, transaction_reference, invite token and refresh token hash have unique indexes in the current model.
- Primary-key indexes are declared through index=True; avoid describing these as unique business identifiers beyond the PK itself.
- disbursement payment_reference is not unique in the model; migration 20260906_04 adds a nonunique index.
- No database CHECK/Literal enforcement for role/status/support type is present in the ORM columns; validation is mostly route/schema logic.
- SQL defaults and Python-side defaults differ. The first migration may give some existing migrated lifecycle columns NOT NULL/server defaults, while the current model leaves those flags/states nullable with client defaults on a freshly created schema. Compare the **chosen actual database**, not just one model file.

### 4.4 How each entity is managed

| Table | Create | Update | Retrieve | Delete or deactivate |
| --- | --- | --- | --- | --- |
| users | public student/donor registration or admin invite | student profile or super-admin account actions | /auth/me, admin users | Super-admin guarded deletion; suspension and token revocation |
| students | student registration | /students/profile | student profile, private application/admin queries | Linked user deletion subject to history guard |
| donors | donor registration | No donor-profile update endpoint identified; common profile UI is not sufficient evidence | own donations; admin users | Guarded user deletion; suspend account |
| administrators | authorized invitation | super-admin promote/demote and account actions | /auth/me, admin operations | Guarded deletion/demotion/suspension; last super-admin protected |
| fundraising_requests | POST /students/requests | approval/rejection and admin campaign status | owner list/detail, admin list/detail, filtered public serializers | No student withdrawal/delete/edit endpoint identified; campaign cancellation is state change |
| verification_documents | owner upload | No replace/delete endpoint identified | owner/admin authorized access | ORM request cascade; no routine UI deletion shown |
| verification_checklists | admin POST | admin PUT | admin review and owner request serialization | Request cascade; no routine deletion UI |
| donation_accounts | super-admin PUT creates if none active | same endpoint updates first active record | public campaign details, admin form | No explicit status/deactivation input endpoint found |
| donation_records | donor POST | proof upload; admin verify/reject | own history, admin pending | No normal donation deletion; profile history guard |
| reports | admin POST type/description | No update endpoint identified | admin GET | No normal delete/export endpoint identified |
| notifications | workflow server functions | owner mark read | owner GET | User cascade |
| disbursements | super-admin POST | separate evidence upload | admin lists and evidence access | No normal edit/delete workflow identified |
| admin_invite_tokens | super-admin POST | used/revoked status | super-admin list, rate-limited token validation | Expiry/revoke; no normal UI deletion |
| activity_logs | administrative functions | No ordinary editing route | super-admin list | Not universally immutable; admin FK can become NULL |
| refresh_tokens | login/refresh | rotation/revocation/logout/cleanup | authentication internals | super-admin cleanup of eligible records |

## 5 Field-Level Database Comparison

The following inventory was generated from the nine actual Word tables, current model declarations and read-only local SQLite metadata. Every report field is included, followed by actual-only fields. Current ORM types/constraints are not claimed to be the deployed PostgreSQL schema.

Conventions: “required” means nullable=False or a primary key; “nullable” means the model does not declare NOT NULL. Default expressions shown are Python/client defaults unless server_default is explicitly listed. Report VARCHAR sizes are proposed limits but current String columns have no length declaration. Integer “size 11” is not PostgreSQL INTEGER precision; timestamp/date behavior must use the actual engine's metadata. Full foreign-key targets and on-delete options are included where present.


### 5.1 users — report Table 1: Users Table (body block 254)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| user_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| full_name | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| email | Varchar; 100; NULL=No; Unique | String; required; UNIQUE; indexed | VARCHAR; NOT NULL | Report length not enforced |
| phone_number | Varchar; 20; NULL=Yes | String; required | VARCHAR; NOT NULL | Report length not enforced; NULL rule differs |
| password_hash | Varchar; 255; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced; Hashed, not encrypted |
| role | Varchar; 20; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| created_at | Timestamp; -; NULL=No; Default current timestamp | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable | NULL rule differs |

Actual fields omitted from this report table:

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| account_status | String; nullable; default='active' | MISSING |
| suspended_at | DateTime; nullable | MISSING |
| suspension_reason | Text; nullable | MISSING |

### 5.2 students — report Table 2: Students table (body block 258)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| student_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| user_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('users.user_id', ondelete='CASCADE') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| matric_number | Varchar; 50; NULL=No; Unique | String; required; UNIQUE; indexed | VARCHAR; NOT NULL | Report length not enforced |
| department | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| faculty | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| level | Varchar; 20; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| student_status | Varchar; 20; NULL=No; Default active | String; nullable; default='active' | VARCHAR; nullable | Report length not enforced; NULL rule differs |

### 5.3 donors — report Table 3: Donors table (body block 262)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| donor_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| user_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('users.user_id', ondelete='CASCADE') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| donor_type | Varchar; 50; NULL=No | String; nullable; default='individual' | VARCHAR; nullable | Report length not enforced; NULL rule differs |
| organization_name | Varchar; 150; NULL=Yes | String; nullable | VARCHAR; nullable | Report length not enforced |
| address | Varchar; 255; NULL=Yes | String; nullable | VARCHAR; nullable | Report length not enforced |

### 5.4 administrators — report Table 4: Administrator table (body block 268)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| admin_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| user_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('users.user_id', ondelete='CASCADE') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| staff_id | Varchar; 50; NULL=Yes; Unique | String; required; UNIQUE; indexed | VARCHAR; NOT NULL | Report length not enforced; NULL rule differs |
| position | Varchar; 100; NULL=Yes | String; required | VARCHAR; NOT NULL | Report length not enforced; NULL rule differs |

Actual fields omitted from this report table:

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| is_super_admin | Boolean; nullable; default=False | MISSING |

### 5.5 fundraising_requests — report Table 5: Support Requests table. (body block 271)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| request_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| student_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('students.student_id', ondelete='CASCADE') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| support_category | Integer; 100; NULL=No | ABSENT | MISSING | FAIL: absent from model; use purpose/requested_support_type mapping, not blind rename |
| title | Varchar; 150; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| description | Text; -; NULL=No | Text; required | TEXT; NOT NULL | Name/type broadly align; verify engine metadata |
| amount_needed | Numeric; 12,2; NULL=No | Numeric(12, 2); required | FLOAT; NOT NULL | Name/type broadly align; verify engine metadata |
| amount_raised | Numeric; 12,2; NULL=No; Default 0.00 | Numeric(12, 2); nullable; default=0 | FLOAT; nullable | NULL rule differs |
| purpose | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| status | Varchar; 20; NULL=No; Default pending | String; nullable; default='pending' | VARCHAR; nullable | Report length not enforced; NULL rule differs; Legacy plus separate application_status/campaign_status |
| date_submitted | Timestamp; -; NULL=No; Default current timestamp | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable | NULL rule differs |

Actual fields omitted from this report table:

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| reason_for_request | Text; required | TEXT; NOT NULL |
| urgency_level | String; required | VARCHAR; NOT NULL |
| student_bank_name | String; nullable | VARCHAR; nullable |
| student_account_name | String; nullable | VARCHAR; nullable |
| student_account_number | String; nullable | VARCHAR; nullable |
| parent_or_guardian_occupation | String; nullable | VARCHAR; NOT NULL |
| previous_support_received | String; nullable | VARCHAR; NOT NULL |
| supporting_statement | Text; required | TEXT; NOT NULL |
| support_need_description | Text; nullable | MISSING |
| functional_impact | Text; nullable | MISSING |
| requested_support_type | String; nullable | MISSING |
| public_story | Text; nullable | MISSING |
| public_display_preference | String; nullable; default='first_name_initial' | MISSING |
| public_consent | Boolean; nullable; default=False | MISSING |
| public_consent_at | DateTime; nullable | MISSING |
| application_status | String; nullable; default='submitted' | MISSING |
| campaign_status | String; nullable; default='unpublished' | MISSING |
| admin_decision_reason | Text; nullable | TEXT; nullable |

### 5.6 verification_documents — report Table 6: Verification Documents table (body block 276)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| document_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| request_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('fundraising_requests.request_id', ondelete='CASCADE') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| document_type | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| file_path | Varchar; 255; NULL=No | String; nullable | VARCHAR; NOT NULL | Report length not enforced; NULL rule differs |
| upload_date | Timestamp; -; NULL=No; Default current timestamp | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable | NULL rule differs |

Actual fields omitted from this report table:

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| storage_key | String; nullable | MISSING |
| storage_resource_type | String; nullable | MISSING |
| storage_format | String; nullable | MISSING |
| storage_version | Integer; nullable | MISSING |

### 5.7 donation_accounts — report Table 7: Donation Accounts table (body block 280)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| account_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| admin_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('administrators.admin_id') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| bank_name | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| account_name | Varchar; 150; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| account_number | Varchar; 20; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| payment_instruction | Text; -; NULL=Yes | Text; required | TEXT; NOT NULL | NULL rule differs |
| status | Varchar; 20; NULL=No; Default active | String; nullable; default='active' | VARCHAR; nullable | Report length not enforced; NULL rule differs |
| updated_at | Timestamp; -; NULL=No; Default current timestamp | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable | NULL rule differs |

### 5.8 donation_records — report Table 8: Donation Records table (body block 284)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| donation_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| donor_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('donors.donor_id') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| request_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('fundraising_requests.request_id', ondelete='CASCADE') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| amount | Numeric; 12,2; NULL=No | Numeric(12, 2); required | FLOAT; NOT NULL | Name/type broadly align; verify engine metadata |
| transaction_reference | Varchar; 100; NULL=No; Unique | String; required; UNIQUE; indexed | VARCHAR; NOT NULL | Report length not enforced |
| proof_file | Varchar; 255; NULL=No | String; nullable | VARCHAR; nullable | Report length not enforced; NULL rule differs |
| donation_date | Date; -; NULL=No | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable | NULL rule differs; DATE vs DATETIME |
| verification_status | Varchar; 20; NULL=No; Default pending | String; nullable; default='pending' | VARCHAR; nullable | Report length not enforced; NULL rule differs |
| verified_by | Integer; 11; NULL=Yes; Foreign key | Integer; nullable; ForeignKey('administrators.admin_id') | INTEGER; nullable | Name/type broadly align; verify engine metadata |
| verified_at | Timestamp; -; NULL=Yes | DateTime; nullable | DATETIME; nullable | Name/type broadly align; verify engine metadata |

Actual fields omitted from this report table:

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| proof_storage_key | String; nullable | MISSING |
| proof_storage_resource_type | String; nullable | MISSING |
| proof_storage_format | String; nullable | MISSING |
| proof_storage_version | Integer; nullable | MISSING |
| rejection_reason | Text; nullable | MISSING |

### 5.9 reports — report Table 9: Report table (body block 288)

| Field | Report declaration (type; size; NULL; key/default) | Current ORM declaration | Local SQLite metadata | Assessment |
| --- | --- | --- | --- | --- |
| report_id | Integer; 11; NULL=No; Primary key; Auto increment | Integer; PK, required; indexed | INTEGER; PK | Name/type broadly align; verify engine metadata |
| admin_id | Integer; 11; NULL=No; Foreign key | Integer; required; ForeignKey('administrators.admin_id') | INTEGER; NOT NULL | Name/type broadly align; verify engine metadata |
| report_type | Varchar; 100; NULL=No | String; required | VARCHAR; NOT NULL | Report length not enforced |
| report_description | Text; -; NULL=Yes | Text; required | TEXT; NOT NULL | NULL rule differs |
| date_generated | Timestamp; -; NULL=No; Default current timestamp | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable | NULL rule differs |

### 5.10 Entire current tables omitted from the report

All columns below are absent from the report's database dictionary, not necessarily from the chosen live database. Local metadata is shown only for the inspected file.

#### verification_checklists — backend/models.py:135

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| checklist_id | Integer; PK, required; indexed | INTEGER; PK |
| request_id | Integer; required; ForeignKey('fundraising_requests.request_id', ondelete='CASCADE') | INTEGER; NOT NULL |
| admin_id | Integer; nullable; ForeignKey('administrators.admin_id', ondelete='SET NULL') | INTEGER; nullable |
| student_identity_confirmed | Boolean; nullable; default=False | BOOLEAN; nullable |
| matric_number_confirmed | Boolean; nullable; default=False | BOOLEAN; nullable |
| department_faculty_confirmed | Boolean; nullable; default=False | BOOLEAN; nullable |
| documents_reviewed | Boolean; nullable; default=False | BOOLEAN; nullable |
| financial_need_confirmed | Boolean; nullable; default=False | BOOLEAN; nullable |
| disability_evidence_confirmed | Boolean; nullable; default=False | MISSING |
| support_need_confirmed | Boolean; nullable; default=False | MISSING |
| evidence_pathway | String; nullable | MISSING |
| requested_amount_reasonable | Boolean; nullable; default=False | BOOLEAN; nullable |
| duplicate_support_checked | Boolean; nullable; default=False | BOOLEAN; nullable |
| decision_recorded | Boolean; nullable; default=False | BOOLEAN; nullable |
| reviewed_at | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable |

#### notifications — backend/models.py:217

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| notification_id | Integer; PK, required; indexed | INTEGER; PK |
| user_id | Integer; required; ForeignKey('users.user_id', ondelete='CASCADE') | INTEGER; NOT NULL |
| title | String; required | VARCHAR; NOT NULL |
| message | Text; required | TEXT; NOT NULL |
| is_read | Boolean; nullable; default=False | BOOLEAN; nullable |
| created_at | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable |

#### disbursements — backend/models.py:231

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| disbursement_id | Integer; PK, required; indexed | INTEGER; PK |
| request_id | Integer; required; ForeignKey('fundraising_requests.request_id', ondelete='CASCADE') | INTEGER; NOT NULL |
| admin_id | Integer; nullable; ForeignKey('administrators.admin_id', ondelete='SET NULL') | INTEGER; nullable |
| recipient_type | String; required | VARCHAR; NOT NULL |
| recipient_name | String; required | VARCHAR; NOT NULL |
| amount_disbursed | Numeric(12, 2); required | FLOAT; NOT NULL |
| payment_reference | String; required | VARCHAR; NOT NULL |
| evidence_file | String; nullable | VARCHAR; nullable |
| evidence_storage_key | String; nullable | MISSING |
| evidence_storage_resource_type | String; nullable | MISSING |
| evidence_storage_format | String; nullable | MISSING |
| evidence_storage_version | Integer; nullable | MISSING |
| disbursement_status | String; nullable; default='disbursed' | VARCHAR; nullable |
| disbursement_notes | Text; nullable | TEXT; nullable |
| disbursed_at | DateTime; nullable; default=datetime.datetime.utcnow | DATETIME; nullable |

#### admin_invite_tokens — backend/models.py:259

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| token_id | Integer; PK, required; indexed | MISSING |
| token | String; required; UNIQUE; indexed | MISSING |
| created_by_admin_id | Integer; nullable; ForeignKey('administrators.admin_id') | MISSING |
| is_used | Boolean; nullable; default=False | MISSING |
| used_by_user_id | Integer; nullable; ForeignKey('users.user_id') | MISSING |
| revoked_at | DateTime; nullable | MISSING |
| expires_at | DateTime; required | MISSING |
| created_at | DateTime; nullable; default=datetime.datetime.utcnow | MISSING |

#### activity_logs — backend/models.py:276

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| log_id | Integer; PK, required; indexed | MISSING |
| admin_id | Integer; nullable; ForeignKey('administrators.admin_id', ondelete='SET NULL') | MISSING |
| action | String; required | MISSING |
| target_type | String; nullable | MISSING |
| target_id | Integer; nullable | MISSING |
| details | Text; nullable | MISSING |
| created_at | DateTime; nullable; default=datetime.datetime.utcnow | MISSING |

#### refresh_tokens — backend/models.py:290

| Field | Current ORM declaration | Local SQLite metadata |
| --- | --- | --- |
| token_id | Integer; PK, required; indexed | MISSING |
| user_id | Integer; required; ForeignKey('users.user_id', ondelete='CASCADE') | MISSING |
| token_hash | String; required; UNIQUE; indexed | MISSING |
| expires_at | DateTime; required | MISSING |
| revoked_at | DateTime; nullable | MISSING |
| created_at | DateTime; nullable; default=datetime.datetime.utcnow | MISSING |

## 6 Student Workflow Audit

Evidence: backend/routes/students.py:30–218; backend/schemas.py:25–163; frontend/src/pages/RegisterPage.jsx, RequestForm.jsx, UploadDocs.jsx, StudentDashboard.jsx and RequestStatus.jsx. PASS below means source-supported, not a completed live transaction.

| Step | Finding | Status |
| --- | --- | --- |
| Public account registration | Student/donor roles only; role-specific profile is created. University identity is not automatically verified against a university registry. | PASS within manual verification scope |
| Student academic profile | Matriculation number, faculty, department and level are collected; unique matriculation number is modeled. | PASS |
| Registration validation | UI allows six-character passwords while backend requires eight. Backend is authoritative, but error experience is inconsistent. | PARTIAL |
| Login, suspension and role routing | JWT and server role checks exist; suspended users are rejected. Actual account/session behavior on the chosen demonstration DB remains untested. | PASS source / UNVERIFIED runtime |
| Create support request | Form collects public and private information separately. API stores the request before documents are uploaded. | PASS |
| Private need description | Description, reason/support need, functional impact and requested support type exist; some backend strings accept empty values despite stricter frontend validation. | PARTIAL |
| Amount/purpose/urgency | Positive two-decimal amount validation exists; several categorical/length constraints are frontend-only rather than equivalent API rules. | PARTIAL |
| Optional bank details | Collected privately; the frontend requires all three bank fields together. Bank fields are not published by campaign serialization. | PASS privacy / PARTIAL equivalent API validation |
| Public story and consent | Separate public story, public display preference, consent and consent timestamp exist. Approval checks story and consent. | PASS |
| Existing application check | A sequential check blocks an existing open application/campaign. It is not a unique DB constraint or a historical cross-department duplicate-aid check. | PARTIAL |
| Evidence upload | Owner-only route, allowed document categories, size/MIME/signature checks and new authenticated Cloudinary storage exist. | PASS source |
| Evidence alternatives | UI explains alternative verification paths. No requirement to upload every listed evidence type or a compulsory disability photograph was found. | PASS policy direction |
| Finish upload | “Finish & Done” is navigation, not a transactional submission gate; it can be used without files. | PARTIAL |
| Approval readiness | Admin must assert checklist flags/path, but the backend does not require a matching uploaded document or a recorded alternative-verification record. | PARTIAL |
| Track outcome | Owner requests, approval/rejection and campaign progress are supported. Several lifecycle states have incomplete display treatment. | PARTIAL |
| Edit/resubmit after changes requested | Schemas/states suggest this lifecycle, but no implemented student request-update/resubmit endpoint was found. | FAIL |
| Notifications | Own notifications and mark-read API exist; actual delivery/display across all paths was not executed. | PASS source / UNVERIFIED runtime |
| Dashboard totals | Decimal response strings can concatenate in reduce calculations. | FAIL: F09 |
| Access private evidence | Owner-authorized short-lived access for new storage; historical raw URL fallback needs review. | PARTIAL: F12 |

### Verification policy to document accurately

Separate **identity verification** from **support-need verification**. A student ID may establish identity; it does not itself establish the disability-related support need. The support-need path should be OR-based: an appropriate professional report OR government disability certificate OR university support-unit confirmation OR accessibility assessment OR a documented approved alternative. A device price estimate supports cost reasonableness, not a medical diagnosis.

Do not rewrite the report to demand every document, a disability photograph or unnecessary medical details. Equally, do not claim the system enforces an OR-based evidence policy merely because an administrator can select a path. Approval currently relies on assertions; enforce or accurately qualify that boundary after approval of fixes.

## 7 Administrator Workflow Audit

Evidence: backend/auth.py:90–137; backend/routes/admin.py; frontend/src/pages/AdminChecklist.jsx, AdminDashboard.jsx, AdminDonations.jsx, AdminCampaigns.jsx, AdminReports.jsx and AdminUsers.jsx.

| Function | Server authorization and behavior | Assessment |
| --- | --- | --- |
| Dashboard | Admin dependency; aggregate request/user/donation counters | Source-supported; totals must be checked against synthetic data |
| Pending application list | Admin; submitted/under_review filtering | PASS; not a complete archive |
| Private application detail | Admin; private student/application information visible | PASS subject to authorized institutional use |
| Evidence access | Admin; access logged; new evidence signed temporarily | PARTIAL because legacy raw URLs remain possible |
| Verification checklist | Admin creates/updates identity, academic, documents, need, reasonableness and duplicate-check assertions | PARTIAL; no actual evidence-path linkage |
| Approval | Admin; checks flags, path, public story and consent; changes application to approved and campaign to active | PASS guards / PARTIAL evidence assurance |
| Rejection | Admin; rejection reason and notification | PASS source |
| Ask for changes | No complete administrative-to-student edit/resubmit workflow identified | FAIL |
| Manage campaigns | Admin can change lifecycle status | PARTIAL: funded/closed not reconciled with finances |
| Verify donor proof | Admin; pending/proof checks, row locks, amount/remaining-target checks and one commit for verified funds update | PASS core path on PostgreSQL; concurrency caveats in §8 |
| Reject proof | Admin; rejection reason | PARTIAL: lacks the locking used by verification |
| User directory | Admin; search/filter exists in frontend | PASS source; not a public endpoint |
| Donation bank account | Super-admin updates the active official receiving account | PASS; no explicit status/deactivation field in UI/API |
| Record disbursement | Super-admin only; balance checks and optional later evidence upload | PARTIAL: concurrency/policy/evidence caveats |
| View disbursement/evidence | Authorized admin access; evidence private for new storage | PASS subject to legacy caveat |
| Reports | Admin creates and lists report descriptions | PARTIAL: not calculated financial report generation |
| Invite/revoke administrators | Super-admin, invitation validation/expiry/usage handling | PASS source |
| Promote/demote/suspend/reactivate/delete users | Super-admin with safeguards, including last-super-admin/history guards | PASS source; chosen DB must contain account/super-admin fields |
| Activity log and refresh-token cleanup | Super-admin endpoints | PASS source; no claim of tamper-proof or complete financial audit ledger |

The ordinary role remains admin; super-administrator authority is represented by administrators.is_super_admin, not a separate public registration role. Report screens and defense explanations must distinguish those privileges. The inspected old local SQLite file does not have that column; this is a demonstration-environment blocker, not proof that the deployed account lost its privileges.

## 8 Donor and Donation Workflow Audit

### 8.1 Financial workflow

| Stage | Current behavior | Status |
| --- | --- | --- |
| Donor registration | Public donor role/profile, optional organization/address | PASS source |
| Browse campaigns | Approved active/funded campaigns with public-story consent; private evidence and financial-impact narrative excluded | PASS source and serializer unit tests |
| View details | Public name format/story, purpose, support type, amounts, urgency and official donation-account instructions | PASS |
| Academic identity | Public academic profile is deliberately withheld | PASS privacy; report output must change |
| Make payment | Donor pays externally using instructions, not through an integrated payment gateway | PASS intended manual-payment design |
| Enter donation | Campaign, amount and payment reference; pending record created | PASS |
| Enter payment date | No donor-entered external payment date | FAIL against report field |
| Upload proof | Separate owner-only upload to authenticated private storage | PASS source / PARTIAL recovery |
| Duplicate reference | Application precheck plus unique DB column; concurrent insert error handling needs review | PARTIAL |
| Await verification | Pending donations do not immediately increase amount_raised | PASS |
| Admin verify | Proof required; donation/request row locking; remaining target guarded; verified amount added | PASS core source path |
| Admin adjust verified amount/comment | Not a separate input; verification uses submitted donation amount | FAIL against report |
| Donor history/status | Owner-filtered history, reference/campaign/status search and rejection reason | PASS source; aggregated total bug F09 |
| Ready for payout | Funded workflows exist, but manual campaign status changes can contradict money and API also allows active-campaign payouts | PARTIAL |
| Record disbursement | Super-admin records recipient, amount and payment reference; funds are not transferred by the application | PASS recording scope / PARTIAL financial guarantees |
| Evidence/closure | Payout evidence is optional and uploaded after record creation; closure can follow fully funded/exhausted funds, but manual closure also exists | PARTIAL |

### 8.2 Concurrency and financial claims

Donation verification locks both donation and request rows on PostgreSQL, checks pending status and checks that the verified amount does not exceed the remaining target. That is a useful guard and must not be dismissed. SQLite does not provide equivalent SELECT FOR UPDATE behavior.

However:

- The rejection route does not acquire the same lock. Simultaneous verify/reject actions can race and leave status inconsistent with funds already credited.
- Disbursement balance calculations and insertion are not protected by a request-row lock/serialization or an equivalent transaction invariant. Simultaneous payout records can each see the same available balance.
- Disbursement payment-reference uniqueness is checked in code but not guaranteed by a unique database constraint. Its index is nonunique.
- Donation reference uniqueness exists in the database, but the concurrent unique-violation path is not handled as a clean business response.
- Manual funded/closed state changes are not proof that a target was reached or money was disbursed.
- Decimal storage improves money precision; it does not make every multi-step workflow atomic, prove an external bank transfer or prevent every corruption scenario.

Do not describe the database as an immutable financial ledger or “without risk of data corruption.” The defensible claim is that the application records submitted donations, administrative verification and disbursement records, with several integrity guards and remaining concurrency limitations.

### 8.3 Disbursement policy conflict

The report describes vendor/school/hospital payment after reaching target, with a justified student exception. Current UI still offers school, hostel, hospital, vendor and student_exception. It does not implement the later conversational proposal of only “transfer to student” and “institution-managed purchase.” That proposal is not counted as an implemented feature.

The API accepts a free-text recipient_type, allows approved active OR funded campaigns, does not require a student-exception justification, and does not require evidence at creation. The frontend largely presents fully funded campaigns but may offer a closed campaign that the API refuses. Decide the approved institutional policy first; then align report, UI, API and tests. No policy change was applied in this audit.

## 9 Input and Output Compliance Matrix

This section accounts for the input and output claims in §§3.3.4–3.3.5. “Automatic” means generated by the system rather than entered by the user.

### 9.1 Inputs

| Report input | Actual mapping / limitation | Status |
| --- | --- | --- |
| Student name, email, phone, password | Registration fields; password hashed server-side, not encrypted/retrievable | PASS; password minimum mismatch |
| Matriculation number, faculty, department, level | Student profile fields | PASS |
| Request title and purpose | title and purpose | PASS |
| Description/disability-related need | private description; reason_for_request also receives support-need description | PASS |
| SupportCategory | No support_category column; current purpose and requested_support_type describe different dimensions | FAIL naming/schema |
| Requested amount | amount_needed, positive two-decimal validation | PASS |
| Reason for request | reason_for_request | PASS |
| Urgency | urgency_level; frontend choices but backend permissive string | PARTIAL |
| Nature of disability/mobility or functional impact | functional_impact/support_need_description; avoid unnecessary diagnosis collection | PARTIAL wording/validation |
| Previous support | previous_support_received exists in schema/model, but current request form does not collect/send it | PARTIAL: report input not present in current UI |
| Supporting statement | supporting_statement is populated from public story in the request form; dedicated public_story also exists | PARTIAL semantics; avoid implying all statements are private |
| Documents: student ID | Supported document type; identity evidence distinct from need evidence | PASS |
| Documents: disability certificate | government_disability_certificate | PASS category |
| Documents: medical/rehabilitation report | medical_professional_report | PASS category |
| Documents: assistive-device price quotation | assistive_device_quote; cost evidence, not diagnosis | PASS |
| Documents: transport/accommodation costs | support_cost_quote is the broad category, not separate required upload fields | PARTIAL mapping |
| Documents: departmental/university recommendation | university_support_office / approved alternative path | PARTIAL terminology mapping |
| Public story, name preference and consent | Added implemented inputs absent from original nine-table dictionary | PASS implementation / report omission |
| Optional private bank/account-name/account-number | Implemented; not an official donor receiving account | PASS |
| Donor name/email/phone/password | Registration | PASS; password minimum mismatch |
| Donor type, organization and address | Donor profile; optional/default handling differs from report nullability | PARTIAL dictionary |
| Donation campaign, amount, payment reference | Donation creation | PASS |
| Donation external payment date | System donation_date timestamp only; no donor date input | FAIL |
| Donation payment-proof file | Separate upload following record creation | PASS / PARTIAL failed-upload recovery |
| Admin identity/matric/department checks | Checklist booleans | PASS assertions |
| Admin documents/need/reasonable amount/duplicate checks | Checklist booleans and selected verification path; no linked evidence requirement or automatic duplicate-aid search | PARTIAL |
| Approval/rejection decision and rejection reason | Approval route / reason-required rejection | PASS |
| Verified amount and verification comment | No distinct input; submitted amount is used; rejection reason is separate | FAIL |
| Donation verification status/rejection reason | Route-driven verify/reject; reason on rejection | PASS |
| Official receiving bank name/account name/account number/payment instruction | Super-admin donation-account update | PASS |
| Official account status input | Status column exists, but no explicit editable status input in inspected update schema/form | FAIL as input claim |
| Disbursement campaign/recipient type/name/amount/reference/notes | Super-admin form and API | PASS fields / PARTIAL policy |
| Disbursement evidence | Optional second upload, not compulsory at creation | PARTIAL |
| Disbursement status input | Default disbursed status, not an independent user-editable field | PARTIAL; document as automatic |
| Report type/description | Admin report form | PASS |
| Report administrator and date/time | Recorded automatically | PASS |

### 9.2 Outputs

| Report output | Current result | Status |
| --- | --- | --- |
| Student registration/submission/upload success | Notifications/messages exist; multi-step partial failure can leave a saved record | PARTIAL |
| Student pending/approved/rejected/completed status | Separate application/campaign lifecycle now used; “completed” is not the exact universal state; paused/changes_requested/cancelled not fully presented | PARTIAL |
| Rejection reason | Admin reason available to owner | PASS |
| Student campaign progress, raised and remaining | Individual values/progress present; dashboard aggregate reduce is incorrect for Decimal strings | PARTIAL |
| Student notifications | Own notification list/read state | PASS source |
| Donor approved campaign list/detail | Privacy-filtered public serialization | PASS |
| Target, raised, remaining and percentage | Present; verify visual arithmetic and rounding with synthetic data | PASS source / UNVERIFIED runtime |
| Official receiving account/instructions | Public campaign detail contains official account, not student bank details | PASS |
| Donor proof confirmation | Exists, but record/proof creation is not atomic | PARTIAL |
| Donation pending/verified/rejected status | Present | PASS source |
| Donor donation history | Own records with safe campaign summary | PASS plus unit test |
| Donor total contributions | Aggregate concatenation bug | FAIL |
| Admin summary total users/students/donors | Dashboard aggregation | PASS source |
| Admin pending/approved/rejected applications | Application lists/statuses exist; pending list is not comprehensive searchable history | PARTIAL archive claim |
| Private application details/evidence | Authorized admin routes | PASS new-storage source / legacy privacy caveat |
| Pending proof and verified/rejected donations | Implemented administrative workflow | PASS source / concurrency caveat |
| Admin campaign progress | Implemented | PASS source |
| Completed/funded campaigns ready for disbursement | Present but frontend eligibility, manual states and API rules differ | PARTIAL |
| Disbursement listing | Implemented, with evidence access where uploaded | PASS source |
| Public campaign title/story/purpose/support category | Title/story/purpose/requested_support_type present, not support_category | PARTIAL terminology |
| Public academic profile summary | Explicitly withheld for privacy, contrary to report output description | FAIL report; do not expose it merely to match prose |
| Public target/raised/progress/urgency | Implemented | PASS source |
| Public donation instructions | Implemented | PASS |
| Report totals: requests and approved campaigns | Dashboard has some counters, but saved reports do not calculate these | FAIL stored-report claim |
| Report totals: submitted/verified donations, amount raised, pending proof | Some dashboard counters exist; no complete calculated report output | FAIL stored-report claim |
| Report totals: completed campaigns and disbursements | No comprehensive saved calculation/export identified | FAIL stored-report claim |
| Report date and description | Stored and listed | PASS |
| Required-field and incorrect-login errors | Exist; some frontend/backend constraints disagree | PARTIAL |
| Invalid file/type/size errors | Backend validation and unit tests cover representative formats/signatures | PASS limited unit scope |
| Duplicate payment-reference error | Sequential path exists; concurrent DB violation is not mapped cleanly | PARTIAL |
| Access denial | Server role/ownership checks | PASS source |
| Upload failure | Errors shown; recovery after saved initial record is incomplete | PARTIAL |
| Incomplete-checklist error | Approval checks flags/path/story/consent | PASS assertions / PARTIAL actual evidence assurance |

## 10 UML and DFD Consistency Audit

### 10.1 Every embedded diagram

Four distinct image files exist in the Word package. Each was viewed in a temporary preview, not inferred only from its caption.

| Diagram | Assessment and exact correction |
| --- | --- |
| Use-case diagram (image3.png, rId8) | Broad student/donor/admin/manual verification roles align. Add or explain the privileged super-admin boundary, private evidence access and record-only disbursement. Do not imply integrated banking, an automated university registry or implemented financial export. PARTIAL. |
| Activity diagram (image4.png, rId9) | Broad application-review-donation path aligns, but it places request storage after uploads; actual request is saved first. Add separate evidence upload, consent, alternative verification, rejection/partial-upload recovery and disbursement/closure. PARTIAL. |
| Class diagram (image1.png, rId10) | Uses User inheritance where implemented roles are separate FK-linked profile tables. Omits six support entities and multiple privacy/lifecycle columns. updateRequest/exportReport methods are unsupported; approval/rejection association points toward DonationRecord rather than the application. Revise from the actual models without pretending every ORM table is a domain inheritance class. FAIL as complete implemented design. |
| Sequence diagram (image2.png, rId11) | Three-tier application/manual external payment concept is useful. It combines record creation/upload, omits private Cloudinary storage and policy/consent gates, and does not show final payout recording/closure. PARTIAL. |

### 10.2 Every later figure and sample-output reference

| Report location | Package evidence | Status |
| --- | --- | --- |
| Figure 4.1 architecture, block 520 | Caption/text but no attached figure image at that location | FAIL |
| Figure 4.2 DFD, block 537 | Caption/text but no actual DFD image identified | FAIL; guideline requirement |
| Figure 4.3 student request, block 543 | Caption without corresponding screenshot | FAIL |
| Figure 4.4 unapproved dashboard, block 546 | Caption without corresponding screenshot | FAIL |
| First Appendix B, blocks 1276–1299 | B1–B5 captions without corresponding images | FAIL |
| Repeated Appendix B: B1, block 2079 | rId11 resolves to the already used sequence diagram, not the claimed application screenshot | FAIL |
| Repeated Appendix B: B2, block 2082 | rId12 resolves to header1.xml, not an image | FAIL |
| Repeated Appendix B: B3, block 2087 | rId13 resolves to footer1.xml, not an image | FAIL |
| Repeated Appendix B: B4, block 2092 | rId14 has no relationship target | FAIL |
| Repeated Appendix B: B5, block 2097 | rId15 has no relationship target | FAIL |

A visual page-by-page check of final pagination, image readability, caption placement and page breaks remains UNVERIFIED without a renderer. Repairing the XML references is not a substitute for exporting and checking the finished document.

### 10.3 Required DFD specification

The supplied embedded UML diagrams are not substitutes for the guideline's Level-1/Level-2 DFD. A faithful Level-1 design should identify:

- External entities: Student, Donor, Administrator, Super-Administrator; private file storage as an external service if included at this boundary. The external bank/payment activity must be labeled external/manual, not an implemented payment integration.
- Processes: authenticate/manage accounts; submit support request and evidence; review/approve/reject; publish approved consented campaign; record donation/proof; verify/reject proof; record disbursement/evidence; retrieve dashboards/reports/notifications.
- Data stores: the 15 tables grouped legibly by responsibility, with every grouping explicitly listing its underlying tables.
- Named flows: credentials/session; private application/evidence; checklist/decision; consented public campaign; donation/reference/proof; verification decision; official account instructions; payout record/evidence; authorized summary results.
- Privacy boundary: public campaign output is a sanitized projection, not unrestricted access to student records or verification_documents.
- Level-2 option: expand either support verification or donation verification/disbursement into its real validation, persistence and failure steps. Do not show a nonexistent request-resubmission process.

No diagram was created or replaced during this audit.

### 10.4 Whole-report structure

Remove duplicate References/Appendix A/Appendix B after deciding which version to retain. Rebuild the contents and lists of figures/tables to include Chapters 4–5. Reconcile source listings with the reviewed commit; the appendix's model/schema naming is misleading, and duplicated source listings are not independent evidence. Standardize title grammar (“Design and Implementation”), terminology and citation years. These are recommendations only.

## 11 Accessibility and Responsiveness Audit

The project targets students with physical disabilities, so “accessible” in Objective 2 requires more than a mobile layout. Static inspection is not a WCAG certification.

| Area | Evidence / result |
| --- | --- |
| Responsive layout | Responsive utility classes are present. Actual 360 px, 768 px and 1280 px layout/overflow were not browser-tested. UNVERIFIED. |
| Light/dark themes | CSS tokens and theme switching exist; both themes need visual/contrast regression checks. PARTIAL. |
| Programmatic labels | Several visible labels lack htmlFor/id association; errors are not consistently linked with aria-describedby. F10. |
| Keyboard access | Native buttons/forms and logout dialog keyboard/focus handling provide a foundation. Complete tab sequence, dropdowns, evidence access and modal focus behavior remain UNVERIFIED. |
| Icon-only controls | Some back/menu controls lack clear accessible naming in inspected source. PARTIAL. |
| Focus visibility | Focus styling exists in places, but full light/dark navigation was not verified. UNVERIFIED. |
| Error accessibility | Visible messages exist; screen-reader announcement/field association is incomplete or unverified. PARTIAL. |
| Small text | Several helper labels use roughly 8–12 px; readability needs review. Small text alone is not a separate WCAG minimum-font-size failure. |
| Touch targets | Inspect all small controls against WCAG 2.2 target-size requirements and exceptions; do not conflate the AA 24 CSS px criterion with a universal 44 px requirement. UNVERIFIED. |
| Animation | Reduced-motion handling is present. Optional Spline configuration/loading and real performance were not verified. Avoid mandatory pointer-only interaction or motion carrying essential information. |
| Evidence/file UI | PDF/PNG/JPG guidance generally matches backend policy, but historical report DOCX examples must not imply current support. |
| Empty/loading/failure states | Source includes these states; no live proof that “no campaigns” reliably distinguishes empty data from every network/configuration error. UNVERIFIED. |

Offline sRGB calculations using the actual CSS token colors:

| Foreground / background | Contrast | Normal-text result |
| --- | --- | --- |
| teal-600 #155e63 / ivory #fffdf8 | 7.34:1 | PASS |
| slate-400 #8e9f99 / ivory #fffdf8 | 2.73:1 | FAIL even for large text |
| slate-500 #607570 / ivory #fffdf8 | 4.83:1 | PASS |
| slate-500 #607570 / dark-950 #0c201f | 3.44:1 | FAIL for normal text |
| teal-400 #70b4ac / dark-900 #172f2d | 5.95:1 | PASS |

Ratios apply to those solid colors; opacity, overlays and actual rendered backgrounds may change them. F11 identifies source uses requiring correction, not a claim every secondary text instance fails.

Standards checked: [WCAG contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum) requires 4.5:1 for ordinary text and 3:1 for qualifying large text. [Labels or instructions](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions) concerns visible guidance; programmatic relationships are a related distinct obligation, not satisfied merely by placing a label nearby. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) is the reference for target-size exceptions and related criteria.

Before claiming accessibility, test keyboard-only registration/request/upload/admin/donor paths, screen-reader names/errors, 200%/400% zoom, both themes and reduced-motion settings. Record device/browser/results instead of declaring a blanket pass.

## 12 Security and Privacy Audit

| Control / claim | Evidence and limit | Assessment |
| --- | --- | --- |
| Role authorization | Server dependencies check authenticated admin/super-admin/student/donor, not just UI visibility | PASS source |
| Ownership | Student request/document and donor donation/proof queries constrain owner IDs | PASS source; penetration tests not performed |
| Public registration | Student/donor literals prevent self-registering as admin | PASS unit test |
| Password storage | Hashing implemented; report “encrypted password” is inaccurate terminology | PASS implementation |
| Public campaign minimization | Explicit safe serializer; private description, functional impact, evidence, student banking withheld | PASS serializer unit tests |
| Consent | Public story/consent required at approval/publication boundary | PASS source; consent withdrawal lifecycle needs policy clarification |
| New evidence | Authenticated Cloudinary assets, size/MIME/signature checks and temporary signed access | PASS representative unit/source checks |
| Historical evidence | Fallback returns an existing file_path; an old public URL is not made private by wrapping it in an authorized endpoint | PARTIAL / high-priority review |
| Local uploads | Static upload mount exists in development; do not put real medical files there and assume role-controlled access | PARTIAL environment boundary |
| Official donor bank account | Deliberately public receiving account; must distinguish from private student payout banking | PASS design |
| Medical details | New fields separate private evidence/impact from public story; no proof of institutional retention/consent procedures | PARTIAL |
| Audit logging | Administrative actions/evidence access logged in source; not a complete immutable financial ledger | PARTIAL |
| Logout | Refresh-token revocation and browser state removal; unexpired access token is not individually blacklisted | PARTIAL: F27 |
| Invite/account management | Super-admin guards/expiry/last-admin safeguards | PASS source; chosen database compatibility required |
| Transport/secrets/backups | No production configuration, secret values, backup restore or deployed TLS/CORS settings inspected | UNVERIFIED |
| Data retention/deletion | Some guarded deletion and cascades exist, but no complete medical-evidence retention/withdrawal policy demonstrated | PARTIAL |

Do not use live medical records, student IDs, banking details or real donor receipts in the defense. Use synthetic accounts/files and explicit “demonstration data” labels. Public consent does not automatically authorize showing private evidence on a projector. The local metadata inspection read no personal records.

No production connection was attempted. No real bank transfer, production account creation, upload or database migration was run.

## 13 Testing Results

### 13.1 Checks actually executed in this audit

- Parsed backend Python source for syntax without importing application/database initialization: PASS.
- Inspected DOCX XML, tables, relationships and four extracted UML images: completed.
- Read local SQLite schema using read-only URI/query-only mode: completed; no stored records read.
- Executed the nine existing tests in tests/test_security_rules.py through an isolated unittest harness: **9 passed; 0 failures; 0 errors**.
- The harness supplied a minimal fake backend.database with an ORM declarative base and a get_db function that raises rather than yielding a connection. It did not load application configuration, create an engine or connect to a database. Python bytecode writing was disabled.
- A synthetic schema probe confirmed backend acceptance of empty private description/impact fields and an unrecognized urgency string where the frontend is stricter. This was not a database submission.
- A synthetic serialization probe confirmed Decimal amount output is a JSON string. The dashboard reduction of 100.00 and 50.00 gives the string 0100.0050.00 with the present addition logic, rather than numeric 150.00.

Existing tests that passed:

| Test class | Methods |
| --- | --- |
| CurrencyValidationTests | test_currency_is_limited_to_two_decimal_places; test_disability_application_requires_new_private_fields |
| PublicCampaignPrivacyTests | test_donation_response_contains_only_a_safe_campaign_summary; test_public_campaign_excludes_private_application_data |
| RegistrationValidationTests | test_public_registration_rejects_unrecognized_and_admin_roles; test_registration_requires_minimum_password_length |
| UploadValidationTests | test_mismatched_file_signature_is_rejected; test_office_documents_are_rejected; test_valid_pdf_signature_is_accepted |

“Requires new private fields” tests field presence, not comprehensive nonempty/length/business validation. Passing it does not contradict the empty-string probe.

### 13.2 Checks not executed

A fresh frontend build/lint, ordinary pytest invocation, database migration, actual endpoint mutation, browser-driven transaction, concurrent DB test, Cloudinary upload, Vercel/Render/Neon health check and full accessibility test were **not executed**. A frontend build would generate artifacts and ordinary database-backed execution could affect the selected environment; neither was needed for the authorized read-only audit. No new dependencies were installed.

The current system Python has the application libraries but not pytest/httpx; the bundled document Python has document libraries but not application libraries. The isolated unittest harness avoided package installation and the normal database import side effects. This is limited unit-test evidence, not an integration-test substitute.

### 13.3 Required test cases before final readiness

| Priority | Case | Expected assertion |
| --- | --- | --- |
| P0 | Chosen synthetic demonstration DB schema | All 15 application tables/current fields, constraints and compatible migration history |
| P0 | Objective 1 full financial path | Pending proof does not increase funds; one verification does; duplicate verify does not; payout balance and closure correct |
| P0 | Concurrent verify/reject and concurrent disbursements | No status/balance inconsistency, double credit or overspend |
| P0 | Evidence/consent approval guard | Approved policy path must be supported by actual evidence or recorded alternative; no publication without consent |
| P0 | UI total arithmetic | 100.00 + 50.00 gives 150.00, not concatenation; both dashboards |
| P1 | Student/donor/admin/super-admin permissions | Each forbidden operation denied server-side; cross-owner document access denied |
| P1 | Duplicate application | Sequential and simultaneous submissions; legitimately closed earlier support handled by approved policy |
| P1 | File upload/recovery | Wrong MIME/signature/overlimit rejected; failed proof upload has a recovery path without a duplicate financial record |
| P1 | Request states | Rejection reason; paused/cancelled/changes_requested handling; no unsupported resubmission claim |
| P1 | Report generation | Numbers reconcile with source records, if calculated reporting is retained as an objective |
| P1 | Accessibility | Keyboard, labels/errors, contrast, zoom, reduced motion, both themes |
| P1 | Privacy | Public serialization and historical private-file URLs; no medical/bank data in public response |
| P2 | Network/config failures | Backend unreachable vs genuinely empty campaigns clearly distinguished |
| P2 | Retention/account actions | Suspension/revocation/deletion history guards and administrative audit trails |

All tests above requiring writes belong in a disposable isolated test database after separate authorization, not against production during this audit.

## 14 Defense Demonstration Readiness

### 14.1 Five-minute slides

Use the guideline's requested order:

1. Abstract: problem, target students, manual external payments and the actual implemented scope.
2. Five objectives: quote approved objectives and state how each will be demonstrated; do not silently replace them with easier claims.
3. Correct Level-1/Level-2 DFD: external entities, named flows/processes/stores and privacy boundary.
4. Input/output designs: readable designed form/output layouts, not screenshots substituted for these design slides.

Keep title/team details concise. Any additional architecture/UML material must fit the five minutes. The plan is proposed, not proof slides have been prepared.

### 14.2 Ten-minute running-program demonstration

| Time | Member / activity | Evidence to show |
| --- | --- | --- |
| 0:00–3:00 | Member 1: database and form-to-table trace | Actual chosen DB table count/structures beside corrected report; submit one synthetic request, show its numeric ID/status and safe metadata in the appropriate tables. Explain private vs public fields and supporting tables. |
| 3:00–7:00 | Member 2: five-objective scenario | Prepared synthetic student/donor/admin sessions: approved consented campaign, pending proof then verified funding, payout record, controlled public/private output, searchable records and reconciled summaries. Explicitly acknowledge any unimplemented department integration/duplicate-aid/report scope; do not fabricate it. |
| 7:00–10:00 | Member 3: units and integration | Explain registration validation, currency validation, file signature checks, safe campaign serializer, role/owner guards, checklist, verification transaction and evidence storage. Show the real nine-test results and distinguish missing integration/concurrency tests. |

The demo must not be represented as fully satisfying all five objectives until the gaps are resolved or supervisor-approved objective wording is adopted. Rehearse with a timer and stable synthetic data; three minutes cannot accommodate an unrehearsed schema tour plus every form.

### 14.3 Required prepared data and fallback evidence

After separate authorization, prepare an isolated demonstration database with clearly dummy accounts for each role, a pending request, a rejected request with reason, an approved active campaign, a funded campaign, pending/verified/rejected proof examples and a disbursement with harmless sample evidence. Keep known amounts small and arithmetic easy. Do not rely on real campus users or production credentials.

Prepare a sanitized backup recording/screenshots of the successful demonstration and a clean export of schema metadata, but do not claim a recording is the same as running the requested program. Confirm the assessors' rules for backup material. Verify signed soft-bound copies, grouping/time, laptop power and connectivity before defense.

### 14.4 Optional schema-only checks for the chosen demonstration database

These are **proposed read-only queries**, not commands executed against a deployed DB. Select the correct database first; never expose a connection string in slides. PostgreSQL system metadata is appropriate for the report's claimed engine; SQLite PRAGMA describes only a SQLite file.

PostgreSQL schema inventory, constrained to the actual 15 application table names:

```sql
BEGIN TRANSACTION READ ONLY;

SELECT table_name, COUNT(*) AS column_count
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN (
    'users', 'students', 'donors', 'administrators',
    'fundraising_requests', 'verification_documents',
    'verification_checklists', 'donation_accounts',
    'donation_records', 'reports', 'notifications',
    'disbursements', 'admin_invite_tokens', 'activity_logs',
    'refresh_tokens'
  )
GROUP BY table_name
ORDER BY table_name;

SELECT table_name, column_name, data_type, udt_name,
       character_maximum_length, numeric_precision, numeric_scale,
       is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN (
    'users', 'students', 'donors', 'administrators',
    'fundraising_requests', 'verification_documents',
    'verification_checklists', 'donation_accounts',
    'donation_records', 'reports', 'notifications',
    'disbursements', 'admin_invite_tokens', 'activity_logs',
    'refresh_tokens'
  )
ORDER BY table_name, ordinal_position;

SELECT tablename, indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public'
  AND tablename IN (
    'users', 'students', 'donors', 'administrators',
    'fundraising_requests', 'verification_documents',
    'verification_checklists', 'donation_accounts',
    'donation_records', 'reports', 'notifications',
    'disbursements', 'admin_invite_tokens', 'activity_logs',
    'refresh_tokens'
  )
ORDER BY tablename, indexname;

ROLLBACK;
```

The first query returns per-table counts, not a single total; count the returned application-table rows and sum their column_count to compare with 15/148. Do not count alembic_version as an application entity. Compare physical metadata rather than assuming ORM declarations automatically migrated the database.

For SQLite, open the intended demonstration file read-only and inspect sqlite_master plus PRAGMA table_info for each allowlisted table. Do not launch the app just to inspect schema; imports/startup may create tables or select a different database. No personal records are required for either metadata check.


## 15 Full Discrepancy Register

All page numbers below are UNVERIFIED; use the supplied report section/figure/table/body-block locator until a corrected PDF is available. Source references use repository-relative paths and one-based lines at the audited commit. Severity is a remediation priority, not a claim of exploited production harm. A missing runtime test is distinguished from a statically demonstrated defect.

| ID | Severity | Finding |
| --- | --- | --- |
| F01 | HIGH | Local demonstration database is behind the current code |
| F02 | HIGH | Nine documented tables do not describe the full implemented inventory |
| F03 | MEDIUM | support_category is an absent column with an unsuitable documented type |
| F04 | MEDIUM | Field lengths nullability defaults and temporal types disagree |
| F05 | HIGH | Report generation does not calculate the claimed summaries |
| F06 | HIGH | Duplicate assistance prevention and departmental integration are overstated |
| F07 | HIGH | Approval can rely on checklist assertions without any uploaded evidence |
| F08 | HIGH | Financial integrity guards are incomplete under concurrent actions |
| F09 | HIGH | Dashboard totals concatenate decimal strings |
| F10 | HIGH | Core forms lack programmatic labels and associated errors |
| F11 | HIGH | Some secondary text fails minimum contrast |
| F12 | HIGH | Historical file URLs are not made private by current access routes |
| F13 | MEDIUM | Frontend and backend validation disagree |
| F14 | MEDIUM | Request-changes and resubmission lifecycle is incomplete |
| F15 | MEDIUM | Several documented financial input fields do not exist in the forms/API |
| F16 | MEDIUM | Disbursement rules differ between prose UI and API |
| F17 | MEDIUM | Administrators can set funded/closed status without financial reconciliation |
| F18 | HIGH | Required DFD and several figure images are absent or broken |
| F19 | MEDIUM | Class diagram does not represent the implemented entity relationships |
| F20 | MEDIUM | Activity and sequence diagrams omit important implemented steps |
| F21 | MEDIUM | The document contains repeated sections and stale navigation |
| F22 | LOW | Title terminology and citations need editorial consistency |
| F23 | MEDIUM | Public academic-profile output conflicts with the implemented privacy boundary |
| F24 | MEDIUM | Searchable archive and long-term reporting claims exceed available tools |
| F25 | HIGH | End-to-end testing claims are unsupported by the automated suite |
| F26 | HIGH | The documented backend startup command is incompatible with package imports |
| F27 | MEDIUM | Logout revokes refresh tokens but existing access tokens remain valid until expiry |
| F28 | MEDIUM | Deployment and real-world impact assertions remain unverified |
| F29 | MEDIUM | Record creation and evidence upload are separate operations with incomplete recovery |

### F01 — Local demonstration database is behind the current code

- Severity: **HIGH**.
- Report locator: §3.3.3; §4.4.1; final page UNVERIFIED.
- Relevant source/evidence location: backend/database.py:6; backend/models.py:15,65,98; migrations/versions/20260904_01_disability_support_foundation.py:19.
- Expected behavior: A demonstration database should match all model columns and the documented inventory.
- Actual behavior: Read-only PRAGMA inspection found 12 application tables, FLOAT money columns and no alembic_version; users lacks account_status/suspension fields, administrators lacks is_super_admin, and requests lacks disability/privacy/lifecycle columns. The migration chain also contains no explicit upgrade of old users/administrators columns.
- Evidence: Local SQLite metadata inspected using URI mode=ro and PRAGMA query_only=ON; no stored records read.
- Recommended correction: Prepare a disposable migrated demo database after separate authorization, reconcile the complete schema including user/admin fields, and revise the report to describe the actual chosen DB. Do not blindly point the current app at this file.
- Correct: **Both**.
- Suggested verification: Compare information_schema/PRAGMA against the inventory; execute registration and a request on a synthetic isolated database.

### F02 — Nine documented tables do not describe the full implemented inventory

- Severity: **HIGH**.
- Report locator: §3.3.3 Tables 1–9; defense guidelines member 1; final page UNVERIFIED.
- Relevant source/evidence location: backend/models.py:6–300.
- Expected behavior: Document all application tables and distinguish migration bookkeeping.
- Actual behavior: Fifteen model tables contain 148 columns. Nine report tables describe 61 fields, of which 60 match a current column name; 31 columns within those nine entities and all 57 columns in six other entities are undocumented.
- Evidence: Static model AST and complete extraction of all nine Word tables; mapping and field inventory below.
- Recommended correction: Add Verification Checklists, Notifications, Disbursements, Admin Invite Tokens, Activity Logs and Refresh Tokens; show actual SQL table names, including fundraising_requests. Mention alembic_version separately when present.
- Correct: **Report**.
- Suggested verification: Count application tables on the demonstration DB and match each to the revised design.

### F03 — support_category is an absent column with an unsuitable documented type

- Severity: **MEDIUM**.
- Report locator: §3.3.3 Table 5; §3.3.4; §4.4 data dictionary; final page UNVERIFIED.
- Relevant source/evidence location: backend/models.py:87,100; frontend/src/pages/RequestForm.jsx:75.
- Expected behavior: A category label should map to a defined column or an integer FK to an actual category table.
- Actual behavior: Table 5 specifies support_category Integer size 100. No such field/category lookup table exists; the form sends purpose and requested_support_type, stored as unbounded strings.
- Evidence: Report Table 5 row plus ORM/schema/form mapping.
- Recommended correction: Describe purpose and requested_support_type accurately, or propose a category lookup as future work. Do not add a column merely to preserve the typo.
- Correct: **Report**.
- Suggested verification: Trace both select values in a synthetic POST payload and the matching columns.

### F04 — Field lengths nullability defaults and temporal types disagree

- Severity: **MEDIUM**.
- Report locator: §3.3.3 Tables 1–9; final page UNVERIFIED.
- Relevant source/evidence location: backend/models.py:9–211; migrations/versions/20260904_01_disability_support_foundation.py:32.
- Expected behavior: Published sizes, null constraints, defaults and relationships must match deployed DDL.
- Actual behavior: All model String fields are unbounded rather than report VARCHAR(n); several client-default fields are nullable; phone, staff, position, payment_instruction and report_description have conflicting NULL claims. donation_date is DateTime, not Date. Python defaults are not SQL server defaults.
- Evidence: Every reported field compared below; local schema defaults are NULL, confirming the distinction.
- Recommended correction: Regenerate the data dictionary from actual DB metadata; label Python defaults separately. Explain PostgreSQL integer size rather than MySQL-style display width 11; call passwords hashed, not encrypted.
- Correct: **Report**.
- Suggested verification: Compare nullable, character_maximum_length, precision/scale and column_default on the demo DB.

### F05 — Report generation does not calculate the claimed summaries

- Severity: **HIGH**.
- Report locator: §3.3.5 Report Output; §4.4; class diagram exportReport; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/admin.py:518–540; frontend/src/pages/AdminReports.jsx:33–50; backend/models.py:204.
- Expected behavior: Generated financial reports should calculate and preserve the advertised request, donation and disbursement metrics.
- Actual behavior: POST /admin/reports saves only report_type, report_description, admin_id and timestamp. No metric query/snapshot or export is performed. GET /admin/dashboard calculates some live metrics, which is a different feature.
- Evidence: Read complete generator, report model and reports UI; no report export endpoint found.
- Recommended correction: Either implement defined computed summaries/export with tests after approval, or narrow report claims to administrative notes plus dashboard statistics. Do not present typed descriptions as generated calculations.
- Correct: **Both**.
- Suggested verification: Create a synthetic report, compare stored output with independently calculated known totals, and demonstrate export only if actually implemented.

### F06 — Duplicate assistance prevention and departmental integration are overstated

- Severity: **HIGH**.
- Report locator: §1.2 fragmented efforts; objective 3; §1.4; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/students.py:78–87; backend/models.py:33,78; frontend/src/pages/AdminChecklist.jsx:154.
- Expected behavior: Coordinate actual departmental inputs and prevent duplicate assistance under a clearly defined policy.
- Actual behavior: A per-student open-request query blocks ordinary sequential overlapping requests; matric number is unique and admins tick duplicate_support_checked. No department-system connector, assistance-period/category constraint, historical aid-matching rule or concurrency-proof open-request constraint exists. Completed/cancelled campaigns permit later requests.
- Evidence: Read creation guard, model constraints and manual checklist. Existing support is centralized inside this app only.
- Recommended correction: State that CampusAid centralizes its own records and supports manual duplicate review; define legitimate repeat support. If automatic cross-department duplication prevention remains an objective, specify and implement it separately.
- Correct: **Both**.
- Suggested verification: Test sequential, simultaneous and completed-history requests in an isolated environment; explain external aid cannot be checked automatically.

### F07 — Approval can rely on checklist assertions without any uploaded evidence

- Severity: **HIGH**.
- Report locator: §3.2.2.2; §3.3.4 verification inputs; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/students.py:71–117; backend/routes/admin.py:253–290; frontend/src/pages/UploadDocs.jsx:215.
- Expected behavior: Submission can precede evidence, but approval must be supported by an accepted disability pathway and separate student-status verification.
- Actual behavior: The request is saved before uploads and Finish & Done has no evidence minimum. Approval checks booleans and a nonempty evidence_pathway string, but neither a document count/type nor a verified-profile record. Checklists can therefore claim review with zero documents. All document types are alternatives, which is appropriate.
- Evidence: Static route branches; direct approval evidence probe was not executed against a database.
- Recommended correction: Keep OR-based alternatives, but require linked evidence or a recorded institutional-verification exception for approval, and enforce the chosen pathway server-side.
- Correct: **Software**.
- Suggested verification: An empty-evidence request with an all-true checklist must not publish without a documented accepted alternative.

### F08 — Financial integrity guards are incomplete under concurrent actions

- Severity: **HIGH**.
- Report locator: §1.3 objective 1; §3.3.5 verified totals; §4.3; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/admin.py:377–438,442–477,754–817; backend/models.py:182,240.
- Expected behavior: Verification/rejection and cumulative disbursements should remain consistent when requests overlap.
- Actual behavior: Verification locks donation and request rows on PostgreSQL; rejection reads without a lock or conditional pending-state update. Disbursement reads balance/history and checks reference without a lock; payment_reference has no unique constraint (migration adds only a nonunique index). Two disbursements can pass the same balance/reference checks. SQLite does not provide PostgreSQL row-lock semantics.
- Evidence: Static transaction/constraint review; concurrent production actions were not attempted.
- Recommended correction: After authorization, use consistent row locking or conditional transitions, enforce reference uniqueness in DB and atomically validate remaining disbursement balance. Describe ordinary serial behavior without claiming race-proof accounting.
- Correct: **Software**.
- Suggested verification: Run isolated PostgreSQL concurrent verify/reject and disbursement tests; assert sum(disbursed) never exceeds verified funds.

### F09 — Dashboard totals concatenate decimal strings

- Severity: **HIGH**.
- Report locator: §1.3 objective 1; §3.3.5 amount raised and donor totals; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/StudentDashboard.jsx:93; frontend/src/pages/DonorDashboard.jsx:27; backend/schemas.py:219,264.
- Expected behavior: Displayed totals should equal numeric verified amounts.
- Actual behavior: Pydantic JSON serializes Decimal values as strings. Two dashboard reducers use sum + amount. A local synthetic probe with 100.00 and 50.00 produced 0100.0050.00 rather than 150. Individual string toLocaleString calls also omit numeric formatting.
- Evidence: Executed schema serialization and JavaScript arithmetic probes using dummy values; no real data.
- Recommended correction: Normalize amounts consistently at the API/UI boundary and test multi-record totals and formatting; retain decimal precision on the server.
- Correct: **Software**.
- Suggested verification: Two verified dummy donations must display ₦150.00; pending/rejected donations must not increase verified totals.

### F10 — Core forms lack programmatic labels and associated errors

- Severity: **HIGH**.
- Report locator: §1.3 objective 2; §3.3.4; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/RegisterPage.jsx:311–450; frontend/src/pages/LoginPage.jsx:95–137; frontend/src/pages/RequestForm.jsx:138–350; frontend/src/pages/UploadDocs.jsx:159–191.
- Expected behavior: Controls must have accessible names and errors connected to the affected control.
- Actual behavior: Many visible labels have no htmlFor and their controls have no id/aria-labelledby; validation text generally has no aria-describedby/aria-invalid. Several icon-only back/menu controls have no accessible name. Visual labels alone do not prove screen-reader accessibility.
- Evidence: Static markup inspection against WCAG 1.3.1, 3.3.1/3.3.2 and 4.1.2; live screen-reader test not performed.
- Recommended correction: Associate labels/errors, name icon buttons, group role choices appropriately and verify keyboard and screen-reader task completion.
- Correct: **Software**.
- Suggested verification: Tab through registration and application; inspect accessible names and announced errors, then complete with a screen reader.

### F11 — Some secondary text fails minimum contrast

- Severity: **HIGH**.
- Report locator: §1.3 objective 2; teal theme across outputs; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/index.css:4–55; frontend/src/pages/UploadDocs.jsx:191; frontend/src/pages/AdminReports.jsx:164.
- Expected behavior: Normal-size text needs at least 4.5:1 contrast for WCAG AA.
- Actual behavior: Offline token calculations give slate-400 on ivory 2.73:1 and slate-500 on dark-950 3.44:1. These classes appear on small explanatory/metadata text. Core teal-600 on ivory passes at 7.34:1; not all combinations fail.
- Evidence: Executed luminance calculations using source hex values. Computed browser styles, opacity and gradients were not exhaustively measured.
- Recommended correction: Use stronger secondary text tokens and verify all actual light/dark text combinations; do not certify full WCAG AA from palette choice alone.
- Correct: **Software**.
- Suggested verification: Measure rendered secondary text, placeholders, errors and focus indicators in both themes.

### F12 — Historical file URLs are not made private by current access routes

- Severity: **HIGH**.
- Report locator: §1.3 objective 5; §3.2.3 Cloudinary; §3.3.3 Table 6; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/students.py:201–218; backend/routes/admin.py:147–168,352–374,864–886; backend/main.py:47–52.
- Expected behavior: Disability evidence and payment proofs should not be available through permanent public URLs.
- Actual behavior: New uploads use authenticated Cloudinary assets and authorized short-lived access. Legacy branches return stored file_path/proof_file/evidence_file directly; development also mounts /uploads publicly. Provider-side privacy of old objects is unverified.
- Evidence: Storage/access implementation inspected; no production objects or private records accessed.
- Recommended correction: Scope privacy claims to new authenticated uploads unless legacy storage has been inventoried/migrated. Use only synthetic local uploads in the defense; never publish real legacy medical evidence.
- Correct: **Both**.
- Suggested verification: Verify unauthorized requests fail, signed URLs expire, and original provider URLs are inaccessible on a synthetic migrated asset.

### F13 — Frontend and backend validation disagree

- Severity: **MEDIUM**.
- Report locator: §3.3.4 validation statements; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/RegisterPage.jsx:153; frontend/src/pages/AdminInviteRegisterPage.jsx:17; frontend/src/pages/RequestForm.jsx:10–47; backend/schemas.py:25,143,311.
- Expected behavior: Equivalent frontend/backend rules should reject incomplete or invalid input consistently.
- Actual behavior: Frontend passwords allow six characters; backend requires eight. A safe schema probe accepted empty private request strings, arbitrary urgency and missing consent/story at submission. The frontend imposes lengths/enums/consent and all-or-none bank data that the backend does not mirror.
- Evidence: Executed schema-only probe; static Zod/Pydantic comparison.
- Recommended correction: Align relevant lengths/enums and cross-field rules server-side; keep pre-evidence submission distinct from publication eligibility.
- Correct: **Software**.
- Suggested verification: Test password lengths 6/7/8, blank private text, invalid urgency, partial banking data and publication consent.

### F14 — Request-changes and resubmission lifecycle is incomplete

- Severity: **MEDIUM**.
- Report locator: §3.3.5 application tracking; current lifecycle comments; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/students.py:71–218; backend/schemas.py:163; frontend/src/pages/RequestStatus.jsx:43–115.
- Expected behavior: States presented as supported should have authorized transitions, edit forms and clear outputs.
- Actual behavior: changes_requested and under_review exist as strings and upload conditions, but no request-update/resubmit or administrator request-changes route was found; FundraisingRequestUpdate is unused. Several status-banner cases are also absent.
- Evidence: Complete student/admin route enumeration and RequestStatus switch.
- Recommended correction: Either complete these transitions after approval or document only currently usable submit/approve/reject and campaign-state flows.
- Correct: **Both**.
- Suggested verification: Request changes as admin, edit as owner, resubmit and verify audit trail; otherwise omit this demo claim.

### F15 — Several documented financial input fields do not exist in the forms/API

- Severity: **MEDIUM**.
- Report locator: §3.2.3; §3.3.4 Donation Record and Donation Verification inputs; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/UploadDonationProof.jsx:58–70; frontend/src/pages/AdminDonations.jsx:30–70; backend/schemas.py:250–253; backend/routes/admin.py:377.
- Expected behavior: A documented payment date, verified amount and verification comment must have actual input/storage semantics.
- Actual behavior: Donation input accepts campaign, amount and reference, then uploads proof. donation_date is server submission time, not a user-entered external payment date. Verify accepts no amount/comment payload; it confirms the original full amount. Rejection reason is implemented.
- Evidence: Form payload, route signatures and schemas.
- Recommended correction: Describe submission timestamp and full-amount manual verification, or implement separate payment-date/verified-amount/comment fields if academically required.
- Correct: **Report**.
- Suggested verification: Trace the actual request payload and distinguish receipt payment date from record creation time.

### F16 — Disbursement rules differ between prose UI and API

- Severity: **MEDIUM**.
- Report locator: §3.2.2.2; §3.3.4 Disbursement Record Input; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/AdminDashboard.jsx:124–184,232,590–640; backend/routes/admin.py:754–817; backend/schemas.py:311.
- Expected behavior: Recipient policy, funding eligibility, justification, evidence and status should have one documented rule.
- Actual behavior: The UI emphasizes fully funded campaigns; API permits active campaigns with verified balance. Status is hardcoded disbursed, evidence upload is optional/separate, recipient_type is unconstrained, and student_exception has no required justification. The earlier discussion of two student-selected methods is not implemented.
- Evidence: Current form, recipient enum-like options, schema and endpoint.
- Recommended correction: Agree the policy with the supervisor; document existing super-admin manual recordkeeping or implement the approved two-method policy later. Do not claim the system executes transfers.
- Correct: **Both**.
- Suggested verification: Try active/part-funded and funded campaigns, student_exception without notes and evidence upload failure on synthetic records.

### F17 — Administrators can set funded/closed status without financial reconciliation

- Severity: **MEDIUM**.
- Report locator: §3.3.5 completed campaigns; activity conclusion; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/admin.py:484–516; frontend/src/pages/AdminCampaigns.jsx:26–31.
- Expected behavior: Completion should reflect reconciled fundraising/disbursement rules.
- Actual behavior: The status endpoint checks approved application and publication consent for active, but funded/closed can be selected without matching targets or complete disbursement. Donor details permit closed campaigns while donations require active.
- Evidence: Static status-transition review.
- Recommended correction: Validate financial transitions or clearly document administrative overrides with mandatory reasons and audit notes.
- Correct: **Both**.
- Suggested verification: Attempt to mark a zero-raised approved campaign funded/closed and confirm the intended restriction or recorded override.

### F18 — Required DFD and several figure images are absent or broken

- Severity: **HIGH**.
- Report locator: Guidelines DFD slide; §4.2 Figures 4.1/4.2; §4.3 Figures 4.3/4.4; Appendix B; final page UNVERIFIED.
- Relevant source/evidence location: PROJECT REPORT.docx word/document.xml blocks 520,537,543,546,2079–2098; word/_rels/document.xml.rels.
- Expected behavior: Every caption should have the correct readable figure, and the defense needs a Level-1/2 DFD.
- Actual behavior: Only four media files are embedded, all UML diagrams. Architecture/DFD/test-image captions have no matching embedded images. Final B1 reuses the sequence image; B2 references a header relationship, B3 a footer, and B4/B5 missing relationships. Earlier B captions have no drawings.
- Evidence: All four images visually inspected; every drawing relationship cross-checked against the ZIP package.
- Recommended correction: Insert correct original diagrams and synthetic screenshots after authorization. Prepare a true Level-1/2 DFD with entities/processes/data stores/labelled flows; do not substitute the activity diagram.
- Correct: **Report**.
- Suggested verification: Open a PDF export and check each caption/figure; trace every DFD flow to actual route and store.

### F19 — Class diagram does not represent the implemented entity relationships

- Severity: **MEDIUM**.
- Report locator: §3.3.1 Figure 3; final page UNVERIFIED.
- Relevant source/evidence location: backend/models.py:21–25,40,54,68–75,111–115,135,231; backend/routes/admin.py:524.
- Expected behavior: Distinguish a conceptual domain diagram from a literal ORM/class diagram.
- Actual behavior: Figure 3 uses inheritance for Student/Donor/Admin whereas implementation uses linked profile tables and relationships. It omits privacy/lifecycle fields and six supporting entities, places an approval/rejection association on donation records and lists updateRequest/exportReport methods absent from routes.
- Evidence: Visually inspected image1.png and actual ORM/endpoint definitions.
- Recommended correction: Label conceptual abstractions explicitly; revise associations, multiplicities and entity inventory; remove unimplemented actions or mark proposed.
- Correct: **Report**.
- Suggested verification: Point from each diagram class/relation to a real model/FK, and each implemented operation to a function.

### F20 — Activity and sequence diagrams omit important implemented steps

- Severity: **MEDIUM**.
- Report locator: §3.2.2.2 Figure 2; §3.3.2 Figure 4; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/students.py:71,143; backend/cloudinary_helper.py:25; backend/routes/admin.py:253,754.
- Expected behavior: Diagrams should show actual request persistence, uploads, review criteria and the end of support.
- Actual behavior: Activity stores pending after uploads, whereas code commits request before upload. Sequence combines steps and omits Cloudinary, consent/pathway gates, separate record/proof writes, super-admin disbursement and final closure. It broadly matches external manual payment, but not the complete implemented lifecycle.
- Evidence: Visually inspected image2.png/image4.png; compared routes.
- Recommended correction: Separate request save from private upload; include manual external payment, proof review, verified-only totals, disbursement/evidence and closure. Show two admin authority levels.
- Correct: **Report**.
- Suggested verification: Narrate a diagram while following the corresponding safe demo endpoints in order.

### F21 — The document contains repeated sections and stale navigation

- Severity: **MEDIUM**.
- Report locator: TOC; references; Appendices A/B; Chapters 4/5; final page UNVERIFIED.
- Relevant source/evidence location: PROJECT REPORT.docx word/document.xml blocks 466,568,1276,1301,1347,1381,2077.
- Expected behavior: The final bound report needs one ordered copy of each section and an up-to-date TOC and figure/table lists.
- Actual behavior: References and Appendices A/B repeat; one appendix set precedes Chapter 5. The cached TOC ends at Chapter 3/references and omits Chapters 4/5 and appendices. Cached figure/table page lists disagree with main TOC locations.
- Evidence: Complete block inventory and OOXML fields; no pagination rendering available.
- Recommended correction: Reorder and deduplicate in Word, regenerate lists/TOC, repair images, then verify a final PDF. Do not use cached page numbers as verified locators.
- Correct: **Report**.
- Suggested verification: Compare regenerated TOC, lists and all body headings against the final PDF.

### F22 — Title terminology and citations need editorial consistency

- Severity: **LOW**.
- Report locator: Title/declaration; §1.3 objective 5; §2 related works; §3.3.4; final page UNVERIFIED.
- Relevant source/evidence location: PROJECT REPORT.docx body blocks 1,19,84,125,144,315,323,324.
- Expected behavior: Use one approved title, audience terminology and consistent citations; avoid poverty wording in disability-specific objectives.
- Actual behavior: Title/declaration use 'Design an Implementation'; objective 5 still refers to campus poverty; terms vary between physically challenged and students with physical disabilities. Adekoya is cited as 2026 in several places but listed as 2020; several input bullet lines are concatenated.
- Evidence: Text extraction of supplied report, not a bibliographic validation of external literature.
- Recommended correction: Use the approved exact title, preferably 'Design and Implementation'; revise stigma wording to disability-related disclosure; check cited years against original references and separate merged bullets.
- Correct: **Report**.
- Suggested verification: Supervisor review of title/objectives and a citation-to-reference cross-check.

### F23 — Public academic-profile output conflicts with the implemented privacy boundary

- Severity: **MEDIUM**.
- Report locator: §3.3.5 Campaign Output; final page UNVERIFIED.
- Relevant source/evidence location: backend/routes/campaigns.py:9–33,66–82; tests/test_security_rules.py:42–94.
- Expected behavior: Public data should match the approved consent policy and the report should state what is deliberately withheld.
- Actual behavior: The report promises student academic profile summary. Public serialization omits academic/contact/medical fields; details replace department/faculty/level with Withheld for privacy. Name format and approved public story are used.
- Evidence: Public serializers and passing privacy unit tests.
- Recommended correction: Correct the report to describe consented display name/public story rather than expose private academic details to match the report.
- Correct: **Report**.
- Suggested verification: Inspect the anonymous dummy campaign JSON; assert private academic/medical/banking data is absent.

### F24 — Searchable archive and long-term reporting claims exceed available tools

- Severity: **MEDIUM**.
- Report locator: §1.2 recordkeeping; objective 4; §3.3.5; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/AdminCampaigns.jsx:57–60; frontend/src/pages/AdminUsers.jsx:332–336; frontend/src/pages/AdminRequestsList.jsx:10–21; backend/routes/admin.py:518–540.
- Expected behavior: A searchable archive should cover the records and retention/reporting dimensions claimed.
- Actual behavior: Client-side searches exist for campaigns/users and a donor's own donation history. Pending applications, admin donation queue, reports and disbursements do not provide a comprehensive shared archive/full-text/date-range search; no backup/retention verification was performed.
- Evidence: Search state/filters and backend route inventory.
- Recommended correction: Describe the actual searchable lists; define scope for broader archive search and retention if the objective is retained as written.
- Correct: **Both**.
- Suggested verification: Find a historic synthetic application/donation/disbursement by a permitted non-sensitive key and generate its linked history.

### F25 — End-to-end testing claims are unsupported by the automated suite

- Severity: **HIGH**.
- Report locator: §4.3 Software Testing; five objective demonstrations; final page UNVERIFIED.
- Relevant source/evidence location: tests/test_security_rules.py:23–139; frontend/package.json scripts.
- Expected behavior: Claimed workflow results need repeatable evidence for the chosen demo environment.
- Actual behavior: The nine existing tests cover upload validation, public serialization, role/password input and currency schema validation. They do not execute registration/login routes, approval, donation verification, reports, disbursements, concurrency or browser accessibility. No frontend test script exists.
- Evidence: Nine tests passed using a database-blocked unit harness; no API/browser financial workflows were run.
- Recommended correction: Keep the passing tests, add isolated integration and accessibility demonstrations after authorization, and report exact procedures/results rather than 'all endpoints tested' without records.
- Correct: **Both**.
- Suggested verification: Rehearse each objective with synthetic data; retain a test-result table with expected/actual results and environment.

### F26 — The documented backend startup command is incompatible with package imports

- Severity: **HIGH**.
- Report locator: §4.3; §4.4.1 Local Installation Procedure; final page UNVERIFIED.
- Relevant source/evidence location: backend/main.py:12–14; backend/database.py:6; migrations/env.py:16.
- Expected behavior: The written procedure should start the same app and correctly prepared database used in defense.
- Actual behavior: Report says cd backend then uvicorn main:app --reload, but main.py uses relative imports such as .database. The working package command is python -m uvicorn backend.main:app --reload from the repository root. The manual also omits schema migration and explicit demonstration DB selection.
- Evidence: Static import structure and documented command; no server started in this audit.
- Recommended correction: Correct the manual and rehearse against an isolated synthetic DB after preparing its schema. Avoid a live production connection during defense.
- Correct: **Report**.
- Suggested verification: From a clean terminal follow the revised root-based command and verify /docs and a protected request.

### F27 — Logout revokes refresh tokens but existing access tokens remain valid until expiry

- Severity: **MEDIUM**.
- Report locator: §1.3 objective 5; authentication/security descriptions; final page UNVERIFIED.
- Relevant source/evidence location: backend/auth.py:22,56–82; backend/routes/auth.py:195–207; frontend/src/context/AuthContext.jsx:71–77.
- Expected behavior: Describe session invalidation accurately rather than imply immediate server-side invalidation of every token.
- Actual behavior: Logout clears browser storage and revokes the supplied refresh token. JWT validation checks user/status but not a token revocation record; an already issued access token may remain usable until its eight-hour expiry unless the account is suspended.
- Evidence: Static auth/token flow; no real token or account tested.
- Recommended correction: Describe the actual behavior; consider shorter access lifetimes or session-version/revocation checks later if immediate revocation is required.
- Correct: **Both**.
- Suggested verification: Using only dummy tokens on an isolated DB, compare requests before logout, after logout, after expiry and after suspension.

### F28 — Deployment and real-world impact assertions remain unverified

- Severity: **MEDIUM**.
- Report locator: Abstract; §2.1.2; §4.1–4.2; §5.1–5.3; final page UNVERIFIED.
- Relevant source/evidence location: backend/database.py:6–13; frontend/src/api/index.js:1–5; README deployment references.
- Expected behavior: Separate implemented architecture from measured performance, adoption and live deployment evidence.
- Actual behavior: Code supports SQLite and PostgreSQL and names hosted services; production infrastructure/data were not inspected. Source does not establish no lag, no corruption, eliminated errors/stigma or institutional adoption. Most DB handlers are synchronous def functions despite broad async-performance wording.
- Evidence: Source configuration and theoretical/report language; no production or load tests.
- Recommended correction: Describe deployed technology as externally verified only when evidence is available; frame equity/stigma benefits as intended outcomes and avoid unsupported guarantees. Keep payment gateways/institutional APIs as future work.
- Correct: **Report**.
- Suggested verification: Present deployment screenshots/config with secrets redacted only after approval; use documented performance/usability measurements for outcome claims.

### F29 — Record creation and evidence upload are separate operations with incomplete recovery

- Severity: **MEDIUM**.
- Report locator: §3.3.4 Donation Record/Disbursement input; sequence diagram; final page UNVERIFIED.
- Relevant source/evidence location: frontend/src/pages/UploadDonationProof.jsx:58–79; frontend/src/pages/AdminDashboard.jsx:149–184; backend/routes/donors.py:52–62; backend/routes/admin.py:788–817.
- Expected behavior: A failed file upload should not make a saved record look entirely absent or encourage a duplicate financial record.
- Actual behavior: Donation/disbursement records commit before their evidence uploads. If the second step fails, pending donation or disbursed record remains. Resubmitting the whole form can hit duplicate-reference guards; disbursement evidence has a separate recovery control, but the initial error message does not distinguish saved record from failed evidence.
- Evidence: Static two-request flow; no cloud writes were performed.
- Recommended correction: Expose saved-record IDs/state and a retry-proof/evidence action; document multi-step behavior. Do not claim atomic record-plus-upload persistence.
- Correct: **Software**.
- Suggested verification: Simulate an upload failure after successful record creation and recover the same record without duplicate creation.

## 16 Recommended Fix Order

This is a recommendation, not authorization to implement. No code, original report, configuration, database or deployment was changed.

### Stage 1 — Agree the truthful scope with the supervisor

1. Review the five exact objectives and the objective matrix. Decide whether the team will implement the missing capabilities or obtain approval to narrow the objective wording. Do not simply mark an objective PASS because its basic screen exists.
2. Decide the disbursement policy: current vendor/school/hospital plus student exception versus the proposed two-option approach. Do not claim the proposal is already implemented.
3. Confirm manual external payments, alternative verification paths, public/private data boundaries and the actual chosen demonstration engine.
4. Preserve legitimate repeat assistance after a closed campaign while defining what “duplication of aid” means. One open application is not the same as proving no prior or external assistance.

If objective wording is revised, preserve a supervisor-approved mapping from original to revised aims. Possible narrower descriptions would be coordinated campus request management rather than departmental-system integration, and administrative record retrieval rather than comprehensive generated financial reports. Those narrower descriptions are NOT adopted by this audit.

### Stage 2 — Resolve high-risk technical blockers in an isolated environment

After explicit authorization:

1. F01: prepare a disposable demo database that matches the complete code schema; handle the old users/administrators gaps explicitly. Back up any file before a separately authorized migration. Do not blindly upgrade production or overwrite campusaid.db.
2. F08/F17: synchronize verification/rejection/payout financial operations and state transitions; add constraints/reliable conflict handling where appropriate.
3. F09: fix and test numeric dashboard totals/formatting.
4. F07/F13: enforce the agreed identity + OR-based need-evidence policy at approval, with equivalent API validation and recorded alternatives.
5. F12/F27: review historical file privacy and session guarantees; use harmless synthetic assets for demonstration.
6. F10/F11: address programmatic labels, accessible errors and failing contrast, then test both themes.
7. F29/F14: provide recovery for partially saved proof/evidence workflows and either implement or stop claiming change-request/resubmission.

Do not suppress exceptions or weaken privacy just to make the demo look successful.

### Stage 3 — Repair the academic document

After explicit authorization to edit the original report:

1. F02–F04: replace the nine-table dictionary with the full actual inventory and constraints; retain legacy fields with explanations rather than pretending they do not exist.
2. F18–F21: create the real DFD, correct the four UML diagrams, repair every figure/sample-output reference, remove duplicated appendices/references and rebuild contents/list fields.
3. F05/F15/F16/F23/F24: reconcile calculated-report claims, financial inputs/policy, withheld academic data and archive/search scope. Implement what the approved objectives require or describe the actual limitation honestly.
4. F22/F26/F28: correct the title, terminology/citations/startup steps and unmeasured deployment/performance/social-outcome assertions.
5. Add a real testing table with environment, case, input, expected output, actual output and date. Do not cite this read-only audit as a successful full-system browser test.
6. Export the corrected report and verify every page, figure/table number, caption, readable field list, cross-reference and print margin. This is the outstanding visual pagination check.

### Stage 4 — Verify, rehearse and freeze

Run the isolated tests in §13, complete the three-member timed rehearsal in §14, confirm every claimed objective has actual input/output evidence, and freeze a clearly identified source/report/database version. Obtain supervisor review/signature and confirm the team's defense slot.

### Final readiness gate

| Gate | Current audit result |
| --- | --- |
| Five objectives demonstrably satisfied as written | PARTIAL: 0 fully supported, 5 partial |
| Complete report-to-code database correspondence | FAIL: all 9 reported table designs need correction; 6 current tables omitted |
| Safe compatible chosen demonstration DB | UNVERIFIED; inspected local file is incompatible/older |
| Required Level-1/2 DFD and reliable figures | FAIL |
| Repeatable core workflow/financial/accessibility evidence | PARTIAL: 9 limited unit tests passed; integration and live UI unverified |
| Original report editing/fixes authorized | NOT APPLICABLE to this audit; separate authorization required |
| Overall final-defense readiness | **PARTIAL — not yet ready for an unqualified final demonstration** |

Final counts: **0 fully supported objectives; 5 partially supported; 8 defined absent/unsupported capabilities; 9/9 logical report entities represented but 0/9 exact table designs matching; 9/9 table designs discrepant; 0 CRITICAL, 13 HIGH, 15 MEDIUM and 1 LOW findings.**

Only this Markdown audit was created in the repository. Temporary previews were created outside the repository with permission. No fixes, installs, commits, pushes, migrations or deployments were performed.

