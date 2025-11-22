from datetime import datetime

from sqlalchemy import and_
from sqlmodel import Session, select

from app.core.exceptions import NotFoundError
from app.core.security import generate_client_api_token
from app.models.client import Client
from app.models.lead import Lead
from app.schemas.client import ClientCreate, ClientUpdate


class ClientService:
    """Service for client management operations with multi-tenant isolation."""

    @staticmethod
    def _get_active_filter(user_id: int):  # type: ignore[no-untyped-def, arg-type]
        """Helper to create active filter condition."""
        # Use == for boolean comparison (SQLModel/SQLAlchemy handles this correctly)
        return and_(Client.user_id == user_id, Client.is_deleted == False)  # noqa: E712  # type: ignore[arg-type]

    @staticmethod
    def get_by_id(db: Session, client_id: int, user_id: int) -> Client | None:
        """Get client by ID, ensuring it belongs to the user - optimized query."""
        # Try direct lookup first, then verify ownership (faster for valid IDs)
        client = db.get(Client, client_id)
        if client and client.user_id == user_id and not client.is_deleted:
            return client
        return None

    @staticmethod
    def get_all(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> list[Client]:
        """Get all clients for a user with edge case handling."""
        # Validate user_id
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        # Validate pagination
        if skip < 0:
            skip = 0
        if limit < 1:
            limit = 100
        if limit > 1000:
            limit = 1000
        if skip > 100000:
            skip = 0

        stmt = (
            select(Client)
            .where(ClientService._get_active_filter(user_id))
            .offset(skip)
            .limit(limit)
        )
        return list(db.exec(stmt))

    @staticmethod
    def create(db: Session, client_in: ClientCreate, user_id: int) -> Client:
        """Create a new client for a user with edge case handling."""
        # Validate user_id
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        # Validate name is not empty
        if not client_in.name or not client_in.name.strip():
            raise ValueError("Client name cannot be empty")

        try:
            client = Client(**client_in.model_dump(), user_id=user_id)
            db.add(client)
            db.commit()
            db.refresh(client)
            return client
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def update(db: Session, client_id: int, client_in: ClientUpdate, user_id: int) -> Client:
        """Update a client with edge case handling."""
        # Validate IDs
        if not client_id or client_id <= 0:
            raise ValueError("Invalid client ID")
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        client = ClientService.get_by_id(db, client_id, user_id)
        if not client:
            raise NotFoundError("Client")

        # Check if client is deleted
        if client.is_deleted:
            raise NotFoundError("Client")

        update_data = client_in.model_dump(exclude_unset=True)

        # Validate name if being updated
        if "name" in update_data and update_data["name"] is not None:
            name = update_data["name"].strip()
            if not name:
                raise ValueError("Client name cannot be empty")
            if len(name) > 255:
                raise ValueError("Client name must be at most 255 characters")
            update_data["name"] = name

        try:
            # Update fields dynamically
            for field, value in update_data.items():
                # Normalize string fields
                if isinstance(value, str):
                    value = value.strip() if value.strip() else None
                setattr(client, field, value)

            db.commit()
            db.refresh(client)
            return client
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete(db: Session, client_id: int, user_id: int) -> None:
        """Soft delete a client."""
        client = ClientService.get_by_id(db, client_id, user_id)
        if not client:
            raise NotFoundError("Client")

        client.is_deleted = True
        client.deleted_at = datetime.utcnow()
        db.commit()

    @staticmethod
    def get_leads(db: Session, client_id: int, user_id: int) -> list[Lead]:
        """Get all leads assigned to a client - optimized query."""
        # Validate client exists efficiently
        client = db.get(Client, client_id)
        if not client or client.user_id != user_id or client.is_deleted:
            raise NotFoundError("Client")

        # Use select for better performance
        stmt = select(Lead).where(
            and_(
                Lead.client_id == client_id,
                Lead.user_id == user_id,
                Lead.is_deleted == False,  # noqa: E712  # type: ignore[arg-type]
            )  # type: ignore[arg-type]
        )
        return list(db.exec(stmt))

    @staticmethod
    def generate_api_token(db: Session, client_id: int, user_id: int) -> str:
        """Generate API token for client portal access."""
        client = ClientService.get_by_id(db, client_id, user_id)
        if not client:
            raise NotFoundError("Client")

        # Generate new token
        api_token = generate_client_api_token()
        client.api_token = api_token
        db.commit()
        db.refresh(client)

        return api_token

    @staticmethod
    def get_by_api_token(db: Session, api_token: str) -> Client | None:
        """Get client by API token for portal access."""
        if not api_token or not api_token.strip():
            return None

        stmt = select(Client).where(
            and_(
                Client.api_token == api_token.strip(),
                Client.is_deleted == False,  # noqa: E712  # type: ignore[arg-type]
                Client.status == "active",
            )  # type: ignore[arg-type]
        )
        return db.exec(stmt).first()
