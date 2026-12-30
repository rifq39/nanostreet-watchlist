import threading
import time
from typing import Any, Callable, Hashable, Optional

from app.constants import CACHE_MAX_ENTRIES


class TTLCache:
    """Small in-memory cache. A ttl of 0 turns it off."""

    def __init__(self, ttl_seconds: float, clock: Callable[[], float] = time.monotonic):
        self.ttl_seconds = ttl_seconds
        self.clock = clock
        self._entries: dict[Hashable, tuple[float, Any]] = {}
        self._lock = threading.Lock()
        # Held while loading, so two opens at the same moment share one fetch.
        self.load_lock = threading.Lock()

    def get(self, key: Hashable) -> Optional[Any]:
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                return None
            expires, value = entry
            if self.clock() >= expires:
                del self._entries[key]
                return None
            return value

    def set(self, key: Hashable, value: Any) -> None:
        if self.ttl_seconds <= 0:
            return
        with self._lock:
            self._entries.pop(key, None)
            if len(self._entries) >= CACHE_MAX_ENTRIES:
                del self._entries[next(iter(self._entries))]
            self._entries[key] = (self.clock() + self.ttl_seconds, value)

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()
