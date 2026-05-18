"""Planner -- Task planning and decomposition engine"""
import logging
from typing import Any, Dict, List
from .task import Task

logger = logging.getLogger(__name__)


class TaskPlanner:
    def __init__(self):
        self._plan_history: List[Dict] = []

    def decompose(self, goal: str, context: Dict[str, Any] = None) -> List[Task]:
        tasks = []
        goal_lower = goal.lower()

        if "analyze" in goal_lower or "research" in goal_lower:
            tasks.append(Task(name="Research", task_type="research", description=f"Research: {goal}"))
            tasks.append(Task(name="Analyze", task_type="research", description=f"Analyze findings for: {goal}"))
            tasks.append(Task(name="Report", task_type="general", description=f"Compile report for: {goal}"))
            tasks[1].dependencies.append(tasks[0].id)
            tasks[2].dependencies.append(tasks[1].id)

        elif "build" in goal_lower or "create" in goal_lower or "develop" in goal_lower:
            tasks.append(Task(name="Plan", task_type="planning", description=f"Plan implementation: {goal}"))
            tasks.append(Task(name="Implement", task_type="coding", description=f"Implement: {goal}"))
            tasks.append(Task(name="Review", task_type="review", description=f"Review code for: {goal}"))
            tasks.append(Task(name="Test", task_type="execution", description=f"Test: {goal}"))
            for i in range(1, len(tasks)):
                tasks[i].dependencies.append(tasks[i-1].id)

        elif "optimize" in goal_lower or "improve" in goal_lower:
            tasks.append(Task(name="Profile", task_type="monitoring", description=f"Profile current state: {goal}"))
            tasks.append(Task(name="Identify", task_type="analysis", description=f"Identify bottlenecks: {goal}"))
            tasks.append(Task(name="Optimize", task_type="optimization", description=f"Apply optimizations: {goal}"))
            tasks[1].dependencies.append(tasks[0].id)
            tasks[2].dependencies.append(tasks[1].id)

        else:
            tasks.append(Task(name="Execute", task_type="general", description=goal))

        self._plan_history.append({"goal": goal, "tasks": len(tasks)})
        return tasks

    def get_stats(self) -> Dict:
        return {
            "total_plans": len(self._plan_history),
            "total_tasks_created": sum(p["tasks"] for p in self._plan_history),
        }
