"""Specialized AI Agents"""
from .researcher import ResearcherAgent
from .coder import CoderAgent
from .reviewer import ReviewerAgent
from .executor import ExecutorAgent
from .optimizer import OptimizerAgent
from .monitor import MonitorAgent
from .planner_agent import PlannerAgent
from .reporter import ReporterAgent

ALL_AGENTS = [
    ResearcherAgent, CoderAgent, ReviewerAgent, ExecutorAgent,
    OptimizerAgent, MonitorAgent, PlannerAgent, ReporterAgent,
]
