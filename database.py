"""Simple in-memory database for the API service."""

from typing import Optional, List, Dict
from datetime import datetime
import threading

from models import User, Session


class Database:
    """In-memory database implementation."""

    def __init__(self):
        """Initialize database."""
        self._users: Dict[int, User] = {}
        self._sessions: Dict[str, Session] = {}
        self._users_by_email: Dict[str, int] = {}
        self._user_counter = 0
        self._session_counter = 0
        self._lock = threading.Lock()

    def create_user(self, user: User) -> int:
        """Create a new user."""
        with self._lock:
            self._user_counter += 1
            user.id = self._user_counter
            user.created_at = datetime.utcnow()

            self._users[user.id] = user
            self._users_by_email[user.email.lower()] = user.id

            return user.id

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self._users.get(user_id)

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        user_id = self._users_by_email.get(email.lower())
        if user_id:
            return self._users.get(user_id)
        return None

    def get_all_users(self) -> List[User]:
        """Get all users."""
        return list(self._users.values())

    def update_user(self, user: User) -> bool:
        """Update user."""
        with self._lock:
            if user.id and user.id in self._users:
                self._users[user.id] = user
                return True
            return False

    def delete_user(self, user_id: int) -> bool:
        """Delete user."""
        with self._lock:
            if user_id in self._users:
                user = self._users[user_id]
                del self._users[user_id]
                del self._users_by_email[user.email.lower()]
                return True
            return False

    def create_session(self, session: Session) -> int:
        """Create a new session."""
        with self._lock:
            self._session_counter += 1
            session.id = self._session_counter

            self._sessions[session.token] = session

            return session.id

    def get_session_by_token(self, token: str) -> Optional[Session]:
        """Get session by token."""
        session = self._sessions.get(token)

        # Clean up expired session
        if session and not session.is_valid():
            self.delete_session(token)
            return None

        return session

    def delete_session(self, token: str) -> bool:
        """Delete session."""
        with self._lock:
            if token in self._sessions:
                del self._sessions[token]
                return True
            return False

    def cleanup_expired_sessions(self):
        """Remove all expired sessions."""
        with self._lock:
            expired_tokens = [
                token for token, session in self._sessions.items()
                if not session.is_valid()
            ]

            for token in expired_tokens:
                del self._sessions[token]

            return len(expired_tokens)

