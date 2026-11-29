"""Add persistent task execution progress."""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op
from lib.db.migration_helpers import preserve_sqlite_indexes

revision: str = "b2d49c803fa1"
down_revision: str | Sequence[str] | None = "8f2c1d4e9b70"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("tasks") as batch_op:
        batch_op.add_column(sa.Column("progress_json", sa.Text(), nullable=True))


def downgrade() -> None:
    with preserve_sqlite_indexes("tasks"), op.batch_alter_table("tasks") as batch_op:
        batch_op.drop_column("progress_json")
