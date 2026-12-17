from dataclasses import asdict

from mcp.server import MCPServer

from app.db import get_session_factory
from app.retrieval import get_incident, search

mcp = MCPServer("incident-copilot")


@mcp.tool()
def search_incidents(query: str, limit: int = 5) -> list[dict]:
    """Search past IT incidents by meaning and return the most similar ones with their resolution."""
    with get_session_factory()() as session:
        return [asdict(hit) for hit in search(session, query, max(1, min(limit, 20)))]


@mcp.tool()
def get_incident_by_id(incident_id: int) -> dict:
    """Return one incident with its description and resolution."""
    with get_session_factory()() as session:
        incident = get_incident(session, incident_id)
        if incident is None:
            return {"error": f"Incident {incident_id} not found"}
        return {
            "id": incident.id,
            "title": incident.title,
            "description": incident.description,
            "resolution": incident.resolution,
            "category": incident.category,
            "system": incident.system,
            "status": incident.status,
            "created": incident.created.isoformat(),
        }


if __name__ == "__main__":
    mcp.run()
