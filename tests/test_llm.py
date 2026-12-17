import pytest

from app import llm
from app.llm import build_context
from app.retrieval import Hit


def test_build_context_includes_id_problem_and_solution():
    hit = Hit(7, "Titulo", "Descripcion", "Solucion", "Red", "VPN", "vpn_caida", 0.9)

    context = build_context([hit])

    assert "[#7] Titulo (VPN)" in context
    assert "Problema: Descripcion" in context
    assert "Solucion: Solucion" in context


def test_ollama_answer_reads_chat_message(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"message": {"content": "usa [#7]"}}

    captured = {}

    def fake_post(url, json, timeout):
        captured["url"] = url
        captured["model"] = json["model"]
        return FakeResponse()

    monkeypatch.setattr(llm.httpx, "post", fake_post)
    hit = Hit(7, "Titulo", "Descripcion", "Solucion", "Red", "VPN", "vpn_caida", 0.9)

    assert llm.answer("pregunta", [hit]) == "usa [#7]"
    assert captured["url"].endswith("/api/chat")
    assert captured["model"] == llm.get_settings().ollama_model


def test_ollama_unreachable_raises_unavailable(monkeypatch):
    def fake_post(url, json, timeout):
        raise llm.httpx.ConnectError("down")

    monkeypatch.setattr(llm.httpx, "post", fake_post)

    with pytest.raises(llm.LLMUnavailable):
        llm.answer("pregunta", [])


def test_anthropic_errors_become_unavailable(monkeypatch):
    settings = llm.get_settings()
    monkeypatch.setattr(settings, "llm_provider", "anthropic")
    monkeypatch.setattr(settings, "anthropic_api_key", "key")

    class FailingMessages:
        def create(self, **kwargs):
            raise llm.anthropic.APIConnectionError(request=llm.httpx.Request("POST", "http://x"))

    class FailingClient:
        def __init__(self, api_key):
            self.messages = FailingMessages()

    monkeypatch.setattr(llm.anthropic, "Anthropic", FailingClient)

    with pytest.raises(llm.LLMUnavailable):
        llm.answer("pregunta", [])
