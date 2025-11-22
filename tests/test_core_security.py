"""Tests for core security utilities."""

from datetime import timedelta

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)


class TestPasswordHashing:
    """Test password hashing and verification."""

    def test_hash_password(self):
        """Test password hashing."""
        password = "testpass123"  # Shorter password for bcrypt limit
        hashed = get_password_hash(password)
        assert hashed != password
        assert len(hashed) > 0

    def test_verify_correct_password(self):
        """Test correct password verification."""
        password = "testpass123"  # Shorter password for bcrypt limit
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_incorrect_password(self):
        """Test incorrect password verification."""
        password = "testpass123"  # Shorter password for bcrypt limit
        hashed = get_password_hash(password)
        assert verify_password("wrongpass", hashed) is False

    def test_different_passwords_different_hashes(self):
        """Test different passwords produce different hashes."""
        hash1 = get_password_hash("pass1")
        hash2 = get_password_hash("pass2")
        assert hash1 != hash2

    def test_same_password_different_hashes(self):
        """Test same password produces different hashes (salt)."""
        password = "testpass123"  # Shorter password for bcrypt limit
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        assert hash1 != hash2  # Should be different due to salt
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestTokenCreation:
    """Test JWT token creation."""

    def test_create_access_token(self):
        """Test access token creation."""
        data = {"sub": 1}
        token = create_access_token(data)
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_refresh_token(self):
        """Test refresh token creation."""
        data = {"sub": 1}
        token = create_refresh_token(data)
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_token_contains_user_id(self):
        """Test token contains user ID."""
        user_id = 123
        token = create_access_token({"sub": user_id})
        payload = decode_token(token)
        assert payload is not None
        assert payload.get("sub") == user_id

    def test_token_has_type(self):
        """Test token has correct type."""
        token = create_access_token({"sub": 1})
        payload = decode_token(token)
        assert payload is not None
        assert payload.get("type") == "access"

        refresh_token = create_refresh_token({"sub": 1})
        refresh_payload = decode_token(refresh_token)
        assert refresh_payload is not None
        assert refresh_payload.get("type") == "refresh"

    def test_token_with_custom_expiry(self):
        """Test token with custom expiry."""
        data = {"sub": 1}
        expires = timedelta(minutes=60)
        token = create_access_token(data, expires_delta=expires)
        payload = decode_token(token)
        assert payload is not None
        assert "exp" in payload


class TestTokenDecoding:
    """Test JWT token decoding."""

    def test_decode_valid_token(self):
        """Test decoding valid token."""
        data = {"sub": 1}
        token = create_access_token(data)
        payload = decode_token(token)
        assert payload is not None
        assert payload.get("sub") == 1

    def test_decode_invalid_token(self):
        """Test decoding invalid token."""
        payload = decode_token("invalid.token.here")
        assert payload is None

    def test_decode_empty_token(self):
        """Test decoding empty token."""
        payload = decode_token("")
        assert payload is None

    def test_decode_expired_token(self):
        """Test decoding expired token."""
        from datetime import datetime, timedelta

        from jose import jwt

        from app.core.config import settings

        # Create expired token
        expire = datetime.utcnow() - timedelta(minutes=1)
        data = {"sub": 1, "exp": expire, "type": "access"}
        token = jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

        payload = decode_token(token)
        assert payload is None

    def test_decode_token_with_wrong_secret(self):
        """Test decoding token with wrong secret."""
        from jose import jwt

        # Create token with wrong secret
        data = {"sub": 1, "type": "access"}
        token = jwt.encode(data, "wrong_secret", algorithm="HS256")

        payload = decode_token(token)
        assert payload is None
