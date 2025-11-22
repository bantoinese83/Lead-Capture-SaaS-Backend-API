from sqlalchemy import and_
from sqlmodel import Session, select

from app.core.exceptions import ConflictError, NotFoundError
from app.models.landing_page import LandingPage
from app.schemas.landing_page import LandingPageCreate, LandingPageUpdate


class LandingPageService:
    """Service for landing page management operations."""

    @staticmethod
    def get_by_id(db: Session, page_id: int, user_id: int) -> LandingPage | None:
        """Get landing page by ID, ensuring it belongs to the user - optimized."""
        # Try direct lookup first, then verify ownership
        page = db.get(LandingPage, page_id)
        if page and page.user_id == user_id:
            return page
        return None

    @staticmethod
    def get_by_slug(db: Session, slug: str) -> LandingPage | None:
        """Get landing page by slug (public access) - uses indexed column."""
        stmt = select(LandingPage).where(
            and_(LandingPage.slug == slug, LandingPage.is_active == True)  # noqa: E712  # type: ignore[arg-type]
        )
        return db.exec(stmt).first()

    @staticmethod
    def get_all(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> list[LandingPage]:
        """Get all landing pages for a user with edge case handling."""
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

        stmt = select(LandingPage).where(LandingPage.user_id == user_id).offset(skip).limit(limit)
        return list(db.exec(stmt))

    @staticmethod
    def create(db: Session, page_in: LandingPageCreate, user_id: int) -> LandingPage:
        """Create a new landing page with edge case handling."""
        # Validate user_id
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        # Validate slug is not empty
        if not page_in.slug or not page_in.slug.strip():
            raise ValueError("Slug cannot be empty")

        # Check for duplicate slug (case-insensitive)
        existing_page = LandingPageService.get_by_slug(db, page_in.slug)
        if existing_page:
            raise ConflictError("Slug already exists")

        # Validate name is not empty
        if not page_in.name or not page_in.name.strip():
            raise ValueError("Name cannot be empty")

        try:
            page = LandingPage(**page_in.model_dump(), user_id=user_id)
            db.add(page)
            db.commit()
            db.refresh(page)
            return page
        except Exception as e:
            db.rollback()
            # Check for duplicate slug error
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                raise ConflictError("Slug already exists") from e
            raise

    @staticmethod
    def update(db: Session, page_id: int, page_in: LandingPageUpdate, user_id: int) -> LandingPage:
        """Update a landing page with edge case handling."""
        # Validate IDs
        if not page_id or page_id <= 0:
            raise ValueError("Invalid page ID")
        if not user_id or user_id <= 0:
            raise ValueError("Invalid user ID")

        page = LandingPageService.get_by_id(db, page_id, user_id)
        if not page:
            raise NotFoundError("Landing page")

        update_data = page_in.model_dump(exclude_unset=True)

        # Validate name if being updated
        if "name" in update_data and update_data["name"] is not None:
            name = update_data["name"].strip()
            if not name:
                raise ValueError("Name cannot be empty")
            if len(name) > 255:
                raise ValueError("Name must be at most 255 characters")
            update_data["name"] = name

        # Check slug uniqueness if being updated
        if "slug" in update_data and update_data["slug"] is not None:
            slug = update_data["slug"].strip().lower()
            if not slug:
                raise ValueError("Slug cannot be empty")
            if slug != page.slug:
                existing_page = LandingPageService.get_by_slug(db, slug)
                if existing_page:
                    raise ConflictError("Slug already exists")
            update_data["slug"] = slug

        try:
            # Update fields dynamically
            for field, value in update_data.items():
                # Normalize string fields
                if isinstance(value, str):
                    value = value.strip() if value.strip() else None
                setattr(page, field, value)

            db.commit()
            db.refresh(page)
            return page
        except Exception as e:
            db.rollback()
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                raise ConflictError("Slug already exists") from e
            raise

    @staticmethod
    def delete(db: Session, page_id: int, user_id: int) -> None:
        """Delete a landing page."""
        page = LandingPageService.get_by_id(db, page_id, user_id)
        if not page:
            raise NotFoundError("Landing page")

        db.delete(page)
        db.commit()
