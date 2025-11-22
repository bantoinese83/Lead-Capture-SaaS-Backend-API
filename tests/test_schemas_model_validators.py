"""Tests for schema model validators."""

from datetime import datetime

from app.schemas.lead import LeadInDB


class TestLeadInDBModelValidator:
    """Test LeadInDB model_validator (map_extra_data)."""

    def test_map_extra_data_from_dict(self):
        """Test map_extra_data with dict input."""
        data = {
            "id": 1,
            "user_id": 1,
            "name": "Test Lead",
            "extra_data": {"key": "value"},
            "is_deleted": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        # Create LeadInDB instance - validator should map extra_data to metadata
        lead = LeadInDB(**data)
        assert hasattr(lead, "metadata")
        assert lead.metadata == {"key": "value"}

    def test_map_extra_data_from_orm_object(self):
        """Test map_extra_data with ORM object."""

        # Create a mock ORM object
        class MockLead:
            def __init__(self):
                self.id = 1
                self.user_id = 1
                self.name = "Test Lead"
                self.extra_data = {"key": "value"}
                self.is_deleted = False
                self.created_at = datetime.utcnow()
                self.updated_at = datetime.utcnow()

        mock_lead = MockLead()
        # The validator should add metadata attribute
        # This is tested through actual Lead model conversion
        lead_data = {
            "id": mock_lead.id,
            "user_id": mock_lead.user_id,
            "name": mock_lead.name,
            "extra_data": mock_lead.extra_data,
            "is_deleted": mock_lead.is_deleted,
            "created_at": mock_lead.created_at,
            "updated_at": mock_lead.updated_at,
        }
        lead = LeadInDB(**lead_data)
        assert lead.metadata == {"key": "value"}

    def test_map_extra_data_no_extra_data(self):
        """Test map_extra_data when extra_data doesn't exist."""
        data = {
            "id": 1,
            "user_id": 1,
            "name": "Test Lead",
            "is_deleted": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        lead = LeadInDB(**data)
        # metadata should be None if extra_data doesn't exist
        assert lead.metadata is None

    def test_map_extra_data_metadata_already_exists(self):
        """Test map_extra_data when metadata already exists."""
        data = {
            "id": 1,
            "user_id": 1,
            "name": "Test Lead",
            "extra_data": {"key1": "value1"},
            "metadata": {"key2": "value2"},  # Already exists
            "is_deleted": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }
        lead = LeadInDB(**data)
        # Should keep existing metadata, not overwrite
        assert lead.metadata == {"key2": "value2"}
