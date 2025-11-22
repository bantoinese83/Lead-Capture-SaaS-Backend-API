from datetime import date, datetime
from typing import Any

from sqlalchemy import and_, func
from sqlmodel import Session, select

from app.core.exceptions import NotFoundError
from app.models.client import Client
from app.models.lead import Lead
from app.schemas.lead import LeadCapture, LeadCreate, LeadUpdate


class LeadService:
    """Service for lead management operations with multi-tenant isolation."""

    @staticmethod
    def _get_active_filter(user_id: int):  # type: ignore[no-untyped-def, arg-type]
        """Helper to create active filter condition."""
        # Use == for boolean comparison (SQLModel/SQLAlchemy handles this correctly)
        return and_(Lead.user_id == user_id, Lead.is_deleted == False)  # noqa: E712  # type: ignore[arg-type]

    @staticmethod
    def _validate_client(db: Session, client_id: int, user_id: int) -> None:
        """Validate that client exists and belongs to user - optimized."""
        # Use direct lookup first (faster), then verify ownership
        client = db.get(Client, client_id)
        if not client or client.user_id != user_id or client.is_deleted:
            raise NotFoundError("Client")

    @staticmethod
    def _map_metadata_to_extra_data(data: dict[str, Any]) -> dict[str, Any]:
        """Map metadata field to extra_data for model compatibility."""
        if "metadata" in data:
            data["extra_data"] = data.pop("metadata")
        return data

    @staticmethod
    def get_by_id(db: Session, lead_id: int, user_id: int) -> Lead | None:
        """Get lead by ID, ensuring it belongs to the user - optimized."""
        # Try direct lookup first, then verify ownership (faster for valid IDs)
        lead = db.get(Lead, lead_id)
        if lead and lead.user_id == user_id and not lead.is_deleted:
            return lead
        return None

    @staticmethod
    def get_all(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 100,
        client_id: int | None = None,
        status: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Lead]:
        """Get all leads for a user with optional filters and edge case handling."""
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
            skip = 0  # Reset to prevent performance issues

        # Validate date range
        if start_date and end_date and end_date < start_date:
            raise ValueError("End date must be after or equal to start date")

        # Validate status if provided
        if status:
            status = status.strip().lower()
            valid_statuses = ["new", "contacted", "qualified", "converted", "lost"]
            if status not in valid_statuses:
                raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")

        # Validate client_id if provided
        if client_id is not None:
            if client_id <= 0:
                raise ValueError("Invalid client ID")

        # Use select for better performance
        stmt = select(Lead).where(LeadService._get_active_filter(user_id))

        # Apply optional filters - avoid func.date() for better index usage
        if client_id is not None:
            stmt = stmt.where(Lead.client_id == client_id)
        if status:
            stmt = stmt.where(Lead.status == status)
        # Use direct date comparison instead of func.date() for index usage
        if start_date:
            stmt = stmt.where(Lead.created_at >= datetime.combine(start_date, datetime.min.time()))
        if end_date:
            stmt = stmt.where(Lead.created_at <= datetime.combine(end_date, datetime.max.time()))

        from sqlalchemy import desc

        stmt = stmt.order_by(desc(Lead.created_at)).offset(skip).limit(limit)  # type: ignore[arg-type]
        return list(db.exec(stmt))

    @staticmethod
    def create(db: Session, lead_in: LeadCreate, user_id: int) -> Lead:
        """Create a new lead for a user with edge case handling."""
        # Validate user_id
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        # Validate client_id if provided
        if lead_in.client_id is not None:
            if lead_in.client_id <= 0:
                raise ValueError("Invalid client ID")
            LeadService._validate_client(db, lead_in.client_id, user_id)

        # Validate name is not empty
        if not lead_in.name or not lead_in.name.strip():
            raise ValueError("Lead name cannot be empty")

        # Validate status
        valid_statuses = ["new", "contacted", "qualified", "converted", "lost"]
        if lead_in.status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")

        try:
            lead_data = LeadService._map_metadata_to_extra_data(lead_in.model_dump())
            lead = Lead(**lead_data, user_id=user_id)
            db.add(lead)
            db.commit()
            db.refresh(lead)
            return lead
        except Exception as e:
            db.rollback()
            # Re-raise with context
            if "foreign key" in str(e).lower():
                raise ValueError("Referenced client does not exist") from e
            raise

    @staticmethod
    def capture(db: Session, lead_in: LeadCapture, user_id: int, source: str = "form") -> Lead:
        """Capture a lead from a public form or webhook with edge case handling."""
        # Validate user_id
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        # Validate name is not empty
        if not lead_in.name or not lead_in.name.strip():
            raise ValueError("Lead name cannot be empty")

        # Validate source
        if not source or not source.strip():
            source = "form"
        source = source.strip()[:100]  # Limit length

        # Normalize email if provided
        email = None
        if lead_in.email:
            email = lead_in.email.strip().lower()
            if not email:
                email = None

        # Normalize phone if provided
        phone = None
        if lead_in.phone:
            phone = lead_in.phone.strip()
            if not phone:
                phone = None

        # Normalize company if provided
        company = None
        if lead_in.company:
            company = lead_in.company.strip()
            if not company:
                company = None

        try:
            lead = Lead(
                name=lead_in.name.strip(),
                email=email,
                phone=phone,
                company=company,
                extra_data=lead_in.metadata,
                user_id=user_id,
                source=source,
                status="new",
            )
            db.add(lead)
            db.commit()  # Use commit for public endpoint to ensure data persistence
            db.refresh(lead)
            return lead
        except Exception as e:
            db.rollback()
            # Check for specific errors
            if "foreign key" in str(e).lower():
                raise ValueError("Invalid user ID") from e
            raise

    @staticmethod
    def update(db: Session, lead_id: int, lead_in: LeadUpdate, user_id: int) -> Lead:
        """Update a lead with edge case handling."""
        # Validate IDs
        if not lead_id or lead_id <= 0:
            raise ValueError("Invalid lead ID")
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        lead = LeadService.get_by_id(db, lead_id, user_id)
        if not lead:
            raise NotFoundError("Lead")

        # Check if lead is deleted
        if lead.is_deleted:
            raise NotFoundError("Lead")

        update_data = LeadService._map_metadata_to_extra_data(
            lead_in.model_dump(exclude_unset=True)
        )

        # Validate name if being updated
        if "name" in update_data:
            name = update_data["name"]
            if name is not None:
                name = name.strip()
                if not name:
                    raise ValueError("Lead name cannot be empty")
                if len(name) > 255:
                    raise ValueError("Lead name must be at most 255 characters")
                update_data["name"] = name

        # Validate status if being updated
        if "status" in update_data and update_data["status"] is not None:
            status = update_data["status"].strip().lower()
            valid_statuses = ["new", "contacted", "qualified", "converted", "lost"]
            if status not in valid_statuses:
                raise ValueError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
            update_data["status"] = status

        # Validate client if being updated
        if "client_id" in update_data and update_data["client_id"] is not None:
            if update_data["client_id"] <= 0:
                raise ValueError("Invalid client ID")
            LeadService._validate_client(db, update_data["client_id"], user_id)

        try:
            # Update fields dynamically
            for field, value in update_data.items():
                # Normalize string fields
                if isinstance(value, str):
                    value = value.strip() if value.strip() else None
                setattr(lead, field, value)

            db.commit()
            db.refresh(lead)
            return lead
        except Exception as e:
            db.rollback()
            if "foreign key" in str(e).lower():
                raise ValueError("Referenced client does not exist") from e
            raise

    @staticmethod
    def delete(db: Session, lead_id: int, user_id: int) -> None:
        """Soft delete a lead."""
        lead = LeadService.get_by_id(db, lead_id, user_id)
        if not lead:
            raise NotFoundError("Lead")

        lead.is_deleted = True
        lead.deleted_at = datetime.utcnow()
        db.commit()

    @staticmethod
    def _apply_date_filters(stmt: Any, start_date: date | None, end_date: date | None) -> Any:
        """Helper to apply date filters - optimized to use direct date comparison."""
        # Use direct datetime comparison instead of func.date() for better index usage
        if start_date:
            start_datetime = datetime.combine(start_date, datetime.min.time())
            stmt = stmt.where(Lead.created_at >= start_datetime)
        if end_date:
            end_datetime = datetime.combine(end_date, datetime.max.time())
            stmt = stmt.where(Lead.created_at <= end_datetime)
        return stmt

    @staticmethod
    def get_statistics(
        db: Session,
        user_id: int,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict:
        """Get aggregated statistics for leads with edge case handling."""
        # Validate user_id
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        # Validate date range
        if start_date and end_date and end_date < start_date:
            raise ValueError("End date must be after or equal to start date")

        # Prevent queries for dates too far in the past or future
        from datetime import date as date_type

        today = date_type.today()
        if start_date and (start_date < date_type(1900, 1, 1) or start_date > today):
            raise ValueError("Start date is invalid")
        if end_date and (end_date < date_type(1900, 1, 1) or end_date > today):
            raise ValueError("End date is invalid")

        base_filter = and_(Lead.user_id == user_id, Lead.is_deleted == False)  # noqa: E712  # type: ignore[arg-type]

        # Build base select statement
        base_stmt = select(Lead).where(base_filter)
        base_stmt = LeadService._apply_date_filters(base_stmt, start_date, end_date)

        # Count total - use subquery for efficiency
        total_stmt = select(func.count(Lead.id)).where(base_filter)  # type: ignore[arg-type]
        total_stmt = LeadService._apply_date_filters(total_stmt, start_date, end_date)
        total_leads = db.exec(total_stmt).one()

        # Count by status - optimized query
        status_stmt = (
            select(Lead.status, func.count(Lead.id))  # type: ignore[arg-type]
            .where(base_filter)  # type: ignore[arg-type]
            .group_by(Lead.status)
        )
        status_stmt = LeadService._apply_date_filters(status_stmt, start_date, end_date)
        status_counts = dict(db.exec(status_stmt).all())

        # Count by client - optimized with proper join
        from sqlalchemy import desc

        client_stmt = (
            select(Client.name, func.count(Lead.id))
            .select_from(Lead)
            .join(Client, Client.id == Lead.client_id)  # type: ignore[arg-type]
            .where(base_filter)
            .group_by(Client.name)
            .order_by(desc(func.count(Lead.id)))  # type: ignore[arg-type]
            .limit(10)
        )
        client_stmt = LeadService._apply_date_filters(client_stmt, start_date, end_date)
        client_counts = [
            {"name": name, "count": count} for name, count in db.exec(client_stmt).all()
        ]

        return {
            "total_leads": total_leads,
            "by_status": status_counts,
            "top_clients": client_counts,
        }
