from fastapi.testclient import TestClient

from app import llm
from app.api import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_search_returns_closest_incident_first(incidents):
    response = client.get("/search", params={"q": "problema con la impresora", "k": 2})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert body[0]["id"] == 2
    assert body[0]["score"] > body[1]["score"]


def test_search_rejects_short_query(incidents):
    assert client.get("/search", params={"q": "ab"}).status_code == 422


def test_ask_returns_answer_and_sources(incidents, monkeypatch):
    monkeypatch.setattr(llm, "answer", lambda question, hits: f"respuesta con [#{hits[0].id}]")

    response = client.post("/ask", json={"question": "la vpn no conecta"})

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "respuesta con [#1]"
    assert body["sources"][0]["id"] == 1


def test_ask_without_llm_returns_503(incidents, monkeypatch):
    settings = llm.get_settings()
    monkeypatch.setattr(settings, "llm_provider", "anthropic")
    monkeypatch.setattr(settings, "anthropic_api_key", "")

    response = client.post("/ask", json={"question": "la vpn no conecta"})

    assert response.status_code == 503
