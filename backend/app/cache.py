"""
Minimal in-process TTL cache for the /recommendations endpoint.

This is deliberately simple (a dict + timestamps, no Redis) because the
point being demonstrated is the *pattern* -- cache the expensive step (the
LLM call), key it on what actually changes the output, log hit/miss and
latency so the effect is visible -- not a production cache implementation.
Swapping the backing store for Redis/Memcached later is a small, isolated
change because all access goes through this one module.
"""
import time
import threading
from collections import OrderedDict


class TTLCache:
    def __init__(self, ttl_seconds: int = 300, max_size: int = 500):
        self.ttl = ttl_seconds
        self.max_size = max_size
        self._store: "OrderedDict[str, tuple[float, object]]" = OrderedDict()
        self._lock = threading.Lock()
        self.hits = 0
        self.misses = 0
        self.log: list[dict] = []  # recent access log, for the /cache-stats endpoint

    def _record(self, key: str, event: str, latency_ms: float):
        self.log.append({
            "key": key,
            "event": event,
            "latency_ms": round(latency_ms, 2),
            "ts": time.time(),
        })
        self.log = self.log[-50:]  # keep it small

    def get_or_set(self, key: str, compute_fn):
        """Return cached value if fresh, otherwise compute, store, and return."""
        start = time.perf_counter()
        with self._lock:
            entry = self._store.get(key)
            if entry is not None:
                ts, value = entry
                if time.time() - ts < self.ttl:
                    self.hits += 1
                    self._store.move_to_end(key)
                    latency_ms = (time.perf_counter() - start) * 1000
                    self._record(key, "hit", latency_ms)
                    return value, True, latency_ms
                else:
                    del self._store[key]  # expired

        # Miss: compute outside the lock so slow LLM calls don't block other keys
        self.misses += 1
        value = compute_fn()
        latency_ms = (time.perf_counter() - start) * 1000
        with self._lock:
            self._store[key] = (time.time(), value)
            self._store.move_to_end(key)
            while len(self._store) > self.max_size:
                self._store.popitem(last=False)  # evict oldest
        self._record(key, "miss", latency_ms)
        return value, False, latency_ms

    def stats(self):
        total = self.hits + self.misses
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": round(self.hits / total, 3) if total else 0.0,
            "size": len(self._store),
            "recent_log": list(reversed(self.log[-10:])),
        }


recommendation_cache = TTLCache(ttl_seconds=300, max_size=500)
