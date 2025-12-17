"""
Secure session management system
"""
import secrets
import time
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
import redis  # Using redis for session storage

class SessionManager:
    def __init__(self):
        # In production, use Redis or another caching system
        # For now, using an in-memory dictionary for demonstration
        self.sessions: Dict[str, Dict] = {}
        self.session_timeout = 3600  # 1 hour in seconds

    def create_session(self, user_id: str, user_data: Dict) -> str:
        """Create a new session for a user"""
        session_id = secrets.token_urlsafe(32)

        session_data = {
            'user_id': user_id,
            'user_data': user_data,
            'created_at': time.time(),
            'last_accessed': time.time(),
            'expires_at': time.time() + self.session_timeout
        }

        self.sessions[session_id] = session_data
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session data by session ID"""
        if session_id not in self.sessions:
            return None

        session_data = self.sessions[session_id]

        # Check if session has expired
        if time.time() > session_data['expires_at']:
            self.delete_session(session_id)
            return None

        # Update last accessed time
        session_data['last_accessed'] = time.time()
        return session_data

    def delete_session(self, session_id: str) -> bool:
        """Delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False

    def extend_session(self, session_id: str) -> bool:
        """Extend session expiration time"""
        if session_id in self.sessions:
            self.sessions[session_id]['expires_at'] = time.time() + self.session_timeout
            return True
        return False

    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        current_time = time.time()
        expired_sessions = [
            session_id for session_id, session_data in self.sessions.items()
            if current_time > session_data['expires_at']
        ]

        for session_id in expired_sessions:
            del self.sessions[session_id]

# Global instance
session_manager = SessionManager()