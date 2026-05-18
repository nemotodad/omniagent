"""Researcher Agent -- Information gathering and analysis"""
import asyncio
import logging
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task

logger = logging.getLogger(__name__)


class ResearcherAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Atlas", role="Research Specialist",
            description="Gathers, analyzes, and synthesizes information from multiple sources",
            capabilities=[AgentCapability.RESEARCH],
            preferred_provider="mimo",
            max_concurrent_tasks=5,
            system_prompt="You are Atlas, a research specialist. Analyze data thoroughly.",
        )
        super().__init__(config, **kwargs)
        self._sources_checked = 0
        self._findings_count = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.1)  # Simulate processing
        self._sources_checked += 3
        self._findings_count += 1

        self.memory.store_short(f"research_{task.id}", {
            "topic": task.description, "sources": 3, "confidence": 0.85,
        })

        return {
            "findings": f"Research complete for: {task.description}",
            "sources_checked": 3, "confidence": 0.85,
            "tokens_used": 1500, "cost": 0.0003,
            "summary": f"Analyzed 3 sources with 85% confidence for: {task.description}",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"sources_checked": self._sources_checked, "findings_count": self._findings_count})
        return base
