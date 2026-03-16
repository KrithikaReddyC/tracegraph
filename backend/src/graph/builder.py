"""
Knowledge graph builder — extracts entities and relationships from
page content using spaCy NER, then stores them as nodes/edges in
a NetworkX graph persisted to disk.
"""
import json
import os
import networkx as nx
import spacy
from pathlib import Path

GRAPH_PATH = "data/knowledge_graph.json"
nlp = None  # lazy load


def _get_nlp():
    global nlp
    if nlp is None:
        try:
            nlp = spacy.load("en_core_web_sm")
        except OSError:
            os.system("python -m spacy download en_core_web_sm")
            nlp = spacy.load("en_core_web_sm")
    return nlp


def extract_entities(text: str) -> list[dict]:
    """Extract named entities from text using spaCy."""
    doc = _get_nlp()(text[:5000])  # cap at 5k chars
    return [
        {"text": ent.text.strip(), "label": ent.label_}
        for ent in doc.ents
        if len(ent.text.strip()) > 1
    ]


def load_graph() -> nx.DiGraph:
    if os.path.exists(GRAPH_PATH):
        data = json.loads(Path(GRAPH_PATH).read_text())
        return nx.node_link_graph(data)
    return nx.DiGraph()


def save_graph(G: nx.DiGraph):
    os.makedirs("data", exist_ok=True)
    Path(GRAPH_PATH).write_text(json.dumps(nx.node_link_data(G)))


def add_page(url: str, title: str, content: str) -> nx.DiGraph:
    """
    Add a browsed page to the knowledge graph.
    - Page URL becomes a node
    - Extracted entities become nodes linked to the page
    - Co-occurring entities on the same page are linked to each other
    """
    G = load_graph()
    entities = extract_entities(content)

    # Add page node
    G.add_node(url, type="page", title=title, url=url)

    entity_texts = []
    for ent in entities:
        node_id = f"{ent['label']}:{ent['text']}"
        G.add_node(node_id, type="entity", label=ent["label"], text=ent["text"])
        G.add_edge(url, node_id, relation="mentions")
        entity_texts.append(node_id)

    # Link co-occurring entities
    for i, a in enumerate(entity_texts):
        for b in entity_texts[i+1:i+4]:  # connect nearby entities
            if not G.has_edge(a, b):
                G.add_edge(a, b, relation="co-occurs")

    save_graph(G)
    return G


def get_graph_data() -> dict:
    """Return graph as node/edge lists for frontend visualization."""
    G = load_graph()
    return {
        "nodes": [{"id": n, **G.nodes[n]} for n in G.nodes],
        "edges": [{"source": u, "target": v, **G.edges[u, v]} for u, v in G.edges],
    }
