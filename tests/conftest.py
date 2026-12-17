import os
from datetime import date

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://copilot:copilot@localhost:5432/copilot_test"
)

import psycopg
import pytest
from sqlalchemy import delete
from sqlalchemy.engine import make_url

from app import retrieval
from app.config import get_settings
from app.db import Incident, get_session_factory, init_schema

DIM = get_settings().embedding_dim
TOPICS = ["vpn", "impresora", "correo"]


def vector_for(text: str) -> list[float]:
    lowered = text.lower()
    vector = [0.01] * DIM
    for index, topic in enumerate(TOPICS):
        if topic in lowered:
            vector[index] = 1.0
    return vector


def ensure_database() -> None:
    url = make_url(os.environ["DATABASE_URL"])
    admin = url.set(drivername="postgresql", database="postgres").render_as_string(
        hide_password=False
    )
    with psycopg.connect(admin, autocommit=True) as conn:
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (url.database,)
        ).fetchone()
        if not exists:
            conn.execute(f'CREATE DATABASE "{url.database}"')


@pytest.fixture(scope="session", autouse=True)
def schema():
    ensure_database()
    init_schema()


@pytest.fixture(autouse=True)
def fake_embeddings(monkeypatch):
    monkeypatch.setattr(retrieval, "embed_one", vector_for)


@pytest.fixture
def incidents():
    rows = [
        (
            1,
            "vpn_caida",
            "No conecta la VPN",
            "La vpn no conecta desde casa",
            "Se renovo el certificado",
        ),
        (
            2,
            "impresora_atasco",
            "La impresora no imprime",
            "La impresora tiene la cola parada",
            "Se reinicio la cola",
        ),
        (3, "correo_buzon_lleno", "Buzon lleno", "El correo no deja enviar", "Se amplio la cuota"),
    ]
    with get_session_factory()() as session:
        session.execute(delete(Incident))
        session.add_all(
            Incident(
                id=id_,
                scenario=scenario,
                title=title,
                description=description,
                resolution=resolution,
                category="Red",
                system="Sistema",
                status="resuelta",
                created=date(2026, 1, 1),
                embedding=vector_for(description),
            )
            for id_, scenario, title, description, resolution in rows
        )
        session.commit()
    yield rows
    with get_session_factory()() as session:
        session.execute(delete(Incident))
        session.commit()
