"""Metrics Collector -- Performance tracking for agents and providers"""
import time
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


class MetricsCollector:
    def __init__(self):
        self._counters: Dict[str, int] = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[float]] = defaultdict(list)
        self._agent_metrics: Dict[str, Dict] = defaultdict(lambda: {
            "tasks_completed": 0, "tasks_failed": 0, "total_tokens": 0,
            "total_cost": 0.0, "avg_latency_ms": 0.0, "latencies": [],
        })
        self._provider_metrics: Dict[str, Dict] = defaultdict(lambda: {
            "requests": 0, "errors": 0, "total_tokens_in": 0,
            "total_tokens_out": 0, "total_cost": 0.0, "latencies": [],
        })
        self._start_time = time.time()

    def increment(self, name: str, value: int = 1, labels: Dict[str, str] = None):
        key = f"{name}:{labels}" if labels else name
        self._counters[key] += value

    def set_gauge(self, name: str, value: float):
        self._gauges[name] = value

    def observe(self, name: str, value: float):
        self._histograms[name].append(value)
        if len(self._histograms[name]) > 10000:
            self._histograms[name] = self._histograms[name][-5000:]

    def record_agent_task(self, agent_id: str, success: bool, tokens: int = 0,
                          cost: float = 0.0, latency_ms: float = 0.0):
        m = self._agent_metrics[agent_id]
        if success:
            m["tasks_completed"] += 1
        else:
            m["tasks_failed"] += 1
        m["total_tokens"] += tokens
        m["total_cost"] += cost
        m["latencies"].append(latency_ms)
        if len(m["latencies"]) > 1000:
            m["latencies"] = m["latencies"][-500:]
        m["avg_latency_ms"] = sum(m["latencies"]) / len(m["latencies"])

    def record_provider_call(self, provider: str, tokens_in: int, tokens_out: int,
                              cost: float, latency_ms: float, error: bool = False):
        m = self._provider_metrics[provider]
        m["requests"] += 1
        if error:
            m["errors"] += 1
        m["total_tokens_in"] += tokens_in
        m["total_tokens_out"] += tokens_out
        m["total_cost"] += cost
        m["latencies"].append(latency_ms)
        if len(m["latencies"]) > 1000:
            m["latencies"] = m["latencies"][-500:]

    def get_agent_stats(self, agent_id: str) -> Dict:
        m = self._agent_metrics[agent_id]
        total = m["tasks_completed"] + m["tasks_failed"]
        return {
            "tasks_completed": m["tasks_completed"],
            "tasks_failed": m["tasks_failed"],
            "total_tokens": m["total_tokens"],
            "total_cost": round(m["total_cost"], 6),
            "success_rate": round(m["tasks_completed"] / total, 4) if total else 0,
            "avg_latency_ms": round(m["avg_latency_ms"], 2),
        }

    def get_provider_stats(self, provider: str) -> Dict:
        m = self._provider_metrics[provider]
        avg_latency = sum(m["latencies"]) / len(m["latencies"]) if m["latencies"] else 0
        return {
            "requests": m["requests"], "errors": m["errors"],
            "error_rate": round(m["errors"] / m["requests"], 4) if m["requests"] else 0,
            "total_tokens_in": m["total_tokens_in"],
            "total_tokens_out": m["total_tokens_out"],
            "total_cost": round(m["total_cost"], 6),
            "avg_latency_ms": round(avg_latency, 2),
        }

    def get_all_agent_stats(self) -> Dict[str, Dict]:
        return {aid: self.get_agent_stats(aid) for aid in self._agent_metrics}

    def get_all_provider_stats(self) -> Dict[str, Dict]:
        return {pid: self.get_provider_stats(pid) for pid in self._provider_metrics}

    def get_platform_stats(self) -> Dict:
        uptime = time.time() - self._start_time
        total_tasks = sum(m["tasks_completed"] + m["tasks_failed"] for m in self._agent_metrics.values())
        total_success = sum(m["tasks_completed"] for m in self._agent_metrics.values())
        total_cost = sum(m["total_cost"] for m in self._agent_metrics.values())
        total_tokens = sum(m["total_tokens"] for m in self._agent_metrics.values())
        return {
            "uptime_seconds": round(uptime), "total_tasks": total_tasks,
            "success_rate": round(total_success / total_tasks, 4) if total_tasks else 0,
            "total_cost": round(total_cost, 6), "total_tokens": total_tokens,
            "active_agents": len(self._agent_metrics),
            "providers_configured": len(self._provider_metrics),
            "counters": dict(self._counters), "gauges": dict(self._gauges),
        }
