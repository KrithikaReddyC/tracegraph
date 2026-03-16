# TraceGraph — Browsing History as a Knowledge Graph

Turn everything you browse into a connected, queryable **knowledge graph**. TraceGraph extracts entities from pages, builds a graph of relationships, and lets you ask questions over your entire browsing history using **GraphRAG**.

## Architecture

```
Page Content (URL + text)
        │
        ▼
spaCy NER Entity Extraction
  Persons, Orgs, Locations, Concepts
        │
        ├──────────────────────────────┐
        ▼                              ▼
NetworkX Knowledge Graph        FAISS Vector Index
  Nodes: pages + entities        OpenAI embeddings
  Edges: mentions, co-occurs     Semantic chunk search
        │                              │
        └──────────┬───────────────────┘
                   ▼
           GraphRAG Engine
     Graph context + semantic retrieval
     → GPT-4o-mini grounded answer
                   │
                   ▼
         FastAPI Backend  +  React Frontend
           (graph viz via React Flow)
```

## Quickstart

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
cp .env.example .env   # add your OpenAI key
uvicorn src.api.app:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## How It Works

1. **Ingest** — paste any page URL + content via the UI or API
2. **Graph** — entities are extracted and linked in a knowledge graph, visualized interactively
3. **Query** — ask natural language questions; GraphRAG retrieves relevant chunks + graph neighbors and generates a grounded answer with source citations

## API

```bash
# Add a page
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "title": "My Article", "content": "..."}'

# Ask a question
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What did I read about neural networks?"}'

# Get full graph
curl http://localhost:8000/graph
```

## Tech Stack

- **Backend**: Python, FastAPI, spaCy (NER), NetworkX (graph), FAISS (vector search), OpenAI
- **Frontend**: React, React Flow (graph viz), Tailwind CSS, Vite
- **Testing**: Pytest + GitHub Actions CI
