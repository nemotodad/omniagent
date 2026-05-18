"""Workflow Engine -- DAG-based workflow execution"""
import asyncio
import logging
import time
from typing import Any, Dict, List, Optional
from core.task import Task, TaskDAG, TaskStatus
from core.orchestrator import Orchestrator

logger = logging.getLogger(__name__)


class WorkflowEngine:
    def __init__(self, orchestrator: Orchestrator):
        self.orchestrator = orchestrator
        self._workflows: Dict[str, Dict] = {}
        self._execution_count = 0

    async def execute(self, name: str, tasks: List[Task]) -> Dict[str, Any]:
        start = time.time()
        dag = TaskDAG()
        for task in tasks:
            dag.add_task(task)
        for task in tasks:
            for dep_id in task.dependencies:
                dag.add_dependency(task.id, dep_id)

        wf_id = f"wf_{name}_{self._execution_count}"
        self._workflows[wf_id] = {
            "name": name, "status": "running", "tasks": len(tasks),
            "started_at": time.time(),
        }

        await self.orchestrator.submit_workflow(dag)
        self._execution_count += 1

        completed = 0
        failed = 0
        for task in dag.get_all_tasks():
            if task.status == TaskStatus.COMPLETED:
                completed += 1
            elif task.status == TaskStatus.FAILED:
                failed += 1

        elapsed = (time.time() - start) * 1000
        self._workflows[wf_id]["status"] = "completed" if failed == 0 else "partial"
        self._workflows[wf_id]["completed"] = completed
        self._workflows[wf_id]["failed"] = failed
        self._workflows[wf_id]["elapsed_ms"] = elapsed

        return {
            "workflow_id": wf_id, "name": name, "total_tasks": len(tasks),
            "completed": completed, "failed": failed, "elapsed_ms": round(elapsed, 2),
        }

    def get_stats(self) -> Dict:
        return {
            "total_executions": self._execution_count,
            "active_workflows": sum(1 for w in self._workflows.values() if w["status"] == "running"),
        }
