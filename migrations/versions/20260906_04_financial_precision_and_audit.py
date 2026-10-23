"""Use fixed-precision currency and retain donation rejection reasons."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from decimal import Decimal, InvalidOperation

revision: str = "20260906_04"
down_revision: Union[str, None] = "20260905_03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Refuse silent rounding/overflow of historical money, on either engine.
    bind = op.get_bind()
    for table_name, column_names in (
        ("fundraising_requests", ("amount_needed", "amount_raised")),
        ("donation_records", ("amount",)),
        ("disbursements", ("amount_disbursed",)),
    ):
        table = sa.table(table_name, *(sa.column(name) for name in column_names))
        for row in bind.execute(sa.select(*table.c)):
            for value in row:
                if value is None:
                    continue
                try:
                    amount = Decimal(str(value))
                except InvalidOperation:
                    raise RuntimeError("Historical monetary values require precision review before migration") from None
                if not amount.is_finite() or abs(amount) > Decimal("9999999999.99") or amount != amount.quantize(Decimal("0.01")):
                    raise RuntimeError("Historical monetary values require precision review before migration")
    with op.batch_alter_table("fundraising_requests") as batch:
        batch.alter_column("amount_needed", existing_type=sa.Float(), type_=sa.Numeric(12, 2), existing_nullable=False)
        batch.alter_column("amount_raised", existing_type=sa.Float(), type_=sa.Numeric(12, 2), existing_nullable=True)

    donation_columns = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("donation_records")}
    with op.batch_alter_table("donation_records") as batch:
        batch.alter_column("amount", existing_type=sa.Float(), type_=sa.Numeric(12, 2), existing_nullable=False)
        if "rejection_reason" not in donation_columns:
            batch.add_column(sa.Column("rejection_reason", sa.Text(), nullable=True))

    indexes = {index["name"] for index in sa.inspect(bind).get_indexes("disbursements")}
    with op.batch_alter_table("disbursements") as batch:
        batch.alter_column("amount_disbursed", existing_type=sa.Float(), type_=sa.Numeric(12, 2), existing_nullable=False)
        if "ix_disbursements_payment_reference" not in indexes:
            batch.create_index("ix_disbursements_payment_reference", ["payment_reference"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("disbursements") as batch:
        batch.drop_index("ix_disbursements_payment_reference")
        batch.alter_column("amount_disbursed", existing_type=sa.Numeric(12, 2), type_=sa.Float(), existing_nullable=False)
    with op.batch_alter_table("donation_records") as batch:
        batch.drop_column("rejection_reason")
        batch.alter_column("amount", existing_type=sa.Numeric(12, 2), type_=sa.Float(), existing_nullable=False)
    with op.batch_alter_table("fundraising_requests") as batch:
        batch.alter_column("amount_raised", existing_type=sa.Numeric(12, 2), type_=sa.Float(), existing_nullable=True)
        batch.alter_column("amount_needed", existing_type=sa.Numeric(12, 2), type_=sa.Float(), existing_nullable=False)
