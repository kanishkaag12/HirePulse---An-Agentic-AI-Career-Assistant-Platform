from threading import RLock
from typing import Dict

from .exceptions import session_not_found
from .schemas import InterviewSession


class InterviewSessionStore:
    """Process-local session store for development; not distributed or persistent."""

    def __init__(self) -> None:
        self._sessions: Dict[str, InterviewSession] = {}
        self._lock = RLock()

    def create(self, session: InterviewSession) -> InterviewSession:
        with self._lock:
            self._sessions[session.session_id] = session
            return session.model_copy(deep=True)

    def get(self, session_id: str) -> InterviewSession:
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                raise session_not_found(session_id)
            return session.model_copy(deep=True)

    def save(self, session: InterviewSession) -> InterviewSession:
        with self._lock:
            if session.session_id not in self._sessions:
                raise session_not_found(session.session_id)
            self._sessions[session.session_id] = session
            return session.model_copy(deep=True)


session_store = InterviewSessionStore()
