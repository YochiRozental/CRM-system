from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.permissions.dependencies import get_current_user
from app.schemas.preferences import WorkBoardPreferencesRead, WorkBoardPreferencesUpdateRequest
from app.services.preferences_service import get_preferences_read, update_preferences

router = APIRouter(prefix="/api/preferences", tags=["preferences"])


@router.get("/work-board", response_model=WorkBoardPreferencesRead)
def get_work_board_preferences_endpoint(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> WorkBoardPreferencesRead:
    return get_preferences_read(db, current_user)


@router.patch("/work-board", response_model=WorkBoardPreferencesRead)
def update_work_board_preferences_endpoint(
    payload: WorkBoardPreferencesUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WorkBoardPreferencesRead:
    return update_preferences(db, current_user, payload)
