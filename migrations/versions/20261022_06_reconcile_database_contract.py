"""Reconcile legacy account fields and the existing consent/lifecycle contract.

Forward correction for databases already stamped at _05 as well as older ones.
No financial rows or existing Platform Administrator grants are removed/changed.
"""
import sqlalchemy as sa
from alembic import op
from migrations.lifecycle import backfill_lifecycle_states

revision = "20261022_06"
down_revision = "20260906_05"
branch_labels = None
depends_on = None

# Frozen inventory: future model changes must not redefine this revision.
REQUIRED_COLUMNS = {
    "users": [
        "user_id",
        "full_name",
        "email",
        "phone_number",
        "password_hash",
        "role",
        "account_status",
        "suspended_at",
        "suspension_reason",
        "created_at"
    ],
    "administrators": [
        "admin_id",
        "user_id",
        "staff_id",
        "position",
        "is_super_admin"
    ],
    "donors": [
        "donor_id",
        "user_id",
        "donor_type",
        "organization_name",
        "address"
    ],
    "notifications": [
        "notification_id",
        "user_id",
        "title",
        "message",
        "is_read",
        "created_at"
    ],
    "refresh_tokens": [
        "token_id",
        "user_id",
        "token_hash",
        "expires_at",
        "revoked_at",
        "created_at"
    ],
    "students": [
        "student_id",
        "user_id",
        "matric_number",
        "department",
        "faculty",
        "level",
        "student_status"
    ],
    "activity_logs": [
        "log_id",
        "admin_id",
        "action",
        "target_type",
        "target_id",
        "details",
        "created_at"
    ],
    "admin_invite_tokens": [
        "token_id",
        "token",
        "created_by_admin_id",
        "is_used",
        "used_by_user_id",
        "revoked_at",
        "expires_at",
        "created_at"
    ],
    "donation_accounts": [
        "account_id",
        "admin_id",
        "bank_name",
        "account_name",
        "account_number",
        "payment_instruction",
        "status",
        "updated_at"
    ],
    "fundraising_requests": [
        "request_id",
        "student_id",
        "title",
        "description",
        "amount_needed",
        "amount_raised",
        "purpose",
        "status",
        "reason_for_request",
        "urgency_level",
        "student_bank_name",
        "student_account_name",
        "student_account_number",
        "parent_or_guardian_occupation",
        "previous_support_received",
        "supporting_statement",
        "support_need_description",
        "functional_impact",
        "requested_support_type",
        "public_story",
        "public_display_preference",
        "public_consent",
        "public_consent_at",
        "application_status",
        "campaign_status",
        "admin_decision_reason",
        "date_submitted"
    ],
    "reports": [
        "report_id",
        "admin_id",
        "report_type",
        "report_description",
        "date_generated"
    ],
    "disbursements": [
        "disbursement_id",
        "request_id",
        "admin_id",
        "recipient_type",
        "recipient_name",
        "amount_disbursed",
        "payment_reference",
        "evidence_file",
        "evidence_storage_key",
        "evidence_storage_resource_type",
        "evidence_storage_format",
        "evidence_storage_version",
        "disbursement_status",
        "disbursement_notes",
        "disbursed_at"
    ],
    "donation_records": [
        "donation_id",
        "donor_id",
        "request_id",
        "amount",
        "transaction_reference",
        "proof_file",
        "proof_storage_key",
        "proof_storage_resource_type",
        "proof_storage_format",
        "proof_storage_version",
        "donation_date",
        "verification_status",
        "rejection_reason",
        "verified_by",
        "verified_at"
    ],
    "verification_checklists": [
        "checklist_id",
        "request_id",
        "admin_id",
        "student_identity_confirmed",
        "matric_number_confirmed",
        "department_faculty_confirmed",
        "documents_reviewed",
        "financial_need_confirmed",
        "disability_evidence_confirmed",
        "support_need_confirmed",
        "evidence_pathway",
        "requested_amount_reasonable",
        "duplicate_support_checked",
        "decision_recorded",
        "reviewed_at"
    ],
    "verification_documents": [
        "document_id",
        "request_id",
        "document_type",
        "file_path",
        "storage_key",
        "storage_resource_type",
        "storage_format",
        "storage_version",
        "upload_date"
    ]
}


def _require_existing_keys(bind):
    """Do not silently add constraints that might reject historical records."""
    inspector = sa.inspect(bind)
    required_unique = {
        "users": ("email",), "students": ("matric_number",),
        "administrators": ("staff_id",), "donation_records": ("transaction_reference",),
        "admin_invite_tokens": ("token",), "refresh_tokens": ("token_hash",),
    }
    for table_name, columns in required_unique.items():
        unique = {tuple(i["column_names"]) for i in inspector.get_indexes(table_name) if i["unique"]}
        unique.update(tuple(c["column_names"]) for c in inspector.get_unique_constraints(table_name))
        if columns not in unique:
            raise RuntimeError(f"Required uniqueness absent on {table_name}; inspect duplicates before a constraint change")


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    present = set(inspector.get_table_names())
    additions = {
        "users": {
            "account_status": sa.String(),
            "suspended_at": sa.DateTime(),
            "suspension_reason": sa.Text(),
        },
        "administrators": {"is_super_admin": sa.Boolean()},
    }
    for table_name, fields in REQUIRED_COLUMNS.items():
        if table_name not in present:
            raise RuntimeError(f"Required table {table_name} missing; explicit schema review required")
        columns = {c["name"] for c in inspector.get_columns(table_name)}
        unexpected_missing = set(fields) - columns - set(additions.get(table_name, {}))
        if unexpected_missing:
            raise RuntimeError(f"Unsupported {table_name} schema; required columns missing; review required")

    _require_existing_keys(bind)
    for table_name, columns_to_add in additions.items():
        existing = {c["name"] for c in sa.inspect(bind).get_columns(table_name)}
        for name, column_type in columns_to_add.items():
            if name not in existing:
                op.add_column(table_name, sa.Column(name, column_type, nullable=True))
        if table_name == "users" and "account_status" not in existing:
            # All columns now exist. Respect any pre-existing suspension marker.
            users = sa.table("users", sa.column("account_status"), sa.column("suspended_at"))
            bind.execute(users.update().values(account_status=sa.case(
                (users.c.suspended_at.is_not(None), "suspended"), else_="active")))
        elif table_name == "administrators" and "is_super_admin" not in existing:
            admins = sa.table("administrators", sa.column("is_super_admin", sa.Boolean()))
            bind.execute(admins.update().values(is_super_admin=False))

    backfill_lifecycle_states(bind)
    requests = sa.table(
        "fundraising_requests", sa.column("public_display_preference"),
        sa.column("public_consent", sa.Boolean()),
    )
    bind.execute(requests.update().where(requests.c.public_display_preference.is_(None)).values(public_display_preference="first_name_initial"))
    bind.execute(requests.update().where(requests.c.public_consent.is_(None)).values(public_consent=False))
    checklist = sa.table(
        "verification_checklists", sa.column("disability_evidence_confirmed", sa.Boolean()),
        sa.column("support_need_confirmed", sa.Boolean()),
    )
    for name in ("disability_evidence_confirmed", "support_need_confirmed"):
        bind.execute(checklist.update().where(checklist.c[name].is_(None)).values({name: False}))

    # Keep the stricter contract that existing legacy migrations already used;
    # fill only genuinely missing values before adding NOT NULL on fresh paths.
    with op.batch_alter_table("fundraising_requests") as batch:
        for name, column_type, default in (
            ("public_display_preference", sa.String(), "first_name_initial"),
            ("public_consent", sa.Boolean(), sa.false()),
            ("application_status", sa.String(), "submitted"),
            ("campaign_status", sa.String(), "unpublished"),
        ):
            batch.alter_column(name, existing_type=column_type, nullable=False, server_default=default)
    with op.batch_alter_table("verification_checklists") as batch:
        for name in ("disability_evidence_confirmed", "support_need_confirmed"):
            batch.alter_column(name, existing_type=sa.Boolean(), nullable=False, server_default=sa.false())

    indexes = {index["name"]: index for index in sa.inspect(bind).get_indexes("disbursements")}
    index = indexes.get("ix_disbursements_payment_reference")
    if index is None:
        op.create_index("ix_disbursements_payment_reference", "disbursements", ["payment_reference"], unique=False)
    elif index["column_names"] != ["payment_reference"]:
        raise RuntimeError("Unexpected payout reference index; explicit constraint review required")


def downgrade():
    raise RuntimeError("Forward-only reconciliation: restore a verified backup for rollback; do not drop account/privacy fields")

