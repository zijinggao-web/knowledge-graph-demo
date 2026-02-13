"""Knowledge graph CRUD operations via Neo4j."""

from app.db import get_driver
from app.schemas import EntityCreate, RelationCreate, Triple


# ── Entity operations ──────────────────────────────────────────────

def create_entity(entity: EntityCreate) -> dict:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            """
            MERGE (e:Entity {name: $name})
            SET e.type = $type, e += $props
            RETURN e.name AS name, e.type AS type
            """,
            name=entity.name,
            type=entity.type,
            props=entity.properties,
        )
        return result.single().data()


def get_entity(name: str) -> dict | None:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            """
            MATCH (e:Entity {name: $name})
            RETURN e.name AS name, e.type AS type, properties(e) AS properties
            """,
            name=name,
        )
        record = result.single()
        return record.data() if record else None


def list_entities(type_filter: str | None = None, limit: int = 50) -> list[dict]:
    driver = get_driver()
    query = "MATCH (e:Entity)"
    params = {"limit": limit}
    if type_filter:
        query += " WHERE e.type = $type"
        params["type"] = type_filter
    query += " RETURN e.name AS name, e.type AS type ORDER BY e.name LIMIT $limit"
    with driver.session() as session:
        result = session.run(query, **params)
        return [r.data() for r in result]


def delete_entity(name: str) -> bool:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            "MATCH (e:Entity {name: $name}) DETACH DELETE e RETURN count(e) AS cnt",
            name=name,
        )
        return result.single()["cnt"] > 0


# ── Relation operations ────────────────────────────────────────────

def create_relation(rel: RelationCreate) -> dict:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            f"""
            MATCH (a:Entity {{name: $source}})
            MATCH (b:Entity {{name: $target}})
            MERGE (a)-[r:{_safe_rel_type(rel.relation)}]->(b)
            SET r += $props
            RETURN a.name AS source, type(r) AS relation, b.name AS target
            """,
            source=rel.source,
            target=rel.target,
            props=rel.properties,
        )
        record = result.single()
        if record is None:
            raise ValueError(f"Source '{rel.source}' or target '{rel.target}' entity not found")
        return record.data()


def get_neighbors(name: str, depth: int = 1) -> list[dict]:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            f"""
            MATCH (e:Entity {{name: $name}})-[r*1..{min(depth, 5)}]-(neighbor:Entity)
            UNWIND r AS rel
            WITH startNode(rel) AS s, rel, endNode(rel) AS t
            RETURN DISTINCT
                s.name AS source, s.type AS source_type,
                type(rel) AS relation,
                t.name AS target, t.type AS target_type
            """,
            name=name,
        )
        return [r.data() for r in result]


def get_all_triples(limit: int = 200) -> list[dict]:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            """
            MATCH (a:Entity)-[r]->(b:Entity)
            RETURN a.name AS source, a.type AS source_type,
                   type(r) AS relation,
                   b.name AS target, b.type AS target_type
            LIMIT $limit
            """,
            limit=limit,
        )
        return [r.data() for r in result]


def shortest_path(source: str, target: str) -> list[dict]:
    driver = get_driver()
    with driver.session() as session:
        result = session.run(
            """
            MATCH p = shortestPath(
                (a:Entity {name: $source})-[*..10]-(b:Entity {name: $target})
            )
            UNWIND relationships(p) AS rel
            RETURN startNode(rel).name AS source,
                   type(rel) AS relation,
                   endNode(rel).name AS target
            """,
            source=source,
            target=target,
        )
        return [r.data() for r in result]


# ── Batch import ───────────────────────────────────────────────────

def import_triples(triples: list[Triple]) -> int:
    driver = get_driver()
    count = 0
    with driver.session() as session:
        for t in triples:
            session.run(
                f"""
                MERGE (a:Entity {{name: $source}})
                SET a.type = $source_type
                MERGE (b:Entity {{name: $target}})
                SET b.type = $target_type
                MERGE (a)-[:{_safe_rel_type(t.relation)}]->(b)
                """,
                source=t.source,
                source_type=t.source_type,
                target=t.target,
                target_type=t.target_type,
            )
            count += 1
    return count


# ── Helpers ────────────────────────────────────────────────────────

def _safe_rel_type(name: str) -> str:
    """Sanitize relationship type to prevent injection."""
    cleaned = "".join(c if c.isalnum() or c == "_" else "_" for c in name)
    return cleaned.upper()
