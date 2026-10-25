> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Enquiry layout correction and unread proposal — 24 October 2026

## Screenshot follow-up

The user's follow-up screenshots showed whole-document scrolling (sidebar moving upward) as well as main scrolling, so the initial flex correction was insufficient. Inspection found unpositioned scroll ancestors around absolutely positioned sr-only descendants, including the attachment input and hidden headings. Added relative positioning to the clipped dashboard shell and main scroll region, plus the attachment label, to establish local containing blocks. This prevents those absolute descendants from using the outer document as their layout reference. No heights, padding or negative margins were added to conceal the gap. Added structural assertions for these boundaries. Browser automation was attempted but failed with “CDP response channel closed”; the visual result still needs confirmation rather than a claim of resolution.

## Implemented layout change

Files: frontend/src/layouts/DashboardLayout.jsx; frontend/tests/dashboard-scroll.test.mjs; this document. Existing dirty working tree preserved. No enquiry content, backend, monetary, schema, production or Git infrastructure change.

Hierarchy: App → one DashboardLayout → content column → main#main-content → Enquiries. Enquiries has normal-flow sections, list, details and composer; it has no fixed-height or vertical overflow container. There is no duplicate DashboardLayout in the inspected route definition.

Found sizing defect: a column flex shell constrained to h-screen placed a full-height content column beneath a separate mobile navigation header. That child's h-full requested the whole parent height rather than only remaining height. The column/main lacked explicit min-h-0 shrink boundaries, leaving height allocation dependent on automatic flex minimums. Headers could shrink rather than reserving their natural height. This is a concrete structural issue; its exact contribution to the reported screenshot gap has not been measured in an authenticated browser.

Correction: retain a viewport-bound app shell using dynamic viewport height (h-dvh), remove h-full from the flexing content column, set min-h-0 on column/main, and make headers shrink-0. Main retains overflow-y-auto as the content scroll owner. Sidebar/drawer navigation retains its independent navigation scroll for small-height screens; textarea scrolling for long composed text is intentional. No fixed conversation height, negative margin, padding workaround or conversation stretching added. Expanded details grow naturally inside main.

A short conversation can legitimately leave unused viewport background below its last element. This is not hidden by stretching bubbles or inventing filler content. If the reported excessive gap persists, inspect the actual browser measurements before further changes.

## Verification

33 frontend tests passed, including two new structural layout checks. Lint completed with existing warnings. Build result is reported in the handoff. These tests do not prove rendered dimensions. No authenticated live browser matrix was completed; protected local backend configuration remains unavailable, and no permission bypass was attempted. No local PostgreSQL records were queried or modified for this frontend-only fix.

Required browser acceptance: short and long synthetic threads at 360px, 768px and desktop in both themes; repeat with Manage Enquiry Status expanded and mobile drawer open/closed. Confirm document height does not exceed viewport due shell sizing, main alone owns conversation scrolling, headers remain visible and composer/file controls remain reachable. Measure main clientHeight/scrollHeight and document scrollHeight; a short thread should not acquire artificial scroll range. Inspect any residual blank background separately from actual overflow. Existing attachment and saved-message retry behavior must be exercised after the environment is available.

## Unread state inspection

Enquiry and EnquiryMessage currently have owner/sender/relationship and timestamp fields, but no per-user last-read marker. Notification.is_read tracks notifications, not conversations. Existing GET /enquiries/{id} is authorized but does not mark messages read. Open/resolved status cannot substitute for unread activity. Frontend currently has no authoritative enquiry unread state to synchronize. No badge was fabricated.

## Exact minimal proposal — NOT implemented; approval required

New supporting table enquiry_read_states:

| Column | Proposed type/constraint |
|---|---|
| enquiry_id | INTEGER NOT NULL; FK enquiries.enquiry_id; combined PK |
| user_id | INTEGER NOT NULL; FK users.user_id; combined PK |
| last_read_message_id | INTEGER NULL; FK enquiry_messages.message_id |
| read_at | timestamp NULL; server-recorded successful read update time |

Combined primary key prevents duplicate per-user state. Validate that the referenced message belongs to the same authorized enquiry; an ordinary FK alone does not prove this. The marker is monotonic. Decide FK deletion actions explicitly during migration review; do not cascade-delete messages or change existing historical retention policies. Administrators have separate read states, never a shared administrator read flag.

Proposed APIs:

- GET /enquiries/unread-count, registered before /{id}: authenticated conversation count, not message count; EXISTS a message newer than the user's marker, sender_id != authenticated user; restrict to owner or currently authorized administrator profile using existing access rules. Include incoming status events consistently; exclude every own message/event. Return {unread_conversations: N}.
- PUT /enquiries/{id}/read with {through_message_id}: authorize the enquiry, validate that message's membership, advance only up to the actual displayed snapshot. Return refreshed scoped count. Do not mark on list/sidebar fetch, mount before content succeeds, or background polling.
- After a successful detail load/render, explicitly submit its last displayed message ID. A concurrently arriving later message remains unread. Dispatch a dedicated enquiry-read-state event only after successful persistence, then update sidebar count; poll/focus refresh covers other sessions. Notifications events and Mark All as Read remain untouched.

## Historical handling and migration risks

Recommended policy for approval: baseline existing history as read for existing authorized participants at the cutover snapshot, so rollout does not falsely badge every historical conversation. Snapshot maximum message IDs per enquiry and seed owner/administrator marker rows using the same snapshot; messages arriving later remain unread. Confirm whether all active administrator profiles should receive that baseline. Newly authorized administrators need an explicit onboarding policy (old history unread versus baseline), not an accidental default. Record cutover policy in the migration/deployment notes.

Risks: read-state row growth proportional to participating users/enquiries; large administrator backfills; concurrent messages during cutover; cross-enquiry markers; stale access after role changes; multiple tabs with out-of-order writes; request failures before persistence; own-only newer messages; deleted-message FK behavior. Back up, review row volumes/index/query plan and test on isolated PostgreSQL before any approved migration. No schema count changes apply today. The proposal would add one supporting table/four columns/three FKs if adopted exactly, subject to reviewed constraints.

## Required implementation tests before badge approval

Owner/admin authorization, outsider/anonymous denial; separate administrator state; incoming versus own messages; distinct conversation count with multiple unread messages; persisted state across refresh/login; GET/list has no read mutation; failed detail/read call leaves state unchanged; concurrent new message survives read of older snapshot; monotonic updates across tabs; resolved conversations with unread incoming activity; historical baseline/cutover races; notification state independence; indexed PostgreSQL count query; mobile/desktop badge accessibility. No production or existing records should be modified to construct test cases.
