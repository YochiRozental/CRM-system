"""add work_board_preferences table

Revision ID: 6c6ad374f090
Revises: 4686b99c88de
Create Date: 2026-07-20 09:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6c6ad374f090'
down_revision: Union[str, Sequence[str], None] = '4686b99c88de'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'work_board_preferences',
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('show_tasks', sa.Boolean(), nullable=False),
        sa.Column('show_meetings', sa.Boolean(), nullable=False),
        sa.Column('show_leads', sa.Boolean(), nullable=False),
        sa.Column('task_date_field', sa.String(length=20), nullable=False),
        sa.Column('lead_date_field', sa.String(length=20), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('user_id'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('work_board_preferences')
