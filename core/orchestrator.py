"""Orchestrator -- Multi-agent task orchestration engine"""
import asyncio
import logging
from typing import Any, Dict, List, Optional
from .agent import BaseAgent, AgentStatus
from .event_bus import EventBus, Event
from .metrics import MetricsCollector
from .task import Task, TaskDAG, TaskStatus

logger = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self, event_bus: Optional[EventBus] = None, metrics: Optional[MetricsCollector] = None):
        self.event_bus = event_bus or EventBus()
        self.metrics = metrics or MetricsCollector()
        self._agents: Dict[str, BaseAgent] = {}
        self._workflows: Dict[str, TaskDAG] = {}
        self._running = False
        self._process_task: Optional[asyncio.Task] = None
        self._completed_tasks = 0
        self._failed_tasks = 0

    def register_agent(self, agent: BaseAgent) -> None:
        self._agents[agent.id] = agent
        self.metrics.set_gauge(f"agent.{agent.id}.status", 1)
        logger.info(f"Registered agent: {agent.name} ({agent.id})")

    def unregister_agent(self, agent_id: str) -> None:
        if agent_id in self._agents:
            del self._agents[agent_id]
            logger.info(f"Unregistered agent: {agent_id}")

    def get_agent_for_task(self, task: Task) -> Optional[BaseAgent]:
        candidates = []
        for agent in self._agents.values():
            if agent.status == AgentStatus.STOPPED:
                continue
            if len(agent._active_tasks) >= agent.config.max_concurrent_tasks:
                continue
            task_caps = set(task.metadata.get("required_capabilities", []))
            agent_caps = set(c.value for c in agent.config.capabilities)
            if task_caps and not task_caps.intersection(agent_caps):
                continue
            candidates.append(agent)
        if not candidates:
            return None
        return min(candidates, key=lambda a: len(a._active_tasks))

    async def submit_task(self, task: Task) -> str:
        agent = self.get_agent_for_task(task)
        if not agent:
            task.status = TaskStatus.QUEUED
            self.metrics.increment("tasks.queued")
            return task.id
        task.assigned_agent = agent.id
        asyncio.create_task(self._run_task(agent, task))
        self.metrics.increment("tasks.submitted")
        return task.id

    async def _run_task(self, agent: BaseAgent, task: Task):
        try:
            result = await agent.process_task(task)
            self._completed_tasks += 1
            self.metrics.record_agent_task(
                agent.id, success=True,
                tokens=result.get("tokens_used", 0),
                cost=result.get("cost", 0.0),
                latency_ms=task.duration_ms or 0,
            )
        except Exception as e:
            self._failed_tasks += 1
            self.metrics.record_agent_task(agent.id, success=False)
            logger.error(f"Task {task.id} failed: {e}")
            if task.can_retry():
                task.retry_count += 1
                task.status = TaskStatus.PENDING
                await self.submit_task(task)

    async def submit_workflow(self, dag: TaskDAG) -> str:
        import uuid
        wf_id = str(uuid.uuid4())[:8]
        self._workflows[wf_id] = dag
        ready = dag.get_ready_tasks()
        for task in ready:
            await self.submit_task(task)
        return wf_id

    async def process_queue(self):
        while self._running:
            for wf_id, dag in self._workflows.items():
                ready = dag.get_ready_tasks()
                for task in ready:
                    if task.status == TaskStatus.PENDING:
                        await self.submit_task(task)
            await asyncio.sleep(0.5)

    async def start(self):
        self._running = True
        self._process_task = asyncio.create_task(self.process_queue())
        await self.event_bus.publish(Event(type="orchestrator.started", source="orchestrator"))
        logger.info("Orchestrator started")

    async def stop(self):
        self._running = False
        if self._process_task:
            self._process_task.cancel()
        for agent in self._agents.values():
            await agent.stop()
        await self.event_bus.publish(Event(type="orchestrator.stopped", source="orchestrator"))
        logger.info("Orchestrator stopped")

    def get_stats(self) -> Dict[str, Any]:
        return {
            "agents": len(self._agents),
            "active_agents": sum(1 for a in self._agents.values() if a.status == AgentStatus.BUSY),
            "workflows": len(self._workflows),
            "completed_tasks": self._completed_tasks,
            "failed_tasks": self._failed_tasks,
            "agents_detail": {aid: a.get_stats() for aid, a in self._agents.items()},
        }
