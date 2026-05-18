"""Scheduler -- Periodic task scheduling and cron-like execution"""
import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Coroutine, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ScheduledTask:
    id: str
    name: str
    callback: Callable
    interval_seconds: float
    last_run: float = 0.0
    run_count: int = 0
    total_time_ms: float = 0.0
    enabled: bool = True
    kwargs: Dict[str, Any] = field(default_factory=dict)


class Scheduler:
    def __init__(self):
        self._tasks: Dict[str, ScheduledTask] = {}
        self._running = False
        self._loop_task: Optional[asyncio.Task] = None

    def schedule(self, task_id: str, name: str, callback: Callable,
                  interval_seconds: float, **kwargs) -> None:
        self._tasks[task_id] = ScheduledTask(
            id=task_id, name=name, callback=callback,
            interval_seconds=interval_seconds, kwargs=kwargs,
        )
        logger.info(f"Scheduled: {name} every {interval_seconds}s")

    def unschedule(self, task_id: str) -> bool:
        return self._tasks.pop(task_id, None) is not None

    async def _run_loop(self):
        while self._running:
            now = time.time()
            for task in self._tasks.values():
                if not task.enabled:
                    continue
                if now - task.last_run >= task.interval_seconds:
                    start = time.time()
                    try:
                        if asyncio.iscoroutinefunction(task.callback):
                            await task.callback(**task.kwargs)
                        else:
                            task.callback(**task.kwargs)
                        elapsed = (time.time() - start) * 1000
                        task.total_time_ms += elapsed
                    except Exception as e:
                        logger.error(f"Scheduled task {task.name} failed: {e}")
                    task.last_run = time.time()
                    task.run_count += 1
            await asyncio.sleep(0.5)

    async def start(self):
        self._running = True
        self._loop_task = asyncio.create_task(self._run_loop())
        logger.info("Scheduler started")

    async def stop(self):
        self._running = False
        if self._loop_task:
            self._loop_task.cancel()
        logger.info("Scheduler stopped")

    def get_stats(self) -> Dict:
        return {
            "total_tasks": len(self._tasks),
            "enabled": sum(1 for t in self._tasks.values() if t.enabled),
            "tasks": {tid: {"name": t.name, "interval": t.interval_seconds,
                           "runs": t.run_count, "enabled": t.enabled}
                     for tid, t in self._tasks.items()},
        }
