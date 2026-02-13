"""FastAPI routes for knowledge graph operations."""

from fastapi import APIRouter, HTTPException, Query
from app import graph_service
from app.schemas import (
    EntityCreate,
    RelationCreate,
    Triple,
    GraphQuery,
    CypherQuery,
)
from app.langchain_graph import ask_graph

router = APIRouter(prefix="/kg", tags=["Knowledge Graph"])


# ── Entity CRUD ────────────────────────────────────────────────────

@router.post("/entities")
def create_entity(entity: EntityCreate):
    return graph_service.create_entity(entity)


@router.get("/entities")
def list_entities(type: str | None = None, limit: int = Query(50, le=500)):
    return graph_service.list_entities(type_filter=type, limit=limit)


@router.get("/entities/{name}")
def get_entity(name: str):
    entity = graph_service.get_entity(name)
    if not entity:
        raise HTTPException(404, f"Entity '{name}' not found")
    return entity


@router.delete("/entities/{name}")
def delete_entity(name: str):
    if not graph_service.delete_entity(name):
        raise HTTPException(404, f"Entity '{name}' not found")
    return {"deleted": name}


# ── Relation operations ────────────────────────────────────────────

@router.post("/relations")
def create_relation(rel: RelationCreate):
    try:
        return graph_service.create_relation(rel)
    except ValueError as e:
        raise HTTPException(404, str(e))


@router.get("/neighbors/{name}")
def get_neighbors(name: str, depth: int = Query(1, ge=1, le=5)):
    return graph_service.get_neighbors(name, depth=depth)


@router.get("/shortest-path")
def shortest_path(source: str, target: str):
    path = graph_service.shortest_path(source, target)
    if not path:
        raise HTTPException(404, "No path found")
    return path


# ── Batch & query ──────────────────────────────────────────────────

@router.post("/triples/import")
def import_triples(triples: list[Triple]):
    count = graph_service.import_triples(triples)
    return {"imported": count}


@router.get("/triples")
def get_all_triples(limit: int = Query(200, le=1000)):
    return graph_service.get_all_triples(limit=limit)


@router.post("/cypher")
def run_cypher(query: CypherQuery):
    """Run a raw Cypher query (for debugging/admin use)."""
    from app.db import get_driver
    driver = get_driver()
    with driver.session() as session:
        result = session.run(query.cypher, **query.params)
        return [r.data() for r in result]


# ── LangChain natural language query ──────────────────────────────

@router.post("/ask")
def ask_knowledge_graph(q: GraphQuery):
    """Ask a natural language question about the knowledge graph."""
    answer = ask_graph(q.question)
    return {"question": q.question, "answer": answer}
