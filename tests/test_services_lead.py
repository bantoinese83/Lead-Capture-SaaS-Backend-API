"""Tests for lead service - golden path and edge cases."""

from datetime import date

import pytest
from sqlmodel import Session

from app.core.exceptions import NotFoundError
from app.models.lead import Lead
from app.schemas.lead import LeadCapture, LeadCreate, LeadUpdate
from app.services.lead_service import LeadService


class TestLeadServiceGoldenPath:
    """Test lead service golden path scenarios."""

    def test_create_lead_success(self, db_session: Session, test_user, test_client):
        """Test successful lead creation."""
        lead_data = LeadCreate(
            name="New Lead",
            email="lead@example.com",
            phone="1234567890",
            company="Test Company",
            status="new",
            client_id=test_client.id,
        )
        lead = LeadService.create(db_session, lead_data, test_user.id)

        assert lead.id is not None
        assert lead.name == "New Lead"
        assert lead.email == "lead@example.com"
        assert lead.user_id == test_user.id
        assert lead.client_id == test_client.id

    def test_get_lead_by_id(self, db_session: Session, test_user, test_lead):
        """Test getting lead by ID."""
        lead = LeadService.get_by_id(db_session, test_lead.id, test_user.id)
        assert lead is not None
        assert lead.id == test_lead.id

    def test_get_all_leads(self, db_session: Session, test_user, test_lead):
        """Test getting all leads."""
        leads = LeadService.get_all(db_session, test_user.id)
        assert len(leads) >= 1
        assert any(lead.id == test_lead.id for lead in leads)

    def test_update_lead_success(self, db_session: Session, test_user, test_lead):
        """Test successful lead update."""
        update_data = LeadUpdate(name="Updated Lead", status="contacted")
        updated_lead = LeadService.update(db_session, test_lead.id, update_data, test_user.id)

        assert updated_lead.name == "Updated Lead"
        assert updated_lead.status == "contacted"

    def test_delete_lead_success(self, db_session: Session, test_user, test_lead):
        """Test successful lead deletion (soft delete)."""
        LeadService.delete(db_session, test_lead.id, test_user.id)

        # Lead should be soft deleted
        lead = db_session.get(Lead, test_lead.id)
        assert lead.is_deleted is True
        assert lead.deleted_at is not None

    def test_capture_lead_success(self, db_session: Session, test_user):
        """Test successful lead capture."""
        lead_data = LeadCapture(
            name="Captured Lead",
            email="captured@example.com",
            phone="9876543210",
        )
        lead = LeadService.capture(db_session, lead_data, test_user.id, source="form")

        assert lead.id is not None
        assert lead.name == "Captured Lead"
        assert lead.status == "new"
        assert lead.source == "form"

    def test_get_statistics(self, db_session: Session, test_user, test_lead):
        """Test getting lead statistics."""
        stats = LeadService.get_statistics(db_session, test_user.id)
        assert "total_leads" in stats
        assert "by_status" in stats
        assert "top_clients" in stats
        assert stats["total_leads"] >= 1


class TestLeadServiceEdgeCases:
    """Test lead service edge cases."""

    def test_create_lead_invalid_client_id(self, db_session: Session, test_user):
        """Test creating lead with invalid client_id raises error."""
        lead_data = LeadCreate(
            name="Test Lead",
            client_id=99999,  # Non-existent client
        )
        with pytest.raises(NotFoundError):
            LeadService.create(db_session, lead_data, test_user.id)

    def test_create_lead_other_user_client(self, db_session: Session, test_user, test_user2):
        """Test creating lead with client from another user raises error."""
        # Create client for user2
        from app.models.client import Client

        client2 = Client(
            name="User2 Client",
            user_id=test_user2.id,
        )
        db_session.add(client2)
        db_session.commit()
        db_session.refresh(client2)

        lead_data = LeadCreate(
            name="Test Lead",
            client_id=client2.id,
        )
        with pytest.raises(NotFoundError):
            LeadService.create(db_session, lead_data, test_user.id)

    def test_get_lead_other_user(self, db_session: Session, test_user, test_user2, test_lead):
        """Test getting lead from another user returns None."""
        lead = LeadService.get_by_id(db_session, test_lead.id, test_user2.id)
        assert lead is None

    def test_get_lead_not_found(self, db_session: Session, test_user):
        """Test getting non-existent lead returns None."""
        lead = LeadService.get_by_id(db_session, 99999, test_user.id)
        assert lead is None

    def test_get_lead_deleted(self, db_session: Session, test_user, test_lead):
        """Test getting deleted lead returns None."""
        test_lead.is_deleted = True
        db_session.commit()

        lead = LeadService.get_by_id(db_session, test_lead.id, test_user.id)
        assert lead is None

    def test_update_lead_not_found(self, db_session: Session, test_user):
        """Test updating non-existent lead raises error."""
        update_data = LeadUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            LeadService.update(db_session, 99999, update_data, test_user.id)

    def test_update_lead_other_user(self, db_session: Session, test_user2, test_lead):
        """Test updating lead from another user raises error."""
        update_data = LeadUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            LeadService.update(db_session, test_lead.id, update_data, test_user2.id)

    def test_update_lead_deleted(self, db_session: Session, test_user, test_lead):
        """Test updating deleted lead raises error."""
        test_lead.is_deleted = True
        db_session.commit()

        update_data = LeadUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            LeadService.update(db_session, test_lead.id, update_data, test_user.id)

    def test_delete_lead_not_found(self, db_session: Session, test_user):
        """Test deleting non-existent lead raises error."""
        with pytest.raises(NotFoundError):
            LeadService.delete(db_session, 99999, test_user.id)

    def test_delete_lead_other_user(self, db_session: Session, test_user2, test_lead):
        """Test deleting lead from another user raises error."""
        with pytest.raises(NotFoundError):
            LeadService.delete(db_session, test_lead.id, test_user2.id)

    def test_create_lead_empty_name(self, db_session: Session, test_user):
        """Test creating lead with empty name."""
        lead_data = LeadCreate(name="")
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            LeadService.create(db_session, lead_data, test_user.id)

    def test_create_lead_invalid_status(self, db_session: Session, test_user):
        """Test creating lead with invalid status."""
        lead_data = LeadCreate(
            name="Test Lead",
            status="invalid_status",
        )
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            LeadService.create(db_session, lead_data, test_user.id)

    def test_get_all_leads_with_filters(self, db_session: Session, test_user, test_lead):
        """Test getting leads with filters."""
        # Filter by status
        leads = LeadService.get_all(db_session, test_user.id, status="new")
        assert len(leads) >= 1

        # Filter by client
        leads = LeadService.get_all(db_session, test_user.id, client_id=test_lead.client_id)
        assert len(leads) >= 1

    def test_get_all_leads_date_range(self, db_session: Session, test_user):
        """Test getting leads with date range."""
        start_date = date(2024, 1, 1)
        end_date = date(2024, 12, 31)
        leads = LeadService.get_all(
            db_session, test_user.id, start_date=start_date, end_date=end_date
        )
        assert isinstance(leads, list)

    def test_get_all_leads_invalid_date_range(self, db_session: Session, test_user):
        """Test getting leads with invalid date range."""
        start_date = date(2024, 12, 31)
        end_date = date(2024, 1, 1)
        with pytest.raises(ValueError):
            LeadService.get_all(db_session, test_user.id, start_date=start_date, end_date=end_date)

    def test_get_all_leads_pagination(self, db_session: Session, test_user):
        """Test getting leads with pagination."""
        leads = LeadService.get_all(db_session, test_user.id, skip=0, limit=10)
        assert len(leads) <= 10

    def test_get_all_leads_negative_skip(self, db_session: Session, test_user):
        """Test getting leads with negative skip is handled."""
        leads = LeadService.get_all(db_session, test_user.id, skip=-1)
        # Should be handled (converted to 0)
        assert isinstance(leads, list)

    def test_get_all_leads_excessive_limit(self, db_session: Session, test_user):
        """Test getting leads with excessive limit is capped."""
        leads = LeadService.get_all(db_session, test_user.id, limit=10000)
        # Should be capped at 1000
        assert len(leads) <= 1000

    def test_update_lead_invalid_client(self, db_session: Session, test_user, test_lead):
        """Test updating lead with invalid client_id."""
        update_data = LeadUpdate(client_id=99999)
        with pytest.raises(NotFoundError):
            LeadService.update(db_session, test_lead.id, update_data, test_user.id)

    def test_update_lead_invalid_status(self, db_session: Session, test_user, test_lead):
        """Test updating lead with invalid status."""
        update_data = LeadUpdate(status="invalid_status")
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            LeadService.update(db_session, test_lead.id, update_data, test_user.id)

    def test_capture_lead_invalid_user_id(self, db_session: Session):
        """Test capturing lead with invalid user_id."""
        lead_data = LeadCapture(name="Test Lead")
        with pytest.raises(ValueError):
            LeadService.capture(db_session, lead_data, 0, source="form")

    def test_capture_lead_empty_name(self, db_session: Session, test_user):
        """Test capturing lead with empty name."""
        lead_data = LeadCapture(name="")
        # Should fail validation
        with pytest.raises(Exception):  # Pydantic validation error
            LeadService.capture(db_session, lead_data, test_user.id)

    def test_get_statistics_date_range(self, db_session: Session, test_user):
        """Test getting statistics with date range."""
        start_date = date(2024, 1, 1)
        end_date = date(2024, 12, 31)
        stats = LeadService.get_statistics(
            db_session, test_user.id, start_date=start_date, end_date=end_date
        )
        assert "total_leads" in stats

    def test_get_statistics_invalid_date_range(self, db_session: Session, test_user):
        """Test getting statistics with invalid date range."""
        start_date = date(2024, 12, 31)
        end_date = date(2024, 1, 1)
        with pytest.raises(ValueError):
            LeadService.get_statistics(
                db_session, test_user.id, start_date=start_date, end_date=end_date
            )

    def test_get_statistics_invalid_user_id(self, db_session: Session):
        """Test getting statistics with invalid user_id."""
        with pytest.raises(ValueError):
            LeadService.get_statistics(db_session, 0)
