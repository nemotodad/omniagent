"""Rate Limiter -- Token bucket rate limiting"""
import time
from typing import Dict, Tuple


class RateLimiter:
    def __init__(self, requests_per_minute: int = 100):
        self.rpm = requests_per_minute
        self._buckets: Dict[str, list] = {}

    def check(self, key: str) -> Tuple[bool, int]:
        now = time.time()
        if key not in self._buckets:
            self._buckets[key] = []
        self._buckets[key] = [t for t in self._buckets[key] if now - t < 60]
        remaining = self.rpm - len(self._buckets[key])
        if remaining <= 0:
            return False, 0
        self._buckets[key].append(now)
        return True, remaining - 1

    def get_stats(self) -> Dict:
        return {key: len(reqs) for key, reqs in self._buckets.items()}
