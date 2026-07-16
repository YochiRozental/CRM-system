import pytest

from app.core.security import hash_password
from app.models.user import Permission, Role, RolePermission, User
from app.schemas.lead import LeadCreateRequest
from app.schemas.party import PersonInput
from app.schemas.task import TaskCreateRequest
from app.schemas.user import UserCreateRequest
from app.services.lead_service import create_lead, list_leads
from app.services.task_service import create_task, list_tasks
from app.services.user_service import (
    DuplicateEmailError,
    RoleNotFoundError,
    create_user,
    list_all_users,
    list_roles,
)
from app.utils.enums import PrimaryContextType


def make_manager(db) -> User:
    """A user with users.manage - the 'sees everything' role."""
    role = Role(name="manager-role")
    db.add(role)
    db.flush()
    perm = Permission(resource="users", action="manage")
    db.add(perm)
    db.flush()
    db.add(RolePermission(role_id=role.id, permission_id=perm.id))
    db.flush()

    user = User(
        name="Manager",
        email_raw="manager@example.com",
        email_normalized="manager@example.com",
        password_hash=hash_password("pw"),
        role_id=role.id,
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


def make_employee(db, name="Employee") -> User:
    """A user with no permissions at all - the 'sees only own' baseline."""
    user = User(
        name=name,
        email_raw=f"{name.lower()}@example.com",
        email_normalized=f"{name.lower()}@example.com",
        password_hash=hash_password("pw"),
    )
    db.add(user)
    db.flush()
    db.commit()
    return user


class TestUserCreation:
    def test_manager_creates_user_with_role(self, db):
        manager = make_manager(db)
        role = Role(name="employee-role")
        db.add(role)
        db.commit()

        created = create_user(
            db,
            UserCreateRequest(
                name="New Hire",
                email="newhire@example.com",
                password="Password123!",
                role_name="employee-role",
            ),
            manager,
        )
        assert created.name == "New Hire"
        assert created.role_name == "employee-role"

    def test_duplicate_email_rejected(self, db):
        manager = make_manager(db)
        create_user(
            db, UserCreateRequest(name="A", email="dup@example.com", password="Password123!"), manager
        )
        with pytest.raises(DuplicateEmailError):
            create_user(
                db, UserCreateRequest(name="B", email="dup@example.com", password="Password123!"), manager
            )

    def test_unknown_role_rejected(self, db):
        manager = make_manager(db)
        with pytest.raises(RoleNotFoundError):
            create_user(
                db,
                UserCreateRequest(
                    name="A", email="a@example.com", password="Password123!", role_name="does-not-exist"
                ),
                manager,
            )

    def test_list_all_users_includes_created_user(self, db):
        manager = make_manager(db)
        create_user(db, UserCreateRequest(name="A", email="a@example.com", password="Password123!"), manager)
        users = list_all_users(db)
        names = [u.name for u in users]
        assert "Manager" in names
        assert "A" in names

    def test_list_roles(self, db):
        make_manager(db)
        db.add(Role(name="another-role"))
        db.commit()
        roles = list_roles(db)
        assert len(roles) >= 2


class TestLeadVisibilityScoping:
    def test_manager_sees_all_leads(self, db):
        manager = make_manager(db)
        employee = make_employee(db)

        create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"),
            manager,
        )
        create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="B", last_name="B"), source="x", assigned_user_id=employee.id
            ),
            manager,
        )

        leads = list_leads(db, current_user=manager)
        assert len(leads) == 2

    def test_employee_sees_only_own_leads(self, db):
        manager = make_manager(db)
        employee = make_employee(db)

        create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"),
            manager,
        )
        create_lead(
            db,
            LeadCreateRequest(
                person=PersonInput(first_name="B", last_name="B"), source="x", assigned_user_id=employee.id
            ),
            manager,
        )

        leads = list_leads(db, current_user=employee)
        assert len(leads) == 1
        assert leads[0].assigned_user_id == employee.id

    def test_employee_cannot_override_visibility_via_filter(self, db):
        """Even if an employee explicitly requests assigned_user_id=None
        (i.e. 'show me everything'), the service must still scope results
        to their own id."""
        manager = make_manager(db)
        employee = make_employee(db)

        create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"),
            manager,
        )
        leads = list_leads(db, assigned_user_id=None, current_user=employee)
        assert len(leads) == 0


class TestTaskVisibilityScoping:
    def test_manager_sees_all_tasks(self, db):
        manager = make_manager(db)
        employee = make_employee(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"),
            manager,
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Task A",
                assigned_user_id=employee.id,
            ),
            manager,
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Task B",
            ),
            manager,
        )

        assert len(list_tasks(db, current_user=manager)) == 2

    def test_employee_sees_only_assigned_tasks(self, db):
        manager = make_manager(db)
        employee = make_employee(db)
        created = create_lead(
            db,
            LeadCreateRequest(person=PersonInput(first_name="A", last_name="A"), source="x"),
            manager,
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Task A",
                assigned_user_id=employee.id,
            ),
            manager,
        )
        create_task(
            db,
            TaskCreateRequest(
                party_id=created.lead.party_id,
                primary_context_type=PrimaryContextType.PARTY,
                title="Task B",
            ),
            manager,
        )

        tasks = list_tasks(db, current_user=employee)
        assert len(tasks) == 1
        assert tasks[0].title == "Task A"
