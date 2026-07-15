import pytest

from app.core.security import hash_password
from app.models.user import User
from app.schemas.organization import OrganizationCreateRequest
from app.schemas.property import PartyPropertyLinkCreateRequest, PropertyCreateRequest
from app.schemas.relationship import PartyRelationshipCreateRequest
from app.services.customer_service import get_customer_detail, list_customers
from app.services.lead_service import convert_lead_to_customer, create_lead
from app.services.organization_service import (
    DuplicateOrganizationError,
    create_organization,
    get_organization,
    list_organizations,
)
from app.services.property_service import (
    create_property,
    get_property_links,
    link_party_to_property,
    list_properties,
)
from app.services.relationship_service import (
    InvalidRelationshipError,
    create_relationship,
    list_relationships_for_party,
)
from app.schemas.lead import LeadCreateRequest
from app.schemas.party import PersonInput
from app.utils.enums import PartyRoleType, PropertyRelationType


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


def make_customer_party(db, user):
    """Helper: create a lead and convert it, returning the resulting party_id."""
    created = create_lead(
        db,
        LeadCreateRequest(person=PersonInput(first_name="Rina", last_name="Azoulay"), source="referral"),
        user,
    )
    convert_lead_to_customer(db, created.lead.id, user)
    return created.lead.party_id


class TestOrganizationService:
    def test_create_and_get_organization(self, db):
        user = make_user(db)
        org = create_organization(
            db,
            OrganizationCreateRequest(legal_name="Acme Ltd", company_number="514000111"),
            user,
        )
        assert org.legal_name == "Acme Ltd"
        assert org.party.party_type.value == "organization"

        fetched = get_organization(db, org.party_id)
        assert fetched.company_number == "514000111"

    def test_duplicate_company_number_rejected(self, db):
        user = make_user(db)
        create_organization(
            db, OrganizationCreateRequest(legal_name="Acme Ltd", company_number="514000111"), user
        )
        with pytest.raises(DuplicateOrganizationError):
            create_organization(
                db,
                OrganizationCreateRequest(legal_name="Acme Ltd 2", company_number="514000111"),
                user,
            )

    def test_list_organizations(self, db):
        user = make_user(db)
        create_organization(db, OrganizationCreateRequest(legal_name="Acme Ltd"), user)
        create_organization(db, OrganizationCreateRequest(legal_name="Beta Ltd"), user)
        orgs = list_organizations(db)
        assert len(orgs) == 2


class TestPropertyService:
    def test_create_and_list_property(self, db):
        user = make_user(db)
        prop = create_property(
            db, PropertyCreateRequest(name="Plot A", gush="1000", helka="5"), user
        )
        assert prop.gush == "1000"
        assert len(list_properties(db)) == 1

    def test_link_party_to_property_and_read_back(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        prop = create_property(db, PropertyCreateRequest(name="Plot A"), user)

        link = link_party_to_property(
            db,
            PartyPropertyLinkCreateRequest(
                party_id=party_id, property_id=prop.id, relation_type=PropertyRelationType.OWNER
            ),
            user,
        )
        assert link.relation_type == PropertyRelationType.OWNER

        links = get_property_links(db, prop.id)
        assert len(links) == 1
        assert links[0].party.display_name == "Rina Azoulay"


class TestRelationshipService:
    def test_create_relationship_between_two_parties(self, db):
        user = make_user(db)
        party_a = make_customer_party(db, user)
        org = create_organization(db, OrganizationCreateRequest(legal_name="Acme Ltd"), user)

        rel = create_relationship(
            db,
            PartyRelationshipCreateRequest(
                from_party_id=party_a, to_party_id=org.party_id, role="signatory", is_primary=True
            ),
            user,
        )
        assert rel.role == "signatory"
        assert rel.from_party.display_name == "Rina Azoulay"
        assert rel.to_party.display_name == "Acme Ltd"

        relationships = list_relationships_for_party(db, party_a)
        assert len(relationships) == 1

    def test_self_relationship_rejected(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        with pytest.raises(InvalidRelationshipError):
            create_relationship(
                db,
                PartyRelationshipCreateRequest(
                    from_party_id=party_id, to_party_id=party_id, role="self"
                ),
                user,
            )


class TestCustomerService:
    def test_converted_lead_appears_in_customer_list(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)

        customers = list_customers(db)
        assert len(customers) == 1
        assert customers[0].party.id == party_id
        assert PartyRoleType.CUSTOMER in customers[0].active_roles

    def test_customer_detail_includes_roles_relationships_and_properties(self, db):
        user = make_user(db)
        party_id = make_customer_party(db, user)
        prop = create_property(db, PropertyCreateRequest(name="Plot A"), user)
        link_party_to_property(
            db,
            PartyPropertyLinkCreateRequest(
                party_id=party_id, property_id=prop.id, relation_type=PropertyRelationType.OWNER
            ),
            user,
        )

        detail = get_customer_detail(db, party_id)
        assert detail.party.display_name == "Rina Azoulay"
        assert any(r.role_type == PartyRoleType.CUSTOMER for r in detail.roles)
        assert len(detail.property_links) == 1

    def test_non_customer_party_not_in_customer_list(self, db):
        user = make_user(db)
        # A lead that was never converted should NOT show up as a customer.
        create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Not", last_name="Converted"), source="x"),
            user,
        )
        assert list_customers(db) == []
