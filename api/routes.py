"""API Routes -- REST endpoints for OmniAgent platform"""
import json
import logging
from typing import Any, Dict, Optional
from core.orchestrator import Orchestrator
from core.task import Task
from core.planner import TaskPlanner
from vector_store.store import VectorStore
from workflows.engine import WorkflowEngine
from workflows.templates import WorkflowTemplates
from utils.auth import AuthManager
from utils.cost_tracker import CostTracker

logger = logging.getLogger(__name__)


class APIRoutes:
    def __init__(self, orchestrator: Orchestrator, vector_store: VectorStore,
                 workflow_engine: WorkflowEngine, auth: AuthManager, cost_tracker: CostTracker):
        self.orchestrator = orchestrator
        self.vector_store = vector_store
        self.workflow_engine = workflow_engine
        self.auth = auth
        self.cost_tracker = cost_tracker
        self.planner = TaskPlanner()

    async def handle_request(self, method: str, path: str, body: Dict = None) -> Dict:
        body = body or {}

        if path == "/api/agents" and method == "GET":
            return {"agents": self.orchestrator.get_stats()["agents_detail"]}

        elif path == "/api/tasks" and method == "POST":
            task = Task(
                name=body.get("name", "Unnamed"),
                task_type=body.get("task_type", "general"),
                description=body.get("description", ""),
                input_data=body.get("input", {}),
            )
            task_id = await self.orchestrator.submit_task(task)
            return {"task_id": task_id, "status": "submitted"}

        elif path == "/api/workflows" and method == "POST":
            workflow_type = body.get("type", "research")
            target = body.get("target", "general task")
            templates = WorkflowTemplates()
            if workflow_type == "research":
                tasks = templates.research_pipeline(target)
            elif workflow_type == "code":
                tasks = templates.code_pipeline(target)
            elif workflow_type == "optimize":
                tasks = templates.optimization_pipeline(target)
            else:
                tasks = templates.monitoring_pipeline(target)
            result = await self.workflow_engine.execute(workflow_type, tasks)
            return result

        elif path == "/api/providers" and method == "GET":
            return {"providers": self.orchestrator.metrics.get_all_provider_stats()}

        elif path == "/api/metrics" and method == "GET":
            return self.orchestrator.metrics.get_platform_stats()

        elif path == "/api/rag/upload" and method == "POST":
            docs = body.get("documents", [])
            ids = self.vector_store.add_documents(docs)
            return {"uploaded": len(ids), "ids": ids}

        elif path == "/api/rag/query" and method == "GET":
            query = body.get("query", "")
            results = self.vector_store.query(query, body.get("limit", 5))
            return {"results": results}

        elif path == "/api/cost" and method == "GET":
            return self.cost_tracker.get_stats()

        elif path == "/api/login" and method == "POST":
            token = self.auth.authenticate(body.get("username", ""), body.get("password", ""))
            return {"token": token} if token else {"error": "Invalid credentials"}

        elif path == "/api/health":
            return {"status": "healthy", "version": "1.0.0"}

        return {"error": "Not found", "path": path}
