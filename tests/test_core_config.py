"""Tests for core configuration."""

import os


class TestSettings:
    """Test application settings."""

    def test_allowed_origins_list(self):
        """Test allowed_origins_list property."""
        os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000,http://localhost:8000"

        # Reload settings
        from importlib import reload

        from app import core

        reload(core.config)

        settings = core.config.settings
        origins = settings.allowed_origins_list
        assert isinstance(origins, list)
        assert len(origins) == 2
        assert "http://localhost:3000" in origins
        assert "http://localhost:8000" in origins

    def test_allowed_origins_list_with_spaces(self):
        """Test allowed_origins_list with spaces."""
        os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000 , http://localhost:8000 "

        # Reload settings
        from importlib import reload

        from app import core

        reload(core.config)

        settings = core.config.settings
        origins = settings.allowed_origins_list
        assert len(origins) == 2
        assert "http://localhost:3000" in origins
        assert "http://localhost:8000" in origins
