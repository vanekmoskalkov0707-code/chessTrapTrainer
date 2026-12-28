"""create user_progress table

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-28
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_progress",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.String(64), nullable=False),
        sa.Column(
            "trap_id",
            sa.Integer(),
            sa.ForeignKey("traps.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("successes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "last_trained_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.UniqueConstraint("session_id", "trap_id", name="uq_session_trap"),
    )
    op.create_index("ix_user_progress_session_id", "user_progress", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_user_progress_session_id", table_name="user_progress")
    op.drop_table("user_progress")