> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Private Enquiries refinement — 24 October 2026

## Changes

- frontend/src/pages/Enquiries.jsx: friendly headings/back navigation; compact authorized request title/transaction reference and status badge; collapsed resolution/disclaimer notes; opposite-side role-labelled bubbles and timezone-aware timestamps; centered status events; compact multiline composer with native keyboard-focusable attachment picker, filename/remove, unchanged validation/retry IDs; administrator-only collapsible Manage Enquiry Status. Changing status still uses the existing endpoint, which records a system event and notification, not a separate chat reply.
- backend/routes/enquiries.py: display-only projection adds request_title, transaction_reference and is_status_event after existing authorization. No bank accounts, storage keys, diagnoses or user profile fields added. Existing status events are identified by their server status-key prefix, generated status text and administrator sender. No schema or monetary changes.
- frontend/tests/enquiry-refinement.test.mjs: two structural regression tests.
- tests/test_final_workflows.py: synthetic projection/status-event/access-denial regression added, pending executable backend environment.

The redesign skill guided smaller summaries, limited reading widths and separation of conversation from administrative actions. Existing accepted edits, saved messages, evidence access checks and notification logic were preserved. No packages or migrations added; no production, Git remote, commit, push or deployment changes.

## Unread enquiry capability — approval required, not implemented

The schema has notification is_read, but no per-user enquiry/message read marker. Notification unread state is not equivalent to an unread conversation. Open enquiry count is not used as a substitute.

Smallest proposed durable design: a separate per-user enquiry read-state table, uniquely keyed by enquiry/user, with last_read_message_id and read timestamp. A scoped count endpoint would count conversations containing incoming messages/status events newer than that user's marker. An authorized read endpoint would advance the marker only through the last message actually loaded, leaving concurrent newer messages unread. Each administrator needs independent state; no shared global read flag. Opening a conversation could call this explicitly according to the approved rule. Notification read state would remain independent. This requires a reviewed migration and explicit approval before implementation. No read receipts need be shown to other participants.

## Tests and limits

- Frontend: 31 tests passed; build passed. Lint run retains warnings; existing bundle-size warning remains.
- Backend tests attempted; protected configuration access remains blocked. The new backend regression is not claimed as passed.
- No live browser, mobile 360px/tablet 768px/desktop, theme, keyboard or screen-reader acceptance completed in this pass. Automated frontend checks are structural, not browser interaction tests.
- No actual private records were inspected or changed. Display projection depends on restarting the local backend before browser review. No production services should be used for acceptance testing.

## Manual defense acceptance

Use synthetic donor, student and administrator sessions on the verified local environment. Check list/detail titles and authorized references; create/reply/resolve/reopen; verify that system events are centered and resolution reason is required; ensure only administrators see status management. At 360/768/desktop widths in both themes, tab to attachment control, choose/remove/replace harmless PDF/image, submit multiline message explicitly with Send, and test failed attachment retry against the same saved message. Verify unauthorized attachment/thread access denial and notification navigation separately. No fake delivery/read indicators or real-time-chat behavior should appear.
