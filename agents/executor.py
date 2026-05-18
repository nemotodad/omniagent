"""Executor Agent -- Task execution and automation"""
import asyncio
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task


class ExecutorAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Forge", role="Task Executor",
            description="Executes tasks, runs tests, deploys code",
            capabilities=[AgentCapability.EXECUTION],
            preferred_provider="mimo",
            max_concurrent_tasks=5,
            system_prompt="You are Forge, a reliable task executor.",
        )
        super().__init__(config, **kwargs)
        self._executions = 0
        self._deployments = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.08)
        self._executions += 1
        return {
            "executed": True, "exit_code": 0, "output": f"Task '{task.name}' completed successfully",
            "tokens_used": 800, "cost": 0.00016,
            "summary": f"Executed: {task.name}",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"executions": self._executions, "deployments": self._deployments})
        return base
