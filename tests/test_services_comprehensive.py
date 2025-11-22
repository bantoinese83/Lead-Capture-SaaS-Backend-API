"""Comprehensive tests for all service methods to achieve 100% coverage."""

from datetime import date

import pytest
from sqlmodel import Session

from app.core.exceptions import ConflictError
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate
from app.schemas.landing_page import LandingPageCreate, LandingPageUpdate
from app.schemas.lead import LeadCapture, LeadCreate, LeadUpdate
from app.schemas.user import UserCreate, UserUpdate
from app.services.client_service import ClientService
from app.services.landing_page_service import LandingPageService
from app.services.lead_service import LeadService
from app.services.user_service import UserService


class TestLeadServiceComprehensive:
    """Comprehensive tests for LeadService to achieve 100% coverage."""

    def test_get_all_leads_with_all_filters(
        self, db_session: Session, test_user, test_client, test_lead
    ):
        """Test get_all with all filters applied."""
        leads = LeadService.get_all(
            db_session,
            test_user.id,
            skip=0,
            limit=10,
            client_id=test_client.id,
            status="new",
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
        )
        assert isinstance(leads, list)

    def test_get_all_leads_no_filters(self, db_session: Session, test_user):
        """Test get_all with no filters."""
        leads = LeadService.get_all(db_session, test_user.id)
        assert isinstance(leads, list)

    def test_create_lead_without_client(self, db_session: Session, test_user):
        """Test creating lead without client_id."""
        lead_data = LeadCreate(
            name="No Client Lead",
            email="lead@example.com",
        )
        lead = LeadService.create(db_session, lead_data, test_user.id)
        assert lead.id is not None
        assert lead.client_id is None

    def test_create_lead_with_metadata(self, db_session: Session, test_user):
        """Test creating lead with metadata."""
        lead_data = LeadCreate(
            name="Lead with Metadata",
            metadata={"source": "website", "campaign": "summer2024"},
        )
        lead = LeadService.create(db_session, lead_data, test_user.id)
        assert lead.extra_data == {"source": "website", "campaign": "summer2024"}

    def test_capture_lead_with_all_fields(self, db_session: Session, test_user):
        """Test capture with all fields populated."""
        lead_data = LeadCapture(
            name="Full Lead",
            email="full@example.com",
            phone="1234567890",
            company="Full Company",
            metadata={"key": "value"},
        )
        lead = LeadService.capture(db_session, lead_data, test_user.id, source="webhook")
        assert lead.name == "Full Lead"
        assert lead.email == "full@example.com"
        assert lead.source == "webhook"

    def test_capture_lead_empty_source(self, db_session: Session, test_user):
        """Test capture with empty source defaults to form."""
        lead_data = LeadCapture(name="Test Lead")
        lead = LeadService.capture(db_session, lead_data, test_user.id, source="")
        assert lead.source == "form"

    def test_capture_lead_long_source(self, db_session: Session, test_user):
        """Test capture with very long source is truncated."""
        lead_data = LeadCapture(name="Test Lead")
        long_source = "a" * 200
        lead = LeadService.capture(db_session, lead_data, test_user.id, source=long_source)
        assert len(lead.source) <= 100

    def test_update_lead_all_fields(self, db_session: Session, test_user, test_lead):
        """Test updating lead with all fields."""
        update_data = LeadUpdate(
            name="Updated Name",
            email="updated@example.com",
            phone="9999999999",
            company="Updated Company",
            status="contacted",
            notes="Updated notes",
            metadata={"new": "data"},
        )
        updated = LeadService.update(db_session, test_lead.id, update_data, test_user.id)
        assert updated.name == "Updated Name"
        assert updated.status == "contacted"

    def test_update_lead_empty_update(self, db_session: Session, test_user, test_lead):
        """Test updating lead with empty update data."""
        update_data = LeadUpdate()
        updated = LeadService.update(db_session, test_lead.id, update_data, test_user.id)
        assert updated.id == test_lead.id

    def test_update_lead_whitespace_name(self, db_session: Session, test_user, test_lead):
        """Test updating lead with whitespace-only name."""
        update_data = LeadUpdate(name="   ")
        with pytest.raises(ValueError):
            LeadService.update(db_session, test_lead.id, update_data, test_user.id)

    def test_update_lead_long_name(self, db_session: Session, test_user, test_lead):
        """Test updating lead with too long name."""
        update_data = LeadUpdate(name="a" * 300)
        with pytest.raises(ValueError):
            LeadService.update(db_session, test_lead.id, update_data, test_user.id)

    def test_update_lead_remove_client(self, db_session: Session, test_user, test_lead):
        """Test updating lead to remove client_id."""
        update_data = LeadUpdate(client_id=None)
        updated = LeadService.update(db_session, test_lead.id, update_data, test_user.id)
        assert updated.client_id is None

    def test_get_statistics_no_leads(self, db_session: Session, test_user2):
        """Test statistics with no leads."""
        stats = LeadService.get_statistics(db_session, test_user2.id)
        assert stats["total_leads"] == 0
        assert stats["by_status"] == {}
        assert stats["top_clients"] == []

    def test_get_statistics_with_leads(self, db_session: Session, test_user, test_lead):
        """Test statistics with leads."""
        stats = LeadService.get_statistics(db_session, test_user.id)
        assert stats["total_leads"] >= 1

    def test_get_statistics_invalid_start_date(self, db_session: Session, test_user):
        """Test statistics with invalid start date."""
        with pytest.raises(ValueError):
            LeadService.get_statistics(db_session, test_user.id, start_date=date(1800, 1, 1))

    def test_get_statistics_future_date(self, db_session: Session, test_user):
        """Test statistics with future date."""
        from datetime import timedelta

        future_date = date.today() + timedelta(days=1)
        with pytest.raises(ValueError):
            LeadService.get_statistics(db_session, test_user.id, start_date=future_date)


class TestClientServiceComprehensive:
    """Comprehensive tests for ClientService to achieve 100% coverage."""

    def test_create_client_all_fields(self, db_session: Session, test_user):
        """Test creating client with all fields."""
        client_data = ClientCreate(
            name="Full Client",
            email="client@example.com",
            phone="1234567890",
            status="active",
            notes="Some notes",
        )
        client = ClientService.create(db_session, client_data, test_user.id)
        assert client.name == "Full Client"
        assert client.email == "client@example.com"

    def test_update_client_all_fields(self, db_session: Session, test_user, test_client):
        """Test updating client with all fields."""
        update_data = ClientUpdate(
            name="Updated Client",
            email="updated@example.com",
            phone="9999999999",
            status="inactive",
            notes="Updated notes",
        )
        updated = ClientService.update(db_session, test_client.id, update_data, test_user.id)
        assert updated.name == "Updated Client"
        assert updated.status == "inactive"

    def test_update_client_whitespace_name(self, db_session: Session, test_user, test_client):
        """Test updating client with whitespace-only name."""
        update_data = ClientUpdate(name="   ")
        with pytest.raises(ValueError):
            ClientService.update(db_session, test_client.id, update_data, test_user.id)

    def test_get_leads_empty(self, db_session: Session, test_user):
        """Test getting leads for client with no leads."""
        client = Client(
            name="Empty Client",
            user_id=test_user.id,
        )
        db_session.add(client)
        db_session.commit()
        db_session.refresh(client)

        leads = ClientService.get_leads(db_session, client.id, test_user.id)
        assert leads == []


class TestLandingPageServiceComprehensive:
    """Comprehensive tests for LandingPageService to achieve 100% coverage."""

    def test_create_landing_page_all_fields(self, db_session: Session, test_user):
        """Test creating landing page with all fields."""
        page_data = LandingPageCreate(
            name="Full Page",
            slug="full-page",
            title="Full Landing Page",
            description="A full description",
            form_config={"fields": ["name", "email"]},
            styling={"color": "blue"},
            is_active=True,
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)
        assert page.name == "Full Page"
        assert page.form_config == {"fields": ["name", "email"]}

    def test_update_landing_page_all_fields(self, db_session: Session, test_user):
        """Test updating landing page with all fields."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        update_data = LandingPageUpdate(
            name="Updated Page",
            slug="updated-page",
            title="Updated Title",
            description="Updated description",
            form_config={"new": "config"},
            styling={"new": "style"},
            is_active=False,
        )
        updated = LandingPageService.update(db_session, page.id, update_data, test_user.id)
        assert updated.name == "Updated Page"
        assert updated.is_active is False

    def test_update_landing_page_same_slug(self, db_session: Session, test_user):
        """Test updating landing page with same slug."""
        page_data = LandingPageCreate(
            name="Test Page",
            slug="test-page",
        )
        page = LandingPageService.create(db_session, page_data, test_user.id)

        update_data = LandingPageUpdate(slug="test-page")  # Same slug
        updated = LandingPageService.update(db_session, page.id, update_data, test_user.id)
        assert updated.slug == "test-page"

    def test_get_by_slug_not_found(self, db_session: Session):
        """Test get_by_slug with non-existent slug."""
        page = LandingPageService.get_by_slug(db_session, "nonexistent-slug")
        assert page is None


class TestUserServiceComprehensive:
    """Comprehensive tests for UserService to achieve 100% coverage."""

    def test_update_user_all_fields(self, db_session: Session, test_user):
        """Test updating user with all fields."""
        update_data = UserUpdate(
            email="updated@example.com",
            full_name="Updated Name",
            password="newpass123",
        )
        updated = UserService.update(db_session, test_user.id, update_data)
        assert updated.email == "updated@example.com"
        assert updated.full_name == "Updated Name"

    def test_update_user_email_only(self, db_session: Session, test_user):
        """Test updating user email only."""
        update_data = UserUpdate(email="newemail@example.com")
        updated = UserService.update(db_session, test_user.id, update_data)
        assert updated.email == "newemail@example.com"

    def test_update_user_full_name_only(self, db_session: Session, test_user):
        """Test updating user full_name only."""
        update_data = UserUpdate(full_name="New Name")
        updated = UserService.update(db_session, test_user.id, update_data)
        assert updated.full_name == "New Name"

    def test_update_user_password_only(self, db_session: Session, test_user):
        """Test updating user password only."""
        update_data = UserUpdate(password="newpass123")
        UserService.update(db_session, test_user.id, update_data)
        # Verify new password works
        authenticated = UserService.authenticate(db_session, test_user.email, "newpass123")
        assert authenticated is not None

    def test_create_user_duplicate_email_different_case(self, db_session: Session, test_user):
        """Test creating user with duplicate email (different case)."""
        user_data = UserCreate(
            email=test_user.email.upper(),
            password="password123",
            full_name="Duplicate User",
        )
        with pytest.raises(ConflictError):
            UserService.create(db_session, user_data)
