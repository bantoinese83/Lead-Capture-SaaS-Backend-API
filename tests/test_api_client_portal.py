"""Tests for client portal API (token-based authentication)."""

from fastapi import status

from app.models.lead import Lead
from app.services.client_service import ClientService


class TestClientTokenGeneration:
    """Test client API token generation."""

    def test_generate_token_success(self, client, auth_headers, test_client):
        """Test successful token generation."""
        response = client.post(
            f"/api/v1/clients/{test_client.id}/generate-token",
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK
        assert "api_token" in response.json()
        assert len(response.json()["api_token"]) > 0

    def test_generate_token_updates_client(self, client, auth_headers, db_session, test_client):
        """Test that generating token updates the client record."""
        response = client.post(
            f"/api/v1/clients/{test_client.id}/generate-token",
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_200_OK

        db_session.refresh(test_client)
        assert test_client.api_token is not None
        assert test_client.api_token == response.json()["api_token"]

    def test_generate_token_other_user_client(self, client, auth_headers_user2, test_client):
        """Test that user cannot generate token for another user's client."""
        response = client.post(
            f"/api/v1/clients/{test_client.id}/generate-token",
            headers=auth_headers_user2,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_generate_token_nonexistent_client(self, client, auth_headers):
        """Test generating token for non-existent client."""
        response = client.post(
            "/api/v1/clients/99999/generate-token",
            headers=auth_headers,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_generate_token_unauthorized(self, client, test_client):
        """Test generating token without authentication."""
        response = client.post(
            f"/api/v1/clients/{test_client.id}/generate-token",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestClientPortalAccess:
    """Test client portal API access with tokens."""

    def test_get_client_leads_success(self, client, db_session, test_client, test_lead):
        """Test successful retrieval of client's leads via API token."""
        # Generate token
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )
        db_session.refresh(test_client)

        # Access client portal
        response = client.get(
            "/api/v1/client-portal/leads",
            headers={"Authorization": f"Bearer {api_token}"},
        )
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.json(), list)
        assert len(response.json()) > 0
        assert response.json()[0]["id"] == test_lead.id

    def test_get_client_leads_empty(self, client, db_session, test_client):
        """Test getting leads when client has no leads."""
        # Generate token
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )

        # Access client portal
        response = client.get(
            "/api/v1/client-portal/leads",
            headers={"Authorization": f"Bearer {api_token}"},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_get_client_leads_with_pagination(self, client, db_session, test_client, test_user):
        """Test getting client leads with pagination."""
        # Create multiple leads
        for i in range(5):
            lead = Lead(
                name=f"Lead {i}",
                email=f"lead{i}@example.com",
                status="new",
                user_id=test_user.id,
                client_id=test_client.id,
            )
            db_session.add(lead)
        db_session.commit()

        # Generate token
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )

        # Access with pagination
        response = client.get(
            "/api/v1/client-portal/leads?skip=0&limit=3",
            headers={"Authorization": f"Bearer {api_token}"},
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) <= 3

    def test_get_client_leads_invalid_token(self, client):
        """Test accessing client portal with invalid token."""
        response = client.get(
            "/api/v1/client-portal/leads",
            headers={"Authorization": "Bearer invalid-token-12345"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid or inactive API token" in response.json()["detail"]

    def test_get_client_leads_missing_token(self, client):
        """Test accessing client portal without token."""
        response = client.get("/api/v1/client-portal/leads")
        # FastAPI returns 403 for missing auth, 401 is also acceptable
        assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)

    def test_get_client_leads_deleted_client(self, client, db_session, test_client):
        """Test accessing portal with token from deleted client."""
        # Generate token
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )

        # Delete client
        ClientService.delete(db_session, test_client.id, test_client.user_id)

        # Try to access portal
        response = client.get(
            "/api/v1/client-portal/leads",
            headers={"Authorization": f"Bearer {api_token}"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_client_leads_inactive_client(self, client, db_session, test_client):
        """Test accessing portal with token from inactive client."""
        # Generate token
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )

        # Deactivate client
        test_client.status = "inactive"
        db_session.commit()

        # Try to access portal
        response = client.get(
            "/api/v1/client-portal/leads",
            headers={"Authorization": f"Bearer {api_token}"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_client_leads_only_own_leads(
        self, client, db_session, test_client, test_user, test_user2
    ):
        """Test that client can only see their own leads, not other clients' leads."""
        # Create another client for different user
        from app.models.client import Client

        other_client = Client(
            name="Other Client",
            user_id=test_user2.id,
            status="active",
        )
        db_session.add(other_client)
        db_session.commit()
        db_session.refresh(other_client)

        # Create lead for other client
        other_lead = Lead(
            name="Other Lead",
            email="other@example.com",
            status="new",
            user_id=test_user2.id,
            client_id=other_client.id,
        )
        db_session.add(other_lead)
        db_session.commit()

        # Generate token for test_client
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )

        # Access portal - should only see test_client's leads
        response = client.get(
            "/api/v1/client-portal/leads",
            headers={"Authorization": f"Bearer {api_token}"},
        )
        assert response.status_code == status.HTTP_200_OK
        lead_ids = [lead["id"] for lead in response.json()]
        assert other_lead.id not in lead_ids


class TestClientTokenService:
    """Test client token service methods."""

    def test_generate_api_token_creates_unique_token(self, db_session, test_client):
        """Test that generated tokens are unique."""
        token1 = ClientService.generate_api_token(db_session, test_client.id, test_client.user_id)
        db_session.refresh(test_client)

        # Generate another token (should replace the first)
        token2 = ClientService.generate_api_token(db_session, test_client.id, test_client.user_id)
        db_session.refresh(test_client)

        assert token1 != token2
        assert test_client.api_token == token2

    def test_get_by_api_token_success(self, db_session, test_client):
        """Test getting client by valid API token."""
        api_token = ClientService.generate_api_token(
            db_session, test_client.id, test_client.user_id
        )
        db_session.refresh(test_client)

        client = ClientService.get_by_api_token(db_session, api_token)
        assert client is not None
        assert client.id == test_client.id

    def test_get_by_api_token_invalid(self, db_session):
        """Test getting client with invalid token."""
        client = ClientService.get_by_api_token(db_session, "invalid-token")
        assert client is None

    def test_get_by_api_token_empty(self, db_session):
        """Test getting client with empty token."""
        client = ClientService.get_by_api_token(db_session, "")
        assert client is None
