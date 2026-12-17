from app.mcp_server import get_incident_by_id, mcp, search_incidents


def test_search_tool_returns_hits(incidents):
    results = search_incidents("la vpn falla", 2)

    assert results[0]["id"] == 1
    assert len(results) == 2


def test_get_incident_tool(incidents):
    assert get_incident_by_id(3)["title"] == "Buzon lleno"
    assert "error" in get_incident_by_id(999)


def test_server_registers_both_tools():
    import asyncio

    tools = asyncio.run(mcp.list_tools())

    assert {tool.name for tool in tools} == {"search_incidents", "get_incident_by_id"}
