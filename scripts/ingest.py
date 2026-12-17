import json
from datetime import date
from pathlib import Path

from sqlalchemy import delete

from app.db import Incident, get_session_factory, init_schema
from app.embeddings import embed

DATA = Path(__file__).resolve().parents[1] / "data" / "incidents.jsonl"
BATCH = 64


def load_rows() -> list[dict]:
    return [json.loads(line) for line in DATA.read_text(encoding="ascii").splitlines() if line]


def main() -> None:
    init_schema()
    rows = load_rows()
    with get_session_factory()() as session:
        session.execute(delete(Incident))
        for start in range(0, len(rows), BATCH):
            chunk = rows[start : start + BATCH]
            vectors = embed([f"{row['title']}. {row['description']}" for row in chunk])
            session.add_all(
                Incident(
                    id=row["id"],
                    scenario=row["scenario"],
                    title=row["title"],
                    description=row["description"],
                    resolution=row["resolution"],
                    category=row["category"],
                    system=row["system"],
                    status=row["status"],
                    created=date.fromisoformat(row["created"]),
                    embedding=vector,
                )
                for row, vector in zip(chunk, vectors)
            )
        session.commit()
    print(f"{len(rows)} incidents ingested")


if __name__ == "__main__":
    main()
