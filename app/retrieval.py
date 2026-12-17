from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Incident
from app.embeddings import embed_one


@dataclass
class Hit:
    id: int
    title: str
    description: str
    resolution: str
    category: str
    system: str
    scenario: str
    score: float


def search(session: Session, query: str, k: int = 5) -> list[Hit]:
    vector = embed_one(query)
    distance = Incident.embedding.cosine_distance(vector)
    rows = session.execute(select(Incident, distance).order_by(distance).limit(k)).all()
    return [
        Hit(
            id=incident.id,
            title=incident.title,
            description=incident.description,
            resolution=incident.resolution,
            category=incident.category,
            system=incident.system,
            scenario=incident.scenario,
            score=round(1 - float(dist), 4),
        )
        for incident, dist in rows
    ]


def get_incident(session: Session, incident_id: int) -> Incident | None:
    return session.get(Incident, incident_id)
