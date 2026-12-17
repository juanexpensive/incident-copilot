import anthropic

from app.config import get_settings
from app.retrieval import Hit

SYSTEM_PROMPT = (
    "Eres un asistente de soporte informatico. Responde en espanol, de forma breve y practica, "
    "usando solo la informacion de las incidencias que se te dan. Cita siempre los numeros de "
    "incidencia que uses con el formato [#id]. Si las incidencias no contienen la respuesta, "
    "di claramente que no hay informacion suficiente."
)


class LLMNotConfigured(Exception):
    pass


def build_context(hits: list[Hit]) -> str:
    return "\n\n".join(
        f"[#{hit.id}] {hit.title} ({hit.system})\nProblema: {hit.description}\nSolucion: {hit.resolution}"
        for hit in hits
    )


def answer(question: str, hits: list[Hit]) -> str:
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise LLMNotConfigured("ANTHROPIC_API_KEY is not set")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    message = client.messages.create(
        model=settings.anthropic_model,
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Incidencias relacionadas:\n\n{build_context(hits)}\n\nPregunta: {question}",
            }
        ],
    )
    return "".join(block.text for block in message.content if block.type == "text")
