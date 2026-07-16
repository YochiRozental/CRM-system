from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import get_current_user
from app.schemas.user import UserListItem

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("", response_model=list[UserListItem])
def list_users_endpoint(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[UserListItem]:
    """Any authenticated user can see the (active, non-archived) user list -
    this is only used to populate assignee / account-manager dropdowns,
    not to expose sensitive account data."""
    stmt = select(User).where(User.is_active.is_(True), User.archived_at.is_(None))
    users = list(db.execute(stmt).scalars().all())
    return [UserListItem.model_validate(u) for u in users]
