"""Bounded, thread-safe idle session cache policy for GPIT inference runtimes.

This module manages Python-side session state only. It does not implement GPU KV
cache allocation or force PyTorch/CUDA to return reserved memory to the driver.
"""
from collections import OrderedDict
from dataclasses import dataclass
import threading
import time
from typing import Any, Callable


@dataclass
class _Entry:
    value: Any
    expires_at: float


class IdleSessionCache:
    """TTL cache that expires idle entries after one second by default.

    In-flight generation must not be stored as an idle entry. Call put() only
    after a request has completed and its reusable session state is safe to keep.
    """

    def __init__(
        self,
        ttl_seconds: float = 1.0,
        max_entries: int = 256,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        if max_entries < 1:
            raise ValueError("max_entries must be at least 1")
        self.ttl_seconds = float(ttl_seconds)
        self.max_entries = int(max_entries)
        self._clock = clock
        self._entries: OrderedDict[str, _Entry] = OrderedDict()
        self._lock = threading.RLock()

    def _purge_expired(self, now: float) -> int:
        expired = [key for key, entry in self._entries.items() if entry.expires_at <= now]
        for key in expired:
            del self._entries[key]
        return len(expired)

    def put(self, session_id: str, value: Any) -> None:
        if not session_id:
            raise ValueError("session_id must not be empty")
        with self._lock:
            now = self._clock()
            self._purge_expired(now)
            self._entries.pop(session_id, None)
            self._entries[session_id] = _Entry(value, now + self.ttl_seconds)
            while len(self._entries) > self.max_entries:
                self._entries.popitem(last=False)

    def get(self, session_id: str) -> Any | None:
        with self._lock:
            now = self._clock()
            self._purge_expired(now)
            entry = self._entries.get(session_id)
            if entry is None:
                return None
            self._entries.move_to_end(session_id)
            return entry.value

    def delete(self, session_id: str) -> bool:
        with self._lock:
            return self._entries.pop(session_id, None) is not None

    def clear(self) -> int:
        with self._lock:
            count = len(self._entries)
            self._entries.clear()
            return count

    def stats(self) -> dict[str, int | float]:
        with self._lock:
            self._purge_expired(self._clock())
            return {
                "entries": len(self._entries),
                "max_entries": self.max_entries,
                "ttl_seconds": self.ttl_seconds,
            }
