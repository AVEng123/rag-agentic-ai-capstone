"""Week 4 offline contract and persistence tests."""
import asyncio
from types import SimpleNamespace
from fastapi.testclient import TestClient
from api.main import app
from src.pipeline.cost import cost_from_usage
from src.pipeline.store import connect

client = TestClient(app)

def test_additive_contract():
    response = client.post("/ask_batched", json={"question": "What is RAG?"})
    assert response.status_code == 200
    data = response.json()
    assert set(("content", "cost_usd", "retries", "confidence", "sources", "schema_version")) <= data.keys()
    assert data["confidence"] == 0.5 and data["sources"] == [] and data["schema_version"] == "v1"

def test_stream():
    response = client.post("/ask", json={"question": "What is RAG?"})
    assert response.status_code == 200
    assert "retrieval-augmented generation" in response.text.lower()

def test_cost():
    usage = SimpleNamespace(prompt_tokens=1000, completion_tokens=500)
    assert cost_from_usage("gpt-4o-mini", usage) == 0.00045

def test_storage_migration(tmp_path):
    with connect(tmp_path / "test.sqlite3") as db:
        names = {row[1] for row in db.execute("PRAGMA table_info(answers)")}
        assert {"cost_usd", "model", "schema_version"} <= names
