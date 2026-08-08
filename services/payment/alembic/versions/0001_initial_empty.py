"""initial empty migration

Revision ID: 0001_initial_empty
Revises:
Create Date: 2026-01-01 00:00:00.000000

"""

from __future__ import annotations

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "0001_initial_empty"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Intentionally empty: scaffold stage. Future migrations add OTP attempts,
    # payment attempts, gateway callbacks, refunds, jobs, and outbox events.
    pass


def downgrade() -> None:
    pass