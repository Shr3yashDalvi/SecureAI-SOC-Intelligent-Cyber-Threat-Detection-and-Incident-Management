"""add_alert_incident_workflow

Revision ID: 20261005_0005
Revises: 20260909_0004
Create Date: 2026-10-05

Adds uniqueness so one risk assessment maps to at most one alert.
Incident uniqueness on alert_id already exists from the initial schema.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "20261005_0005"
down_revision: Union[str, Sequence[str], None] = "20260909_0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "uq_alerts_risk_assessment_id",
        "alerts",
        ["risk_assessment_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_alerts_risk_assessment_id", table_name="alerts")
