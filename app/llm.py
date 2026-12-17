import anthropic
import httpx

from app.config import get_settings
from app.retrieval import Hit

SYSTEM_PROMPT = (
    "Eres un asistente de soporte informatico. Responde en espanol, de forma breve y practica, "
    "usando solo la informacion de las incidencias que se te dan. El usuario describe su problema "
    "con otras palabras que las incidencias: si alguna incidencia trata del mismo tipo de problema, "
    "aunque no coincida palabra por palabra, explica su solucion y cita su numero con el formato "
    "[#id]. Cita siempre los numeros que uses. Di que no hay informacion suficiente solo si "
    "ninguna incidencia tiene relacion con el problema."
)


class LLMUnavailable(Exception):
    pass


def build_context(hits: list[Hit]) -> str:
    return "\n\n".join(
        f"[#{hit.id}] {hit.title} ({hit.system})\nProblema: {hit.description}\nSolucion: {hit.resolution}"
        for hit in hits
    )


def build_user_message(question: str, hits: list[Hit]) -> str:
    return f"Incidencias relacionadas:\n\n{build_context(hits)}\n\nPregunta: {question}"


def _ask_anthropic(user_message: str) -> str:
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise LLMUnavailable("ANTHROPIC_API_KEY is not set")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    try:
        message = client.messages.create(
            model=settings.anthropic_model,
            max_tokens=600,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
    except anthropic.APIError as error:
        raise LLMUnavailable(f"Anthropic request failed: {error}") from error
    return "".join(block.text for block in message.content if block.type == "text")


def _ask_ollama(user_message: str) -> str:
    settings = get_settings()
    try:
        response = httpx.post(
            f"{settings.ollama_url}/api/chat",
            json={
                "model": settings.ollama_model,
                "stream": False,
                "think": False,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
            },
            timeout=300,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise LLMUnavailable(f"Ollama is not reachable: {error}") from error
    return response.json()["message"]["content"]


def answer(question: str, hits: list[Hit]) -> str:
    user_message = build_user_message(question, hits)
    if get_settings().llm_provider == "anthropic":
        return _ask_anthropic(user_message)
    return _ask_ollama(user_message)
