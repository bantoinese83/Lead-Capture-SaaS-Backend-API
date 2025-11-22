"""Integration tests for complete workflows."""

from fastapi.testclient import TestClient


class TestCompleteWorkflows:
    """Test complete user workflows."""

    def test_user_signup_to_lead_creation_workflow(self, client: TestClient):
        """Test complete workflow: signup -> login -> create client -> create lead."""
        # 1. Signup
        signup_response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "workflow@example.com",
                "password": "password123",
                "full_name": "Workflow User",
            },
        )
        assert signup_response.status_code == 201
        _ = signup_response.json()["id"]  # User ID not used in this test

        # 2. Login
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": "workflow@example.com", "password": "password123"},
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Create client
        client_response = client.post(
            "/api/v1/clients",
            json={
                "name": "Workflow Client",
                "email": "client@example.com",
            },
            headers=headers,
        )
        assert client_response.status_code == 201
        client_id = client_response.json()["id"]

        # 4. Create lead
        lead_response = client.post(
            "/api/v1/leads",
            json={
                "name": "Workflow Lead",
                "email": "lead@example.com",
                "client_id": client_id,
            },
            headers=headers,
        )
        assert lead_response.status_code == 201
        assert lead_response.json()["name"] == "Workflow Lead"

    def test_lead_capture_to_statistics_workflow(self, client: TestClient, test_user):
        """Test workflow: capture lead -> view statistics."""
        # 1. Capture lead
        capture_response = client.post(
            "/api/v1/leads/capture",
            params={"user_id": test_user.id},
            json={
                "name": "Captured Lead",
                "email": "captured@example.com",
            },
        )
        assert capture_response.status_code == 201

        # 2. Login
        login_response = client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "testpassword123"},
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Get statistics
        stats_response = client.get("/api/v1/dashboard/statistics", headers=headers)
        assert stats_response.status_code == 200
        stats = stats_response.json()
        assert stats["total_leads"] >= 1

    def test_multi_tenant_isolation(self, client: TestClient):
        """Test that users cannot access each other's data."""
        # Create two users
        user1_response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "user1@example.com",
                "password": "password123",
                "full_name": "User 1",
            },
        )
        _ = user1_response.json()["id"]  # User ID not used in this test

        user2_response = client.post(
            "/api/v1/auth/signup",
            json={
                "email": "user2@example.com",
                "password": "password123",
                "full_name": "User 2",
            },
        )
        _ = user2_response.json()["id"]  # User ID not used in this test

        # Login as user1
        login1 = client.post(
            "/api/v1/auth/login",
            data={"username": "user1@example.com", "password": "password123"},
        )
        token1 = login1.json()["access_token"]
        headers1 = {"Authorization": f"Bearer {token1}"}

        # Login as user2
        login2 = client.post(
            "/api/v1/auth/login",
            data={"username": "user2@example.com", "password": "password123"},
        )
        token2 = login2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}

        # User1 creates a lead
        lead_response = client.post(
            "/api/v1/leads",
            json={
                "name": "User1 Lead",
                "email": "lead1@example.com",
            },
            headers=headers1,
        )
        lead_id = lead_response.json()["id"]

        # User2 tries to access user1's lead
        access_response = client.get(f"/api/v1/leads/{lead_id}", headers=headers2)
        assert access_response.status_code == 404  # Should not find it

    def test_soft_delete_workflow(self, client: TestClient, auth_headers, test_lead):
        """Test soft delete workflow."""
        lead_id = test_lead.id

        # Delete lead
        delete_response = client.delete(f"/api/v1/leads/{lead_id}", headers=auth_headers)
        assert delete_response.status_code == 204

        # Try to get deleted lead
        get_response = client.get(f"/api/v1/leads/{lead_id}", headers=auth_headers)
        assert get_response.status_code == 404

        # Try to update deleted lead
        update_response = client.patch(
            f"/api/v1/leads/{lead_id}",
            json={"name": "Updated"},
            headers=auth_headers,
        )
        assert update_response.status_code == 404
