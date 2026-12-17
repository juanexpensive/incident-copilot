from app.llm import build_context
from app.retrieval import Hit


def test_build_context_includes_id_problem_and_solution():
    hit = Hit(7, "Titulo", "Descripcion", "Solucion", "Red", "VPN", "vpn_caida", 0.9)

    context = build_context([hit])

    assert "[#7] Titulo (VPN)" in context
    assert "Problema: Descripcion" in context
    assert "Solucion: Solucion" in context
