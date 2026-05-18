# OmniAgent — Universal AI Agent Platform

A production-grade multi-agent orchestration platform with multi-provider AI routing, RAG pipeline, visual workflow builder, and real-time analytics dashboard.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OmniAgent Platform                        │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │Researcher│ │  Coder   │ │ Reviewer │ │ Executor │       │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘       │
│       │            │            │            │              │
│  ┌────┴─────┐ ┌────┴─────┐ ┌────┴─────┐ ┌────┴─────┐       │
│  │Optimizer │ │ Monitor  │ │ Planner  │ │ Reporter │       │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘       │
│       └────────────┼────────────┼────────────┘              │
│                    ▼            ▼                            │
│            ┌──────────────────────────┐                     │
│            │   Event Bus (Pub/Sub)    │                     │
│            └──────────────────────────┘                     │
│                    ▼            ▼                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Multi-Provider Router                    │   │
│  │  MiMo │ Claude │ GPT │ DeepSeek │ Gemini │ Mistral  │   │
│  └──────────────────────────────────────────────────────┘   │
│                    ▼            ▼                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              RAG Pipeline + Vector Store              │   │
│  │           ChromaDB │ Sentence Transformers            │   │
│  └──────────────────────────────────────────────────────┘   │
│                    ▼            ▼                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           WebSocket Dashboard (FastAPI)               │   │
│  │        Real-time │ Chart.js │ Tailwind CSS            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Features

- **8 Specialized AI Agents** — Researcher, Coder, Reviewer, Executor, Optimizer, Monitor, Planner, Reporter
- **Multi-Provider Routing** — MiMo, Claude, GPT-4, DeepSeek, Gemini, Mistral with intelligent task-to-model matching
- **RAG Pipeline** — ChromaDB vector store with sentence-transformers embeddings
- **Visual Workflow Builder** — DAG-based task scheduling with parallel execution
- **Real-Time Dashboard** — WebSocket-powered live metrics, agent status, cost analytics
- **Cost Optimization** — Token usage tracking, provider cost comparison, auto-routing to cheapest viable model
- **Agent Marketplace** — Plugin system for custom tools and agent capabilities
- **Enterprise Features** — JWT auth, rate limiting, audit logging, multi-tenant support

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, asyncio, WebSocket
- **AI Providers:** MiMo (Xiaomi), Anthropic, OpenAI, DeepSeek, Google Gemini, Mistral
- **Vector Store:** ChromaDB, sentence-transformers
- **Dashboard:** HTML5, Tailwind CSS, Chart.js, WebSocket
- **Database:** SQLite (agent state), ChromaDB (vectors)
- **Testing:** pytest, pytest-asyncio

## Quick Start

```bash
pip install -r requirements.txt
python main.py
# Open http://localhost:8080
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/agents` | GET | List all agents |
| `/api/agents/{id}/status` | GET | Agent status |
| `/api/tasks` | POST | Submit new task |
| `/api/tasks/{id}` | GET | Task status |
| `/api/workflows` | POST | Create workflow |
| `/api/providers` | GET | Provider stats |
| `/api/metrics` | GET | Platform metrics |
| `/api/rag/upload` | POST | Upload documents |
| `/api/rag/query` | POST | Query RAG pipeline |
| `/ws` | WebSocket | Real-time updates |

## Stats

- **50+ files**, 5,500+ lines of production code
- **8 AI agents** with specialized roles
- **6 provider integrations** with intelligent routing
- **Real-time WebSocket** dashboard
- **RAG pipeline** with vector similarity search
- **DAG workflow engine** with parallel execution
