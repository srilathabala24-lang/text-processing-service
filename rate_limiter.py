
from __future__ import annotations

import threading
import time
from typing import Dict


class TokenBucket:
    def __init__(self, rate_per_minute: int, capacity_multiplier: float = 1.5) -> None:
        self.rate_per_minute = rate_per_minute
        self.tokens_per_second = rate_per_minute / 60.0
        self.capacity = rate_per_minute * capacity_multiplier
        self.tokens = self.capacity
        self.last_refill = time.time()
        self.lock = threading.Lock()

    def _refill(self) -> None:
        now = time.time()
        elapsed = now - self.last_refill
        if elapsed <= 0:
            return
        added = elapsed * self.tokens_per_second
        self.tokens = min(self.capacity, self.tokens + added)
        self.last_refill = now

    def consume(self, tokens: float) -> bool:
        with self.lock:
            self._refill()
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False


class TokenBucketRateLimiter:
    def __init__(self, normal_rate_per_minute: int, high_rate_per_minute: int) -> None:
        self.normal_rate_per_minute = normal_rate_per_minute
        self.high_rate_per_minute = high_rate_per_minute
        self._buckets: Dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def register_stream(self, stream_id: str) -> None:
        with self._lock:
            self._buckets[stream_id] = TokenBucket(self.normal_rate_per_minute)

    def unregister_stream(self, stream_id: str) -> None:
        with self._lock:
            self._buckets.pop(stream_id, None)

    def consume(self, stream_id: str, text: str, priority: str) -> bool:
        words = text.split()
        tokens_needed = float(len(words))

        with self._lock:
            bucket = self._buckets.get(stream_id)
            if bucket is None:
                bucket = TokenBucket(self.normal_rate_per_minute)
                self._buckets[stream_id] = bucket

            if priority == "high":
                bucket.rate_per_minute = self.high_rate_per_minute
                bucket.tokens_per_second = self.high_rate_per_minute / 60.0
            else:
                bucket.rate_per_minute = self.normal_rate_per_minute
                bucket.tokens_per_second = self.normal_rate_per_minute / 60.0

        return bucket.consume(tokens_needed)
