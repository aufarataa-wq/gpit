"""Bounded idle metadata and GPU KV-session caches for GPIT."""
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
    """TTL cache for small Python-side session metadata."""
    def __init__(self, ttl_seconds: float = 1.0, max_entries: int = 256,
                 clock: Callable[[], float] = time.monotonic) -> None:
        if ttl_seconds <= 0 or max_entries < 1:
            raise ValueError("ttl_seconds and max_entries must be positive")
        self.ttl_seconds, self.max_entries, self._clock = float(ttl_seconds), int(max_entries), clock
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
            self._purge_expired(self._clock())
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
            return {"entries": len(self._entries), "max_entries": self.max_entries,
                    "ttl_seconds": self.ttl_seconds}


@dataclass
class _KVEntry:
    prefix_tokens: tuple[int, ...]
    past_key_values: Any
    expires_at: float
    token_count: int


class KVSessionCache:
    """Completed-session KV tensors with idle TTL and hard entry/token bounds.

    take() removes an entry before use, so active generation never expires mid-flight.
    """
    def __init__(self, ttl_seconds: float = 1.0, max_entries: int = 16,
                 max_tokens: int = 8192, clock: Callable[[], float] = time.monotonic):
        if ttl_seconds <= 0 or max_entries < 1 or max_tokens < 1:
            raise ValueError("TTL, max_entries and max_tokens must be positive")
        self.ttl_seconds, self.max_entries, self.max_tokens = float(ttl_seconds), int(max_entries), int(max_tokens)
        self._clock = clock
        self._entries: OrderedDict[str, _KVEntry] = OrderedDict()
        self._lock = threading.RLock()
        self._tokens = 0

    def _purge_expired(self, now):
        expired = [key for key, entry in self._entries.items() if entry.expires_at <= now]
        for key in expired:
            self._tokens -= self._entries.pop(key).token_count
        return len(expired)

    def purge_expired(self):
        with self._lock:
            return self._purge_expired(self._clock())

    def take(self, session_id: str, requested_tokens: list[int]):
        with self._lock:
            self._purge_expired(self._clock())
            entry = self._entries.pop(session_id, None)
            if entry is None:
                return None
            self._tokens -= entry.token_count
            prefix = entry.prefix_tokens
            requested = tuple(requested_tokens)
            if len(requested) <= len(prefix) or requested[:len(prefix)] != prefix:
                return None
            return prefix, entry.past_key_values

    def put(self, session_id: str, prefix_tokens: list[int], past_key_values: Any):
        if not session_id or not prefix_tokens or past_key_values is None:
            return
        count = len(prefix_tokens)
        if count > self.max_tokens:
            return
        with self._lock:
            now = self._clock()
            self._purge_expired(now)
            old = self._entries.pop(session_id, None)
            if old:
                self._tokens -= old.token_count
            self._entries[session_id] = _KVEntry(tuple(prefix_tokens), past_key_values,
                                                  now + self.ttl_seconds, count)
            self._tokens += count
            while len(self._entries) > self.max_entries or self._tokens > self.max_tokens:
                _, removed = self._entries.popitem(last=False)
                self._tokens -= removed.token_count

    def delete(self, session_id: str) -> bool:
        with self._lock:
            entry = self._entries.pop(session_id, None)
            if entry is None:
                return False
            self._tokens -= entry.token_count
            return True

    def clear(self) -> int:
        with self._lock:
            count = len(self._entries)
            self._entries.clear()
            self._tokens = 0
            return count

    def stats(self):
        with self._lock:
            self._purge_expired(self._clock())
            return {"entries": len(self._entries), "cached_prefix_tokens": self._tokens,
                    "max_entries": self.max_entries, "max_tokens": self.max_tokens,
                    "ttl_seconds": self.ttl_seconds}
