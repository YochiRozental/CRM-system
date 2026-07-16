from datetime import date, datetime, time, timezone

from sqlalchemy.orm import Session

from app.models.user import User
from app.permissions.service import user_can_view_all
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.task_repository import TaskRepository
from app.schemas.calendar import CalendarItem


def get_work_board(
    db: Session, *, start_date: date, end_date: date, current_user: User
) -> list[CalendarItem]:
    assigned_user_id = None
    if not user_can_view_all(db, user=current_user):
        assigned_user_id = current_user.id

    items: list[CalendarItem] = []

    task_repo = TaskRepository(db)
    for task in task_repo.list_with_due_date_in_range(
        start_date=start_date, end_date=end_date, assigned_user_id=assigned_user_id
    ):
        assigned_user = db.get(User, task.assigned_user_id) if task.assigned_user_id else None
        items.append(
            CalendarItem(
                id=task.id,
                item_type="task",
                title=task.title,
                date=task.due_date,
                status=task.status,
                priority=task.priority,
                assigned_user_name=assigned_user.name if assigned_user else None,
            )
        )

    meeting_repo = MeetingRepository(db)
    range_start = datetime.combine(start_date, time.min, tzinfo=timezone.utc)
    range_end = datetime.combine(end_date, time.max, tzinfo=timezone.utc)
    for meeting in meeting_repo.list_in_range(
        start=range_start, end=range_end, assigned_user_id=assigned_user_id
    ):
        assigned_user = db.get(User, meeting.assigned_user_id) if meeting.assigned_user_id else None
        items.append(
            CalendarItem(
                id=meeting.id,
                item_type="meeting",
                title=meeting.title,
                date=meeting.start_time.date(),
                start_time=meeting.start_time,
                end_time=meeting.end_time,
                location=meeting.location,
                assigned_user_name=assigned_user.name if assigned_user else None,
            )
        )

    items.sort(key=lambda i: (i.date, i.start_time or datetime.min.replace(tzinfo=timezone.utc)))
    return items
