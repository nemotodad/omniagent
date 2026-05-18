"""OmniAgent -- Universal AI Agent Platform
Main entry point: FastAPI application with WebSocket dashboard"""
import asyncio
import json
import logging
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config.settings import settings
from core.event_bus import EventBus, Event
from core.orchestrator import Orchestrator
from core.metrics import MetricsCollector
from vector_store.store import VectorStore
from providers.mimo import MiMoProvider
from providers.router import ProviderRouter
from workflows.engine import WorkflowEngine
from utils.auth import AuthManager
from utils.cost_tracker import CostTracker
from utils.rate_limiter import RateLimiter
from api.routes import APIRoutes
from api.websocket import WebSocketManager

# Import all agents
from agents.researcher import ResearcherAgent
from agents.coder import CoderAgent
from agents.reviewer import ReviewerAgent
from agents.executor import ExecutorAgent
from agents.optimizer import OptimizerAgent
from agents.monitor import MonitorAgent
from agents.planner_agent import PlannerAgent
from agents.reporter import ReporterAgent

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")
logger = logging.getLogger("omniagent")

# Global instances
event_bus = EventBus()
metrics = MetricsCollector()
orchestrator = Orchestrator(event_bus=event_bus, metrics=metrics)
vector_store = VectorStore()
provider_router = ProviderRouter()
workflow_engine = WorkflowEngine(orchestrator)
auth_manager = AuthManager()
cost_tracker = CostTracker()
rate_limiter = RateLimiter()
ws_manager = WebSocketManager()
api_routes = APIRoutes(orchestrator, vector_store, workflow_engine, auth_manager, cost_tracker)


def setup_agents():
    agent_classes = [
        ResearcherAgent, CoderAgent, ReviewerAgent, ExecutorAgent,
        OptimizerAgent, MonitorAgent, PlannerAgent, ReporterAgent,
    ]
    for cls in agent_classes:
        agent = cls(event_bus=event_bus)
        orchestrator.register_agent(agent)
    logger.info(f"Registered {len(agent_classes)} agents")


def setup_providers():
    provider_router.register_provider(MiMoProvider())
    logger.info("Providers configured")


async def metrics_broadcast():
    while True:
        try:
            stats = orchestrator.metrics.get_platform_stats()
            await ws_manager.send_metrics(stats)
        except Exception as e:
            logger.error(f"Metrics broadcast error: {e}")
        await asyncio.sleep(2)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_agents()
    setup_providers()
    await orchestrator.start()
    asyncio.create_task(metrics_broadcast())
    logger.info("OmniAgent platform started")
    yield
    await orchestrator.stop()
    logger.info("OmniAgent platform stopped")


app = FastAPI(title="OmniAgent", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard.html", {
        "agents": orchestrator.get_stats()["agents_detail"],
        "platform": orchestrator.metrics.get_platform_stats(),
    })


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)


@app.post("/api/tasks")
async def create_task(request: Request):
    body = await request.json()
    return await api_routes.handle_request("POST", "/api/tasks", body)


@app.get("/api/agents")
async def list_agents():
    return await api_routes.handle_request("GET", "/api/agents")


@app.get("/api/providers")
async def list_providers():
    return await api_routes.handle_request("GET", "/api/providers")


@app.get("/api/metrics")
async def get_metrics():
    return await api_routes.handle_request("GET", "/api/metrics")


@app.post("/api/workflows")
async def create_workflow(request: Request):
    body = await request.json()
    return await api_routes.handle_request("POST", "/api/workflows", body)


@app.post("/api/rag/upload")
async def rag_upload(request: Request):
    body = await request.json()
    return await api_routes.handle_request("POST", "/api/rag/upload", body)


@app.get("/api/rag/query")
async def rag_query(q: str, limit: int = 5):
    return await api_routes.handle_request("GET", "/api/rag/query", {"query": q, "limit": limit})


@app.get("/api/cost")
async def get_cost():
    return await api_routes.handle_request("GET", "/api/cost")


@app.get("/api/health")
async def health():
    return await api_routes.handle_request("GET", "/api/health")


@app.post("/api/login")
async def login(request: Request):
    body = await request.json()
    return await api_routes.handle_request("POST", "/api/login", body)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port, log_level="info")
