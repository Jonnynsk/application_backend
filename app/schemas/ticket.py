import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.enums import SortOrder, TicketPriority, TicketSortBy, TicketStatus


class TicketCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    status: TicketStatus = TicketStatus.NEW
    priority: TicketPriority = TicketPriority.NORMAL

    @field_validator("description", mode="before")
    @classmethod
    def empty_description_to_none(cls, value: object) -> object:
        if value == "":
            return None
        return value


class TicketUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None

    @field_validator("description", mode="before")
    @classmethod
    def empty_description_to_none(cls, value: object) -> object:
        if value == "":
            return None
        return value

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "TicketUpdate":
        if all(
            field is None
            for field in (self.title, self.description, self.status, self.priority)
        ):
            raise ValueError("At least one field must be provided")
        return self


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str | None
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime
    updated_at: datetime


class PaginatedTicketResponse(BaseModel):
    items: list[TicketRead]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    size: int = Field(ge=1)


class TicketListParams(BaseModel):
    page: int = Field(default=1, ge=1)
    size: int = Field(default=10, ge=1, le=100)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    search: str | None = None
    sort_by: TicketSortBy | None = None
    sort_order: SortOrder = SortOrder.DESC
