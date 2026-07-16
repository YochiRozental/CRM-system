"""add lead reminder_date and project_property_links

Revision ID: 161164e18c24
Revises: 9d43289f88fe
Create Date: 2026-07-16 09:43:08.414285

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '161164e18c24'
down_revision: Union[str, Sequence[str], None] = '9d43289f88fe'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('leads', sa.Column('reminder_date', sa.Date(), nullable=True))
    op.create_index('ix_leads_reminder_date', 'leads', ['reminder_date'])

    op.create_table(
        'project_property_links',
        sa.Column('project_id', sa.UUID(), nullable=False),
        sa.Column('property_id', sa.UUID(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('archived_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['property_id'], ['properties.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_project_property_links_project_id', 'project_property_links', ['project_id'])
    op.create_index('ix_project_property_links_property_id', 'project_property_links', ['property_id'])
    # A given project<->property pair should only be linked once while active.
    op.create_index(
        'uq_project_property_links_active_pair',
        'project_property_links',
        ['project_id', 'property_id'],
        unique=True,
        postgresql_where=sa.text('archived_at IS NULL'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('uq_project_property_links_active_pair', table_name='project_property_links')
    op.drop_index('ix_project_property_links_property_id', table_name='project_property_links')
    op.drop_index('ix_project_property_links_project_id', table_name='project_property_links')
    op.drop_table('project_property_links')

    op.drop_index('ix_leads_reminder_date', table_name='leads')
    op.drop_column('leads', 'reminder_date')
