from datetime import datetime

from pydantic import BaseModel, EmailStr


class ClientBase(BaseModel):
    """Base client schema with common fields."""

    name: str
    email: EmailStr | None = None
    phone: str | None = None
    status: str = "active"
    notes: str | None = None


class ClientCreate(ClientBase):
    """Schema for client creation."""

    pass


class ClientUpdate(BaseModel):
    """Schema for client updates."""

    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    status: str | None = None
    notes: str | None = None


class ClientInDB(ClientBase):
    """Client schema as stored in database."""

    id: int
    user_id: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    class Config:
        from_attributes = True


class Client(ClientInDB):
    """Client schema for API responses."""

    pass
