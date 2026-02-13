"""Seed the knowledge graph with sample data for demo purposes.

Run: python seed.py
"""

import httpx

BASE = "http://localhost:8000/kg"

# Sample knowledge graph: AI/ML technology domain
TRIPLES = [
    # Core concepts
    {"source": "人工智能", "source_type": "领域", "relation": "INCLUDES", "target": "机器学习", "target_type": "领域"},
    {"source": "人工智能", "source_type": "领域", "relation": "INCLUDES", "target": "自然语言处理", "target_type": "领域"},
    {"source": "人工智能", "source_type": "领域", "relation": "INCLUDES", "target": "计算机视觉", "target_type": "领域"},
    {"source": "机器学习", "source_type": "领域", "relation": "INCLUDES", "target": "深度学习", "target_type": "技术"},
    {"source": "机器学习", "source_type": "领域", "relation": "INCLUDES", "target": "强化学习", "target_type": "技术"},
    {"source": "深度学习", "source_type": "技术", "relation": "USES", "target": "神经网络", "target_type": "技术"},

    # Models
    {"source": "GPT-4", "source_type": "模型", "relation": "BELONGS_TO", "target": "大语言模型", "target_type": "技术"},
    {"source": "Claude", "source_type": "模型", "relation": "BELONGS_TO", "target": "大语言模型", "target_type": "技术"},
    {"source": "大语言模型", "source_type": "技术", "relation": "IS_A", "target": "深度学习", "target_type": "技术"},
    {"source": "大语言模型", "source_type": "技术", "relation": "USES", "target": "Transformer", "target_type": "架构"},
    {"source": "Transformer", "source_type": "架构", "relation": "USES", "target": "注意力机制", "target_type": "技术"},

    # Organizations
    {"source": "OpenAI", "source_type": "公司", "relation": "DEVELOPED", "target": "GPT-4", "target_type": "模型"},
    {"source": "Anthropic", "source_type": "公司", "relation": "DEVELOPED", "target": "Claude", "target_type": "模型"},
    {"source": "Google", "source_type": "公司", "relation": "DEVELOPED", "target": "Transformer", "target_type": "架构"},

    # Applications
    {"source": "知识图谱", "source_type": "应用", "relation": "USES", "target": "自然语言处理", "target_type": "领域"},
    {"source": "知识图谱", "source_type": "应用", "relation": "STORED_IN", "target": "Neo4j", "target_type": "工具"},
    {"source": "RAG", "source_type": "技术", "relation": "COMBINES", "target": "知识图谱", "target_type": "应用"},
    {"source": "RAG", "source_type": "技术", "relation": "COMBINES", "target": "大语言模型", "target_type": "技术"},
    {"source": "GraphRAG", "source_type": "技术", "relation": "IS_A", "target": "RAG", "target_type": "技术"},
    {"source": "GraphRAG", "source_type": "技术", "relation": "USES", "target": "知识图谱", "target_type": "应用"},

    # Tech stack
    {"source": "LangChain", "source_type": "框架", "relation": "SUPPORTS", "target": "RAG", "target_type": "技术"},
    {"source": "LangChain", "source_type": "框架", "relation": "INTEGRATES", "target": "Neo4j", "target_type": "工具"},
    {"source": "FastAPI", "source_type": "框架", "relation": "USED_FOR", "target": "API服务", "target_type": "应用"},
]


def main():
    print("Importing triples...")
    resp = httpx.post(f"{BASE}/triples/import", json=TRIPLES)
    resp.raise_for_status()
    print(f"Imported: {resp.json()}")

    print("\n--- All entities ---")
    resp = httpx.get(f"{BASE}/entities")
    for e in resp.json():
        print(f"  [{e['type']}] {e['name']}")

    print("\n--- Neighbors of '大语言模型' (depth=2) ---")
    resp = httpx.get(f"{BASE}/neighbors/大语言模型", params={"depth": 2})
    for r in resp.json():
        print(f"  {r['source']} --[{r['relation']}]--> {r['target']}")

    print("\n--- Shortest path: Anthropic -> 知识图谱 ---")
    resp = httpx.get(f"{BASE}/shortest-path", params={"source": "Anthropic", "target": "知识图谱"})
    for r in resp.json():
        print(f"  {r['source']} --[{r['relation']}]--> {r['target']}")

    print("\nDone! Try the API at http://localhost:8000/docs")
    print("Try natural language query: POST /kg/ask {\"question\": \"哪些公司开发了大语言模型？\"}")


if __name__ == "__main__":
    main()
