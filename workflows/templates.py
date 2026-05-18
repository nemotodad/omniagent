"""Workflow Templates -- Pre-built workflow definitions"""
from typing import List
from core.task import Task


class WorkflowTemplates:
    @staticmethod
    def research_pipeline(topic: str) -> List[Task]:
        t1 = Task(name="Gather Data", task_type="research", description=f"Research: {topic}")
        t2 = Task(name="Analyze", task_type="research", description=f"Analyze: {topic}")
        t3 = Task(name="Report", task_type="general", description=f"Report: {topic}")
        t2.dependencies = [t1.id]
        t3.dependencies = [t2.id]
        return [t1, t2, t3]

    @staticmethod
    def code_pipeline(spec: str) -> List[Task]:
        t1 = Task(name="Plan", task_type="planning", description=f"Plan: {spec}")
        t2 = Task(name="Implement", task_type="coding", description=f"Code: {spec}")
        t3 = Task(name="Review", task_type="review", description=f"Review: {spec}")
        t4 = Task(name="Test", task_type="execution", description=f"Test: {spec}")
        t2.dependencies = [t1.id]
        t3.dependencies = [t2.id]
        t4.dependencies = [t3.id]
        return [t1, t2, t3, t4]

    @staticmethod
    def optimization_pipeline(target: str) -> List[Task]:
        t1 = Task(name="Profile", task_type="monitoring", description=f"Profile: {target}")
        t2 = Task(name="Identify", task_type="research", description=f"Bottlenecks: {target}")
        t3 = Task(name="Optimize", task_type="optimization", description=f"Optimize: {target}")
        t4 = Task(name="Verify", task_type="execution", description=f"Verify: {target}")
        t2.dependencies = [t1.id]
        t3.dependencies = [t2.id]
        t4.dependencies = [t3.id]
        return [t1, t2, t3, t4]

    @staticmethod
    def monitoring_pipeline(system: str) -> List[Task]:
        t1 = Task(name="Health Check", task_type="monitoring", description=f"Check: {system}")
        t2 = Task(name="Analyze Logs", task_type="research", description=f"Logs: {system}")
        t3 = Task(name="Generate Alert", task_type="general", description=f"Alert: {system}")
        t2.dependencies = [t1.id]
        t3.dependencies = [t2.id]
        return [t1, t2, t3]
