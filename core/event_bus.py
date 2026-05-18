"""Event Bus — Pub/Sub system for inter-agent communication"""
import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Coroutine, Dict, List, Optional
from uuid import uuid4

logger = logging.getLogger(__name__)

@dataclass
class Event:
    id: str = field(default_factory=lambda: str(uuid4())[:8])
    type: str = ""
    source: str = ""
    target: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    priority: int = 0  # 0=normal, 1=high, 2=critical

class EventBus:
    _instance: Optional["EventBus"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._subscribers: Dict[str, List[Callable]] = {}
        self._history: List[Event] = []
        self._max_history = 1000
        self._event_count = 0
        self._lock = asyncio.Lock()

    async def publish(self, event: Event) -> int:
        async with self._lock:
            self._history.append(event)
            if len(self._history) > self._max_history:
                self._history = self._history[-self._max_history:]
            self._event_count += 1

        handlers = self._subscribers.get(event.type, [])
        wildcard_handlers = self._subscribers.get("*", [])
        all_handlers = handlers + wildcard_handlers

        if not all_handlers:
            logger.debug(f"No handlers for event: {event.type}")
            return 0

        delivered = 0
        for handler in all_handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
                delivered += 1
            except Exception as e:
                logger.error(f"Handler error for {event.type}: {e}")

        logger.debug(f"Event {event.type} delivered to {delivered}/{len(all_handlers)} handlers")
        return delivered

    def subscribe(self, event_type: str, handler: Callable) -> None:
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        logger.debug(f"Subscribed to {event_type}")

    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        if event_type in self._subscribers:
            self._subscribers[event_type] = [
                h for h in self._subscribers[event_type] if h != handler
            ]

    def get_history(self, event_type: Optional[str] = None, limit: int = 50) -> List[Event]:
        events = self._history
        if event_type:
            events = [e for e in events if e.type == event_type]
        return events[-limit:]

    @property
    def stats(self) -> Dict[str, Any]:
        return {
            "total_events": self._event_count,
            "subscriber_count": sum(len(h) for h in self._subscribers.values()),
            "event_types": list(self._subscribers.keys()),
            "history_size": len(self._history),
        }

    def reset(self):
        self._subscribers.clear()
        self._history.clear()
        self._event_count = 0
