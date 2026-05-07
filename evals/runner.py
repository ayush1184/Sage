"""
Usage:
    uv run python -m evals.runner

Runs all 5 eval cases against the retrieval subgraph directly (not the full
graph) to isolate retrieval quality from routing. Logs pass/fail results to
evals/results/results_<timestamp>.json.
"""
import json
import datetime
from pathlib import Path
from sage.retrieval.subgraph import build_retrieval_subgraph
from evals.cases import EVAL_CASES

RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


def run_evals() -> dict:
    subgraph = build_retrieval_subgraph()
    results = []

    for case in EVAL_CASES:
        output = subgraph.invoke({"query": case.query})
        summary = output.get("summary", "")
        passed = case.pass_fn(summary)

        results.append({
            "id": case.id,
            "query": case.query,
            "summary": summary,
            "passed": passed,
        })
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {case.id}")
        if not passed:
            print(f"       summary: {summary[:160]!r}")

    total = len(results)
    n_passed = sum(r["passed"] for r in results)
    print(f"\n{n_passed}/{total} passed")

    timestamp = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    out_path = RESULTS_DIR / f"results_{timestamp}.json"
    out_path.write_text(
        json.dumps(
            {"timestamp": timestamp, "passed": n_passed, "total": total, "cases": results},
            indent=2,
        )
    )
    print(f"Results written to {out_path}")
    return {"passed": n_passed, "total": total, "cases": results}


if __name__ == "__main__":
    run_evals()
