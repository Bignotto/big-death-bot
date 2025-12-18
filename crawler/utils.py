from __future__ import annotations

import hashlib
import threading
import time


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class RateLimiter:
    """Simple token bucket rate limiter (thread-safe)."""

    def __init__(self, rate_per_minute: int):
        self.capacity = max(1, rate_per_minute)
        self.tokens = self.capacity
        self.refill_rate = self.capacity / 60.0
        self.last_refill = time.monotonic()
        self._lock = threading.Lock()

    def acquire(self):
        with self._lock:
            now = time.monotonic()
            elapsed = now - self.last_refill
            self.last_refill = now
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            if self.tokens < 1:
                sleep_time = (1 - self.tokens) / self.refill_rate
                time.sleep(sleep_time)
                self.tokens = 0
            self.tokens -= 1

