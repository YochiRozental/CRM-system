import uuid

from pydantic import BaseModel, Field


class UserListItem(BaseModel):
    id: uuid.UUID
    name: str
    email: str = Field(validation_alias="email_raw")

    model_config = {"from_attributes": True, "populate_by_name": True}
