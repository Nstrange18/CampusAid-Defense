"""Require unique external payout references without discarding legacy rows."""
from alembic import op
import sqlalchemy as sa

revision = "20261022_07"
down_revision = "20261022_06"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    table = sa.table("disbursements", sa.column("payment_reference", sa.String()))
    invalid = sa.or_(table.c.payment_reference.is_(None), sa.func.trim(table.c.payment_reference) == "", table.c.payment_reference != sa.func.trim(table.c.payment_reference))
    duplicate = sa.select(table.c.payment_reference).group_by(table.c.payment_reference).having(sa.func.count() > 1)
    if bind.execute(sa.select(sa.func.count()).select_from(table).where(invalid)).scalar() or bind.execute(duplicate).first():
        raise RuntimeError("Payout references need explicit reconciliation (duplicates/blank/padded values); no records were deleted or renamed")
    indexes = {i["name"]: i for i in sa.inspect(bind).get_indexes("disbursements")}
    existing = indexes.get("ix_disbursements_payment_reference")
    if existing and existing["column_names"] != ["payment_reference"]:
        raise RuntimeError("Unexpected payout-reference index; review required")
    if existing and not existing["unique"]:
        op.drop_index("ix_disbursements_payment_reference", table_name="disbursements")
    if not existing or not existing["unique"]:
        op.create_index("ix_disbursements_payment_reference", "disbursements", ["payment_reference"], unique=True)


def downgrade():
    raise RuntimeError("Financial integrity migration is forward-only; use a reviewed backup/rollback plan")
