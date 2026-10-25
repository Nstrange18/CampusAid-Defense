> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# CampusAid Stage 5 Accessibility Corrections and Manual Verification

Date: 22 October 2026  
Branch: `codex/stage1b-db-migrations`  
Scope: only the three Stage 5 contrast failures and one unnamed button. The three contrast failures were the same Administrator-dashboard funded badge at 360, 768 and 1280 pixels, not three independent source defects.

## Corrections

| File | Focused change |
| --- | --- |
| `frontend/src/pages/AdminDashboard.jsx` | Replaced invalid `dark:bg-blue-955/20` with existing themed `dark:bg-blue-950/20` for funded/closed badges. No palette, financial, lifecycle or permission changes |
| `frontend/src/pages/CampaignDetails.jsx` | Added `aria-label="Back to campaigns"` to the existing button. Destination and behavior unchanged |
| `frontend/tests/stage5-accessibility.test.mjs` | Two regressions for the valid funded/closed utility and named unchanged navigation |
| `frontend/tests/stage5-accessibility-browser.mjs` | Focused local browser verification reusing the existing rendered contrast scanner, with actual funded data and keyboard navigation |
| `docs/archive/2026-10/evidence/STAGE5_ACCESSIBILITY_FOLLOWUP.json` | Sanitized measured browser results and explicit out-of-scope observations |
| This document and Stage 5 handoff note | Results, limitations and manual verification procedures; previous stage evidence retained historically |

All earlier uncommitted changes were retained. No dependencies were installed. No backend/application workflow, original academic report, original database, production service or configuration was modified. No commit, merge, push or deployment occurred. The two application changes are one class replacement and one accessible-name attribute, not a refactor.

## Results

| Check | Result |
| --- | --- |
| Original dark badge failures at 360/768/1280 | **PASS**, 6.06:1 in each case, previously 2.17:1; required 4.5:1 |
| Same badge light mode at all three widths | **PASS**, 8.79:1 |
| Back button at all three widths, both themes | **PASS**, named in browser accessibility tree as Back to campaigns; no unnamed buttons on the tested details page |
| Back button keyboard activation | **PASS**, focus then Enter navigated from `/campaigns/3` to `/campaigns` |
| Focused browser scope | 12 viewport/theme executions on dashboard/details; no page/main overflow or unnamed controls. Original four correction gates pass; separate page-wide contrast warnings below do NOT pass |
| Frontend tests | **15 passed**, zero failed: existing 13 plus two focused regressions |
| Frontend build | **PASS**, 220 modules; existing large main-chunk warning (691.56 kB) and plugin timing warnings remain |
| Lint | **PASS**, exit 0, 40 pre-existing warnings; not warning-free |
| Synthetic live workflow | Existing Stage 5 script rerun to prepare a genuinely funded campaign: **91/91 checks passed** |
| Full backend regression suite | Not rerun for this two-attribute frontend pass; Stage 5's 74 backend passes remain historical evidence, not a newly claimed run |
| Original database | SHA-256 unchanged: `b5e00c4e9e6a7b47acc4be5d1d404158a2a83044c040cf95a2ff1997788e5d24` |

Only fresh synthetic SQLite was used, from `tests/stage3_browser_fixture.py --synthetic-uploads`, at `C:/Users/USER/AppData/Local/Temp/campusaid-stage1b-browser-8w081qtw/`. Loopback API 8018 and Vite 5178 used process-local overrides; provider credentials were blanked by the fixture and upload/download helpers mocked/disabled. No real file storage was contacted. Synthetic state files must not be published. Test processes are stopped after review; databases/backups remain in TEMP.

The first focused browser run exposed a harness focus/scroll issue before its navigation assertion: selector-based focus did not activate the button. A manual fresh accessibility-reference check succeeded. The harness was corrected to resolve a fresh named accessibility reference and scroll/focus it before Enter, then rerun successfully. No application behavior was altered to make the test pass.

Reproduce frontend checks from `C:/Projects/CampusAid/frontend`:

```powershell
node --test tests/financial.test.mjs tests/stage3.test.mjs tests/stage4.test.mjs tests/stage5-accessibility.test.mjs
npm run build
npm run lint
```

The focused browser harness requires an already-running **fresh isolated fixture**, the Stage 5 live preparation script to create the funded request, and the explicit local frontend described in the Stage 5 handoff. Then run `node tests/stage5-accessibility-browser.mjs '<printed temporary fixture directory>'`. Never substitute the original DB or production target. Its PASS is for the requested corrections; it separately reports other contrast observations instead of hiding them.

## Remaining findings outside the requested four corrections

Scanning the campaign-details page, which Stage 5 had inspected for the unnamed button but had not included in its contrast matrix, found three additional contrast patterns. They were left unchanged to respect this request's explicit scope:

| Campaign-details text | Theme | Measured ratio | Required |
| --- | --- | --- | --- |
| Amount Raised value | Light | 3.59:1 | 4.5:1 |
| Campaign funded target-reached notice (`dark:text-emerald-450`) | Dark | 2.68:1 | 4.5:1 |
| Campus Verification Guard (`dark:text-slate-350`) | Dark | 1.58:1 | 4.5:1 |

Each repeats at three widths: nine additional observations, not nine newly introduced defects. Original funded-dashboard failures are corrected. A blanket page-wide contrast/WCAG PASS would still be inaccurate. Stage 5's separate narrow-screen status-badge wrapping remains a cosmetic warning. No screen reader was used in this pass.

## Manual verification 1 Browser CSV download and contents

Current status: **UNVERIFIED for actual browser file saving**. Earlier automated attempts returned Download was canceled. API response content tests and the Python-saved API CSV are not proof of a browser download.

Preparation: use the intended defense browser against the verified synthetic frontend/API only. The Stage 5 live rehearsal fixture provides campaign 3 with the known values below. If using another fixture, record its actual source totals first instead of assuming these IDs/amounts. Do not create a real donation or open a production account.

1. Sign in as an Administrator. Open Archive & Reports. Set Campaign ID to 3, leave dates blank and Calculate summary. Confirm the seven metrics: verified 150.00, pending 25.00, rejected 10.00, recorded-disbursed 75.00, reserved 0.00, remaining-verified 75.00 and available-verified 75.00, in NGN.
2. Click Export financial CSV once. Inspect the browser's Downloads list and actual filesystem. Allow the intended local download only if the browser prompts; do not disable browser security globally. Record the saved filename, location, time and nonzero size. A UI prepared message alone is insufficient.
3. Open that newly browser-saved file in a text editor first, then optionally a spreadsheet using UTF-8 and decimal numeric columns. Preserve the original bytes; do not resave it while verifying. Expected suggested filename is `campusaid-recorded-finances.csv`, though browser duplicate-name suffixes may differ.
4. Check the header `section,request_id,record_id,kind,status,recorded_at,amount,metric,value`. Filter `section=summary`; compare every metric/value with the seven values above. Check metadata currency NGN, calculation time and selected campaign filter. The file is record-date activity with current statuses, not a historical bank closing balance.
5. For campaign 3, trace donation IDs 2/3 at 100.10/49.90 verified, ID 4 at 25 pending, ID 5 at 10 rejected, and payout ID 1 at 75 recorded-disbursed. Compare with read-only `tests/stage5_database_review.py <synthetic directory> trace 3`. Sum each record once; do not sum a fan-out join.
6. Confirm no student identity, matric number, diagnoses, bank details, private evidence keys/URLs or private notes are exported. Record only the result and synthetic IDs, not credentials/tokens.
7. Mark PASS only if an actual file exists, opens and reconciles. If canceled/missing/corrupt, record the browser/version and error, leave saving UNVERIFIED (or FAIL if a reproducible application defect is established), and use the on-screen summary/snapshot for the demonstration. Do not substitute `stage5-api-response.csv` and call it a browser export.

## Manual verification 2 Real authenticated private storage with synthetic files

Current status: **UNVERIFIED**. The current browser fixture deliberately mocks upload metadata and disables authorized downloads. It cannot prove real provider delivery, even when it reports upload success. The harmless fixture PDF is only a signature stub; use an actual valid synthetic PDF/image for real viewing.

This check requires a separately authorized **non-production provider sandbox and isolated local/staging API/database**. It is an operator checklist, not authorization to alter production. Do not repoint the existing fixture or production service. Before starting, an authorized operator must verify the absolute disposable database target, backups, non-production provider account and test-only secrets supplied securely before app imports. Do not reuse production credentials, load the repository's network-selected `.env` by accident, store secrets in frontend code or project credential values. If a safe sandbox is unavailable, stop and keep this item UNVERIFIED.

1. Create a valid one-page PDF and/or PNG containing only “CampusAid synthetic private-storage test”, a random test ID and no personal/medical/payment data. Record its local SHA-256. Use a generic filename. Create distinct synthetic Student A, Student B, Donor A, Donor B and Administrator accounts in the isolated database; privileged actions retain their existing permission requirements.
2. Through Student A's submitted application, upload the test file as identity/support evidence. Through Donor A, upload a second synthetic receipt to an existing dummy donation. Confirm these requests reach the real sandbox storage implementation, not `synthetic_upload`, and provider metadata identifies authenticated—not public—assets. Inspect only these test assets in the sandbox; do not inventory real historical files.
3. Student A opens their own evidence and an authorized Administrator opens it. Donor A opens their own receipt and an authorized Administrator opens it. Expect authenticated API success, no-store/private response headers, short-lived access metadata, and the actual synthetic file rendering/downloading. Download the original if needed and compare its hash with the uploaded original; do not compare a transformed preview's hash to original bytes.
4. With fresh separate browser sessions, request the **CampusAid access endpoint** as anonymous, unrelated Student B, Donor B and wrong-role accounts. Expect 401 for no session, 403 for wrong role, or owner-scoped 404 as appropriate. No restricted response may return a signed URL or bytes to an unauthorized actor. Confirm public campaigns/listings never expose private file keys or access URLs.
5. Check that an **unsigned/permanent public provider URL** cannot deliver the private test asset. A currently valid signed download URL is a temporary bearer capability: someone possessing it may access the file until expiry, even without a CampusAid session. That is distinct from an unauthorized API user being allowed to mint the URL; never circulate valid URLs or log their query strings.
6. Record the returned expiration time without recording the URL. The helper currently requests 300 seconds. After expiry plus a small clock allowance, issue a fresh network request to the same test-only signed URL with caching disabled; expect delivery denied, not a cached previously downloaded preview. Obtain a new link through the authorized API and confirm it works. An expiry failure must be reported, not assumed safe because the UI says private.
7. Keep a redacted result matrix with actor category, synthetic record ID, API/delivery status and expiry/hash outcomes. Never retain tokens, full signed URLs, secret keys or real documents in screenshots/HAR/logs. If test-asset cleanup is required, obtain explicit approval and identify only those disposable assets; do not bulk-delete or modify historical/production assets.

PASS requires actual sandbox upload, authorized original-file retrieval, unauthorized API denial, nonpublic unsigned delivery and expiry checks. Otherwise report each substep separately as PASS/FAIL/UNVERIFIED. This does not resolve earlier historical public-URL remediation or certify all storage/retention operations.

## Manual verification 3 Screen-reader core workflows

Current status: **UNVERIFIED**. Programmatic labels, contrast measurements and keyboard tests do not prove a screen reader announces the intended content.

Use an available screen reader such as NVDA or Windows Narrator on the intended defense laptop. Record the reader/version, browser/version, date and operator. Test with synthetic accounts and documents only; use headphones if speech could expose account details. Do not claim all screen readers/browsers work from one combination. Avoid installing software without approval.

Student checklist:

1. With the reader running and mouse unused, navigate registration/login by headings, landmarks and Tab/Shift+Tab. Verify labels, required state, password visibility control, role selection and submit control are announced correctly and in a logical order. Submit invalid fields: hear meaningful errors, find linked guidance and confirm focus reaches the first invalid field.
2. Register/login a synthetic student; navigate dashboard/profile and the application form. Confirm private background/support/impact descriptions and optional bank/public-story fields are understandable, with consent unchecked by default. Complete a valid request and hear the saved outcome and destination. Do not confuse a silent outcome with success just because the screen changed visually.
3. Navigate the native file picker by keyboard, select a valid synthetic file and upload it. Confirm filename, document category, supported formats/size, busy state and success/error are discoverable. Verify the instructions distinguish identity evidence from ONE acceptable support pathway and never imply a compulsory disability photograph.
4. As the test administrator records approval/rejection, refresh student tracking/notifications. Confirm the reader announces status and reason as text, not only color; check notification read controls. Test an approved private application remains unpublished without consent.

Donor checklist:

1. Browse/search consented campaigns, open a detail page, identify headings/progress/status and official external-payment instructions. Confirm “Back to campaigns” is announced as a button and works with Enter/Space. Do not perform a real transfer.
2. Enter a dummy amount/reference, choose a synthetic receipt, submit, and identify the pending outcome. Trigger a harmless validation/upload failure in the isolated environment and confirm saved-record/retry guidance is announced and reuses the existing record rather than encouraging duplicate entry.
3. After a test Administrator verifies/rejects the record, open donation history. Confirm table/card reading order, column headers, amount, reference, verification status, rejection reason and receipt/retry controls are understandable. Pending/rejected amounts must not be announced as verified support.
4. In both workflows, test Tab/Shift+Tab, Enter/Space, select arrows and Escape. At mobile width, open navigation, cycle controls, close with Escape and verify focus returns to its opener. Confirm visible focus and usable zoom/reflow, including 200% zoom; note any status-badge wrapping. Check both themes without relying on color alone.

Record each scenario as PASS/FAIL/UNVERIFIED with expected announcement/focus, actual speech/focus and a safe synthetic reproduction. A silent success/error announcement, unnamed control, lost focus or unusable reading order is a failure to investigate. Keep this item UNVERIFIED until a real reader session is performed; passing these core checks is not full WCAG certification.

## Final local demonstration readiness

**The original four requested correction gates now pass locally.** The teal theme and existing functionality are preserved. A controlled synthetic defense demonstration remains ready with the Stage 5 qualifications: actual browser CSV saving, real private-provider delivery and screen-reader compatibility still need the manual checks above. External institutional integration and production-engine/operational assurances remain outside this pass. Newly observed campaign-detail contrast issues and earlier badge wrapping remain documented, so do not describe the entire site as accessibility-complete.
