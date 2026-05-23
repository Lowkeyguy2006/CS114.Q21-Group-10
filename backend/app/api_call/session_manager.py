from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import threading


@dataclass
class Turn:
    user_message: str
    assistant_message: str
    detection_level: str
    detection_tag: str
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Session:
    session_id: str
    turns: List[Turn] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_active: datetime = field(default_factory=datetime.utcnow)


class SessionManager:
    """
    In-memory session store.
    - Keeps up to `max_history` turns per session.
    - Auto-expires sessions after `ttl_hours` hours of inactivity.
    """

    def __init__(self, max_history: int = 5, ttl_hours: int = 2):
        self.max_history = max_history
        self.ttl = timedelta(hours=ttl_hours)
        self._sessions: Dict[str, Session] = {}
        self._lock = threading.Lock()

    def create_session(self, session_id: str) -> Session:
        with self._lock:
            session = Session(session_id=session_id)
            self._sessions[session_id] = session
            return session

    def session_exists(self, session_id: str) -> bool:
        with self._lock:
            self._evict_expired()
            return session_id in self._sessions

    def get_history(self, session_id: str) -> List[Turn]:
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                return []
            session.last_active = datetime.utcnow()
            return list(session.turns)  # return a copy

    def add_turn(
        self,
        session_id: str,
        user_message: str,
        assistant_message: str,
        detection: Any
    ) -> None:
        with self._lock:
            session = self._sessions.get(session_id)
            if not session:
                session = Session(session_id=session_id)
                self._sessions[session_id] = session

            turn = Turn(
                user_message=user_message,
                assistant_message=assistant_message,
                detection_level=detection.level,
                detection_tag=detection.tag
            )
            session.turns.append(turn)

            # Keep only the last N turns
            if len(session.turns) > self.max_history:
                session.turns = session.turns[-self.max_history:]

            session.last_active = datetime.utcnow()

    def delete_session(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)

    def _evict_expired(self) -> None:
        """Remove sessions that have been inactive beyond TTL."""
        now = datetime.utcnow()
        expired = [
            sid for sid, s in self._sessions.items()
            if now - s.last_active > self.ttl
        ]
        for sid in expired:
            del self._sessions[sid]
