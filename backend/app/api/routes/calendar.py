from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import require_permission
from app.schemas.calendar import CalendarItem
from app.services.calendar_service import get_work_board

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


@router.get("", response_model=list[CalendarItem])
def get_work_board_endpoint(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("tasks", "read")),
) -> list[CalendarItem]:
    """Unified work-board view: tasks (by due_date) + meetings (by
    start_time) in the given range, scoped to the current user unless
    they're a manager (see app.permissions.service.user_can_view_all)."""
    return get_work_board(db, start_date=start_date, end_date=end_date, current_user=current_user)
