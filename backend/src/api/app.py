"""
FastAPI service:
  POST /ingest        → add a browsed page (URL + content)
  POST /query         → ask a question over browsing history
  GET  /graph         → return full knowledge graph for visualization
  DELETE /graph       → clear all data
  GET  /health
"""
import os
import shutil
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="TraceGraph API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PageRequest(BaseModel):
    url: str
    title: str
    content: str


class QueryRequest(BaseModel):
    question: str


@app.post("/ingest", status_code=201)
def ingest(req: PageRequest):
    from src.graph.builder import add_page
    from src.embeddings.store import add_document
    if not req.content.strip():
        raise HTTPException(400, "Content cannot be empty.")
    G = add_page(req.url, req.title, req.content)
    add_document(req.url, req.title, req.content)
    return {
        "message": "Page ingested.",
        "graph_nodes": G.number_of_nodes(),
        "graph_edges": G.number_of_edges(),
    }


@app.post("/query")
def query(req: QueryRequest):
    if not req.question.strip():
        raise HTTPException(400, "Question cannot be empty.")
    from src.rag.engine import query as rag_query
    return rag_query(req.question)


@app.get("/graph")
def get_graph():
    from src.graph.builder import get_graph_data
    return get_graph_data()


@app.delete("/graph")
def clear_graph():
    for path in ["data/knowledge_graph.json", "data/faiss.bin", "data/chunks.pkl"]:
        if os.path.exists(path):
            os.remove(path)
    return {"message": "Graph cleared."}


@app.get("/health")
def health():
    return {"status": "ok"}
