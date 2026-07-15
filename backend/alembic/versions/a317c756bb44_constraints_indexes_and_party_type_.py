"""constraints, indexes, and party_type enforcement triggers

Revision ID: a317c756bb44
Revises: 8eb0ee50a0aa
Create Date: 2026-07-15 11:43:30.775860

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a317c756bb44'
down_revision: Union[str, Sequence[str], None] = '8eb0ee50a0aa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # --- Partial unique constraints (only enforced when value is present) ---
    op.create_index(
        "uq_persons_national_id",
        "persons",
        ["national_id"],
        unique=True,
        postgresql_where=sa.text("national_id IS NOT NULL"),
    )
    op.create_index(
        "uq_organizations_company_number",
        "organizations",
        ["company_number"],
        unique=True,
        postgresql_where=sa.text("company_number IS NOT NULL"),
    )
    op.create_index(
        "uq_properties_gush_helka_sub_helka",
        "properties",
        ["gush", "helka", "sub_helka"],
        unique=True,
        postgresql_where=sa.text(
            "gush IS NOT NULL AND helka IS NOT NULL AND sub_helka IS NOT NULL"
        ),
    )
    # Only one *active* role of a given type per party at a time (history is
    # preserved via valid_to, so this only guards the currently-open period).
    op.create_index(
        "uq_party_roles_party_id_role_type_active",
        "party_roles",
        ["party_id", "role_type"],
        unique=True,
        postgresql_where=sa.text("valid_to IS NULL"),
    )

    # --- Search / duplicate-check indexes ---
    op.create_index("ix_parties_phone_normalized", "parties", ["phone_normalized"])
    op.create_index("ix_parties_email_normalized", "parties", ["email_normalized"])
    op.create_index("ix_parties_party_type", "parties", ["party_type"])

    op.create_index("ix_organizations_parent_party_id", "organizations", ["parent_party_id"])

    op.create_index("ix_properties_gush_helka", "properties", ["gush", "helka"])
    op.create_index("ix_properties_authority", "properties", ["authority"])
    op.create_index("ix_properties_city", "properties", ["city"])

    op.create_index("ix_leads_party_id", "leads", ["party_id"])
    op.create_index("ix_leads_status", "leads", ["status"])
    op.create_index("ix_leads_campaign_id", "leads", ["campaign_id"])
    op.create_index("ix_leads_assigned_user_id", "leads", ["assigned_user_id"])

    op.create_index("ix_party_roles_role_type", "party_roles", ["role_type"])
    op.create_index("ix_party_roles_party_id", "party_roles", ["party_id"])

    op.create_index("ix_party_relationships_from_party_id", "party_relationships", ["from_party_id"])
    op.create_index("ix_party_relationships_to_party_id", "party_relationships", ["to_party_id"])
    op.create_index("ix_party_relationships_role", "party_relationships", ["role"])

    op.create_index("ix_timeline_events_party_id", "timeline_events", ["party_id"])
    op.create_index("ix_timeline_events_lead_id", "timeline_events", ["lead_id"])
    op.create_index("ix_timeline_events_property_id", "timeline_events", ["property_id"])
    op.create_index("ix_timeline_events_correlation_id", "timeline_events", ["correlation_id"])
    op.create_index("ix_timeline_events_created_at", "timeline_events", ["created_at"])

    op.create_index("ix_tasks_party_id", "tasks", ["party_id"])
    op.create_index("ix_tasks_lead_id", "tasks", ["lead_id"])
    op.create_index("ix_tasks_property_id", "tasks", ["property_id"])
    op.create_index("ix_tasks_assigned_user_id", "tasks", ["assigned_user_id"])
    op.create_index("ix_tasks_status", "tasks", ["status"])
    op.create_index("ix_tasks_due_date", "tasks", ["due_date"])

    op.create_index("ix_audit_events_entity_type_id", "audit_events", ["entity_type", "entity_id"])
    op.create_index("ix_audit_events_actor_type_ref", "audit_events", ["actor_type", "actor_ref"])
    op.create_index("ix_audit_events_correlation_id", "audit_events", ["correlation_id"])
    op.create_index("ix_audit_events_created_at", "audit_events", ["created_at"])

    # --- party_type enforcement triggers ---
    # A `persons` row may only exist for a party whose party_type='person',
    # and that same party_id must not already have an `organizations` row
    # (i.e. a Party can never be extended as both Person and Organization).
    op.execute(
        """
        CREATE OR REPLACE FUNCTION arion_check_person_party_type() RETURNS trigger AS $$
        DECLARE
            v_party_type varchar;
        BEGIN
            SELECT party_type INTO v_party_type FROM parties WHERE id = NEW.party_id;

            IF v_party_type IS NULL THEN
                RAISE EXCEPTION 'Party % does not exist', NEW.party_id;
            END IF;

            IF v_party_type <> 'person' THEN
                RAISE EXCEPTION
                    'Party % has party_type=%, cannot have a persons row',
                    NEW.party_id, v_party_type;
            END IF;

            IF EXISTS (SELECT 1 FROM organizations WHERE party_id = NEW.party_id) THEN
                RAISE EXCEPTION
                    'Party % already has an organizations row; a party cannot be both a person and an organization',
                    NEW.party_id;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_check_person_party_type
        BEFORE INSERT OR UPDATE ON persons
        FOR EACH ROW EXECUTE FUNCTION arion_check_person_party_type();
        """
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION arion_check_organization_party_type() RETURNS trigger AS $$
        DECLARE
            v_party_type varchar;
        BEGIN
            SELECT party_type INTO v_party_type FROM parties WHERE id = NEW.party_id;

            IF v_party_type IS NULL THEN
                RAISE EXCEPTION 'Party % does not exist', NEW.party_id;
            END IF;

            IF v_party_type <> 'organization' THEN
                RAISE EXCEPTION
                    'Party % has party_type=%, cannot have an organizations row',
                    NEW.party_id, v_party_type;
            END IF;

            IF EXISTS (SELECT 1 FROM persons WHERE party_id = NEW.party_id) THEN
                RAISE EXCEPTION
                    'Party % already has a persons row; a party cannot be both a person and an organization',
                    NEW.party_id;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_check_organization_party_type
        BEFORE INSERT OR UPDATE ON organizations
        FOR EACH ROW EXECUTE FUNCTION arion_check_organization_party_type();
        """
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP TRIGGER IF EXISTS trg_check_organization_party_type ON organizations;")
    op.execute("DROP FUNCTION IF EXISTS arion_check_organization_party_type();")
    op.execute("DROP TRIGGER IF EXISTS trg_check_person_party_type ON persons;")
    op.execute("DROP FUNCTION IF EXISTS arion_check_person_party_type();")

    op.drop_index("ix_audit_events_created_at", table_name="audit_events")
    op.drop_index("ix_audit_events_correlation_id", table_name="audit_events")
    op.drop_index("ix_audit_events_actor_type_ref", table_name="audit_events")
    op.drop_index("ix_audit_events_entity_type_id", table_name="audit_events")

    op.drop_index("ix_tasks_due_date", table_name="tasks")
    op.drop_index("ix_tasks_status", table_name="tasks")
    op.drop_index("ix_tasks_assigned_user_id", table_name="tasks")
    op.drop_index("ix_tasks_property_id", table_name="tasks")
    op.drop_index("ix_tasks_lead_id", table_name="tasks")
    op.drop_index("ix_tasks_party_id", table_name="tasks")

    op.drop_index("ix_timeline_events_created_at", table_name="timeline_events")
    op.drop_index("ix_timeline_events_correlation_id", table_name="timeline_events")
    op.drop_index("ix_timeline_events_property_id", table_name="timeline_events")
    op.drop_index("ix_timeline_events_lead_id", table_name="timeline_events")
    op.drop_index("ix_timeline_events_party_id", table_name="timeline_events")

    op.drop_index("ix_party_relationships_role", table_name="party_relationships")
    op.drop_index("ix_party_relationships_to_party_id", table_name="party_relationships")
    op.drop_index("ix_party_relationships_from_party_id", table_name="party_relationships")

    op.drop_index("ix_party_roles_party_id", table_name="party_roles")
    op.drop_index("ix_party_roles_role_type", table_name="party_roles")

    op.drop_index("ix_leads_assigned_user_id", table_name="leads")
    op.drop_index("ix_leads_campaign_id", table_name="leads")
    op.drop_index("ix_leads_status", table_name="leads")
    op.drop_index("ix_leads_party_id", table_name="leads")

    op.drop_index("ix_properties_city", table_name="properties")
    op.drop_index("ix_properties_authority", table_name="properties")
    op.drop_index("ix_properties_gush_helka", table_name="properties")

    op.drop_index("ix_organizations_parent_party_id", table_name="organizations")

    op.drop_index("ix_parties_party_type", table_name="parties")
    op.drop_index("ix_parties_email_normalized", table_name="parties")
    op.drop_index("ix_parties_phone_normalized", table_name="parties")

    op.drop_index("uq_party_roles_party_id_role_type_active", table_name="party_roles")
    op.drop_index("uq_properties_gush_helka_sub_helka", table_name="properties")
    op.drop_index("uq_organizations_company_number", table_name="organizations")
    op.drop_index("uq_persons_national_id", table_name="persons")
