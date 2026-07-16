from datetime import date

from app.core.security import hash_password
from app.models.user import User
from app.schemas.lead import LeadCreateRequest
from app.schemas.organization import OrganizationCreateRequest
from app.schemas.party import PartyUpdateRequest, PersonInput
from app.schemas.project import ProjectCreateRequest, ProjectUpdateRequest
from app.schemas.property import PropertyCreateRequest, PropertyUpdateRequest
from app.schemas.task_template import TaskTemplateCreateRequest, TaskTemplateItemInput
from app.services.lead_service import create_lead
from app.services.organization_service import create_organization
from app.services.party_service import get_party_edit, update_party
from app.services.project_service import create_project, update_project
from app.services.property_service import create_property, update_property
from app.services.task_template_service import (
    ProjectNotFoundForTemplateError,
    TaskTemplateNotFoundError,
    apply_template_to_project,
    create_template,
    get_template,
    list_templates,
)
from app.services.task_service import list_tasks
from app.utils.enums import TaskPriority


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


class TestPartyEditing:
    def test_update_person_fields(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Avi", last_name="Katz"), source="x"),
            user,
        )
        party_id = created.lead.party_id

        updated = update_party(
            db,
            party_id,
            PartyUpdateRequest(first_name="Avraham", city="Beer Sheva", phone="0509998877"),
            user,
        )
        assert updated.first_name == "Avraham"
        assert updated.last_name == "Katz"  # untouched
        assert updated.city == "Beer Sheva"
        assert updated.phone == "0509998877"

    def test_update_organization_fields(self, db):
        user = make_user(db)
        org = create_organization(db, OrganizationCreateRequest(legal_name="Acme"), user)

        updated = update_party(
            db, org.party_id, PartyUpdateRequest(legal_name="Acme Ltd", trade_name="Acme"), user
        )
        assert updated.legal_name == "Acme Ltd"
        assert updated.trade_name == "Acme"

    def test_get_party_edit_returns_flat_view(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Avi", last_name="Katz"), source="x"),
            user,
        )
        edit_view = get_party_edit(db, created.lead.party_id)
        assert edit_view.first_name == "Avi"
        assert edit_view.legal_name is None


class TestPropertyEditing:
    def test_update_property_fields(self, db):
        user = make_user(db)
        prop = create_property(db, PropertyCreateRequest(name="Plot X", gush="500"), user)

        updated = update_property(
            db, prop.id, PropertyUpdateRequest(city="Netanya", helka="20"), user
        )
        assert updated.city == "Netanya"
        assert updated.helka == "20"
        assert updated.gush == "500"  # untouched


class TestProjectEditing:
    def test_update_project_name_and_description(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Avi", last_name="Katz"), source="x"),
            user,
        )
        project = create_project(
            db, ProjectCreateRequest(party_id=created.lead.party_id, name="Old"), user
        )
        updated = update_project(
            db, project.id, ProjectUpdateRequest(name="New", description="desc"), user
        )
        assert updated.name == "New"
        assert updated.description == "desc"


class TestTaskTemplates:
    def test_create_and_list_template(self, db):
        user = make_user(db)
        template = create_template(
            db,
            TaskTemplateCreateRequest(
                name="Renovation checklist",
                items=[
                    TaskTemplateItemInput(title="Measure site", priority=TaskPriority.HIGH, relative_due_days=1),
                    TaskTemplateItemInput(title="Order materials", relative_due_days=7),
                    TaskTemplateItemInput(title="Coordinate contractors"),
                ],
            ),
            user,
        )
        assert len(template.items) == 3
        assert template.items[0].sequence == 0
        assert len(list_templates(db)) == 1

    def test_get_template_not_found_raises(self, db):
        import uuid
        import pytest

        with pytest.raises(TaskTemplateNotFoundError):
            get_template(db, uuid.uuid4())

    def test_apply_template_creates_tasks_with_computed_due_dates(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Avi", last_name="Katz"), source="x"),
            user,
        )
        project = create_project(
            db, ProjectCreateRequest(party_id=created.lead.party_id, name="Reno"), user
        )
        template = create_template(
            db,
            TaskTemplateCreateRequest(
                name="Checklist",
                items=[
                    TaskTemplateItemInput(title="Step 1", relative_due_days=2),
                    TaskTemplateItemInput(title="Step 2"),
                ],
            ),
            user,
        )

        tasks = apply_template_to_project(db, template.id, project.id, user)
        assert len(tasks) == 2
        assert tasks[0].title == "Step 1"
        assert tasks[0].due_date == project.created_at.date() + __import__("datetime").timedelta(days=2)
        assert tasks[1].due_date is None
        assert all(t.project_id == project.id for t in tasks)
        assert all(t.party_id == project.party_id for t in tasks)

        tasks_for_project = list_tasks(db, project_id=project.id)
        assert len(tasks_for_project) == 2

    def test_apply_template_twice_creates_independent_tasks(self, db):
        user = make_user(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="Avi", last_name="Katz"), source="x"),
            user,
        )
        project = create_project(
            db, ProjectCreateRequest(party_id=created.lead.party_id, name="Reno"), user
        )
        template = create_template(
            db, TaskTemplateCreateRequest(name="Checklist", items=[TaskTemplateItemInput(title="Step 1")]), user
        )

        apply_template_to_project(db, template.id, project.id, user)
        apply_template_to_project(db, template.id, project.id, user)

        tasks_for_project = list_tasks(db, project_id=project.id)
        assert len(tasks_for_project) == 2

    def test_apply_to_missing_project_raises(self, db):
        import uuid
        import pytest

        user = make_user(db)
        template = create_template(
            db, TaskTemplateCreateRequest(name="Checklist", items=[TaskTemplateItemInput(title="Step 1")]), user
        )
        with pytest.raises(ProjectNotFoundForTemplateError):
            apply_template_to_project(db, template.id, uuid.uuid4(), user)
