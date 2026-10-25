> Preserved academic/defense material. Use the [current database reference](../database.md) and [local operation guide](../local-development.md) for current counts and commands; older examples and dated results below retain their original scope.

# Fictional UNN defense dataset

## Scope and identity warning

All newly seeded identities, matriculation references, support histories,
verification statements, providers and payments are fictional local demonstration
scenarios. Coincidental matches with real names are not intentional. There is no
claim of UNN endorsement, actual institutional verification, genuine disability
documentation, bank settlement or delivery of real services.

Faculty/department names use the existing profile text fields and were checked
against the [official UNN department directory](https://www.unn.edu.ng/departments/).
No academic-structure tables or schema migrations are introduced.

## Files and operation

- `scripts/verify_unn_restore.py`: reads only the two authorized loopback databases;
  compares schema, per-table counts, complete row fingerprints, foreign-key
  integrity, campaign totals and reserved/paid limits. Its strict default expects
  the pre-seed databases to match. It is not the post-seed verifier.
- `scripts/seed_unn_demo.py`: validates the fictional plan by default; `--apply`
  is the explicit insertion mode. After a completed run, either invocation checks
  the manifest and existing seed records without inserting again.
- `scripts/verify_unn_seed.py`: read-only post-seed check against the untouched
  restored baseline, including preservation of every original row.
- `tests/test_unn_seed_plan.py`: pure plan, currency, fictional-identifier,
  consent, PDF fixture and local ASGI-harness regressions.

Only `campusaid_dev` at `127.0.0.1:5432` can be written. The restored database
`campusaid_restore_check` remains read-only. An active privileged administrator
must exist before the seeder runs; no unrestricted administrator registration or
direct privilege flag assignment is used.

New API operations run inside savepoints within one outer repeatable-read
transaction. All seed rows commit together after validation. An interruption
rolls back new rows, although PostgreSQL sequences can retain harmless gaps and
unreferenced newly generated private fixture files can remain after failure.
Do not delete historical rows or reset sequences to remove those gaps.

The in-process harness overrides only the database-session provider. All route
authorization, validation, evidence, financial and notification code still runs.
It uses the application's token-signing utility for fixture actors and verifies
representative real password logins for student, donor, privileged administrator
and ordinary administrator. Registration and upload rate limits remain enabled;
the seeder waits when rate-limited. It never calls an external payment system.

## Planned scenario coverage

Twenty students, ten donors and three invited administrators are added. One of
the new administrators is promoted through the existing privileged route. The
academic model still has only Student, Donor and Administrator actors.

Each new student has one prepared request/draft:

| Student | Intended scenario |
| --- | --- |
| Chinedu Okafor | Saved transport draft |
| Amara Eze | Saved workstation draft |
| Aisha Bello | Awaiting institutional verification |
| Tosin Adebayo | Awaiting institutional verification |
| Ifeoma Nwankwo | Submitted, awaiting review |
| Emeka Obi | Submitted, awaiting review |
| Zainab Yusuf | Under review |
| Damilola Adeyemi | Under review |
| Ngozi Umeh | Approved tuition-related request; no publication consent |
| Ibrahim Musa | Rejected with a recorded explanation |
| Chiamaka Nnadi | Active, not yet funded |
| Olumide Balogun | Active, partially funded workstation |
| Nkiruka Okeke | Active, partially funded accommodation |
| Hauwa Sani | Fully funded; provider amount reserved, evidence outstanding |
| Chukwudi Ezeani | Financially closed; delivery not yet confirmed |
| Temiloluwa Akinola | Financially closed and fictional fulfillment recorded |
| Adaora Onyekwere | Financially closed and fictional fulfillment recorded |
| Yusuf Abdullahi | Active, partially funded rehabilitation support |
| Uchenna Anozie | Fully funded; partial provider payment and delivery in progress |
| Folake Ogunleye | Active, not yet funded |

There is no start-review endpoint. Only the two newly created intermediate
under-review scenarios are assigned that non-approval state directly, with
explicit simulation activity logs. Approvals are never assigned directly.

Approved requests use the existing privileged, recorded institutional-alternative
pathway with explicitly simulation-only references. Student-status files are
harmless fixture PDFs, not forged identity cards. The submitted/under-review
scenarios also contain clearly marked accessibility-scenario fixtures, not actual
professional reports. No diagnosis, photograph or real medical record is used.

Forty fictional donation submissions comprise 24 verified, eight pending and
eight rejected records. Pending/rejected submissions are created before a campaign
reaches its target, preserving actual donation acceptance rules. Six provider-only
payment records distinguish reservation, evidence-backed recording and fulfillment.
All evidence PDFs state that no payment occurred; recorded status is a workflow
simulation, not independent settlement confirmation.

Six saved enquiries cover donor payment clarification and student support delivery,
with ordinary administrator replies and open/in-review/resolved states. Notifications
are created by the actual routes, not by artificial unread-count assignments.

## Credentials and manual review

After a successful commit, open the protected, ignored file
`C:\Projects\CampusAid\.local-defense\unn-demo-access.txt` locally. It contains
the demonstration addresses and password. Do not paste its password into chat,
the academic report, screenshots or Git.

Login URL: `http://127.0.0.1:5179/login` when the local frontend is running.

1. Use Chinedu or Amara to resume a saved draft without submitting it.
2. Use Olumide to view partially funded support and a private saved enquiry.
3. Use Ngozi to confirm approval does not publish without consent.
4. Use Chukwudi to demonstrate that financial closure is not delivery confirmation.
5. Use Temiloluwa or Adaora to inspect separately recorded fictional fulfillment.
6. Use Victoria Okonkwo to inspect contribution history and saved enquiries.
7. Use Chizoba Emenike for privileged financial/alternative-verification controls;
   Adekunle Owolabi and Maryam Danjuma are ordinary administrators.
8. In Archive & Reports calculate an all-time summary without date filters, then
   export CSV and Excel. Date filtering reports period record activity, not a
   closing bank balance.
9. In pgAdmin select `campusaid_dev`, refresh the table tree, and use the query
   below to find the new records without retrieving private stories or files.

```sql
SELECT r.request_id, r.title, r.application_status, r.campaign_status,
       r.amount_needed, r.amount_raised, r.fulfillment_status
FROM fundraising_requests r
JOIN students s ON s.student_id = r.student_id
JOIN users u ON u.user_id = s.user_id
WHERE u.email LIKE '%.unn-demo@example.com'
ORDER BY r.request_id;

SELECT verification_status, count(*), sum(amount)
FROM donation_records
WHERE transaction_reference LIKE 'UNN-DEFENSE-2026-V1-D-%'
GROUP BY verification_status;

SELECT disbursement_status, count(*), sum(amount_disbursed)
FROM disbursements
WHERE payment_reference LIKE 'UNN-DEFENSE-2026-V1-P-%'
GROUP BY disbursement_status;
```

## Backup and recovery

The original backup was restored successfully by the owner and independently
compared before seeding. Additional local login sessions appended after that backup
are permitted only when every backed-up record is unchanged and no other application
data differs. A fresh protected dump is then created to retain those new sessions.
The exact pre-seed dump filename and counts are recorded in the private manifest.

Keep both the original restored baseline and fresh dump. Recovery means restoring
into a separate database, verifying it, and explicitly reviewing a configuration
switch. Do not overwrite `campusaid_dev`, blindly delete financial rows, or seed the
restored baseline. No production database or Git operation is part of this procedure.

## Execution results

**Completed on 24 October 2026.** The seed committed to local `campusaid_dev` only.
Independent post-commit SQL and API checks passed. All restored baseline rows,
Jeremy Myers and request #5 match their original fingerprints. Before seeding,
two additional legitimate local login sessions had appeared since the original
backup; they were retained and included in the fresh pre-seed backup:

`.local-defense/backups/before-unn-seed-20261024-145143.dump`

The fresh dump passed checksum/archive-list checks. The original archive's actual
restore was verified against every backed-up row, not merely accepted on pgAdmin's
completion message. The fresh archive itself was not separately restored.

| Application table | Before seed | Inserted | After seed |
| --- | ---: | ---: | ---: |
| users | 10 | 33 | 43 |
| students | 5 | 20 | 25 |
| donors | 2 | 10 | 12 |
| administrators | 3 | 3 | 6 |
| fundraising_requests | 5 | 20 | 25 |
| verification_documents | 5 | 22 | 27 |
| verification_checklists | 5 | 11 | 16 |
| donation_accounts | 1 | 0 | 1 |
| donation_records | 4 | 40 | 44 |
| disbursements | 2 | 6 | 8 |
| reports | 2 | 1 | 3 |
| notifications | 47 | 208 | 255 |
| admin_invite_tokens | 1 | 3 | 4 |
| activity_logs | 36 | 86 | 122 |
| refresh_tokens | 37 | 4 | 41 |
| support_request_drafts | 5 | 20 | 25 |
| enquiries | 4 | 6 | 10 |
| enquiry_messages | 12 | 16 | 28 |

The additional `alembic_version` metadata table remains one row. Schema remains
18 application tables, 188 columns, 29 foreign keys, 18 primary keys, revision
`20261022_09`, with zero SQLAlchemy model drift. There are zero foreign-key
orphans, stored fundraising-total mismatches or overspent campaigns.

| Financial measure | New fictional records only | Combined local records |
| --- | ---: | ---: |
| Verified contributions | ₦1,785,000.00 | ₦1,995,000.00 |
| Pending contributions | ₦159,600.00 | ₦159,600.00 |
| Rejected contributions | ₦68,400.00 | ₦68,425.00 |
| Recorded external disbursements | ₦960,000.00 | ₦1,110,000.00 |
| Reserved provider amount awaiting evidence | ₦60,000.00 | ₦60,000.00 |
| Verified funds remaining before reservation | ₦825,000.00 | ₦885,000.00 |
| Available verified funds after reservation | ₦765,000.00 | ₦825,000.00 |

Pending and rejected contributions do not enter verified balances. Five new
provider payments have simulation receipts; one is reserved/pending evidence.
Financially closed and fulfilled remain separate states.

Verification performed:

- **115 backend regression tests passed**, zero failures/errors, using the
  network-blocked disposable SQLite runner. The original `campusaid.db` was
  unchanged. The five new pure seeder tests also passed separately in owner
  context; they are included in the 115, not five additional distinct tests.
- Seven integrated scenario groups in the atomic seeder passed, including real
  password logins, administrator invitation/promotion, verification/consent,
  contribution and provider workflows, enquiries, private-file access and exports.
- All 67 newly referenced private PDF fixtures exist and visibly identify
  themselves as simulation-only; no genuine institutional documents were created.
- Independent committed-data API checks passed for role dashboards, enquiries,
  notifications, CSV and four-sheet Excel contents. Monetary totals reconcile to
  the authoritative summary; unauthorized export requests are denied.
- Rerunning the completed seeder returned `INSERTED_THIS_RUN 0` and unchanged
  record fingerprints. No duplicate demonstration records were created.
- `campusaid_restore_check` was not written or seeded. No production access,
  migrations, Git operations, new dependencies or deployment occurred.

An initial attempt stopped before account insertion because the installed
Starlette test client required an unavailable package. No package was installed;
the existing dependency-free ASGI testing pattern was used instead. An interrupted
attempt rolled back, leaving no partial accounts/requests; harmless sequence gaps
may remain. Existing rows were never reset or rewritten.

## Remaining manual checks / starting locally

This pass verified backend API behavior and export bytes, not browser rendering,
the browser's download/save dialog, screen-reader output or a fresh physical
internet-disconnection rehearsal. Frontend code was not changed and frontend
tests/build were not rerun in this seeding pass. Do not treat this dataset check
as a blanket defense-readiness certification.

At the port inspection, neither local application port was listening. From
`C:\Projects\CampusAid`, start these in two separate PowerShell terminals:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_backend.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_local_frontend.ps1
```

These are the existing guarded local startup scripts; they do not migrate the
database. If either port is occupied, inspect its owner instead of terminating it
blindly. Open `http://127.0.0.1:5179/login` and use the protected credential file
listed above. Refresh pgAdmin's `campusaid_dev` tables to inspect committed rows.
Keep the existing private evidence directory alongside the database backups:
PostgreSQL dump files do not contain uploaded file bytes.
