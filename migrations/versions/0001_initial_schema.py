"""Initial marketplace catalog schema.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
from app.database.base import Base
import app.models  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Bootstrap migration for the portfolio MVP. For subsequent changes,
    # generate explicit Alembic migrations with `alembic revision --autogenerate`.
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
