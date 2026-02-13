"""Neo4j database connection management."""

from neo4j import GraphDatabase
from app.config import get_settings

_driver = None


def get_driver():
    global _driver
    if _driver is None:
        settings = get_settings()
        _driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_username, settings.neo4j_password),
        )
        _driver.verify_connectivity()
    return _driver


def close_driver():
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None


def init_schema():
    """Create constraints and indexes for the knowledge graph."""
    driver = get_driver()
    constraints = [
        "CREATE CONSTRAINT entity_name IF NOT EXISTS FOR (e:Entity) REQUIRE e.name IS UNIQUE",
        "CREATE INDEX entity_type IF NOT EXISTS FOR (e:Entity) ON (e.type)",
    ]
    with driver.session() as session:
        for stmt in constraints:
            session.run(stmt)
