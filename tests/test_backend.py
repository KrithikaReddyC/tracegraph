import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


# ── Graph builder ──────────────────────────────────────────────────────────

def test_extract_entities_returns_list():
    from backend.src.graph.builder import extract_entities
    result = extract_entities("Apple was founded by Steve Jobs in California.")
    assert isinstance(result, list)
    assert all("text" in e and "label" in e for e in result)


def test_add_page_creates_nodes(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    from backend.src.graph.builder import add_page
    G = add_page("https://example.com", "Test Page", "OpenAI was founded in San Francisco by Sam Altman.")
    assert G.has_node("https://example.com")
    assert G.number_of_nodes() > 1


# ── API ────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def client():
    from backend.src.api.app import app
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_ingest_empty_content(client):
    r = client.post("/ingest", json={"url": "https://x.com", "title": "X", "content": "  "})
    assert r.status_code == 400


def test_query_empty_question(client):
    r = client.post("/query", json={"question": ""})
    assert r.status_code == 400


def test_get_graph(client):
    r = client.get("/graph")
    assert r.status_code == 200
    data = r.json()
    assert "nodes" in data and "edges" in data
