"""add meetings table

Revision ID: 4686b99c88de
Revises: 84e08c27d026
Create Date: 2026-07-16 10:59:42.494196

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4686b99c88de'
down_revision: Union[str, Sequence[str], None] = '84e08c27d026'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'meetings',
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('start_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('party_id', sa.UUID(), nullable=True),
        sa.Column('lead_id', sa.UUID(), nullable=True),
        sa.Column('property_id', sa.UUID(), nullable=True),
        sa.Column('project_id', sa.UUID(), nullable=True),
        sa.Column('assigned_user_id', sa.UUID(), nullable=True),
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('archived_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(['assigned_user_id'], ['users.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['party_id'], ['parties.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['property_id'], ['properties.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_meetings_start_time', 'meetings', ['start_time'])
    op.create_index('ix_meetings_assigned_user_id', 'meetings', ['assigned_user_id'])
    op.create_index('ix_meetings_party_id', 'meetings', ['party_id'])
    op.create_index('ix_meetings_lead_id', 'meetings', ['lead_id'])
    op.create_index('ix_meetings_project_id', 'meetings', ['project_id'])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_meetings_project_id', table_name='meetings')
    op.drop_index('ix_meetings_lead_id', table_name='meetings')
    op.drop_index('ix_meetings_party_id', table_name='meetings')
    op.drop_index('ix_meetings_assigned_user_id', table_name='meetings')
    op.drop_index('ix_meetings_start_time', table_name='meetings')
    op.drop_table('meetings')
