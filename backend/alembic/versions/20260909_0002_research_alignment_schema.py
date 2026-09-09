"""research_alignment_schema

Revision ID: 20260909_0002
Revises: 20260904_0001
Create Date: 2026-09-09

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20260909_0002"
down_revision: Union[str, Sequence[str], None] = "20260904_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("security_events", "timestamp", new_column_name="occurred_at")
    op.add_column(
        "security_events",
        sa.Column("received_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.add_column("security_events", sa.Column("city", sa.String(length=128), nullable=True))
    op.add_column("security_events", sa.Column("country", sa.String(length=128), nullable=True))
    op.execute("ALTER INDEX IF EXISTS ix_security_events_timestamp RENAME TO ix_security_events_occurred_at")

    op.add_column("behaviour_profiles", sa.Column("usual_city", sa.String(length=128), nullable=True))
    op.add_column("behaviour_profiles", sa.Column("usual_country", sa.String(length=128), nullable=True))
    op.add_column(
        "behaviour_profiles",
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.add_column("risk_assessments", sa.Column("base_risk", sa.Float(), nullable=True))
    op.add_column(
        "risk_assessments",
        sa.Column("risk_floor_applied", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.add_column("risk_assessments", sa.Column("risk_floor_reason", sa.String(length=255), nullable=True))

    op.create_table(
        "rule_results",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("rule_id", sa.Integer(), nullable=True),
        sa.Column("rule_code", sa.String(length=64), nullable=False),
        sa.Column("triggered", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("score_contribution", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("severity", sa.String(length=32), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("explanation", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["security_events.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["rule_id"], ["detection_rules.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_rule_results_event_id", "rule_results", ["event_id"], unique=False)
    op.create_index("ix_rule_results_rule_code", "rule_results", ["rule_code"], unique=False)
    op.create_index("ix_rule_results_rule_id", "rule_results", ["rule_id"], unique=False)

    op.create_table(
        "ml_predictions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("model_version_id", sa.Integer(), nullable=True),
        sa.Column("prediction", sa.String(length=64), nullable=True),
        sa.Column("attack_probability", sa.Float(), nullable=True),
        sa.Column("ml_score", sa.Float(), nullable=True),
        sa.Column("model_version", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="UNAVAILABLE"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["security_events.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["model_version_id"], ["model_versions.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("event_id", name="uq_ml_predictions_event_id"),
    )

    op.create_table(
        "anomaly_results",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("model_version_id", sa.Integer(), nullable=True),
        sa.Column("is_anomaly", sa.Boolean(), nullable=True),
        sa.Column("raw_anomaly_score", sa.Float(), nullable=True),
        sa.Column("normalized_anomaly_risk", sa.Float(), nullable=True),
        sa.Column("model_version", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="UNAVAILABLE"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["event_id"], ["security_events.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["model_version_id"], ["model_versions.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("event_id", name="uq_anomaly_results_event_id"),
    )

    op.create_table(
        "analyst_feedback",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("incident_id", sa.Integer(), nullable=False),
        sa.Column("analyst_id", sa.Integer(), nullable=False),
        sa.Column("label", sa.String(length=32), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["analyst_id"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_analyst_feedback_incident_id", "analyst_feedback", ["incident_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_analyst_feedback_incident_id", table_name="analyst_feedback")
    op.drop_table("analyst_feedback")
    op.drop_table("anomaly_results")
    op.drop_table("ml_predictions")
    op.drop_index("ix_rule_results_rule_id", table_name="rule_results")
    op.drop_index("ix_rule_results_rule_code", table_name="rule_results")
    op.drop_index("ix_rule_results_event_id", table_name="rule_results")
    op.drop_table("rule_results")

    op.drop_column("risk_assessments", "risk_floor_reason")
    op.drop_column("risk_assessments", "risk_floor_applied")
    op.drop_column("risk_assessments", "base_risk")

    op.drop_column("behaviour_profiles", "created_at")
    op.drop_column("behaviour_profiles", "usual_country")
    op.drop_column("behaviour_profiles", "usual_city")

    op.execute("ALTER INDEX IF EXISTS ix_security_events_occurred_at RENAME TO ix_security_events_timestamp")
    op.drop_column("security_events", "country")
    op.drop_column("security_events", "city")
    op.drop_column("security_events", "received_at")
    op.alter_column("security_events", "occurred_at", new_column_name="timestamp")
