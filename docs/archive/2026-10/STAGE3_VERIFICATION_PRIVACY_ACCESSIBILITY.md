> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Stage 3 — Disability Verification, Privacy and Accessibility

Date: 22 October 2026  
Branch: `codex/stage1b-db-migrations`  
Baseline: `FINAL_DEFENSE_AUDIT.md` F07, F10, F11, F12 and F13; Stage 1B/2 technical reports.  
Scope: focused backend policy/privacy, validation and frontend accessibility corrections. Earlier uncommitted work is preserved. No commit, push, merge or deployment.

## 1. Outcome and safety boundary

The two-group approval policy is enforced on the server. Checkbox assertions without supporting evidence no longer suffice. A private application can be approved without being published. Historical permanent evidence links are quarantined by the application, not returned to clients. Platform Administrator privilege remains `administrators.is_super_admin`; it is not a fourth public registration role.

Only newly generated, disposable SQLite databases and synthetic records were used. Every migration-fixture mutation has a prior backup. The browser fixture also creates before-schema and before-synthetic-data backups. The actual project `.env` can select a network database: normal backend startup must NOT be assumed to use SQLite. Test processes set an explicit disposable target before application imports; provider variables are blanked, and the regression runner prohibits network connections and non-disposable/non-SQLite connections.

The original `campusaid.db` SHA-256 remains `b5e00c4e9e6a7b47acc4be5d1d404158a2a83044c040cf95a2ff1997788e5d24`. No production database, real medical file, production provider asset, existing personal record or original academic Word report was modified. No packages were installed.

## 2. Verification policy — F07

Approval requires both A and B, plus the existing identity/matric/department/review/support-need/amount/duplicate-support checks.

| Group | Accepted evidence | Backend rule |
| --- | --- | --- |
| A: Student status | Student ID card, matriculation evidence, admission/registration evidence | Selected category must actually exist as private evidence on this application |
| A: Institutional alternative | Previously verified institutional student status | Restricted institutional reference/check performed, authorized by a Platform Administrator |
| B: Disability-related support | Medical/rehabilitation report OR government disability certificate OR university disability/support office confirmation OR accessibility assessment | ONE selected matching private document on this application is sufficient |
| B: Institutional alternative | Documented institutional verification alternative | Restricted reference/check performed, authorized by a Platform Administrator; a student-uploaded alternative label alone is insufficient |

Student status `active` is an account/profile status, not proof of prior institutional verification. Quotes support cost assessment but do not prove student status or disability-related need. Quarantined public-URL-only records do not count as reviewed evidence. Documents from a different application do not satisfy the selected application's category check.

No photograph is required and no disability-photograph category is offered as conclusive evidence. Do not request a photograph to demonstrate disability. If a future optional photograph feature is proposed, it needs explicit consent/retention policy and must not replace an accepted evidence pathway; this patch does not add that feature.

The server checks evidence presence/category, required review assertions and authorization records. It does **not** independently authenticate a report's issuer, diagnose disability or integrate with a university registry. Administrators must inspect the appropriate document and verify institutional references using an authorized process. The system deliberately avoids recording unnecessary diagnoses in alternative references or activity-log descriptions.

### Institutional authorization

Five nullable columns are added to `verification_checklists` by revision `20261022_08`:

| Column | Type | Meaning |
| --- | --- | --- |
| student_status_pathway | VARCHAR(40) | Selected student-status route |
| student_status_reference | VARCHAR(500) | Prior institutional verification reference and check performed |
| alternative_reference | VARCHAR(500) | Institutional disability-support alternative reference and check performed |
| alternative_authorized_by | INTEGER, FK to administrators.admin_id, ON DELETE SET NULL | Platform Administrator authorizing the current alternative basis |
| alternative_authorized_at | DATETIME / timestamp without time zone | Server-recorded UTC authorization time |

References must contain 20–500 trimmed characters when supplied. A new or changed institutional alternative requires Platform Administrator privilege; the server records actor/time and an activity entry. Standard reviewers can retain an unchanged authorized basis but cannot substitute a new reference or forge authorization fields in their input. The authorizer is separate from the latest checklist reviewer. Deleting an authorizer clears the FK and prevents that orphaned authorization from satisfying a future approval.

Saving a checklist cannot assert that a final decision has happened: `decision_recorded` is set by the approve/reject routes. A failed approval leaves the application unapproved. Old decisions/statuses are not retrospectively revoked, reapproved or inferred by migration. An unreviewed older checklist must acquire a valid basis before a new approval can succeed.

### Submission versus publication

A student can save an application before evidence is uploaded and without a public story/consent. Approval can result in `application_status='approved'`, `campaign_status='unpublished'`. Publication requires consent and a valid 20–3000-character public story; ordinary campaign activation still enforces publication eligibility and financial rules.

There is no newly invented consent-edit/resubmission workflow in this stage. An approved private application cannot simply be forced public by an administrator. A future student-owned consent/story amendment flow needs separate design/review if required. Existing approved financial records are not automatically changed.

## 3. Validation parity — F13

| Input | Current rule |
| --- | --- |
| Public/invited-admin password | Minimum 8 characters in frontend and backend; login still accepts an existing password attempt without imposing registration rules |
| Campaign title | Trimmed, 1–150 characters |
| Private application background | Trimmed, 10–5000 characters |
| Support needed, functional impact | Trimmed, 20–5000 characters each |
| Purpose / requested support type | Trimmed, 1–100 characters each |
| Legacy reason/supporting statement input | Required 20–5000 characters; current form derives these from the private support description, not a mandatory public story |
| Urgency | Exactly low, medium or high |
| Amount needed | Positive, maximum 9,999,999,999.99, at most two decimal places; fixed-decimal input, no scientific notation; backend remains Decimal |
| Private bank group | Entirely optional. If any value is supplied, all three are required: bank name up to 100, account name up to 150, exactly 10 numeric account-number digits |
| Public story | Optional for private submission; if supplied, 20–3000 characters |
| Publication consent | Optional for private submission; consenting requires a valid public story |
| Public name format | first_name_initial, full_name or anonymous |
| Uploaded categories | The same ten explicit categories appear in the upload form and backend policy; automated parity test included |

The API retains structured validation details and the existing client formatter produces field/message text rather than `[object Object]`. Newly constrained inputs do not add SQL constraints to or truncate old personal records. Historical response data remains readable; current submission validation is stricter than earlier clients. Existing backend financial calculations and Stage 2 recording/retry semantics remain unchanged.

## 4. Evidence privacy — F12

The owner-authorized student/donor and administrator access endpoints still generate short-lived authenticated-provider download links for private storage keys. They do not serialize permanent URLs, storage keys or private application contents into donor/public campaign summaries.

Changes:

- No environment, including development, mounts private historical `/uploads` as public static content.
- Verification evidence, donor receipts and disbursement evidence with only a legacy URL return HTTP 410 and a quarantine/replacement message instead of that URL.
- Availability flags reflect private storage identifiers, not an old public link. The student upload list identifies quarantined files rather than offering a working public link.
- A legacy public-only receipt cannot be newly verified as if the administrator had reviewed private proof.
- All five access endpoints use `Cache-Control: no-store, private` and `Pragma: no-cache` for responses containing temporary bearer links.
- Existing owner/role checks remain server-enforced; unauthorized roles receive 403, another student's document is not found, anonymous access receives 401.

### Controlled historical remediation — NOT executed

Blocking links in CampusAid cannot make an already-public provider URL private or invalidate copies already disclosed. This remains a deployment/privacy gate for real historical assets.

1. Obtain specific authorization and establish a restricted inventory/backup. Do not put URLs, diagnoses, IDs or medical filenames in public tickets/screenshots.
2. Identify historical `file_path`, `proof_file`, `evidence_file` and old local-file references using a private audit, not a public export. Assess which assets were externally accessible and whether incident handling is required.
3. Prefer an authorized secure replacement upload. Alternatively, migrate a specific asset to authenticated storage under a reviewed provider procedure. Verify ownership, correct application association and private delivery before changing metadata.
4. Test owner, standard-admin, unrelated-user and unauthenticated access with a harmless test asset first. Confirm the original unsigned/permanent URL can no longer deliver the asset, including any cached derivative/CDN paths.
5. Only after backup, retention/legal review and verified replacement, explicitly revoke/invalidate old public delivery. Do not delete original medical evidence automatically.
6. Keep an access-controlled remediation log; notify affected people through the institution's approved process if required.

This stage did not query Cloudinary or download any real document. Provider ACLs, cache invalidation and real-asset remediation are **UNVERIFIED**. SQL/provider operations are not a distributed transaction; an upload followed by SQL failure can leave an unused provider asset, as documented in Stage 2.

## 5. Administrative permissions

| Actor | Review applications / accepted private evidence | Verify donations | Record payout / change receiving account / create admin invitation | Authorize institutional alternative |
| --- | --- | --- | --- | --- |
| Student | Own application/evidence only | No | No | No |
| Donor | No student private evidence; own receipt only | No | No | No |
| Standard Administrator | Yes | Yes | No | No new/changed alternative; may use an unchanged authorized basis |
| Platform Administrator | Yes | Yes | Yes | Yes, with documented restricted references |

User-facing Super Admin labels/messages now say Platform Administrator. Internal function/route names and the legacy `is_super_admin` DB flag are retained for compatibility. Public registration remains student/donor only; administrator onboarding remains invitation-based. Financial operations still record external payments; no real transfer is executed.

## 6. Accessibility and responsive corrections — F10/F11

- Login, registration, invited-admin registration and request fields have programmatic labels, invalid states and linked error IDs. Errors use alert announcements and relevant success states use status announcements.
- File controls remain visible, labelled native controls rather than invisible overlays with no focus indication; supported formats/size guidance is retained.
- Password visibility, theme, navigation, back and private-evidence icon buttons have names. Role and decision selectors expose pressed state.
- Mobile navigation uses hidden/inert closed content, an expanded-state opener, Escape handling, focus cycling and focus return. A skip-to-main link and main-content focus target are provided.
- The financial-record dialog uses native modal behavior, a labelled heading, named close control, keyboard focus cycling, Escape and explicit focus restoration. Its buttons stack on narrow screens.
- Shared visible focus outlines, readable placeholder/secondary/error colors and reduced-motion overrides are implemented without changing the teal/ivory visual direction.
- Invalid dark-theme text classes and two invalid administrator badge backgrounds were corrected. Long private application text wraps within bounded layouts.

Targeted normal-text contrast uses the WCAG AA 4.5:1 threshold, with 3:1 only for qualifying large text. See [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [W3C labels/instructions guidance](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html). Programmatic association is also an information/relationships and name/role/value concern; an aria-label alone does not establish full form accessibility.

### Browser verification

Installed agent-browser was used against local ports 5178/8018 and a fresh synthetic SQLite database. No package installation or production browser login was used. Provider calls were explicitly disabled by the browser fixture.

66 combinations were checked: 11 routes × 360/768/1280 CSS-pixel widths × light/dark themes:

- login and registration;
- student dashboard, new support application and evidence upload;
- campaign browsing, donor dashboard and donation receipt submission;
- administrator dashboard, application review and verification checklist.

Final matrix: **0 page/main horizontal overflows, 0 unnamed visible form controls/icon buttons, 0 below-threshold ratios in 1,818 measured text instances**. Eighteen text instances involving background images/gradients were skipped by the contrast scanner; it is not a substitute for visual/assistive-technology assessment. The scanner converts modern CSS colors through the browser canvas, composites alpha backgrounds and waits for theme transitions; initial false positives from parsing OKLCH as RGB were corrected before these results were recorded. Public-route checks verify the actual URL to avoid counting an authenticated redirect as a login test.

Additional browser checks:

- Mobile navigation opens by keyboard, closes on Escape, restores focus and leaves hidden navigation inert.
- Empty request submission by keyboard shows five linked invalid-field messages and focuses the title field.
- Financial dialog is a native modal; reverse Tab cycles inside it and Escape restores the Log Disbursement button.
- Synthetic application 1 was approved using student ID plus one support-office pathway; server returned 200 for checklist save and approval, the pending list cleared, and the resulting synthetic campaign appeared in donor browsing. No real evidence was opened.
- Representative mobile form/error, application review, payment dialog and desktop campaign screenshots were visually inspected. Narrow dialog footer button wrapping was corrected.

Browser artifacts (temporary, synthetic only):

`C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-wevo2r32/`

Includes `browser-review.json`, screenshots, the synthetic DB and pre-operation backups. Generated state files contain short-lived **synthetic** session tokens; do not publish those files. Temporary files may be cleaned by the OS. The reproducible fixture and browser script remain in the repository.

This is **not a claim of full WCAG 2.2 compliance**. Screen-reader announcements were implemented/structurally checked, not validated by a full NVDA/JAWS/VoiceOver session. Browser zoom/reflow beyond the representative widths, forced-colors mode, every hover/focus/error state, touch target geometry, all administration pages and a second browser/device still need wider review. Placeholder/focus color pair tests supplement, but do not replace, rendered-state checks.

## 7. Migration and deployment implications

Current head is `20261022_08`: **15 application tables, 153 columns, 20 FK declarations, 22 explicit indexes and the seven existing unique keys**. Alembic bookkeeping is separate. The corrected Chapter 3 dictionary includes all five new fields and the authorizer relationship.

Revision _08 is additive/nullable and leaves historical authorization empty. Fresh and supported legacy fixtures migrate with no metadata drift; existing financial state and records remain covered by Stage 1B/2 regressions. No automatic downgrade drops authorization history. Any real upgrade requires its own verified target, backup and authorization. Earlier _07 synthetic demo copies are retained unchanged and are not automatically compatible with current code until a separately authorized copied-target upgrade occurs.

PostgreSQL migration execution remains **UNVERIFIED**. The historical first migration still imports current model metadata; that known mutable-bootstrap limitation is not silently rewritten here. Unusual partially modified schemas, historical uniqueness/precision defects or missing prerequisites require explicit review rather than a forced migration.

## 8. Tests and warnings

Commands:

```powershell
# Repository root; explicit disposable target and network-blocking runner
python -B tests/run_database_checks.py

# Frontend directory
node --test tests/financial.test.mjs tests/stage3.test.mjs
npm run build
npm run lint
```

Final result:

| Check | Result |
| --- | --- |
| Backend migration/security/financial/Stage 3 suite | 62 passed, 0 failures, 0 errors (20 migration, 18 financial, 9 original security, 15 Stage 3) |
| JavaScript financial/validation/accessibility regressions | 10 passed |
| Frontend build | Passed; large ~680 kB minified JS chunk and plugin timing warnings remain |
| Frontend lint | Exit 0, 40 existing unused import/catch, hook-dependency and Fast Refresh warnings; no lint error |
| Browser matrix | 66 combinations passed within the measured scope above |
| Original local database | SHA-256 unchanged |
| Production DB/provider | Not accessed; not certified |

New backend regressions cover missing A, missing B, cost quotes not sufficient, each individual B pathway accepted, no all-document/photo requirement, quarantined documents rejected for approval, authorized institutional alternatives and forged/changed-reference denial, private approval without publication, owner/role/anonymous access, legacy URL quarantine for all evidence classes, no public upload mount, no-store access responses, Platform Administrator account/invite permissions, exact document-category parity, server-owned final decision flag and input validation. All prior Stage 1B/2 regression tests remain.

During development, old schema count expectations were updated for the deliberate new FK/fields; a test's incorrect campaign URL was corrected; the new no-store regression caught two access routes initially missing the custom response class. Each issue was corrected and the suite rerun. Browser automation had one redirect-wait timeout; subsequent UI state and server 200 responses confirmed the completed synthetic approval. No result relies on that timed-out wait alone.

## 9. Files changed in Stage 3

Earlier Stage 1B/2 files already modified remain uncommitted. This stage specifically adds/updates:

| Files | Change |
| --- | --- |
| backend/verification.py (new) | Evidence groups, actual private category checks, restricted institutional authorization |
| backend/models.py; backend/schemas.py | Five verification fields, explicit relationship FK selection, privacy availability flags, validation/input-output contracts |
| backend/routes/students.py | Shared allowed document categories and fail-closed historical access |
| backend/routes/admin.py | Verification-basis recording/enforcement, private approval versus publication, server-owned final decision flag, legacy evidence quarantine, privilege wording |
| backend/routes/donors.py | Historical donor receipt quarantine; existing financial workflow preserved |
| backend/cloudinary_helper.py; backend/main.py | Noncacheable private-access response; remove unauthenticated private upload serving |
| backend/auth.py; backend/routes/auth.py | Platform Administrator wording, internal compatibility retained |
| migrations/versions/20261022_08_verification_basis.py (new) | Additive nullable basis/authorizer migration |
| frontend/src/utils/requestValidation.js (new); pages/RequestForm.jsx | Testable aligned schema, optional publication consent/story, linked labels/errors |
| pages/LoginPage.jsx; RegisterPage.jsx; AdminInviteRegisterPage.jsx | Eight-character registration rule, labels/errors/named controls |
| pages/UploadDocs.jsx; UploadDonationProof.jsx | Labelled visible file controls, names/status, verification guidance and category parity |
| pages/AdminChecklist.jsx; AdminRequestReview.jsx | Separate A/B selectors, institutional references, named checklist/evidence controls, readable dark text |
| pages/AdminDashboard.jsx; AdminUsers.jsx; layouts/DashboardLayout.jsx | Platform privilege labels, labelled finance controls, modal/navigation keyboard behavior |
| pages/CampaignListing.jsx; frontend/src/index.css | Named filters, valid dark classes, contrast/focus/reduced-motion/wrapping corrections |
| tests/test_verification_privacy.py (new); tests/test_database_migrations.py; tests/run_database_checks.py | New regressions, updated current schema assertions, provider-env safety |
| tests/stage3_browser_fixture.py (new); frontend/tests/stage3-browser-review.mjs (new) | Reproducible isolated server/role fixtures and browser matrix |
| frontend/tests/stage3.test.mjs (new) | Validation, form association, contrast-pair and navigation regressions |
| docs/defense/CHAPTER3_DATABASE_DESIGN.md; docs/defense/MEMBER1_DATABASE_DEMO.md; this report | Current schema/data dictionary, old-demo compatibility warning, results and handoff |

Frontend page paths in the table are relative to `frontend/src/` where abbreviated. No unrelated financial-policy redesign was introduced.

## 10. Required Chapters 3–5 updates

### Chapter 3

- Use the corrected 15-table/153-field dictionary and 20-FK relationship list; explain the five nullable verification-basis fields.
- Separate student-status verification from the OR-based support-evidence group. Do not list all medical evidence types or a disability photograph as mandatory.
- Model the Platform Administrator as a privilege within Administrator, retaining `is_super_admin` physically.
- Distinguish private application submission, reviewed approval and consented publication. Describe external private file storage and authorized temporary access, not public `/uploads` URLs.
- Include quarantined historical evidence and controlled remediation rather than claiming old URLs were automatically secured.

### Chapter 4

- Record the actual synthetic SQLite tests/browser widths/themes/results, not invented production or provider screenshots.
- Include approval-denied-without-A/B, single-B acceptance, authorized-alternative and role-denial test cases.
- Show accessible error/focus states and responsive examples from synthetic data only.
- Qualify the contrast/browser scope, skipped gradient/image cases, lint/build warnings and untested assistive technologies/PostgreSQL/provider behavior.

### Chapter 5

- Explain the implemented flexible verification policy and minimized public disclosure, not automatic medical diagnosis or guaranteed institutional authenticity.
- Report targeted accessibility progress without claiming complete WCAG certification.
- Retain provider-level legacy remediation, independent PostgreSQL rehearsal, full assistive-technology review and any consent-amendment flow as remaining work.

The original Word report has not been edited.

## 11. Controlled practical demonstration

### Objective 5 — disability-support verification/privacy

1. Start a fresh isolated fixture, never the normal network-selected environment. Use only synthetic accounts/documents; the browser fixture deliberately disables provider uploads/downloads.
2. Show the student application: private support/functional-impact fields, optional bank group and publication choice. Evidence can follow saved application creation.
3. Explain A versus B in the upload/checklist screens: one valid student-status source plus ONE accepted support pathway, not every medical document and never a compulsory disability photograph.
4. Use the automated synthetic regression to demonstrate missing-A and missing-B rejection without modifying existing real applications.
5. Review the two harmless synthetic category records. Select student ID plus support-office confirmation, complete genuine review checks and approve the synthetic application. Show the selected pathways and decision result.
6. Explain/test a documented institutional alternative: standard admin is denied a new authorization; Platform Administrator records reference/check, authorizer and time. Do not enter diagnoses in those references.
7. Demonstrate private access denial for another student/donor/anonymous user through the regression results. Explain HTTP 410 quarantine and that real provider revocation is a separate authorized operation.
8. Explain that approval without consent/story stays unpublished; do not claim an administrator may override student consent.

### Objective 2 — accessibility portion

1. Use Tab/Enter through login/registration and the request form. Submit an empty request by keyboard, show the linked errors and first-field focus.
2. Open/close mobile navigation with the keyboard, use Escape, and show focus returns to the opener.
3. Show the native file input and its visible keyboard focus; describe accepted formats/size.
4. Compare light/dark modes at mobile/tablet/desktop widths and show readable long-text wrapping.
5. Open the external-payment recording dialog; demonstrate focus cycling/Escape without recording a real payment.
6. State the tested scope and the remaining screen-reader/production checks honestly.

For reproducibility, `python -B tests/stage3_browser_fixture.py` creates a NEW temporary synthetic DB each run and starts only a loopback server on 8018. A separate Vite process may use `VITE_API_URL=http://127.0.0.1:8018` on port 5178. These are process-local rehearsal settings, not changes to `.env` or deployment configuration. The fixture creates synthetic browser state files rather than production credentials; they are not public demo passwords. Stop the temporary processes afterwards. Do not point this script or the regular server at an original/personal database.

## Final readiness

**Ready for a controlled local defense demonstration of the implemented verification policy, owner/role access controls, private-versus-public eligibility and the tested accessibility/responsive behavior.**

**Not a production/privacy clearance or complete accessibility certification.** Real historical provider URLs still require controlled remediation, and PostgreSQL migration behavior, real authenticated-storage delivery/revocation, full screen-reader/zoom/forced-color testing and broader browser/device coverage remain unverified.
