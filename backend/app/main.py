"""FastAPI application with CORS, WebSocket, and lifespan management."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import dispose_db, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup, dispose on shutdown."""
    await init_db()
    yield
    await dispose_db()


app = FastAPI(
    title="AutoAgent v5",
    description="Hybrid Search Orchestrator for multi-objective agent optimization",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
from app.api.dashboard import router as dashboard_router
from app.api.experiments import router as experiments_router
from app.api.pareto import router as pareto_router
from app.api.trees import router as trees_router
from app.api.websocket import router as ws_router

app.include_router(trees_router)
app.include_router(experiments_router)
app.include_router(pareto_router)
app.include_router(dashboard_router)
app.include_router(ws_router)

# Deployments and constraints inline to avoid circular imports
from app.api.deployments import router as deployments_router
from app.api.constraints import router as constraints_router

app.include_router(deployments_router)
app.include_router(constraints_router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}
