"""Planner Agent -- Strategic planning and task decomposition"""
import asyncio
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task


class PlannerAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Oracle", role="Strategic Planner",
            description="Decomposes complex goals into actionable task plans",
            capabilities=[AgentCapability.PLANNING],
            preferred_provider="claude",
            max_concurrent_tasks=2,
            system_prompt="You are Oracle, a strategic planner.",
        )
        super().__init__(config, **kwargs)
        self._plans_created = 0
        self._tasks_generated = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.12)
        subtasks = 4
        self._plans_created += 1
        self._tasks_generated += subtasks
        return {
            "plan_created": True, "subtasks": subtasks,
            "estimated_time": "15m", "complexity": "medium",
            "tokens_used": 2000, "cost": 0.006,
            "summary": f"Plan created with {subtasks} subtasks for: {task.description}",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"plans_created": self._plans_created, "tasks_generated": self._tasks_generated})
        return base
