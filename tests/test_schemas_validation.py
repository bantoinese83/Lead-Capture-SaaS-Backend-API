"""Tests for schema validators to achieve 100% coverage."""

import pytest
from pydantic import ValidationError

from app.schemas.landing_page import LandingPageBase
from app.schemas.lead import LeadBase, LeadCreate
from app.schemas.user import UserBase, UserCreate


class TestLeadSchemaValidators:
    """Test Lead schema validators."""

    def test_lead_base_name_validation(self):
        """Test LeadBase name validation."""
        # Valid name
        lead = LeadBase(name="Valid Name", status="new")
        assert lead.name == "Valid Name"

        # Empty name
        with pytest.raises(ValidationError):
            LeadBase(name="", status="new")

        # Whitespace only
        with pytest.raises(ValidationError):
            LeadBase(name="   ", status="new")

        # Too long
        with pytest.raises(ValidationError):
            LeadBase(name="a" * 300, status="new")

    def test_lead_base_email_validation(self):
        """Test LeadBase email validation."""
        # Valid email
        lead = LeadBase(name="Test", email="test@example.com")
        assert lead.email == "test@example.com"

        # None email
        lead = LeadBase(name="Test", email=None)
        assert lead.email is None

        # Invalid email format
        with pytest.raises(ValidationError):
            LeadBase(name="Test", email="invalid-email")

    def test_lead_base_phone_validation(self):
        """Test LeadBase phone validation."""
        # Valid phone
        lead = LeadBase(name="Test", phone="1234567890")
        assert lead.phone == "1234567890"

        # None phone
        lead = LeadBase(name="Test", phone=None)
        assert lead.phone is None

        # Too long phone
        with pytest.raises(ValidationError):
            LeadBase(name="Test", phone="a" * 25)

    def test_lead_base_status_validation(self):
        """Test LeadBase status validation."""
        # Valid statuses
        for status in ["new", "contacted", "qualified", "converted", "lost"]:
            lead = LeadBase(name="Test", status=status)
            assert lead.status == status

        # Invalid status
        with pytest.raises(ValidationError):
            LeadBase(name="Test", status="invalid")

    def test_lead_base_metadata_validation(self):
        """Test LeadBase metadata validation."""
        # Valid metadata
        lead = LeadBase(name="Test", metadata={"key": "value"})
        assert lead.metadata == {"key": "value"}

        # Too many keys
        with pytest.raises(ValidationError):
            LeadBase(name="Test", metadata={f"key{i}": "value" for i in range(150)})

        # Too deep nesting
        deep_dict = {
            "level1": {
                "level2": {
                    "level3": {
                        "level4": {
                            "level5": {
                                "level6": {
                                    "level7": {
                                        "level8": {"level9": {"level10": {"level11": "value"}}}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        with pytest.raises(ValidationError):
            LeadBase(name="Test", metadata=deep_dict)

    def test_lead_create_client_id_validation(self):
        """Test LeadCreate client_id validation."""
        # Valid client_id
        lead = LeadCreate(name="Test", client_id=1)
        assert lead.client_id == 1

        # Zero client_id
        with pytest.raises(ValidationError):
            LeadCreate(name="Test", client_id=0)

        # Negative client_id
        with pytest.raises(ValidationError):
            LeadCreate(name="Test", client_id=-1)


class TestUserSchemaValidators:
    """Test User schema validators."""

    def test_user_base_full_name_validation(self):
        """Test UserBase full_name validation."""
        # Valid full_name
        user = UserBase(email="test@example.com", full_name="John Doe")
        assert user.full_name == "John Doe"

        # None full_name
        user = UserBase(email="test@example.com", full_name=None)
        assert user.full_name is None

        # Whitespace only
        user = UserBase(email="test@example.com", full_name="   ")
        assert user.full_name is None  # Should be normalized to None

        # Too long
        with pytest.raises(ValidationError):
            UserBase(email="test@example.com", full_name="a" * 300)

    def test_user_create_password_validation(self):
        """Test UserCreate password validation."""
        # Valid password
        user = UserCreate(email="test@example.com", password="password123")
        assert user.password == "password123"

        # Empty password
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com", password="")

        # Too short
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com", password="short")

        # Too long
        with pytest.raises(ValidationError):
            UserCreate(email="test@example.com", password="a" * 200)

    def test_user_create_email_validation(self):
        """Test UserCreate email validation."""
        # Valid email
        user = UserCreate(email="test@example.com", password="password123")
        assert user.email == "test@example.com"

        # Empty email
        with pytest.raises(ValidationError):
            UserCreate(email="", password="password123")

        # Too long
        with pytest.raises(ValidationError):
            UserCreate(email="a" * 250 + "@example.com", password="password123")


class TestLandingPageSchemaValidators:
    """Test LandingPage schema validators."""

    def test_landing_page_base_name_validation(self):
        """Test LandingPageBase name validation."""
        # Valid name
        page = LandingPageBase(name="Test Page", slug="test-page")
        assert page.name == "Test Page"

        # Empty name
        with pytest.raises(ValidationError):
            LandingPageBase(name="", slug="test-page")

        # Too long
        with pytest.raises(ValidationError):
            LandingPageBase(name="a" * 300, slug="test-page")

    def test_landing_page_base_slug_validation(self):
        """Test LandingPageBase slug validation."""
        # Valid slug
        page = LandingPageBase(name="Test", slug="test-page-123")
        assert page.slug == "test-page-123"

        # Empty slug
        with pytest.raises(ValidationError):
            LandingPageBase(name="Test", slug="")

        # Too short
        with pytest.raises(ValidationError):
            LandingPageBase(name="Test", slug="ab")

        # Invalid characters
        with pytest.raises(ValidationError):
            LandingPageBase(name="Test", slug="test page!")

        # Too long
        with pytest.raises(ValidationError):
            LandingPageBase(name="Test", slug="a" * 150)

    def test_landing_page_base_dict_fields_validation(self):
        """Test LandingPageBase dict fields validation."""
        # Valid form_config
        page = LandingPageBase(
            name="Test",
            slug="test",
            form_config={"field1": "value1", "field2": "value2"},
        )
        assert page.form_config == {"field1": "value1", "field2": "value2"}

        # Too many keys
        with pytest.raises(ValidationError):
            LandingPageBase(
                name="Test",
                slug="test",
                form_config={f"key{i}": "value" for i in range(150)},
            )

        # Too deep nesting
        deep_dict = {
            "level1": {
                "level2": {
                    "level3": {
                        "level4": {
                            "level5": {
                                "level6": {
                                    "level7": {
                                        "level8": {"level9": {"level10": {"level11": "value"}}}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        with pytest.raises(ValidationError):
            LandingPageBase(name="Test", slug="test", form_config=deep_dict)
