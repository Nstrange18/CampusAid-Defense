"""Add nullable verification-basis records; never infer historical authorization."""
from alembic import op
import sqlalchemy as sa

revision = "20261022_08"
down_revision = "20261022_07"
branch_labels = None
depends_on = None


def upgrade():
    existing = {c["name"] for c in sa.inspect(op.get_bind()).get_columns("verification_checklists")}
    with op.batch_alter_table("verification_checklists") as batch:
        for name, kind in (
            ("student_status_pathway", sa.String(40)),
            ("student_status_reference", sa.String(500)),
            ("alternative_reference", sa.String(500)),
            ("alternative_authorized_at", sa.DateTime()),
        ):
            if name not in existing:
                batch.add_column(sa.Column(name, kind, nullable=True))
        if "alternative_authorized_by" not in existing:
            batch.add_column(sa.Column("alternative_authorized_by", sa.Integer(), nullable=True))
            batch.create_foreign_key("fk_checklist_alternative_authorizer", "administrators", ["alternative_authorized_by"], ["admin_id"], ondelete="SET NULL")


def downgrade():
    raise RuntimeError("Preserve verification authorizations: use a reviewed backup/rollback plan")
