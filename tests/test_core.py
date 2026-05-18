"""Unit tests for OmniAgent core modules"""
import asyncio
import pytest
from core.event_bus import EventBus, Event
from core.task import Task, TaskDAG, TaskStatus
from core.memory import AgentMemory
from core.metrics import MetricsCollector
from core.planner import TaskPlanner


class TestEventBus:
    def setup_method(self):
        EventBus._instance = None
        self.bus = EventBus()

    def test_subscribe_publish(self):
        received = []
        self.bus.subscribe("test", lambda e: received.append(e))
        asyncio.run(self.bus.publish(Event(type="test", data={"msg": "hello"})))
        assert len(received) == 1
        assert received[0].data["msg"] == "hello"

    def test_wildcard(self):
        received = []
        self.bus.subscribe("*", lambda e: received.append(e))
        asyncio.run(self.bus.publish(Event(type="any")))
        assert len(received) == 1

    def test_stats(self):
        assert self.bus.stats["total_events"] == 0


class TestTask:
    def test_lifecycle(self):
        task = Task(name="Test", task_type="general")
        assert task.status == TaskStatus.PENDING
        task.mark_running()
        assert task.status == TaskStatus.RUNNING
        task.mark_completed({"result": "ok"})
        assert task.status == TaskStatus.COMPLETED

    def test_retry(self):
        task = Task(name="Fail", max_retries=3)
        task.mark_failed("error")
        assert task.can_retry()


class TestTaskDAG:
    def test_dependencies(self):
        dag = TaskDAG()
        t1 = Task(name="A")
        t2 = Task(name="B")
        dag.add_task(t1)
        dag.add_task(t2)
        dag.add_dependency(t2.id, t1.id)
        ready = dag.get_ready_tasks()
        assert len(ready) == 1
        assert ready[0].id == t1.id

    def test_execution_order(self):
        dag = TaskDAG()
        t1 = Task(name="A")
        t2 = Task(name="B")
        t3 = Task(name="C")
        dag.add_task(t1)
        dag.add_task(t2)
        dag.add_task(t3)
        dag.add_dependency(t2.id, t1.id)
        dag.add_dependency(t3.id, t2.id)
        order = dag.get_execution_order()
        assert len(order) == 3


class TestMemory:
    def test_short_term(self):
        mem = AgentMemory()
        mem.store_short("key1", "value1")
        assert mem.recall_short("key1") == "value1"

    def test_long_term(self):
        mem = AgentMemory()
        mem.store_long("key1", {"data": "test"}, importance=0.8)
        assert mem.recall_long("key1")["data"] == "test"

    def test_search(self):
        mem = AgentMemory()
        mem.store_long("research", {"topic": "crypto analysis"})
        results = mem.search_long_term("crypto")
        assert len(results) == 1


class TestMetrics:
    def test_agent_metrics(self):
        m = MetricsCollector()
        m.record_agent_task("agent1", True, tokens=100, cost=0.01)
        stats = m.get_agent_stats("agent1")
        assert stats["tasks_completed"] == 1
        assert stats["total_tokens"] == 100

    def test_provider_metrics(self):
        m = MetricsCollector()
        m.record_provider_call("mimo", 500, 200, 0.001, 150.0)
        stats = m.get_provider_stats("mimo")
        assert stats["requests"] == 1


class TestPlanner:
    def test_research_plan(self):
        p = TaskPlanner()
        tasks = p.decompose("Research crypto trends")
        assert len(tasks) == 3
        assert tasks[0].task_type == "research"

    def test_code_plan(self):
        p = TaskPlanner()
        tasks = p.decompose("Build a REST API")
        assert len(tasks) == 4
