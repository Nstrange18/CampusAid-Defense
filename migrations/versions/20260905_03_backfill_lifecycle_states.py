"""Backfill separate application and campaign lifecycle states."""
from typing import Sequence, Union

from alembic import op
from migrations.lifecycle import backfill_lifecycle_states

revision: str = "20260905_03"
down_revision: Union[str, None] = "20260904_02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    backfill_lifecycle_states(op.get_bind())


def downgrade() -> None:
    # The legacy status mirror remains populated, so no destructive backfill is needed.
    pass
