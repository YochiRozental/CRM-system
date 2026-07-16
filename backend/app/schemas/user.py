import uuid

from pydantic import BaseModel, Field


class UserListItem(BaseModel):
    id: uuid.UUID
    name: str
    email: str = Field(validation_alias="email_raw")

    model_config = {"from_attributes": True, "populate_by_name": True}


class UserFullRead(BaseModel):
    id: uuid.UUID
    name: str
    email: str = Field(validation_alias="email_raw")
    is_active: bool
    role_id: uuid.UUID | None
    role_name: str | None = None

    model_config = {"from_attributes": True, "populate_by_name": True}


class UserCreateRequest(BaseModel):
    name: str
    email: str
    password: str = Field(min_length=8)
    role_name: str | None = None


class RoleListItem(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None = None

    model_config = {"from_attributes": True}
