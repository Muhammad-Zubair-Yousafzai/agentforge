# AgentForge

A production-grade multi-agent orchestration framework built from scratch — no LangChain, no LlamaIndex. Demonstrates deep understanding of agent internals: task decomposition, ReAct loops, tool routing, semantic memory, agent handoffs, retry logic, and observability.

Fully local and zero-cost: runs on CPU with Ollama, DuckDuckGo search, and Qdrant.

---

## Architecture

```
User Query
    │
    ▼
TaskPlanner        ← decomposes task into subtasks via LLM
    │
    ▼
AgentRouter        ← topological sort into parallel execution waves
    │
    ├─► ResearcherAgent   (DuckDuckGo search, ReAct loop)
    ├─► AnalystAgent      (calculator + file reader, ReAct loop)
    └─► SummarizerAgent   (synthesis, no tools)
    │
    ▼
HandoffManager     ← formats prior agent results as context
    │
    ▼
SSE Stream         ← real-time events to React frontend
```

**Memory tiers:**
- Short-term: sliding-window `ConversationBuffer` with token budget trimming
- Long-term: Qdrant vector store with `all-MiniLM-L6-v2` embeddings (cosine similarity)

---

## Stack

| Layer | Technology |
|---|---|
| LLM | Ollama — qwen2.5:7b (CPU) |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Vector DB | Qdrant (Docker) |
| Web Search | DuckDuckGo (`ddgs`) |
| Backend | FastAPI + SSE streaming |
| Frontend | React + TypeScript + Vite + Tailwind CSS |
| State | Zustand with localStorage persistence |

---

## Prerequisites

- Python 3.11+
- [Conda](https://docs.conda.io/en/latest/miniconda.html)
- [Docker](https://docs.docker.com/get-docker/)
- [Node.js 18+](https://nodejs.org/)
- [Ollama](https://ollama.com/)

---

## Setup

### 1. Install Ollama and pull the model

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull qwen2.5:7b (4.7 GB — CPU-compatible)
ollama pull qwen2.5:7b
```

### 2. Start Qdrant

```bash
docker compose up -d
```

### 3. Create Python environment

```bash
conda create -n agentforge python=3.11 -y
conda activate agentforge
```

### 4. Install Python dependencies

> Install CPU-only PyTorch first to avoid downloading the 915 MB CUDA build:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pip install -e .
```

### 5. Configure environment

```bash
cp .env.example .env
# Edit .env if you need to change ports or model name
```

### 6. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

---

## Running

**Terminal 1 — Backend:**

```bash
conda activate agentforge
python main.py serve
```

The API starts at `http://localhost:8000`. On first run, `all-MiniLM-L6-v2` (~90 MB) downloads from HuggingFace automatically.

**Terminal 2 — Frontend:**

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173`.

---

## CLI Usage

Run a task directly without the UI:

```bash
conda activate agentforge
python main.py run "Research the latest advances in quantum computing"
```

---

## Frontend

Built with React 18 + TypeScript + Vite + Tailwind CSS. State is managed with Zustand and persisted to localStorage. Responses render as formatted markdown (tables, headings, code blocks) via `react-markdown` + `remark-gfm`.

```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

API calls are proxied to the backend — no CORS config needed in development.

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/tasks/stream` | Run task, stream SSE events |
| `POST` | `/tasks` | Run task, return final result |
| `POST` | `/memory/search` | Semantic search over long-term memory |
| `DELETE` | `/memory/{point_id}` | Delete a memory entry |
| `POST` | `/files/extract` | Extract text from uploaded file (PDF, txt, code) |
| `GET` | `/health` | Health check |

---

## Project Structure

```
portfolio/
├── src/agent_framework/
│   ├── agents/          # ResearcherAgent, AnalystAgent, SummarizerAgent
│   ├── orchestrator/    # TaskPlanner, AgentRouter, HandoffManager, Orchestrator
│   ├── memory/          # ConversationBuffer, QdrantMemoryStore, MemoryManager
│   ├── llm/             # OllamaClient, parser, prompts
│   ├── tools/           # DuckDuckGo search, calculator, file reader
│   ├── observability/   # Tracer (ContextVar spans), RichRenderer
│   ├── api/             # FastAPI routers (tasks, memory, files)
│   └── config.py
├── frontend/            # React + TypeScript UI
├── docker-compose.yml   # Qdrant
├── requirements.txt
└── main.py
```

---

## Key Design Decisions

- **No LLM frameworks** — the ReAct loop, tool routing, and agent handoffs are implemented from scratch to demonstrate internals
- **CPU-first** — qwen2.5:7b runs on 16 GB RAM with no GPU required
- **Two-tier memory** — short-term buffer prevents context overflow; long-term Qdrant store enables cross-conversation recall
- **Async throughout** — `asyncio.gather` for parallel agent waves, async Qdrant client, async embedder via `run_in_executor`
- **Tenacity retries** — exponential backoff on all LLM calls
- **ContextVar tracer** — async-safe span tracking without threading issues
