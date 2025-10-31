"""Session management for storing and tracking user sessions."""
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import threading
from backend.config import settings


class SessionData:
    """Data structure for storing session information."""
    
    def __init__(self, session_id: str, vector_store, graph):
        self.session_id = session_id
        self.vector_store = vector_store
        self.graph = graph
        self.message_history = []
        self.created_at = datetime.now()
        self.last_activity = datetime.now()
    
    def update_activity(self):
        """Update the last activity timestamp."""
        self.last_activity = datetime.now()
    
    def is_expired(self, timeout_minutes: int) -> bool:
        """
        Check if the session has expired based on inactivity.
        
        Args:
            timeout_minutes: Number of minutes before expiration
            
        Returns:
            True if session is expired, False otherwise
        """
        expiration_time = self.last_activity + timedelta(minutes=timeout_minutes)
        return datetime.now() > expiration_time


class SessionManager:
    """Manages user sessions with automatic cleanup."""
    
    def __init__(self):
        self._sessions: Dict[str, SessionData] = {}
        self._lock = threading.Lock()
        self._cleanup_thread = None
        self._running = False
    
    def create_session(self, vector_store, graph) -> str:
        """
        Create a new session.
        
        Args:
            vector_store: The vector store for this session
            graph: The compiled graph for this session
            
        Returns:
            Session ID
        """
        session_id = str(uuid.uuid4())
        
        with self._lock:
            self._sessions[session_id] = SessionData(session_id, vector_store, graph)
        
        return session_id
    
    def get_session(self, session_id: str) -> Optional[SessionData]:
        """
        Retrieve a session by ID.
        
        Args:
            session_id: The session ID
            
        Returns:
            SessionData if found and not expired, None otherwise
        """
        with self._lock:
            if session_id not in self._sessions:
                return None
            
            session = self._sessions[session_id]
            
            # Check if expired
            if session.is_expired(settings.session_timeout_minutes):
                del self._sessions[session_id]
                return None
            
            # Update activity
            session.update_activity()
            return session
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: The session ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                return True
            return False
    
    def cleanup_expired_sessions(self):
        """Remove all expired sessions."""
        with self._lock:
            expired_ids = [
                sid for sid, session in self._sessions.items()
                if session.is_expired(settings.session_timeout_minutes)
            ]
            
            for sid in expired_ids:
                del self._sessions[sid]
            
            return len(expired_ids)
    
    def get_session_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status information for a session.
        
        Args:
            session_id: The session ID
            
        Returns:
            Dictionary with session status or None if not found
        """
        session = self.get_session(session_id)
        if not session:
            return None
        
        return {
            "session_id": session.session_id,
            "created_at": session.created_at,
            "last_activity": session.last_activity,
            "message_count": len(session.message_history),
            "status": "active"
        }
    
    def get_all_sessions_count(self) -> int:
        """Get the total number of active sessions."""
        with self._lock:
            return len(self._sessions)


# Global session manager instance
session_manager = SessionManager()
