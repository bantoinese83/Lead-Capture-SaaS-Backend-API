"""Tests for service helper methods."""

from datetime import date

import pytest
from sqlmodel import Session

from app.models.client import Client
from app.services.client_service import ClientService
from app.services.lead_service import LeadService


class TestLeadServiceHelpers:
    """Test LeadService helper methods."""

    def test_get_active_filter(self, db_session: Session, test_user):
        """Test _get_active_filter helper."""
        filter_expr = LeadService._get_active_filter(test_user.id)
        assert filter_expr is not None

    def test_validate_client_success(self, db_session: Session, test_user, test_client):
        """Test _validate_client with valid client."""
        # Should not raise
        LeadService._validate_client(db_session, test_client.id, test_user.id)

    def test_validate_client_not_found(self, db_session: Session, test_user):
        """Test _validate_client with non-existent client."""
        from app.core.exceptions import NotFoundError

        with pytest.raises(NotFoundError):
            LeadService._validate_client(db_session, 99999, test_user.id)

    def test_validate_client_other_user(self, db_session: Session, test_user, test_user2):
        """Test _validate_client with client from another user."""
        from app.core.exceptions import NotFoundError

        # Create client for user2
        client2 = Client(
            name="User2 Client",
            user_id=test_user2.id,
        )
        db_session.add(client2)
        db_session.commit()
        db_session.refresh(client2)

        with pytest.raises(NotFoundError):
            LeadService._validate_client(db_session, client2.id, test_user.id)

    def test_map_metadata_to_extra_data(self):
        """Test _map_metadata_to_extra_data helper."""
        data = {"name": "Test", "metadata": {"key": "value"}}
        result = LeadService._map_metadata_to_extra_data(data)
        assert "extra_data" in result
        assert "metadata" not in result
        assert result["extra_data"] == {"key": "value"}

    def test_map_metadata_no_metadata(self):
        """Test _map_metadata_to_extra_data without metadata."""
        data = {"name": "Test"}
        result = LeadService._map_metadata_to_extra_data(data)
        assert result == data

    def test_apply_date_filters_start_date(self, db_session: Session, test_user):
        """Test _apply_date_filters with start_date."""
        stmt = LeadService.get_all(db_session, test_user.id)
        start_date = date(2024, 1, 1)
        filtered = LeadService._apply_date_filters(stmt, start_date, None)
        assert filtered is not None

    def test_apply_date_filters_end_date(self, db_session: Session, test_user):
        """Test _apply_date_filters with end_date."""
        stmt = LeadService.get_all(db_session, test_user.id)
        end_date = date(2024, 12, 31)
        filtered = LeadService._apply_date_filters(stmt, None, end_date)
        assert filtered is not None

    def test_apply_date_filters_both(self, db_session: Session, test_user):
        """Test _apply_date_filters with both dates."""
        stmt = LeadService.get_all(db_session, test_user.id)
        start_date = date(2024, 1, 1)
        end_date = date(2024, 12, 31)
        filtered = LeadService._apply_date_filters(stmt, start_date, end_date)
        assert filtered is not None

    def test_apply_date_filters_none(self, db_session: Session, test_user):
        """Test _apply_date_filters with no dates."""
        stmt = LeadService.get_all(db_session, test_user.id)
        filtered = LeadService._apply_date_filters(stmt, None, None)
        assert filtered is not None


class TestClientServiceHelpers:
    """Test ClientService helper methods."""

    def test_get_active_filter(self, db_session: Session, test_user):
        """Test _get_active_filter helper."""
        filter_expr = ClientService._get_active_filter(test_user.id)
        assert filter_expr is not None
