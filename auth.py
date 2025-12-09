"""User authentication module."""

import hashlib
from typing import Optional


def hash_password(password: str) -> str:
    """Hash a password using SHA-256.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against its hash.
    
    Args:
        password: Plain text password to verify
        hashed: Stored password hash
        
    Returns:
        True if password matches hash
    """
    return hash_password(password) == hashed


def validate_email(email: str) -> bool:
    """Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email is valid
    """
    if not email or "@" not in email:
        return False

    parts = email.split("@")
    if len(parts) != 2:
        return False

    local, domain = parts
    if not local or not domain:
        return False

    return "." in domain


def create_session_token(user_id: int) -> str:
    """Create a session token for a user.
    
    Args:
        user_id: User ID
        
    Returns:
        Session token
    """
    import time
    data = f"{user_id}-{time.time()}"
    return hashlib.sha256(data.encode()).hexdigest()

