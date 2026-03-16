"""
GraphRAG query engine — combines FAISS semantic retrieval with
knowledge graph context to answer questions grounded in browsing history.
"""
import networkx as nx
from openai import OpenAI
from src.embeddings.store import search
from src.graph.builder import load_graph

client = OpenAI()

SYSTEM_PROMPT = """You are a knowledge assistant with access to the user's browsing history,
organized as a knowledge graph. Answer the question using ONLY the context below.
If the answer isn't in the context, say "I couldn't find that in your browsing history."

Always mention which page(s) the information came from.

Context:
{context}"""


def _graph_context(query: str, G: nx.DiGraph, top_chunks: list[dict]) -> str:
    """Enrich retrieved chunks with connected graph neighbors."""
    parts = []

    # Semantic chunks
    for chunk in top_chunks:
        parts.append(f"[From: {chunk['title']} ({chunk['url']})]\n{chunk['text']}")

    # Graph neighbors of matched page nodes
    matched_urls = {c["url"] for c in top_chunks}
    for url in matched_urls:
        if url not in G:
            continue
        neighbors = list(G.neighbors(url))[:10]
        if neighbors:
            neighbor_labels = [G.nodes[n].get("text", n) for n in neighbors]
            parts.append(f"[Graph context for {url}]: related concepts → {', '.join(neighbor_labels)}")

    return "\n\n".join(parts)


def query(question: str) -> dict:
    chunks = search(question, k=5)
    G = load_graph()
    context = _graph_context(question, G, chunks)

    if not context.strip():
        return {
            "answer": "No browsing history found. Add some pages first via POST /ingest.",
            "sources": [],
            "graph_nodes_used": 0,
        }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(context=context)},
        {"role": "user", "content": question},
    ]
    resp = client.chat.completions.create(model="gpt-4o-mini", messages=messages, temperature=0)

    return {
        "answer": resp.choices[0].message.content,
        "sources": list({c["url"] for c in chunks}),
        "graph_nodes_used": len(list(G.nodes)),
    }
