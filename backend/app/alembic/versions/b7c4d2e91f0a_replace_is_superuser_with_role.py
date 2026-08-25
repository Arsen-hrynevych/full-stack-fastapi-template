"""Replace is_superuser with role

Revision ID: b7c4d2e91f0a
Revises: fe56fa70289e
Create Date: 2026-08-24 22:58:00.000000

"""

from alembic import op
import sqlalchemy as sa


revision = "b7c4d2e91f0a"
down_revision = "fe56fa70289e"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "user",
        sa.Column(
            "role",
            sa.String(length=32),
            nullable=False,
            server_default="member",
        ),
    )
    op.execute("UPDATE \"user\" SET role = 'admin' WHERE is_superuser IS true")
    op.drop_column("user", "is_superuser")
    op.alter_column("user", "role", server_default=None)


def downgrade():
    op.add_column(
        "user",
        sa.Column(
            "is_superuser",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.execute("UPDATE \"user\" SET is_superuser = true WHERE role = 'admin'")
    op.drop_column("user", "role")
