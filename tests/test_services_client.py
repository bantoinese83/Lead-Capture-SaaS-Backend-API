"""Tests for client service - golden path and edge cases."""

import pytest
from sqlmodel import Session

from app.core.exceptions import NotFoundError
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate
from app.services.client_service import ClientService


class TestClientServiceGoldenPath:
    """Test client service golden path scenarios."""

    def test_create_client_success(self, db_session: Session, test_user):
        """Test successful client creation."""
        client_data = ClientCreate(
            name="New Client",
            email="client@example.com",
            phone="1234567890",
            status="active",
        )
        client = ClientService.create(db_session, client_data, test_user.id)

        assert client.id is not None
        assert client.name == "New Client"
        assert client.user_id == test_user.id

    def test_get_client_by_id(self, db_session: Session, test_user, test_client):
        """Test getting client by ID."""
        client = ClientService.get_by_id(db_session, test_client.id, test_user.id)
        assert client is not None
        assert client.id == test_client.id

    def test_get_all_clients(self, db_session: Session, test_user, test_client):
        """Test getting all clients."""
        clients = ClientService.get_all(db_session, test_user.id)
        assert len(clients) >= 1
        assert any(c.id == test_client.id for c in clients)

    def test_update_client_success(self, db_session: Session, test_user, test_client):
        """Test successful client update."""
        update_data = ClientUpdate(name="Updated Client")
        updated_client = ClientService.update(db_session, test_client.id, update_data, test_user.id)

        assert updated_client.name == "Updated Client"

    def test_delete_client_success(self, db_session: Session, test_user, test_client):
        """Test successful client deletion (soft delete)."""
        ClientService.delete(db_session, test_client.id, test_user.id)

        # Client should be soft deleted
        client = db_session.get(Client, test_client.id)
        assert client.is_deleted is True
        assert client.deleted_at is not None

    def test_get_client_leads(self, db_session: Session, test_user, test_client, test_lead):
        """Test getting leads for a client."""
        leads = ClientService.get_leads(db_session, test_client.id, test_user.id)
        assert len(leads) >= 1
        assert any(lead.id == test_lead.id for lead in leads)


class TestClientServiceEdgeCases:
    """Test client service edge cases."""

    def test_get_client_other_user(self, db_session: Session, test_user, test_user2, test_client):
        """Test getting client from another user returns None."""
        client = ClientService.get_by_id(db_session, test_client.id, test_user2.id)
        assert client is None

    def test_get_client_not_found(self, db_session: Session, test_user):
        """Test getting non-existent client returns None."""
        client = ClientService.get_by_id(db_session, 99999, test_user.id)
        assert client is None

    def test_get_client_deleted(self, db_session: Session, test_user, test_client):
        """Test getting deleted client returns None."""
        test_client.is_deleted = True
        db_session.commit()

        client = ClientService.get_by_id(db_session, test_client.id, test_user.id)
        assert client is None

    def test_update_client_not_found(self, db_session: Session, test_user):
        """Test updating non-existent client raises error."""
        update_data = ClientUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            ClientService.update(db_session, 99999, update_data, test_user.id)

    def test_update_client_other_user(self, db_session: Session, test_user2, test_client):
        """Test updating client from another user raises error."""
        update_data = ClientUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            ClientService.update(db_session, test_client.id, update_data, test_user2.id)

    def test_update_client_deleted(self, db_session: Session, test_user, test_client):
        """Test updating deleted client raises error."""
        test_client.is_deleted = True
        db_session.commit()

        update_data = ClientUpdate(name="Updated")
        with pytest.raises(NotFoundError):
            ClientService.update(db_session, test_client.id, update_data, test_user.id)

    def test_delete_client_not_found(self, db_session: Session, test_user):
        """Test deleting non-existent client raises error."""
        with pytest.raises(NotFoundError):
            ClientService.delete(db_session, 99999, test_user.id)

    def test_delete_client_other_user(self, db_session: Session, test_user2, test_client):
        """Test deleting client from another user raises error."""
        with pytest.raises(NotFoundError):
            ClientService.delete(db_session, test_client.id, test_user2.id)

    def test_create_client_empty_name(self, db_session: Session, test_user):
        """Test creating client with empty name."""
        client_data = ClientCreate(name="")
        with pytest.raises(ValueError):
            ClientService.create(db_session, client_data, test_user.id)

    def test_create_client_invalid_user_id(self, db_session: Session):
        """Test creating client with invalid user_id."""
        client_data = ClientCreate(name="Test Client")
        with pytest.raises(ValueError):
            ClientService.create(db_session, client_data, 0)

    def test_get_all_clients_pagination(self, db_session: Session, test_user):
        """Test getting clients with pagination."""
        clients = ClientService.get_all(db_session, test_user.id, skip=0, limit=10)
        assert len(clients) <= 10

    def test_get_all_clients_negative_skip(self, db_session: Session, test_user):
        """Test getting clients with negative skip is handled."""
        clients = ClientService.get_all(db_session, test_user.id, skip=-1)
        # Should be handled (converted to 0)
        assert isinstance(clients, list)

    def test_get_all_clients_excessive_limit(self, db_session: Session, test_user):
        """Test getting clients with excessive limit is capped."""
        clients = ClientService.get_all(db_session, test_user.id, limit=10000)
        # Should be capped at 1000
        assert len(clients) <= 1000

    def test_get_client_leads_invalid_client(self, db_session: Session, test_user):
        """Test getting leads for invalid client raises error."""
        with pytest.raises(NotFoundError):
            ClientService.get_leads(db_session, 99999, test_user.id)

    def test_get_client_leads_other_user(self, db_session: Session, test_user2, test_client):
        """Test getting leads for client from another user raises error."""
        with pytest.raises(NotFoundError):
            ClientService.get_leads(db_session, test_client.id, test_user2.id)

    def test_update_client_empty_name(self, db_session: Session, test_user, test_client):
        """Test updating client with empty name."""
        update_data = ClientUpdate(name="")
        with pytest.raises(ValueError):
            ClientService.update(db_session, test_client.id, update_data, test_user.id)

    def test_update_client_invalid_user_id(self, db_session: Session, test_client):
        """Test updating client with invalid user_id."""
        update_data = ClientUpdate(name="Updated")
        with pytest.raises(ValueError):
            ClientService.update(db_session, test_client.id, update_data, 0)
