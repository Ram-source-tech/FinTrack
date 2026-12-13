"""Create the normalized FinTrack ORM tables.

Revision ID: 0001_initial_tables
Revises:
"""
from alembic import op
from app.database.session import Base
import app.models.entities  # noqa: F401

revision = "0001_initial_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
