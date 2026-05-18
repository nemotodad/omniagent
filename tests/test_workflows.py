"""Tests for workflow engine and templates"""
import asyncio
import pytest
from core.event_bus import EventBus
from core.orchestrator import Orchestrator
from core.metrics import MetricsCollector
from workflows.engine import WorkflowEngine
from workflows.templates import WorkflowTemplates
from core.task import Task


class TestWorkflowTemplates:
    def test_research_pipeline(self):
        tasks = WorkflowTemplates.research_pipeline("AI trends")
        assert len(tasks) == 3
        assert tasks[0].task_type == "research"

    def test_code_pipeline(self):
        tasks = WorkflowTemplates.code_pipeline("REST API")
        assert len(tasks) == 4
        assert tasks[0].task_type == "planning"

    def test_optimization_pipeline(self):
        tasks = WorkflowTemplates.optimization_pipeline("database")
        assert len(tasks) == 4

    def test_monitoring_pipeline(self):
        tasks = WorkflowTemplates.monitoring_pipeline("server")
        assert len(tasks) == 3


class TestWorkflowEngine:
    def test_execute(self):
        EventBus._instance = None
        bus = EventBus()
        metrics = MetricsCollector()
        orch = Orchestrator(event_bus=bus, metrics=metrics)
        engine = WorkflowEngine(orch)
        tasks = WorkflowTemplates.research_pipeline("test topic")
        result = asyncio.run(engine.execute("test", tasks))
        assert result["total_tasks"] == 3
        assert "workflow_id" in result
