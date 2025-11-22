from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Integer
from sqlmodel import Column, Field, ForeignKey, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.lead import Lead
    from app.models.user import User


class Client(SQLModel, table=True):
    """Client model representing customers/users of the SaaS platform."""

    __tablename__ = "clients"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(
        sa_column=Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    )
    name: str
    email: str | None = None
    phone: str | None = None
    status: str = Field(default="active")  # active, inactive, archived
    notes: str | None = None
    api_token: str | None = Field(
        default=None, unique=True, index=True
    )  # Token for client portal access
    is_deleted: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = Field(default_factory=datetime.utcnow)
    deleted_at: datetime | None = None

    # Relationships
    user: "User" = Relationship(back_populates="clients")
    leads: list["Lead"] = Relationship(back_populates="client")

    def __repr__(self) -> str:
        return f"<Client(id={self.id}, name={self.name}, user_id={self.user_id})>"
