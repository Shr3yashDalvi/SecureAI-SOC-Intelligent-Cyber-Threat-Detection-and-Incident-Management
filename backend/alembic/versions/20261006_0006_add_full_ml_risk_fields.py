"""add_full_ml_risk_fields

Revision ID: 20261006_0006
Revises: 20261005_0005
Create Date: 2026-10-06
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20261006_0006"
down_revision: Union[str, Sequence[str], None] = "20261005_0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "ml_predictions",
        sa.Column(
            "explanation",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
    )
    op.add_column(
        "risk_assessments",
        sa.Column("rf_model_version", sa.String(length=128), nullable=True),
    )
    op.add_column(
        "risk_assessments",
        sa.Column("if_model_version", sa.String(length=128), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("risk_assessments", "if_model_version")
    op.drop_column("risk_assessments", "rf_model_version")
    op.drop_column("ml_predictions", "explanation")
