from alembic import op
from app.db import Base
from app.models import entities  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Metadata-driven baseline for this portfolio starter. For a production team,
    # generate and review explicit Alembic operations before deploying schema changes.
    Base.metadata.create_all(bind=op.get_bind())

def downgrade():
    Base.metadata.drop_all(bind=op.get_bind())
