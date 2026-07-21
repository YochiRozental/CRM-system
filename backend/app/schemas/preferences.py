from app.utils.enums import LeadDateField, TaskDateField
from pydantic import BaseModel


class WorkBoardPreferencesRead(BaseModel):
    show_tasks: bool
    show_meetings: bool
    show_leads: bool
    task_date_field: TaskDateField
    lead_date_field: LeadDateField

    model_config = {"from_attributes": True}


class WorkBoardPreferencesUpdateRequest(BaseModel):
    show_tasks: bool | None = None
    show_meetings: bool | None = None
    show_leads: bool | None = None
    task_date_field: TaskDateField | None = None
    lead_date_field: LeadDateField | None = None
