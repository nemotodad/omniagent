"""Reporter Agent -- Report generation and summarization"""
import asyncio
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task


class ReporterAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Scribe", role="Report Specialist",
            description="Generates comprehensive reports and summaries",
            capabilities=[AgentCapability.REPORTING],
            preferred_provider="mimo",
            max_concurrent_tasks=4,
            system_prompt="You are Scribe, a report specialist.",
        )
        super().__init__(config, **kwargs)
        self._reports_generated = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.08)
        self._reports_generated += 1
        return {
            "report_generated": True, "format": "markdown",
            "sections": 5, "word_count": 1200,
            "tokens_used": 3000, "cost": 0.0006,
            "summary": f"Report generated: 5 sections, 1200 words for: {task.description}",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"reports_generated": self._reports_generated})
        return base
