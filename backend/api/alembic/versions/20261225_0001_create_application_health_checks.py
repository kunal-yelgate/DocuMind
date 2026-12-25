"""Create application health checks table.

Revision ID: 20261225_0001
Revises:
Create Date: 2026-12-25
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20261225_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "foundation_health_checks",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("dependency", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("detail", sa.String(length=2048), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_foundation_health_checks_dependency",
        "foundation_health_checks",
        ["dependency"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_foundation_health_checks_dependency",
        table_name="foundation_health_checks",
    )
    op.drop_table("foundation_health_checks")
