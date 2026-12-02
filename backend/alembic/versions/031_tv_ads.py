"""tv_ads: advertisement banners for the lobby TV.

Revision ID: 031_tv_ads
Revises: 030_temple_tv_sections
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "031_tv_ads"
down_revision: Union[str, None] = "030_temple_tv_sections"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tv_ads",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("advertiser", sa.String(100), nullable=False),
        sa.Column("image_url", sa.String(500), nullable=False),
        sa.Column("placement", sa.String(20), nullable=False, server_default="banner"),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index("ix_tv_ads_id", "tv_ads", ["id"])


def downgrade() -> None:
    op.drop_index("ix_tv_ads_id", table_name="tv_ads")
    op.drop_table("tv_ads")
