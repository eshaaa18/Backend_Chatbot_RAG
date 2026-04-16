
from __future__ import annotations
from dataclasses import dataclass, field
from threading import Lock
from typing import Optional


@dataclass
class UserSession:
    pdf_path: Optional[str] = None
    pdf_text: str = ""
    analysis_report: str = ""
    chat_history: list[dict] = field(default_factory=list)
    backend_override: Optional[str] = None


class SessionStore:
    def __init__(self):
        self._store: dict[str, UserSession] = {}
        self._lock = Lock()
        self.MAX_HISTORY = 20

    def get(self, user_id: str) -> UserSession:
        with self._lock:
            if user_id not in self._store:
                self._store[user_id] = UserSession()
            return self._store[user_id]

    def add_chat(self, user_id: str, role: str, content: str):
        with self._lock:
            session = self.get(user_id)
            session.chat_history.append({"role": role, "content": content})

            if len(session.chat_history) > self.MAX_HISTORY:
                session.chat_history = session.chat_history[-self.MAX_HISTORY:]

    def clear_chat(self, user_id: str):
        with self._lock:
            session = self._store.get(user_id)
            if session:
                session.chat_history = []

    def reset(self, user_id: str):
        with self._lock:
            self._store[user_id] = UserSession()

    def delete(self, user_id: str):
        with self._lock:
            if user_id in self._store:
                del self._store[user_id]


store = SessionStore()

