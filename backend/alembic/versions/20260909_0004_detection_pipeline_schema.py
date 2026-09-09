"""detection_pipeline_schema

Revision ID: 20260909_0004
Revises: 20260909_0003
Create Date: 2026-09-09

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260909_0004"
down_revision: Union[str, Sequence[str], None] = "20260909_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "event_feature_snapshots",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("reference_event_id", sa.Integer(), nullable=False),
        sa.Column("reference_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("failed_logins_5_min", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failed_logins_30_min", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("login_hour", sa.Integer(), nullable=True),
        sa.Column("is_off_hours", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_known_device", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_new_location", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("downloads_10_min", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("sensitive_downloads_10_min", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("admin_access_attempt", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("restricted_access_attempt", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("requests_5_min", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("bytes_transferred", sa.Float(), nullable=False, server_default="0"),
        sa.Column("downloads_8h", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("sensitive_downloads_8h", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["reference_event_id"], ["security_events.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reference_event_id", name="uq_event_feature_snapshots_reference_event_id"),
    )
    op.create_index("ix_event_feature_snapshots_user_id", "event_feature_snapshots", ["user_id"])
    op.create_index("ix_event_feature_snapshots_reference_time", "event_feature_snapshots", ["reference_time"])

    op.add_column(
        "risk_assessments",
        sa.Column("calculation_mode", sa.String(length=32), nullable=False, server_default="PRE_ML"),
    )


def downgrade() -> None:
    op.drop_column("risk_assessments", "calculation_mode")
    op.drop_index("ix_event_feature_snapshots_reference_time", table_name="event_feature_snapshots")
    op.drop_index("ix_event_feature_snapshots_user_id", table_name="event_feature_snapshots")
    op.drop_table("event_feature_snapshots")
