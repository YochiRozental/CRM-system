import pytest

from app.core.security import hash_password
from app.models.party import PartyRole
from app.models.user import User
from app.schemas.lead import LeadConvertRequest, LeadCreateRequest, LeadStatusUpdateRequest
from app.schemas.party import PersonInput
from app.services.lead_service import (
    LeadNotFoundError,
    convert_lead_to_customer,
    create_lead,
    get_lead,
    get_lead_timeline,
    list_leads,
    update_lead_status,
)
from app.utils.enums import LeadStatus, PartyRoleStatus, PartyRoleType


def make_user(db) -> User:
    user = User(
        name="Test User",
        email_raw="user@example.com",
        email_normalized="user@example.com",
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


class TestCreateLead:
    def test_creates_new_party_and_lead(self, db):
        user = make_user(db)
        request = LeadCreateRequest(
            person=PersonInput(first_name="Dana", last_name="Levi"),
            phone="0521234567",
            email="dana@example.com",
            source="website",
        )
        response = create_lead(db, request, user)
        assert response.lead is not None
        assert response.lead.status == LeadStatus.NEW
        assert response.lead.party.display_name == "Dana Levi"
        assert response.duplicate_candidates == []

    def test_duplicate_phone_surfaces_candidate_without_creating_lead(self, db):
        user = make_user(db)
        first = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"),
                phone="0521234567",
                source="website",
            ),
            user,
        )
        assert first.lead is not None

        second = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi Typo"),
                phone="0521234567",
                source="website",
            ),
            user,
        )
        assert second.lead is None
        assert len(second.duplicate_candidates) == 1
        assert second.duplicate_candidates[0].party_id == first.lead.party_id

    def test_force_create_new_party_bypasses_duplicate_check(self, db):
        user = make_user(db)
        first = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"),
                phone="0521234567",
                source="website",
            ),
            user,
        )
        second = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Different Person"),
                phone="0521234567",
                source="website",
                force_create_new_party=True,
            ),
            user,
        )
        assert second.lead is not None
        assert second.lead.party_id != first.lead.party_id

    def test_reusing_existing_party_id_does_not_create_new_party(self, db):
        user = make_user(db)
        first = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"),
                phone="0521234567",
                source="website",
            ),
            user,
        )
        second = create_lead(
            db,
            LeadCreateRequest(existing_party_id=first.lead.party_id, source="repeat_inquiry"),
            user,
        )
        assert second.lead is not None
        assert second.lead.party_id == first.lead.party_id
        # Two distinct leads/opportunities for the SAME party - not merged.
        assert second.lead.id != first.lead.id


class TestLeadLifecycle:
    def test_status_update_creates_timeline_event(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"), source="website"
            ),
            user,
        )
        lead_id = created.lead.id

        updated = update_lead_status(db, lead_id, LeadStatus.IN_PROGRESS, user, reason="reviewed")
        assert updated.status == LeadStatus.IN_PROGRESS

        events = get_lead_timeline(db, lead_id)
        event_types = [e.event_type for e in events]
        assert "lead_created" in event_types
        assert "status_change" in event_types

    def test_status_update_on_missing_lead_raises(self, db):
        import uuid

        user = make_user(db)
        with pytest.raises(LeadNotFoundError):
            update_lead_status(db, uuid.uuid4(), LeadStatus.IN_PROGRESS, user)

    def test_get_lead_returns_party_info(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"), source="website"
            ),
            user,
        )
        fetched = get_lead(db, created.lead.id)
        assert fetched.party.display_name == "Dana Levi"

    def test_list_leads_returns_created_lead(self, db):
        user = make_user(db)
        create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"), source="website"
            ),
            user,
        )
        leads = list_leads(db)
        assert len(leads) == 1


class TestLeadConversion:
    def test_convert_adds_party_role_without_copying_lead(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"), source="website"
            ),
            user,
        )
        lead_id = created.lead.id
        party_id = created.lead.party_id

        from app.schemas.lead import LeadConvertRequest

        converted = convert_lead_to_customer(db, lead_id, user, request=LeadConvertRequest(note="signed"))

        # Same lead row, same id - not duplicated.
        assert converted.id == lead_id
        assert converted.party_id == party_id
        assert converted.status == LeadStatus.SIGNED

        roles = db.query(PartyRole).filter(PartyRole.party_id == party_id).all()
        assert len(roles) == 1
        assert roles[0].role_type == PartyRoleType.CUSTOMER
        assert roles[0].status == PartyRoleStatus.ACTIVE
        assert roles[0].valid_to is None

        events = get_lead_timeline(db, lead_id)
        assert "converted_to_customer" in [e.event_type for e in events]

    def test_converting_twice_does_not_duplicate_active_role(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="Dana", last_name="Levi"), source="website"
            ),
            user,
        )
        lead_id = created.lead.id
        party_id = created.lead.party_id

        convert_lead_to_customer(db, lead_id, user)
        convert_lead_to_customer(db, lead_id, user)  # idempotent-ish: no duplicate active role

        roles = db.query(PartyRole).filter(PartyRole.party_id == party_id).all()
        active_customer_roles = [
            r for r in roles if r.role_type == PartyRoleType.CUSTOMER and r.valid_to is None
        ]
        assert len(active_customer_roles) == 1
