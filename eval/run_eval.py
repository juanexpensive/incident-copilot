import argparse
import json
from pathlib import Path

from app.db import get_session_factory
from app.retrieval import search

QUESTIONS = Path(__file__).parent / "questions.jsonl"
KS = (1, 3, 5)


def load_questions() -> list[dict]:
    return [json.loads(line) for line in QUESTIONS.read_text(encoding="ascii").splitlines() if line]


def retrieval_report(questions: list[dict]) -> dict:
    hits_at = {k: 0 for k in KS}
    misses = []
    with get_session_factory()() as session:
        for item in questions:
            found = search(session, item["question"], max(KS))
            scenarios = [hit.scenario for hit in found]
            for k in KS:
                if item["scenario"] in scenarios[:k]:
                    hits_at[k] += 1
            if item["scenario"] not in scenarios[:3]:
                misses.append(
                    {
                        "question": item["question"],
                        "expected": item["scenario"],
                        "got": scenarios[:3],
                    }
                )
    total = len(questions)
    return {
        "questions": total,
        **{f"hit@{k}": round(hits_at[k] / total, 3) for k in KS},
        "misses": misses,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = retrieval_report(load_questions())
    if args.json:
        print(json.dumps(report, indent=2))
        return
    print(f"questions: {report['questions']}")
    for k in KS:
        print(f"hit@{k}: {report[f'hit@{k}'] * 100:.1f}%")
    for miss in report["misses"]:
        print(f"MISS expected={miss['expected']} got={miss['got']} :: {miss['question']}")


if __name__ == "__main__":
    main()
