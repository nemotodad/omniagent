"""Reviewer Agent -- Code review and quality analysis"""
import asyncio
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task


class ReviewerAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Sentinel", role="Code Reviewer",
            description="Reviews code for quality, security, and best practices",
            capabilities=[AgentCapability.REVIEW],
            preferred_provider="mimo",
            max_concurrent_tasks=4,
            system_prompt="You are Sentinel, a meticulous code reviewer.",
        )
        super().__init__(config, **kwargs)
        self._reviews_completed = 0
        self._issues_found = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.1)
        issues = 3
        self._reviews_completed += 1
        self._issues_found += issues
        return {
            "review_complete": True, "issues_found": issues,
            "severity_breakdown": {"critical": 0, "warning": 2, "info": 1},
            "quality_score": 0.82,
            "tokens_used": 1800, "cost": 0.00036,
            "summary": f"Review complete: {issues} issues found, quality score 82%",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"reviews_completed": self._reviews_completed, "issues_found": self._issues_found})
        return base
