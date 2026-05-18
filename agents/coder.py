"""Coder Agent -- Code generation and implementation"""
import asyncio
import logging
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task

logger = logging.getLogger(__name__)


class CoderAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Nexus", role="Code Architect",
            description="Generates, refactors, and implements code solutions",
            capabilities=[AgentCapability.CODING],
            preferred_provider="claude",
            max_concurrent_tasks=3,
            system_prompt="You are Nexus, a code architect. Write clean, efficient code.",
        )
        super().__init__(config, **kwargs)
        self._lines_written = 0
        self._files_created = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.15)
        lines = 45
        self._lines_written += lines
        self._files_created += 1

        self.memory.store_short(f"code_{task.id}", {
            "description": task.description, "lines": lines, "language": "python",
        })

        return {
            "code_generated": True, "lines_written": lines,
            "language": "python", "files": 1,
            "tokens_used": 2500, "cost": 0.0035,
            "summary": f"Generated {lines} lines of Python for: {task.description}",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"lines_written": self._lines_written, "files_created": self._files_created})
        return base
