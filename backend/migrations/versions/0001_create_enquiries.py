"""Create quote enquiry table."""
from alembic import op
import sqlalchemy as sa

revision = "0001_create_enquiries"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "enquiries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("company", sa.String(length=160), nullable=True),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("phone", sa.String(length=40), nullable=True),
        sa.Column("requirements", sa.String(length=2000), nullable=False),
        sa.Column("location", sa.String(length=200), nullable=True),
        sa.Column("details", sa.String(length=4000), nullable=True),
        sa.Column("notification_status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_enquiries_created_at", "enquiries", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_enquiries_created_at", table_name="enquiries")
    op.drop_table("enquiries")
