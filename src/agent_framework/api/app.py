from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_framework.api.dependencies import get_orchestrator_instance
from agent_framework.api.routers import tasks, memory, files
from agent_framework.api.schemas import HealthResponse
from agent_framework.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialise memory (creates Qdrant collection if needed)
    orchestrator = get_orchestrator_instance()
    await orchestrator.init()
    yield
    # Shutdown: nothing to clean up for now


def create_app() -> FastAPI:
    app = FastAPI(
        title="AgentForge",
        description="A production-grade multi-agent orchestration framework built from scratch.",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(tasks.router)
    app.include_router(memory.router)
    app.include_router(files.router)

    @app.get("/health", response_model=HealthResponse, tags=["health"])
    async def health():
        return HealthResponse(
            ollama_host=settings.ollama_host,
            qdrant_host=f"{settings.qdrant_host}:{settings.qdrant_port}",
        )

    return app
