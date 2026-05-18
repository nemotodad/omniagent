"""Cost Tracker -- Track and optimize AI spending"""
from collections import defaultdict
from typing import Dict


class CostTracker:
    def __init__(self):
        self._provider_costs: Dict[str, float] = defaultdict(float)
        self._task_costs: Dict[str, float] = defaultdict(float)
        self._total_cost = 0.0
        self._daily_budget = 50.0

    def record(self, provider: str, cost: float, task_type: str = "general"):
        self._provider_costs[provider] += cost
        self._task_costs[task_type] += cost
        self._total_cost += cost

    def check_budget(self) -> bool:
        return self._total_cost < self._daily_budget

    def get_cheapest_provider(self) -> str:
        if not self._provider_costs:
            return "mimo"
        return min(self._provider_costs, key=self._provider_costs.get)

    def get_stats(self) -> Dict:
        return {
            "total_cost": round(self._total_cost, 6),
            "by_provider": {k: round(v, 6) for k, v in self._provider_costs.items()},
            "by_task_type": {k: round(v, 6) for k, v in self._task_costs.items()},
            "budget_remaining": round(self._daily_budget - self._total_cost, 6),
        }
