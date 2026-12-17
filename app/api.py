from dataclasses import asdict

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import llm
from app.config import get_settings
from app.db import get_session_factory
from app.retrieval import search

app = FastAPI(title="Incident Copilot")


def get_session():
    with get_session_factory()() as session:
        yield session


class AskRequest(BaseModel):
    question: str = Field(min_length=3)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/search")
def search_incidents(
    q: str = Query(min_length=3),
    k: int = Query(default=5, ge=1, le=20),
    session: Session = Depends(get_session),
):
    return [asdict(hit) for hit in search(session, q, k)]


@app.post("/ask")
def ask(body: AskRequest):
    with get_session_factory()() as session:
        hits = search(session, body.question, get_settings().top_k)
    try:
        text = llm.answer(body.question, hits)
    except llm.LLMUnavailable:
        raise HTTPException(status_code=503, detail="LLM is not available")
    return {"answer": text, "sources": [asdict(hit) for hit in hits]}
