from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import Integer
from sqlmodel import JSON, Column, Field, ForeignKey, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.client import Client
    from app.models.user import User


class Lead(SQLModel, table=True):
    """Lead model representing captured leads."""

    __tablename__ = "leads"

    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(
        sa_column=Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    )
    client_id: int | None = Field(
        default=None,
        sa_column=Column(
            Integer, ForeignKey("clients.id", ondelete="SET NULL"), index=True, nullable=True
        ),
    )

    # Lead information
    name: str
    email: str | None = Field(default=None, index=True)
    phone: str | None = None
    company: str | None = None
    status: str = Field(default="new", index=True)  # new, contacted, qualified, converted, lost
    source: str | None = None  # form, webhook, manual, etc.
    notes: str | None = None
    extra_data: dict[str, Any] | None = Field(
        default=None, sa_column=Column(JSON)
    )  # For storing additional form data

    # Soft delete
    is_deleted: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime | None = Field(default_factory=datetime.utcnow)
    deleted_at: datetime | None = None

    # Relationships
    user: "User" = Relationship(back_populates="leads")
    client: Optional["Client"] = Relationship(back_populates="leads")

    def __repr__(self) -> str:
        return (
            f"<Lead(id={self.id}, name={self.name}, status={self.status}, user_id={self.user_id})>"
        )
