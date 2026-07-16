import uuid
from datetime import date, datetime

from pydantic import BaseModel


class CalendarItem(BaseModel):
    id: uuid.UUID
    item_type: str  # "task" | "meeting"
    title: str
    date: date
    start_time: datetime | None = None
    end_time: datetime | None = None
    status: str | None = None
    priority: str | None = None
    location: str | None = None
    assigned_user_name: str | None = None
