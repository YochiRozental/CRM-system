from datetime import date

import pytest

from app.core.security import hash_password
from app.models.party import CustomerProfile
from app.models.user import User
from app.schemas.lead import LeadConvertRequest, LeadCreateRequest, LeadUpdateRequest
from app.schemas.party import PersonInput
from app.schemas.project import ProjectCreateRequest
from app.schemas.property import ProjectPropertyLinkCreateRequest, PropertyCreateRequest
from app.services.lead_service import convert_lead_to_customer, create_lead, update_lead_details
from app.services.project_service import create_project
from app.services.property_service import (
    DuplicateProjectPropertyLinkError,
    create_property,
    get_projects_for_property,
    get_properties_for_project,
    link_project_to_property,
)


def make_user(db, name="Test User", email="user@example.com") -> User:
    user = User(
        name=name,
        email_raw=email,
        email_normalized=email,
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


class TestLeadAssigneeAndReminder:
    def test_create_lead_with_assignee_and_reminder(self, db):
        user = make_user(db)
        response = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Noa", last_name="Shani"),
                source="website",
                assigned_user_id=user.id,
                reminder_date=date(2026, 8, 1),
            ),
            user,
        )
        assert response.lead.assigned_user_id == user.id
        assert response.lead.assigned_user_name == user.name
        assert response.lead.reminder_date == date(2026, 8, 1)

    def test_update_lead_details_changes_reminder_date(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Noa", last_name="Shani"), source="x"),
            user,
        )
        updated = update_lead_details(
            db, created.lead.id, LeadUpdateRequest(reminder_date=date(2026, 9, 1)), user
        )
        assert updated.reminder_date == date(2026, 9, 1)

    def test_update_lead_details_reassigns_user(self, db):
        user = make_user(db)
        other_user = make_user(db, name="Other", email="other@example.com")
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Noa", last_name="Shani"), source="x"),
            user,
        )
        updated = update_lead_details(
            db, created.lead.id, LeadUpdateRequest(assigned_user_id=other_user.id), user
        )
        assert updated.assigned_user_id == other_user.id
        assert updated.assigned_user_name == "Other"


class TestLeadConversionReview:
    def test_convert_applies_party_corrections_and_customer_profile(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Noa", last_name="Shani"), source="x"),
            user,
        )
        lead_id = created.lead.id
        party_id = created.lead.party_id

        converted = convert_lead_to_customer(
            db,
            lead_id,
            user,
            request=LeadConvertRequest(
                note="Signed",
                email="noa@example.com",
                city="Ramat Gan",
                preferred_payment_terms="Net 30",
                assigned_account_manager_id=user.id,
                customer_notes="VIP",
            ),
        )
        assert converted.party.email_raw == "noa@example.com"
        assert converted.party.city == "Ramat Gan"

        profile = db.get(CustomerProfile, party_id)
        assert profile is not None
        assert profile.preferred_payment_terms == "Net 30"
        assert profile.assigned_account_manager_id == user.id
        assert profile.notes == "VIP"

    def test_convert_without_request_still_works(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Noa", last_name="Shani"), source="x"),
            user,
        )
        converted = convert_lead_to_customer(db, created.lead.id, user)
        assert converted.status == "signed"


class TestProjectPropertyLinking:
    def test_link_project_to_property_both_directions_queryable(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Noa", last_name="Shani"), source="x"),
            user,
        )
        convert_lead_to_customer(db, created.lead.id, user)
        party_id = created.lead.party_id

        project = create_project(db, ProjectCreateRequest(party_id=party_id, name="Pergola"), user)
        prop = create_property(db, PropertyCreateRequest(name="Backyard"), user)

        link = link_project_to_property(
            db,
            ProjectPropertyLinkCreateRequest(project_id=project.id, property_id=prop.id, notes="site"),
            user,
        )
        assert link.property.name == "Backyard"
        assert link.project_name == "Pergola"

        properties_for_project = get_properties_for_project(db, project.id)
        assert len(properties_for_project) == 1

        projects_for_property = get_projects_for_property(db, prop.id)
        assert len(projects_for_property) == 1

    def test_duplicate_link_rejected(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Noa", last_name="Shani"), source="x"),
            user,
        )
        convert_lead_to_customer(db, created.lead.id, user)
        party_id = created.lead.party_id

        project = create_project(db, ProjectCreateRequest(party_id=party_id, name="Pergola"), user)
        prop = create_property(db, PropertyCreateRequest(name="Backyard"), user)

        link_project_to_property(
            db, ProjectPropertyLinkCreateRequest(project_id=project.id, property_id=prop.id), user
        )
        with pytest.raises(DuplicateProjectPropertyLinkError):
            link_project_to_property(
                db, ProjectPropertyLinkCreateRequest(project_id=project.id, property_id=prop.id), user
            )
