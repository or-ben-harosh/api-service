"""Tests for auth module."""

import pytest
from auth import hash_password, verify_password, validate_email, create_session_token


class TestPasswordHashing:
    """Test password hashing functions."""
    
    def test_hash_password(self):
        """Test that password hashing works."""
        hashed = hash_password("mypassword123")
        assert len(hashed) == 64  # SHA-256 produces 64 char hex
        
    def test_hash_is_deterministic(self):
        """Test that same password produces same hash."""
        hash1 = hash_password("test123")
        hash2 = hash_password("test123")
        assert hash1 == hash2
        
    def test_different_passwords_different_hashes(self):
        """Test that different passwords produce different hashes."""
        hash1 = hash_password("password1")
        hash2 = hash_password("password2")
        assert hash1 != hash2


class TestPasswordVerification:
    """Test password verification."""
    
    def test_verify_correct_password(self):
        """Test that correct password verifies."""
        password = "mysecret"
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True
        
    def test_verify_wrong_password(self):
        """Test that wrong password fails."""
        password = "correct"
        hashed = hash_password(password)
        assert verify_password("wrong", hashed) is False


class TestEmailValidation:
    """Test email validation."""
    
    def test_valid_email(self):
        """Test valid email addresses."""
        assert validate_email("user@example.com") is True
        assert validate_email("test.user@company.org") is True
        
    def test_invalid_email_no_at(self):
        """Test email without @ symbol."""
        assert validate_email("userexample.com") is False
        
    def test_invalid_email_no_domain(self):
        """Test email without domain."""
        assert validate_email("user@") is False


class TestSessionToken:
    """Test session token generation."""
    
    def test_create_token(self):
        """Test that token is created."""
        token = create_session_token(123)
        assert len(token) == 64
        
    def test_tokens_are_unique(self):
        """Test that tokens are unique each time."""
        token1 = create_session_token(123)
        token2 = create_session_token(123)
        assert token1 != token2  # Should be different due to timestamp

