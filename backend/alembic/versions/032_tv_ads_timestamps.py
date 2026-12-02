"""tv_ads.created_at / updated_at, which app.models.base.Base gives every table.

031 left them out; CI's schema check caught it.

Revision ID: 032_tv_ads_timestamps
Revises: 031_tv_ads
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "032_tv_ads_timestamps"
down_revision: Union[str, None] = "031_tv_ads"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    for name in ("created_at", "updated_at"):
        op.add_column("tv_ads", sa.Column(name, sa.DateTime(), nullable=False, server_default=sa.func.now()))


def downgrade() -> None:
    op.drop_column("tv_ads", "updated_at")
    op.drop_column("tv_ads", "created_at")
