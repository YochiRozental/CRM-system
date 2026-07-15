"""Resource+action permission checks.

Deliberately simple for the MVP (role -> permissions), but the function
signature (user, resource, action) is stable so that project-level,
department-level, or field-level checks can be layered in later without
changing every call site.
"""
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.role_repository import RoleRepository


def user_has_permission(db: Session, *, user: User, resource: str, action: str) -> bool:
    if user.role_id is None:
        return False

    role_repo = RoleRepository(db)
    role = role_repo.get_with_permissions(user.role_id)
    if role is None:
        return False

    for role_permission in role.role_permissions:
        permission = role_permission.permission
        if permission.resource == resource and permission.action == action:
            return True
    return False
