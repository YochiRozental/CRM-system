from sqlalchemy.orm import Session

from app.models.user import User
from app.models.work_board_preference import WorkBoardPreference
from app.schemas.preferences import WorkBoardPreferencesRead, WorkBoardPreferencesUpdateRequest


def get_or_create_preferences(db: Session, user: User) -> WorkBoardPreference:
    prefs = db.get(WorkBoardPreference, user.id)
    if prefs is None:
        prefs = WorkBoardPreference(user_id=user.id)
        db.add(prefs)
        db.commit()
    return prefs


def get_preferences_read(db: Session, user: User) -> WorkBoardPreferencesRead:
    return WorkBoardPreferencesRead.model_validate(get_or_create_preferences(db, user))


def update_preferences(
    db: Session, user: User, request: WorkBoardPreferencesUpdateRequest
) -> WorkBoardPreferencesRead:
    prefs = get_or_create_preferences(db, user)

    for field in ["show_tasks", "show_meetings", "show_leads", "task_date_field", "lead_date_field"]:
        value = getattr(request, field)
        if value is not None:
            setattr(prefs, field, value)

    db.commit()
    return WorkBoardPreferencesRead.model_validate(prefs)
