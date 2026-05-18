"""OmniAgent Demo -- Interactive demonstration"""
import asyncio
import json
import time


async def demo():
    print("=" * 60)
    print("  OmniAgent -- Universal AI Agent Platform")
    print("=" * 60)
    print()

    # Import core modules
    from core.event_bus import EventBus, Event
    from core.task import Task, TaskDAG
    from core.orchestrator import Orchestrator
    from core.metrics import MetricsCollector
    from core.planner import TaskPlanner
    from vector_store.store import VectorStore
    from providers.mimo import MiMoProvider
    from providers.router import ProviderRouter
    from workflows.engine import WorkflowEngine
    from workflows.templates import WorkflowTemplates

    # Import all agents
    from agents.researcher import ResearcherAgent
    from agents.coder import CoderAgent
    from agents.reviewer import ReviewerAgent
    from agents.executor import ExecutorAgent
    from agents.optimizer import OptimizerAgent
    from agents.monitor import MonitorAgent
    from agents.planner_agent import PlannerAgent
    from agents.reporter import ReporterAgent

    # Initialize
    event_bus = EventBus()
    metrics = MetricsCollector()
    orchestrator = Orchestrator(event_bus=event_bus, metrics=metrics)
    vector_store = VectorStore()

    # Register agents
    agents = [
        ResearcherAgent(event_bus=event_bus), CoderAgent(event_bus=event_bus),
        ReviewerAgent(event_bus=event_bus), ExecutorAgent(event_bus=event_bus),
        OptimizerAgent(event_bus=event_bus), MonitorAgent(event_bus=event_bus),
        PlannerAgent(event_bus=event_bus), ReporterAgent(event_bus=event_bus),
    ]
    for agent in agents:
        orchestrator.register_agent(agent)
    await orchestrator.start()

    print("[1] Agent Fleet")
    for agent in agents:
        print(f"  {agent.name:10s} | {agent.role:25s} | {agent.config.preferred_provider}")
    print()

    # Submit tasks
    print("[2] Task Execution")
    tasks = [
        Task(name="Research BTC", task_type="research", description="Analyze Bitcoin price trends"),
        Task(name="Build API", task_type="coding", description="Create REST API endpoint"),
        Task(name="Review Code", task_type="review", description="Review security module"),
        Task(name="Monitor Health", task_type="monitoring", description="Check system health"),
    ]
    for task in tasks:
        await orchestrator.submit_task(task)
        print(f"  Submitted: {task.name} ({task.id})")
    await asyncio.sleep(1)
    print()

    # Workflow
    print("[3] Workflow Execution")
    templates = WorkflowTemplates()
    workflow_tasks = templates.research_pipeline("DeFi market analysis")
    wf_engine = WorkflowEngine(orchestrator)
    result = await wf_engine.execute("research", workflow_tasks)
    print(f"  Workflow: {result['name']} | Tasks: {result['total_tasks']} | Completed: {result['completed']}")
    print()

    # Provider
    print("[4] Provider Router")
    router = ProviderRouter()
    router.register_provider(MiMoProvider())
    response = await router.route("Analyze market sentiment", task_type="research")
    print(f"  Provider: {response.provider} | Tokens: {response.tokens_in}+{response.tokens_out} | Cost: ${response.cost:.6f}")
    print()

    # Vector Store
    print("[5] RAG Pipeline")
    docs = [
        {"text": "Bitcoin reached all-time high in 2025", "metadata": {"source": "news"}},
        {"text": "Ethereum 2.0 staking rewards increased", "metadata": {"source": "report"}},
        {"text": "DeFi TVL surpasses $200 billion", "metadata": {"source": "analytics"}},
    ]
    ids = vector_store.add_documents(docs)
    results = vector_store.query("crypto market trends")
    print(f"  Documents: {len(ids)} | Query results: {len(results)}")
    if results:
        print(f"  Top match: {results[0]['text'][:60]}... (score: {results[0]['score']})")
    print()

    # Planner
    print("[6] Task Planner")
    planner = TaskPlanner()
    plan = planner.decompose("Build and deploy a multi-agent trading system")
    print(f"  Plan: {len(plan)} tasks generated")
    for i, t in enumerate(plan):
        print(f"    {i+1}. {t.name} ({t.task_type})")
    print()

    # Metrics
    print("[7] Platform Metrics")
    stats = orchestrator.metrics.get_platform_stats()
    print(f"  Tasks: {stats['total_tasks']} | Success: {stats['success_rate']*100:.1f}%")
    print(f"  Tokens: {stats['total_tokens']} | Cost: ${stats['total_cost']:.6f}")
    print(f"  Agents: {stats['active_agents']} | Providers: {stats['providers_configured']}")
    print()

    await orchestrator.stop()
    print("=" * 60)
    print("  Demo complete! Run 'python main.py' for full dashboard.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(demo())
