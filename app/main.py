"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db import init_schema, close_driver
from app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create constraints/indexes
    init_schema()
    yield
    # Shutdown: close Neo4j driver
    close_driver()


app = FastAPI(
    title="Knowledge Graph Demo",
    description="Neo4j + FastAPI + LangChain GraphRAG demo",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health")
def health():
    return {"status": "ok"}
