"""Tests for landing page service - golden path and edge cases."""

import pytest
from sqlmodel import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.landing_page import LandingPage
from app.schemas.landing_page import LandingPageCreate, LandingPageUpdate
from app.services.landing_page_service import LandingPageService


class TestLandingPageServiceGoldenPath:
    """Test landing page service golden path scenarios."""

    def test_create_landing_page_success(self, db_session: Session, test_user):
        """Test successful landing page creation."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
            title="Test Landing Page",
            description="A test landing page",
            is_active=True,
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        assert page.id is not None
        assert page.name == "Test Page"
        assert page.slug == "test-page"
        assert page.user_id == test_user.id

    def test_get_landing_page_by_id(self, db_session: Session, test_user):
        """Test getting landing page by ID."""
        # Create a page first
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        # Get it
        retrieved = LandingPageService.get_by_id(db_session, page.id, test_user.id)
        assert retrieved is not None
        assert retrieved.id == page.id

    def test_get_landing_page_by_slug(self, db_session: Session, test_user):
        """Test getting landing page by slug."""
        # Create a page first
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
            is_active=True,
        )
        LandingPageService.create(db_session, page_data, test_user.id)

        # Get it by slug
        retrieved = LandingPageService.get_by_slug(db_session, "test-page")
        assert retrieved is not None
        assert retrieved.slug == "test-page"

    def test_get_all_landing_pages(self, db_session: Session, test_user):
        """Test getting all landing pages."""
        # Create a page first
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        LandingPageService.create(db_session, page_data, test_user.id)

        pages = LandingPageService.get_all(db_session, test_user.id)
        assert len(pages) >= 1

    def test_update_landing_page_success(self, db_session: Session, test_user):
        """Test successful landing page update."""
        # Create a page first
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        # Update it
        update_data = LandingPageUpdate(name="Updated Page")
        updated = LandingPageService.update(db_session, page.id, update_data, test_user.id)

        assert updated.name == "Updated Page"

    def test_delete_landing_page_success(self, db_session: Session, test_user):
        """Test successful landing page deletion."""
        # Create a page first
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        # Delete it
        LandingPageService.delete(db_session, page.id, test_user.id)

        # Verify it's deleted
        retrieved = db_session.get(LandingPage, page.id)
        assert retrieved is None  # Hard delete


class TestLandingPageServiceEdgeCases:
    """Test landing page service edge cases."""

    def test_create_duplicate_slug_raises(self, db_session: Session, test_user):
        """Test creating page with duplicate slug raises error."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        LandingPageService.create(db_session, page_data, test_user.id)

        # Try to create another with same slug
        page_data2 = LandingPageCreate(
            name="Another Page",
            slug="test-page",
        )
        with pytest.raises(ConflictError):
            LandingPageService.create(db_session, page_data2, test_user.id)

    def test_create_empty_slug_raises(self, db_session: Session, test_user):
        """Test creating page with empty slug."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="",
        )
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            LandingPageService.create(db_session, page_data, test_user.id)

    def test_create_invalid_slug_raises(self, db_session: Session, test_user):
        """Test creating page with invalid slug format."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test page!",  # Invalid characters
        )
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            LandingPageService.create(db_session, page_data, test_user.id)

    def test_get_landing_page_other_user(self, db_session: Session, test_user, test_user2):
        """Test getting page from another user returns None."""
        # Create page for user1
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        # Try to get it as user2
        retrieved = LandingPageService.get_by_id(db_session, page.id, test_user2.id)
        assert retrieved is None

    def test_get_landing_page_not_found(self, db_session: Session, test_user):
        """Test getting non-existent page returns None."""
        retrieved = LandingPageService.get_by_id(db_session, 99999, test_user.id)
        assert retrieved is None

    def test_get_landing_page_by_slug_inactive(self, db_session: Session, test_user):
        """Test getting inactive page by slug returns None."""
        # Create inactive page
        page_data = LandingPageCreate(
            name="Test Page",
            slug="inactive-page",
            is_active=False,
        )
        LandingPageService.create(db_session, page_data, test_user.id)

        # Try to get it by slug (should not find inactive)
        retrieved = LandingPageService.get_by_slug(db_session, "inactive-page")
        assert retrieved is None

    def test_update_landing_page_not_found(self, db_session: Session, test_user):
        """Test updating non-existent page raises error."""
        update_data = LandingPageUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            LandingPageService.update(db_session, 99999, update_data, test_user.id)

    def test_update_landing_page_other_user(self, db_session: Session, test_user, test_user2):
        """Test updating page from another user raises error."""
        # Create page for user1
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        # Try to update as user2
        update_data = LandingPageUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            LandingPageService.update(db_session, page.id, update_data, test_user2.id)

    def test_update_duplicate_slug_raises(self, db_session: Session, test_user):
        """Test updating page with duplicate slug raises error."""
        # Create two pages
        page_data1 = LandingPageCreate(
            name="Page 1",
            slug="page-1",
        )
        LandingPageService.create(db_session, page_data1, test_user.id)

        page_data2 = LandingPageCreate(
            name="Page 2",
            slug="page-2",
        )
        page2 = LandingPageService.create(db_session, page_data2, test_user.id)

        # Try to update page2 with page1's slug
        update_data = LandingPageUpdate(slug="page-1")
        with pytest.raises(ConflictError):
            LandingPageService.update(db_session, page2.id, update_data, test_user.id)

    def test_delete_landing_page_not_found(self, db_session: Session, test_user):
        """Test deleting non-existent page raises error."""
        with pytest.raises(NotFoundError):
            LandingPageService.delete(db_session, 99999, test_user.id)

    def test_delete_landing_page_other_user(self, db_session: Session, test_user, test_user2):
        """Test deleting page from another user raises error."""
        # Create page for user1
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        # Try to delete as user2
        with pytest.raises(NotFoundError):
            LandingPageService.delete(db_session, page.id, test_user2.id)

    def test_create_landing_page_invalid_user_id(self, db_session: Session):
        """Test creating page with invalid user_id."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        with pytest.raises(ValueError):
            LandingPageService.create(db_session, page_data, 0)

    def test_get_all_landing_pages_pagination(self, db_session: Session, test_user):
        """Test getting pages with pagination."""
        pages = LandingPageService.get_all(db_session, test_user.id, skip=0, limit=10)
        assert len(pages) <= 10

    def test_get_all_landing_pages_negative_skip(self, db_session: Session, test_user):
        """Test getting pages with negative skip is handled."""
        pages = LandingPageService.get_all(db_session, test_user.id, skip=-1)
        # Should be handled (converted to 0)
        assert isinstance(pages, list)
