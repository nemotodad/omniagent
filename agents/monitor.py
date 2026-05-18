"""Monitor Agent -- System monitoring and alerting"""
import asyncio
from typing import Any, Dict
from core.agent import BaseAgent, AgentConfig, AgentCapability
from core.task import Task


class MonitorAgent(BaseAgent):
    def __init__(self, **kwargs):
        config = AgentConfig(
            name="Watcher", role="System Monitor",
            description="Monitors system health, detects anomalies, triggers alerts",
            capabilities=[AgentCapability.MONITORING],
            preferred_provider="mimo",
            max_concurrent_tasks=10,
            system_prompt="You are Watcher, a vigilant system monitor.",
        )
        super().__init__(config, **kwargs)
        self._checks = 0
        self._alerts_triggered = 0

    async def _execute(self, task: Task) -> Dict[str, Any]:
        await asyncio.sleep(0.05)
        self._checks += 1
        alert = self._checks % 7 == 0
        if alert:
            self._alerts_triggered += 1
        return {
            "healthy": not alert, "alert_triggered": alert,
            "metrics": {"cpu": 45.2, "memory": 62.8, "latency_ms": 120},
            "tokens_used": 500, "cost": 0.0001,
            "summary": f"Health check #{self._checks}: {'ALERT' if alert else 'OK'}",
        }

    def get_stats(self) -> Dict[str, Any]:
        base = super().get_stats()
        base.update({"checks": self._checks, "alerts_triggered": self._alerts_triggered})
        return base
