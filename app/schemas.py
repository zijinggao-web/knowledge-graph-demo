"""Pydantic models for request/response."""

from pydantic import BaseModel


class EntityCreate(BaseModel):
    name: str
    type: str = "Concept"
    properties: dict = {}


class RelationCreate(BaseModel):
    source: str  # source entity name
    target: str  # target entity name
    relation: str  # relationship type, e.g. "RELATED_TO"
    properties: dict = {}


class Triple(BaseModel):
    source: str
    source_type: str
    relation: str
    target: str
    target_type: str


class GraphQuery(BaseModel):
    question: str


class CypherQuery(BaseModel):
    cypher: str
    params: dict = {}
