"""Short-lived in-memory storage for extracted resume text."""

from dataclasses import dataclass
from threading import Lock
from time import monotonic
from typing import Dict
from uuid import uuid4

from app.config import UPLOAD_TTL_SECONDS


@dataclass(frozen=True)
class StoredResume:
    text: str
    file_type: str
    expires_at: float


class UploadStore:
    """Keep extracted text in process memory for a limited time only."""

    def __init__(self, ttl_seconds: int = UPLOAD_TTL_SECONDS) -> None:
        self.ttl_seconds = ttl_seconds
        self._items: Dict[str, StoredResume] = {}
        self._lock = Lock()

    def add(self, text: str, file_type: str) -> str:
        with self._lock:
            self._discard_expired()
            resume_id = str(uuid4())
            self._items[resume_id] = StoredResume(
                text=text, file_type=file_type, expires_at=monotonic() + self.ttl_seconds
            )
            return resume_id

    def get_text(self, resume_id: str) -> str | None:
        with self._lock:
            self._discard_expired()
            item = self._items.get(resume_id)
            return item.text if item else None

    def _discard_expired(self) -> None:
        now = monotonic()
        expired_ids = [key for key, value in self._items.items() if value.expires_at <= now]
        for resume_id in expired_ids:
            del self._items[resume_id]
