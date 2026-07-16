"""add projects table and project_id context to timeline_events/tasks

Revision ID: 9d43289f88fe
Revises: a317c756bb44
Create Date: 2026-07-16 08:36:15.942760

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9d43289f88fe'
down_revision: Union[str, Sequence[str], None] = 'a317c756bb44'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'projects',
        sa.Column('party_id', sa.UUID(), nullable=False),
        sa.Column('lead_id', sa.UUID(), nullable=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('archived_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_by', sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['party_id'], ['parties.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_projects_party_id', 'projects', ['party_id'])
    op.create_index('ix_projects_lead_id', 'projects', ['lead_id'])
    op.create_index('ix_projects_status', 'projects', ['status'])

    # --- timeline_events: add project_id + widen the two context CHECKs ---
    op.add_column('timeline_events', sa.Column('project_id', sa.UUID(), nullable=True))
    op.create_foreign_key(
        'timeline_events_project_id_fkey', 'timeline_events', 'projects',
        ['project_id'], ['id'], ondelete='RESTRICT',
    )
    op.create_index('ix_timeline_events_project_id', 'timeline_events', ['project_id'])

    op.drop_constraint('ck_timeline_events_at_least_one_context', 'timeline_events', type_='check')
    op.drop_constraint('ck_timeline_events_primary_context_matches_fk', 'timeline_events', type_='check')
    op.create_check_constraint(
        'ck_timeline_events_at_least_one_context',
        'timeline_events',
        "party_id IS NOT NULL OR lead_id IS NOT NULL OR property_id IS NOT NULL OR project_id IS NOT NULL",
    )
    op.create_check_constraint(
        'ck_timeline_events_primary_context_matches_fk',
        'timeline_events',
        "(primary_context_type = 'party' AND party_id IS NOT NULL) OR "
        "(primary_context_type = 'lead' AND lead_id IS NOT NULL) OR "
        "(primary_context_type = 'property' AND property_id IS NOT NULL) OR "
        "(primary_context_type = 'project' AND project_id IS NOT NULL)",
    )

    # --- tasks: add project_id + widen the two context CHECKs ---
    op.add_column('tasks', sa.Column('project_id', sa.UUID(), nullable=True))
    op.create_foreign_key(
        'tasks_project_id_fkey', 'tasks', 'projects',
        ['project_id'], ['id'], ondelete='RESTRICT',
    )
    op.create_index('ix_tasks_project_id', 'tasks', ['project_id'])

    op.drop_constraint('ck_tasks_at_least_one_context', 'tasks', type_='check')
    op.drop_constraint('ck_tasks_primary_context_matches_fk', 'tasks', type_='check')
    op.create_check_constraint(
        'ck_tasks_at_least_one_context',
        'tasks',
        "party_id IS NOT NULL OR lead_id IS NOT NULL OR property_id IS NOT NULL OR project_id IS NOT NULL",
    )
    op.create_check_constraint(
        'ck_tasks_primary_context_matches_fk',
        'tasks',
        "(primary_context_type = 'party' AND party_id IS NOT NULL) OR "
        "(primary_context_type = 'lead' AND lead_id IS NOT NULL) OR "
        "(primary_context_type = 'property' AND property_id IS NOT NULL) OR "
        "(primary_context_type = 'project' AND project_id IS NOT NULL)",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('ck_tasks_primary_context_matches_fk', 'tasks', type_='check')
    op.drop_constraint('ck_tasks_at_least_one_context', 'tasks', type_='check')
    op.create_check_constraint(
        'ck_tasks_at_least_one_context',
        'tasks',
        "party_id IS NOT NULL OR lead_id IS NOT NULL OR property_id IS NOT NULL",
    )
    op.create_check_constraint(
        'ck_tasks_primary_context_matches_fk',
        'tasks',
        "(primary_context_type = 'party' AND party_id IS NOT NULL) OR "
        "(primary_context_type = 'lead' AND lead_id IS NOT NULL) OR "
        "(primary_context_type = 'property' AND property_id IS NOT NULL)",
    )
    op.drop_index('ix_tasks_project_id', table_name='tasks')
    op.drop_constraint('tasks_project_id_fkey', 'tasks', type_='foreignkey')
    op.drop_column('tasks', 'project_id')

    op.drop_constraint('ck_timeline_events_primary_context_matches_fk', 'timeline_events', type_='check')
    op.drop_constraint('ck_timeline_events_at_least_one_context', 'timeline_events', type_='check')
    op.create_check_constraint(
        'ck_timeline_events_at_least_one_context',
        'timeline_events',
        "party_id IS NOT NULL OR lead_id IS NOT NULL OR property_id IS NOT NULL",
    )
    op.create_check_constraint(
        'ck_timeline_events_primary_context_matches_fk',
        'timeline_events',
        "(primary_context_type = 'party' AND party_id IS NOT NULL) OR "
        "(primary_context_type = 'lead' AND lead_id IS NOT NULL) OR "
        "(primary_context_type = 'property' AND property_id IS NOT NULL)",
    )
    op.drop_index('ix_timeline_events_project_id', table_name='timeline_events')
    op.drop_constraint('timeline_events_project_id_fkey', 'timeline_events', type_='foreignkey')
    op.drop_column('timeline_events', 'project_id')

    op.drop_index('ix_projects_status', table_name='projects')
    op.drop_index('ix_projects_lead_id', table_name='projects')
    op.drop_index('ix_projects_party_id', table_name='projects')
    op.drop_table('projects')
