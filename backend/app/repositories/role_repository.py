from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.user import Permission, Role, RolePermission
from app.repositories.base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    def __init__(self, db: Session):
        super().__init__(db, Role)

    def get_by_name(self, name: str) -> Role | None:
        stmt = select(Role).where(Role.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_with_permissions(self, role_id) -> Role | None:
        stmt = (
            select(Role)
            .where(Role.id == role_id)
            .options(selectinload(Role.role_permissions).selectinload(RolePermission.permission))
        )
        return self.db.execute(stmt).scalar_one_or_none()


class PermissionRepository(BaseRepository[Permission]):
    def __init__(self, db: Session):
        super().__init__(db, Permission)

    def get_by_resource_action(self, resource: str, action: str) -> Permission | None:
        stmt = select(Permission).where(
            Permission.resource == resource, Permission.action == action
        )
        return self.db.execute(stmt).scalar_one_or_none()
