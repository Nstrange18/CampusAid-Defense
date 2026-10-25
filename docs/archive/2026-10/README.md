# October 2026 development archive

These reports preserve implementation history, academic evidence, earlier findings and scope-specific results. They are not current installation or deployment instructions. No Git history was rewritten.

Use the [current references](../../../README.md#current-references), [academic defense sources](../../defense/CHAPTER3_DATABASE_DESIGN.md) and [unimplemented unread-state proposal](../../plans/enquiry-unread-state.md).

## Reports and handoffs

- [DATABASE_ENVIRONMENT_SETUP.md](DATABASE_ENVIRONMENT_SETUP.md)
- [ENQUIRY_LAYOUT_AND_UNREAD_PLAN.md](ENQUIRY_LAYOUT_AND_UNREAD_PLAN.md)
- [EXCEL_EXPORT_AND_DEPLOYMENT_READINESS.md](EXCEL_EXPORT_AND_DEPLOYMENT_READINESS.md)
- [FINAL_AUDIT_DEFECT_CORRECTIONS.md](FINAL_AUDIT_DEFECT_CORRECTIONS.md)
- [FINAL_BROWSER_OFFLINE_ACCEPTANCE_AUDIT.md](FINAL_BROWSER_OFFLINE_ACCEPTANCE_AUDIT.md)
- [FINAL_DEFENSE_AUDIT.md](FINAL_DEFENSE_AUDIT.md)
- [FINAL_PRE_DEFENSE_STABILITY_AUDIT.md](FINAL_PRE_DEFENSE_STABILITY_AUDIT.md)
- [FINAL_VERIFICATION_CORRECTIONS.md](FINAL_VERIFICATION_CORRECTIONS.md)
- [FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md](FINAL_WORKFLOW_ENQUIRIES_AND_NOTIFICATIONS.md)
- [LOADING_UI_AND_BACKEND_DIAGNOSIS.md](LOADING_UI_AND_BACKEND_DIAGNOSIS.md)
- [LOCAL_POSTGRESQL_DEFENSE_GUIDE.md](LOCAL_POSTGRESQL_DEFENSE_GUIDE.md)
- [PORTAL_UI_REFINEMENT.md](PORTAL_UI_REFINEMENT.md)
- [PRE_DEFENSE_UI_POLISH.md](PRE_DEFENSE_UI_POLISH.md)
- [PRIVATE_ENQUIRIES_REFINEMENT.md](PRIVATE_ENQUIRIES_REFINEMENT.md)
- [ROOT_README_BEFORE_CLEANUP.md](ROOT_README_BEFORE_CLEANUP.md)
- [STAGE1_DATABASE_RECONCILIATION.md](STAGE1_DATABASE_RECONCILIATION.md)
- [STAGE1B_MIGRATION_CORRECTIONS.md](STAGE1B_MIGRATION_CORRECTIONS.md)
- [STAGE2_FINANCIAL_INTEGRITY.md](STAGE2_FINANCIAL_INTEGRITY.md)
- [STAGE3_VERIFICATION_PRIVACY_ACCESSIBILITY.md](STAGE3_VERIFICATION_PRIVACY_ACCESSIBILITY.md)
- [STAGE4_OBJECTIVES_COMPLETION.md](STAGE4_OBJECTIVES_COMPLETION.md)
- [STAGE5_ACCESSIBILITY_FOLLOWUP.md](STAGE5_ACCESSIBILITY_FOLLOWUP.md)
- [STAGE5_END_TO_END_DEFENSE_READINESS.md](STAGE5_END_TO_END_DEFENSE_READINESS.md)
- [STUDENT_SUPPORT_REQUEST_REDESIGN.md](STUDENT_SUPPORT_REQUEST_REDESIGN.md)
- [UNN_DEMONSTRATION_SEED_PREPARATION.md](UNN_DEMONSTRATION_SEED_PREPARATION.md)

## Preserved evidence

- [STAGE5_ACCESSIBILITY_FOLLOWUP.json](evidence/STAGE5_ACCESSIBILITY_FOLLOWUP.json)
- [STAGE5_TEST_EVIDENCE.json](evidence/STAGE5_TEST_EVIDENCE.json)

## Retired source

[Legacy backend seeder](development-tools/backend_seed.py.txt) is an inert source copy, not an executable setup step. It retains fixed demonstration passwords and old sample-upload references for provenance; never use those credentials or that seeder for hosted accounts. The original local upload files and database records were preserved.

The historical scripts/write_admin_checklist.py generator stays at its original path to preserve its root-dependent behavior, but is retired from the operating procedure: it embeds an older page and must not overwrite the current checklist.
