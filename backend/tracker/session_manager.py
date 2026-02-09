import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

class SessionManager:
    """
    Utility for managing persistent API sessions to avoid repeated logins.
    """
    def __init__(self, storage_path: Optional[str] = None):
        if storage_path is None:
            # Default to backend directory
            storage_path = os.path.join(os.path.dirname(__file__), "..", ".sessions.json")
        self.storage_path = os.path.abspath(storage_path)

    def save_session(self, provider: str, data: Dict[str, Any]):
        """
        Save session data for a provider.
        """
        sessions = self._load_all()
        sessions[provider] = {
            "data": data,
            "saved_at": datetime.utcnow().isoformat()
        }
        
        try:
            with open(self.storage_path, "w") as f:
                json.dump(sessions, f, indent=4)
        except Exception as e:
            print(f"Error saving session for {provider}: {e}")

    def load_session(self, provider: str, ttl_hours: int = 24) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data if it exists and hasn't expired.
        """
        sessions = self._load_all()
        if provider not in sessions:
            return None
        
        session = sessions[provider]
        saved_at = datetime.fromisoformat(session["saved_at"])
        
        if datetime.utcnow() - saved_at > timedelta(hours=ttl_hours):
            return None # Expired
            
        return session["data"]

    def _load_all(self) -> Dict[str, Any]:
        """Load all saved sessions"""
        if not os.path.exists(self.storage_path):
            return {}
        
        try:
            with open(self.storage_path, "r") as f:
                return json.load(f)
        except:
            return {}

# Singleton instance
session_manager = SessionManager()
