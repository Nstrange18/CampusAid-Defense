> Historical record preserved during repository cleanup. Dates, results and pending tasks below describe the original scope, not current release readiness. Use [current references](../../../README.md#current-references); file links were adjusted for relocation.

# Student Support Request redesign

This companion note summarizes the implemented form change. The complete schema, permissions, tests, limitations, diagram checklist and manual walkthrough are in `FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md`.

## Old versus new

| Previous form | New experience |
|---|---|
| Fundraising application / Campaign Title | New Support Request / Request Title |
| Funding purpose plus compulsory Requested Support Type | One support category; required custom answer only for Other |
| Application Background + Support Needed + repeated statements | One primary private explanation; genuine legacy mirrors remain consistent |
| Compulsory/repetitive functional impact | Optional separate practical barrier, no diagnosis requested |
| Evidence on disconnected later page | Step 2 integrated after internal draft preparation |
| Unclear publication checkbox | Separate Step 3 story/name/explicit backend-recorded consent |
| Immediate long-form submission | Step 4 readable review and explicit final submit |
| Optional student bank collection | No new student banking collection; institution-managed provider payment |

## Four-step flow and persistence

Details → Verification Evidence → Public Campaign Information → Review & Submit. The UI preserves existing teal/light/dark styling. Native labels, keyboard controls, focus/error associations and step announcements are provided. Save explicitly before leaving; saved private JSON lives on the server, not localStorage. Prepare/retry/final-submit use the same request ID. A stale revision returns a controlled conflict, not an overwrite. Final submission never publishes a campaign.

Main category maps to existing `purpose`, and to `requested_support_type` (Other stores the custom answer). The authoritative explanation is `support_need_description`, mirrored as real text into existing required description/reason/supporting-statement fields. Optional impact stays NULL when omitted. Original historical values/columns are not deleted or relabelled in bulk. Older review/status displays remain compatible.

## Verification, privacy and student questions

- The old private disbursement account inputs existed for direct-to-student payment exceptions. The final approved policy prohibits new direct student payments; those inputs are removed. Donation destination and provider payments stay under institutional control and privileged Administrator authorization. Students see progress, not confidential institutional banking information.
- A useful explanation is: “My current mobility device needs replacement so I can travel between accommodation and lecture halls.” Tuition must describe its disability-related support connection. Do not request diagnoses, identification numbers or copied medical histories in general text fields.
- Additional functional impact means a different practical study/access barrier, not another version of the same answer. Leave it blank if already explained.
- “Risk of exclusion” was ambiguous. Urgency now says urgently needed for studies or campus access; it is not limited to exclusion from a social event.
- Consent is stored by the backend, with an explicit value and timestamp; it is never assumed from continuing the form. No consent/story means no public fundraising publication, although private review may proceed.
- Other support opens a required custom field. Identity evidence and ONE appropriate support pathway are distinct requirements. Missing documents can be routed to explicitly requested institutional verification, never automatic verification. The existing privileged recorded alternative and administrator approval checklist remain necessary.
- Auth/landing visual motion remains deferred; no Framer Motion dependency was installed in this workflow pass. The final brief specifically prioritizes straightforward workflows and avoiding unnecessary animation.

## Validation

Title 1–150; explanation 20–5000; optional impact at most 5000; Other 3–100; canonical category and urgency enums; positive money with at most two decimals and ten integer digits; public story at most 3000, and 20–3000 when publication consent is given at final submit. Partial drafts can be incomplete. Private file type/size validation and ownership restrictions remain server-enforced. Institutional verification is not an approval bypass.

## Report impact and review

Update Chapter 3 input design to four steps, output design to saved/waiting/submitted states and safe progress, database dictionary to 18 application tables/188 columns/29 FKs including the new draft/enquiry tables, and UML/DFD flows as listed in the full workflow document. Chapter 4 needs new form, verification, consent, enquiry and institutional-payment screenshots. Keep exactly three academic actors. Do not remove the internal `is_super_admin` field from the actual dictionary.

Local review entry: `http://127.0.0.1:5178/student/requests/new` with the isolated synthetic fixture running. The full workflow document distinguishes executed automated/browser checks from real-storage, PostgreSQL, CSV-download and screen-reader items still needing verification. Neither original report nor original database was modified.


Final verification: 89 backend and 20 frontend tests passed; build passed; lint completed with warnings. Fresh synthetic login details, local server paths, browser results and screenshot locations are in the completion section of the full workflow document. Awaiting institutional verification remains visibly distinct from approved/submitted, and financial closure is not labelled delivered support.
