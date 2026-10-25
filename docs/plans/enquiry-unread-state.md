# Enquiry unread state - proposal only

Status: not implemented or approved for deployment. No migration, table, API or historical read-state backfill is part of the current application. Notification read flags are separate.

The preserved proposal follows; it must be reviewed and tested before implementation. Historical source: [layout and unread proposal](../archive/2026-10/ENQUIRY_LAYOUT_AND_UNREAD_PLAN.md).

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
