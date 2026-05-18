"""Task and TaskDAG — DAG-based task scheduling with dependency resolution"""
import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from uuid import uuid4

class TaskStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"

@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid4())[:12])
    name: str = ""
    task_type: str = "general"
    description: str = ""
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    assigned_agent: str = ""
    dependencies: List[str] = field(default_factory=list)
    priority: int = 0
    max_retries: int = 3
    retry_count: int = 0
    timeout: int = 300
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def mark_running(self):
        self.status = TaskStatus.RUNNING
        self.started_at = datetime.now(timezone.utc).isoformat()

    def mark_completed(self, output: Dict[str, Any] = None):
        self.status = TaskStatus.COMPLETED
        self.output_data = output or {}
        self.completed_at = datetime.now(timezone.utc).isoformat()

    def mark_failed(self, error: str):
        self.status = TaskStatus.FAILED
        self.error = error
        self.completed_at = datetime.now(timezone.utc).isoformat()

    def can_retry(self) -> bool:
        return self.retry_count < self.max_retries

    @property
    def duration_ms(self) -> Optional[float]:
        if self.started_at and self.completed_at:
            start = datetime.fromisoformat(self.started_at)
            end = datetime.fromisoformat(self.completed_at)
            return (end - start).total_seconds() * 1000
        return None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "name": self.name, "task_type": self.task_type,
            "status": self.status.value, "assigned_agent": self.assigned_agent,
            "dependencies": self.dependencies, "priority": self.priority,
            "duration_ms": self.duration_ms, "error": self.error,
        }

class TaskDAG:
    def __init__(self):
        self._tasks: Dict[str, Task] = {}
        self._adjacency: Dict[str, Set[str]] = {}

    def add_task(self, task: Task) -> None:
        self._tasks[task.id] = task
        if task.id not in self._adjacency:
            self._adjacency[task.id] = set()

    def add_dependency(self, task_id: str, depends_on: str) -> None:
        if task_id in self._tasks and depends_on in self._tasks:
            self._tasks[task_id].dependencies.append(depends_on)
            if depends_on not in self._adjacency:
                self._adjacency[depends_on] = set()
            self._adjacency[depends_on].add(task_id)

    def get_ready_tasks(self) -> List[Task]:
        ready = []
        for task in self._tasks.values():
            if task.status != TaskStatus.PENDING:
                continue
            deps_met = all(
                self._tasks[dep].status == TaskStatus.COMPLETED
                for dep in task.dependencies
                if dep in self._tasks
            )
            if deps_met:
                ready.append(task)
        return sorted(ready, key=lambda t: t.priority, reverse=True)

    def get_task(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def get_all_tasks(self) -> List[Task]:
        return list(self._tasks.values())

    def get_stats(self) -> Dict[str, int]:
        stats = {}
        for status in TaskStatus:
            stats[status.value] = sum(1 for t in self._tasks.values() if t.status == status)
        stats["total"] = len(self._tasks)
        return stats

    def get_execution_order(self) -> List[List[str]]:
        levels = []
        remaining = set(self._tasks.keys())
        while remaining:
            level = []
            for tid in list(remaining):
                deps = set(self._tasks[tid].dependencies) & remaining
                if not deps:
                    level.append(tid)
            if not level:
                break
            levels.append(level)
            remaining -= set(level)
        return levels
