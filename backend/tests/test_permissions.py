from app.models.user import Permission, Role, RolePermission, User
from app.permissions.service import user_has_permission


def make_user_with_permissions(db, resource_actions: list[tuple[str, str]]) -> User:
    role = Role(name=f"role-{id(resource_actions)}")
    db.add(role)
    db.flush()

    for resource, action in resource_actions:
        perm = Permission(resource=resource, action=action)
        db.add(perm)
        db.flush()
        db.add(RolePermission(role_id=role.id, permission_id=perm.id))
    db.flush()

    user = User(
        name="Test User",
        email_raw="test@example.com",
        email_normalized="test@example.com",
        password_hash="x",
        role_id=role.id,
    )
    db.add(user)
    db.flush()
    return user


class TestPermissionChecking:
    def test_user_with_granted_permission_passes(self, db):
        user = make_user_with_permissions(db, [("leads", "read")])
        assert user_has_permission(db, user=user, resource="leads", action="read") is True

    def test_user_without_permission_fails(self, db):
        user = make_user_with_permissions(db, [("leads", "read")])
        assert user_has_permission(db, user=user, resource="leads", action="create") is False

    def test_user_with_no_role_fails_everything(self, db):
        user = User(
            name="No Role",
            email_raw="norole@example.com",
            email_normalized="norole@example.com",
            password_hash="x",
            role_id=None,
        )
        db.add(user)
        db.flush()
        assert user_has_permission(db, user=user, resource="leads", action="read") is False

    def test_resource_and_action_must_both_match(self, db):
        user = make_user_with_permissions(db, [("leads", "read")])
        assert user_has_permission(db, user=user, resource="parties", action="read") is False
        assert user_has_permission(db, user=user, resource="leads", action="update") is False

    def test_multiple_permissions_on_same_role(self, db):
        user = make_user_with_permissions(
            db, [("leads", "read"), ("leads", "create"), ("parties", "read")]
        )
        assert user_has_permission(db, user=user, resource="leads", action="read") is True
        assert user_has_permission(db, user=user, resource="leads", action="create") is True
        assert user_has_permission(db, user=user, resource="parties", action="read") is True
        assert user_has_permission(db, user=user, resource="parties", action="update") is False
