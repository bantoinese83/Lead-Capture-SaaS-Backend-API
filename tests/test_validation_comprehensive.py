"""Comprehensive tests for validation utilities."""

import pytest
from fastapi import HTTPException

from app.core.validation import sanitize_dict, validate_password


class TestSanitizeDict:
    """Test sanitize_dict function."""

    def test_sanitize_dict_none(self):
        """Test sanitize_dict with None."""
        result = sanitize_dict(None)
        assert result is None

    def test_sanitize_dict_valid(self):
        """Test sanitize_dict with valid dict."""
        data = {"key1": "value1", "key2": "value2"}
        result = sanitize_dict(data)
        assert result == data

    def test_sanitize_dict_too_many_keys(self):
        """Test sanitize_dict with too many keys."""
        data = {f"key{i}": "value" for i in range(150)}
        with pytest.raises(HTTPException) as exc:
            sanitize_dict(data)
        assert exc.value.status_code == 400

    def test_sanitize_dict_deep_nesting(self):
        """Test sanitize_dict with deep nesting."""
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
        with pytest.raises(HTTPException) as exc:
            sanitize_dict(deep_dict)
        assert exc.value.status_code == 400

    def test_sanitize_dict_with_list(self):
        """Test sanitize_dict with list values."""
        data = {"items": [1, 2, 3, {"nested": "value"}]}
        result = sanitize_dict(data)
        assert result == data

    def test_sanitize_dict_max_depth(self):
        """Test sanitize_dict at max depth."""
        # Create dict at exactly max depth (10)
        data = {
            "level1": {
                "level2": {
                    "level3": {
                        "level4": {
                            "level5": {
                                "level6": {"level7": {"level8": {"level9": {"level10": "value"}}}}
                            }
                        }
                    }
                }
            }
        }
        result = sanitize_dict(data, max_depth=10)
        assert result == data


class TestValidatePassword:
    """Test validate_password function."""

    def test_validate_password_valid(self):
        """Test validate_password with valid password."""
        result = validate_password("password123")
        assert result == "password123"

    def test_validate_password_empty(self):
        """Test validate_password with empty password."""
        with pytest.raises(HTTPException) as exc:
            validate_password("")
        assert exc.value.status_code == 400

    def test_validate_password_too_short(self):
        """Test validate_password with too short password."""
        with pytest.raises(HTTPException) as exc:
            validate_password("short")
        assert exc.value.status_code == 400

    def test_validate_password_too_long(self):
        """Test validate_password with too long password."""
        long_password = "a" * 200
        with pytest.raises(HTTPException) as exc:
            validate_password(long_password)
        assert exc.value.status_code == 400

    def test_validate_password_custom_min_length(self):
        """Test validate_password with custom min length."""
        result = validate_password("pass123", min_length=6)
        assert result == "pass123"

    def test_validate_password_custom_max_length(self):
        """Test validate_password with custom max length."""
        result = validate_password("password123", max_length=20)
        assert result == "password123"
