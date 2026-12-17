import json
import re
import time

from app import llm
from app.config import get_settings
from app.db import get_session_factory
from app.retrieval import search
from eval.run_eval import load_questions

CITATION = re.compile(r"\[#(\d+)\]")


def grade(answer: str, hits, expected: str) -> dict:
    cited = {int(number) for number in CITATION.findall(answer)}
    by_id = {hit.id: hit.scenario for hit in hits}
    valid = cited & set(by_id)
    return {
        "cited": sorted(cited),
        "all_citations_valid": bool(cited) and cited <= set(by_id),
        "cites_correct_scenario": any(by_id[number] == expected for number in valid),
        "only_correct_citations": bool(cited)
        and all(by_id.get(number) == expected for number in cited),
    }


def main() -> None:
    questions = load_questions()
    results = []
    started = time.time()
    with get_session_factory()() as session:
        for item in questions:
            hits = search(session, item["question"], get_settings().top_k)
            answer = llm.answer(item["question"], hits)
            results.append({**item, "answer": answer, **grade(answer, hits, item["scenario"])})
            print(f"{len(results)}/{len(questions)}", flush=True)
    total = len(results)
    correct = sum(row["cites_correct_scenario"] for row in results)
    valid = sum(row["all_citations_valid"] for row in results)
    print(
        f"model: {get_settings().ollama_model if get_settings().llm_provider == 'ollama' else get_settings().anthropic_model}"
    )
    print(f"answers citing the right scenario: {correct}/{total} ({correct / total * 100:.1f}%)")
    strict = sum(row["only_correct_citations"] for row in results)
    print(
        f"answers whose citations are all correct: {strict}/{total} ({strict / total * 100:.1f}%)"
    )
    print(f"answers with only valid citations: {valid}/{total} ({valid / total * 100:.1f}%)")
    print(f"seconds per answer: {(time.time() - started) / total:.1f}")
    with open("eval/answers_report.json", "w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
