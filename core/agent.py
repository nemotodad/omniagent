"""Base Agent -- Foundation class for all AI agents in the platform"""
import asyncio
import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4

from .event_bus import EventBus, Event
from .memory import AgentMemory
from .task import Task, TaskStatus

logger = logging.getLogger(__name__)


class AgentStatus(str, Enum):
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    STOPPED = "stopped"


class AgentCapability(str, Enum):
    RESEARCH = "research"
    CODING = "coding"
    REVIEW = "review"
    EXECUTION = "execution"
    OPTIMIZATION = "optimization"
    MONITORING = "monitoring"
    PLANNING = "planning"
    REPORTING = "reporting"


@dataclass
class AgentConfig:
    name: str = ""
    role: str = ""
    description: str = ""
    capabilities: List[AgentCapability] = field(default_factory=list)
    preferred_provider: str = "mimo"
    max_concurrent_tasks: int = 3
    timeout: int = 300
    system_prompt: str = ""


class BaseAgent(ABC):
    def __init__(self, config: AgentConfig, event_bus: Optional[EventBus] = None):
        self.id = f"{config.name.lower().replace(' ', '_')}_{str(uuid4())[:6]}"
        self.config = config
        self.status = AgentStatus.IDLE
        self.memory = AgentMemory()
        self.event_bus = event_bus or EventBus()
        self._active_tasks: Dict[str, Task] = {}
        self._task_history: List[Dict] = []
        self._total_tokens = 0
        self._total_cost = 0.0
        self._error_count = 0
        self._start_time = time.time()

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def role(self) -> str:
        return self.config.role

    @property
    def uptime(self) -> float:
        return time.time() - self._start_time

    async def process_task(self, task: Task) -> Dict[str, Any]:
        if len(self._active_tasks) >= self.config.max_concurrent_tasks:
            raise RuntimeError(f"Agent {self.name} at max capacity")

        self._active_tasks[task.id] = task
        task.mark_running()
        self.status = AgentStatus.BUSY

        await self.event_bus.publish(Event(
            type="agent.task_started", source=self.id,
            data={"task_id": task.id, "task_type": task.task_type},
        ))

        start_time = time.time()
        try:
            result = await self._execute(task)
            elapsed = (time.time() - start_time) * 1000
            task.mark_completed(result)

            tokens = result.get("tokens_used", 0)
            cost = result.get("cost", 0.0)
            self._total_tokens += tokens
            self._total_cost += cost

            self._task_history.append({
                "task_id": task.id, "success": True, "duration_ms": elapsed,
                "tokens": tokens, "cost": cost,
            })

            await self.event_bus.publish(Event(
                type="agent.task_completed", source=self.id,
                data={"task_id": task.id, "duration_ms": elapsed, "tokens": tokens},
            ))

            return result

        except Exception as e:
            elapsed = (time.time() - start_time) * 1000
            task.mark_failed(str(e))
            self._error_count += 1

            self._task_history.append({
                "task_id": task.id, "success": False, "duration_ms": elapsed, "error": str(e),
            })

            await self.event_bus.publish(Event(
                type="agent.task_failed", source=self.id,
                data={"task_id": task.id, "error": str(e)},
            ))

            raise

        finally:
            self._active_tasks.pop(task.id, None)
            if not self._active_tasks:
                self.status = AgentStatus.IDLE

    @abstractmethod
    async def _execute(self, task: Task) -> Dict[str, Any]:
        pass

    def get_stats(self) -> Dict[str, Any]:
        return {
            "id": self.id, "name": self.name, "role": self.role,
            "status": self.status.value,
            "capabilities": [c.value for c in self.config.capabilities],
            "active_tasks": len(self._active_tasks),
            "total_tasks": len(self._task_history),
            "total_tokens": self._total_tokens,
            "total_cost": round(self._total_cost, 6),
            "error_count": self._error_count,
            "uptime_seconds": round(self.uptime),
            "preferred_provider": self.config.preferred_provider,
        }

    async def stop(self):
        self.status = AgentStatus.STOPPED
        for task in self._active_tasks.values():
            task.mark_failed("Agent stopped")
        self._active_tasks.clear()
