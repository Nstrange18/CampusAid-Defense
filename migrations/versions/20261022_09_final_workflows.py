"""Add drafts, enquiry threads and explicit institutional fulfillment metadata.

Historical values remain NULL/unknown, never inferred verified or fulfilled.
"""
from alembic import op
import sqlalchemy as sa

revision = "20261022_09"
down_revision = "20261022_08"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    # Initial historical bootstrap may already create current metadata on a fresh DB.
    definitions = {
        "support_request_drafts": [sa.Column("student_id", sa.Integer, sa.ForeignKey("students.student_id", ondelete="CASCADE"), primary_key=True), sa.Column("payload", sa.Text, nullable=False), sa.Column("request_id", sa.Integer, sa.ForeignKey("fundraising_requests.request_id")), sa.Column("revision", sa.Integer, nullable=False), sa.Column("updated_at", sa.DateTime, nullable=False), sa.Column("submitted_at", sa.DateTime)],
        "enquiries": [sa.Column("enquiry_id", sa.Integer, primary_key=True), sa.Column("enquiry_type", sa.String(30), nullable=False), sa.Column("donation_id", sa.Integer, sa.ForeignKey("donation_records.donation_id")), sa.Column("request_id", sa.Integer, sa.ForeignKey("fundraising_requests.request_id"), nullable=False), sa.Column("owner_id", sa.Integer, sa.ForeignKey("users.user_id"), nullable=False), sa.Column("status", sa.String(20), nullable=False), sa.Column("resolution", sa.Text), sa.Column("created_at", sa.DateTime, nullable=False), sa.Column("updated_at", sa.DateTime, nullable=False)],
        "enquiry_messages": [sa.Column("message_id", sa.Integer, primary_key=True), sa.Column("enquiry_id", sa.Integer, sa.ForeignKey("enquiries.enquiry_id"), nullable=False), sa.Column("sender_id", sa.Integer, sa.ForeignKey("users.user_id"), nullable=False), sa.Column("message", sa.Text, nullable=False), sa.Column("client_key", sa.String(80), nullable=False, unique=True), sa.Column("created_at", sa.DateTime, nullable=False), sa.Column("storage_key", sa.String), sa.Column("storage_resource_type", sa.String), sa.Column("storage_format", sa.String), sa.Column("storage_version", sa.Integer)],
    }
    for name, columns in definitions.items():
        if name not in sa.inspect(bind).get_table_names():
            op.create_table(name, *columns)
    additions = {
        "fundraising_requests": [("fulfillment_status", sa.String(30)), ("fulfillment_note", sa.Text), ("fulfilled_at", sa.DateTime), ("fulfilled_by", sa.Integer)],
        "notifications": [("enquiry_id", sa.Integer)],
        "disbursements": [("approved_purpose", sa.String), ("payment_reason", sa.Text), ("recipient_verification", sa.Text), ("recipient_confirmed_at", sa.DateTime), ("policy_version", sa.String(30))],
    }
    for table, fields in additions.items():
        existing = {c["name"] for c in sa.inspect(bind).get_columns(table)}
        with op.batch_alter_table(table) as batch:
            for name, kind in fields:
                if name in existing:
                    continue
                batch.add_column(sa.Column(name, kind, nullable=True))
                if name == "fulfilled_by":
                    batch.create_foreign_key("fk_request_fulfilled_by", "administrators", [name], ["admin_id"], ondelete="SET NULL")
                if name == "enquiry_id":
                    batch.create_foreign_key("fk_notification_enquiry", "enquiries", [name], ["enquiry_id"], ondelete="SET NULL")


def downgrade():
    raise RuntimeError("Preserve enquiries, fulfillment and payout evidence; use a reviewed backup/rollback plan")
