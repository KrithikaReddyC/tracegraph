"""
Embedding store — encodes page content chunks using OpenAI embeddings
and stores them in a FAISS index alongside graph node metadata.
"""
import os
import pickle
import numpy as np
import faiss
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

INDEX_PATH = "data/faiss.bin"
CHUNKS_PATH = "data/chunks.pkl"
client = OpenAI()


def _embed(text: str) -> np.ndarray:
    resp = client.embeddings.create(
        model="text-embedding-3-small",
        input=text[:8000],
    )
    return np.array(resp.data[0].embedding, dtype=np.float32)


def load_store() -> tuple[faiss.IndexFlatL2 | None, list]:
    if os.path.exists(INDEX_PATH) and os.path.exists(CHUNKS_PATH):
        index = faiss.read_index(INDEX_PATH)
        with open(CHUNKS_PATH, "rb") as f:
            chunks = pickle.load(f)
        return index, chunks
    return None, []


def add_document(url: str, title: str, content: str):
    """Chunk content, embed, and add to FAISS index."""
    index, chunks = load_store()

    # Simple fixed-size chunking
    words = content.split()
    raw_chunks = [" ".join(words[i:i+200]) for i in range(0, len(words), 180)]

    os.makedirs("data", exist_ok=True)
    new_vecs = []
    for chunk in raw_chunks:
        vec = _embed(chunk)
        new_vecs.append(vec)
        chunks.append({"url": url, "title": title, "text": chunk})

    if not new_vecs:
        return

    matrix = np.vstack(new_vecs)
    if index is None:
        index = faiss.IndexFlatL2(matrix.shape[1])

    index.add(matrix)
    faiss.write_index(index, INDEX_PATH)
    with open(CHUNKS_PATH, "wb") as f:
        pickle.dump(chunks, f)


def search(query: str, k: int = 5) -> list[dict]:
    """Return top-k relevant chunks for a query."""
    index, chunks = load_store()
    if index is None or index.ntotal == 0:
        return []
    vec = _embed(query).reshape(1, -1)
    _, indices = index.search(vec, min(k, index.ntotal))
    return [chunks[i] for i in indices[0] if i < len(chunks)]
