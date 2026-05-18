"""Agent Memory -- Short-term and long-term memory management"""
import json
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class MemoryEntry:
    key: str
    value: Any
    timestamp: float = field(default_factory=time.time)
    ttl: Optional[float] = None
    importance: float = 0.5
    access_count: int = 0

    @property
    def expired(self) -> bool:
        if self.ttl is None:
            return False
        return (time.time() - self.timestamp) > self.ttl

    def access(self) -> Any:
        self.access_count += 1
        return self.value


class AgentMemory:
    def __init__(self, short_term_size: int = 100, long_term_size: int = 10000):
        self._short_term: deque = deque(maxlen=short_term_size)
        self._long_term: Dict[str, MemoryEntry] = {}
        self._long_term_size = long_term_size
        self._total_reads = 0
        self._total_writes = 0

    def store_short(self, key: str, value: Any, ttl: float = 3600) -> None:
        entry = MemoryEntry(key=key, value=value, ttl=ttl)
        self._short_term.append(entry)
        self._total_writes += 1

    def store_long(self, key: str, value: Any, importance: float = 0.5) -> None:
        if len(self._long_term) >= self._long_term_size:
            self._evict_least_important()
        self._long_term[key] = MemoryEntry(key=key, value=value, importance=importance)
        self._total_writes += 1

    def recall_short(self, key: str) -> Optional[Any]:
        self._total_reads += 1
        for entry in reversed(self._short_term):
            if entry.key == key and not entry.expired:
                return entry.access()
        return None

    def recall_long(self, key: str) -> Optional[Any]:
        self._total_reads += 1
        entry = self._long_term.get(key)
        if entry and not entry.expired:
            return entry.access()
        return None

    def recall(self, key: str) -> Optional[Any]:
        return self.recall_short(key) or self.recall_long(key)

    def search_long_term(self, query: str, limit: int = 10) -> List[Dict]:
        results = []
        query_lower = query.lower()
        for entry in self._long_term.values():
            if not entry.expired:
                value_str = json.dumps(entry.value) if isinstance(entry.value, dict) else str(entry.value)
                if query_lower in value_str.lower():
                    results.append({
                        "key": entry.key, "value": entry.value,
                        "importance": entry.importance, "access_count": entry.access_count,
                    })
        results.sort(key=lambda x: x["importance"], reverse=True)
        return results[:limit]

    def _evict_least_important(self):
        if not self._long_term:
            return
        min_key = min(self._long_term, key=lambda k: self._long_term[k].importance)
        del self._long_term[min_key]

    def get_recent_short(self, limit: int = 10) -> List[Dict]:
        entries = list(self._short_term)[-limit:]
        return [{"key": e.key, "value": e.value, "age_s": time.time() - e.timestamp} for e in entries]

    def cleanup_expired(self) -> int:
        removed = 0
        for key in list(self._long_term.keys()):
            if self._long_term[key].expired:
                del self._long_term[key]
                removed += 1
        return removed

    @property
    def stats(self) -> Dict:
        return {
            "short_term_size": len(self._short_term),
            "long_term_size": len(self._long_term),
            "total_reads": self._total_reads,
            "total_writes": self._total_writes,
        }
