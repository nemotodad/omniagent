"""Tests for all 8 specialized agents"""
import asyncio
import pytest
from core.event_bus import EventBus
from core.task import Task
from agents.researcher import ResearcherAgent
from agents.coder import CoderAgent
from agents.reviewer import ReviewerAgent
from agents.executor import ExecutorAgent
from agents.optimizer import OptimizerAgent
from agents.monitor import MonitorAgent
from agents.planner_agent import PlannerAgent
from agents.reporter import ReporterAgent


class TestAllAgents:
    def setup_method(self):
        EventBus._instance = None
        self.bus = EventBus()
        self.agents = [
            ResearcherAgent(event_bus=self.bus), CoderAgent(event_bus=self.bus),
            ReviewerAgent(event_bus=self.bus), ExecutorAgent(event_bus=self.bus),
            OptimizerAgent(event_bus=self.bus), MonitorAgent(event_bus=self.bus),
            PlannerAgent(event_bus=self.bus), ReporterAgent(event_bus=self.bus),
        ]

    def test_agent_count(self):
        assert len(self.agents) == 8

    def test_agent_names(self):
        names = [a.name for a in self.agents]
        assert "Atlas" in names
        assert "Nexus" in names
        assert "Sentinel" in names
        assert "Forge" in names
        assert "Prism" in names
        assert "Watcher" in names
        assert "Oracle" in names
        assert "Scribe" in names

    def test_agent_capabilities(self):
        for agent in self.agents:
            assert len(agent.config.capabilities) > 0

    def test_agent_stats(self):
        for agent in self.agents:
            stats = agent.get_stats()
            assert "id" in stats
            assert "name" in stats
            assert "status" in stats


class TestResearcherAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = ResearcherAgent(event_bus=EventBus())
        task = Task(name="Research", task_type="research", description="Test research")
        result = asyncio.run(agent.process_task(task))
        assert "findings" in result
        assert result["tokens_used"] > 0


class TestCoderAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = CoderAgent(event_bus=EventBus())
        task = Task(name="Code", task_type="coding", description="Write function")
        result = asyncio.run(agent.process_task(task))
        assert result["code_generated"] is True
        assert result["lines_written"] > 0


class TestReviewerAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = ReviewerAgent(event_bus=EventBus())
        task = Task(name="Review", task_type="review", description="Check code")
        result = asyncio.run(agent.process_task(task))
        assert result["review_complete"] is True
        assert "quality_score" in result


class TestExecutorAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = ExecutorAgent(event_bus=EventBus())
        task = Task(name="Run", task_type="execution", description="Run tests")
        result = asyncio.run(agent.process_task(task))
        assert result["executed"] is True


class TestOptimizerAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = OptimizerAgent(event_bus=EventBus())
        task = Task(name="Optimize", task_type="optimization", description="Optimize DB")
        result = asyncio.run(agent.process_task(task))
        assert result["optimized"] is True
        assert result["improvement_pct"] > 0


class TestMonitorAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = MonitorAgent(event_bus=EventBus())
        task = Task(name="Check", task_type="monitoring", description="Health check")
        result = asyncio.run(agent.process_task(task))
        assert "healthy" in result
        assert "metrics" in result


class TestPlannerAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = PlannerAgent(event_bus=EventBus())
        task = Task(name="Plan", task_type="planning", description="Plan project")
        result = asyncio.run(agent.process_task(task))
        assert result["plan_created"] is True
        assert result["subtasks"] > 0


class TestReporterAgent:
    def test_execute(self):
        EventBus._instance = None
        agent = ReporterAgent(event_bus=EventBus())
        task = Task(name="Report", task_type="general", description="Generate report")
        result = asyncio.run(agent.process_task(task))
        assert result["report_generated"] is True
        assert result["word_count"] > 0
