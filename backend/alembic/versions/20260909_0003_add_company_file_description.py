"""add_company_file_description

Revision ID: 20260909_0003
Revises: 20260909_0002
Create Date: 2026-09-09

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260909_0003"
down_revision: Union[str, Sequence[str], None] = "20260909_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("company_files", sa.Column("description", sa.String(length=512), nullable=True))


def downgrade() -> None:
    op.drop_column("company_files", "description")
