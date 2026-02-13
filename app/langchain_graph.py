"""LangChain + Neo4j GraphRAG integration.

Provides natural language querying over the knowledge graph using
GraphCypherQAChain — LLM generates Cypher from user questions,
executes it, and returns a natural language answer.
"""

from langchain_neo4j import Neo4jGraph, GraphCypherQAChain
from langchain_openai import ChatOpenAI
from app.config import get_settings

_chain = None


def _get_chain() -> GraphCypherQAChain:
    global _chain
    if _chain is not None:
        return _chain

    settings = get_settings()
    if not settings.openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is required for natural language graph queries")

    graph = Neo4jGraph(
        url=settings.neo4j_uri,
        username=settings.neo4j_username,
        password=settings.neo4j_password,
    )
    graph.refresh_schema()

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        api_key=settings.openai_api_key,
    )

    _chain = GraphCypherQAChain.from_llm(
        llm=llm,
        graph=graph,
        verbose=True,
        return_intermediate_steps=True,
        allow_dangerous_requests=True,
    )
    return _chain


def ask_graph(question: str) -> dict:
    """Ask a natural language question about the knowledge graph.

    Returns the answer and the generated Cypher query for transparency.
    """
    chain = _get_chain()
    result = chain.invoke({"query": question})

    cypher = ""
    if result.get("intermediate_steps"):
        cypher = result["intermediate_steps"][0].get("query", "")

    return {
        "result": result.get("result", ""),
        "generated_cypher": cypher,
    }
