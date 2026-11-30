"""Re-score saved eval runs against the current eval/questions.jsonl labels, then refresh the comparison.

Usage:  python rescore.py
Run it after editing labels (for example adding "supporting" pages). It reads the retrieved pages stored in each
runs/eval_*.json, so it needs no re-ingest, no extraction and no LLM calls. The Markdown reports are not rewritten.
"""
import json
from pathlib import Path

from evidence import compute_evidence_metrics
from scoring import compute_metrics

QUESTIONS = Path("eval/questions.jsonl")
RUNS_DIR = Path("runs")


def main():
    questions = [json.loads(line) for line in QUESTIONS.read_text(encoding="utf-8").splitlines() if line.strip()]
    for path in sorted(RUNS_DIR.glob("eval_*.json")):
        run = json.loads(path.read_text(encoding="utf-8"))
        stored = {q["id"]: q["pages"] for q in run["questions"]}
        usable = [q for q in questions if q["id"] in stored]
        metrics = compute_metrics(usable, {q["id"]: stored[q["id"]] for q in usable})
        run["questions"] = metrics.pop("questions")
        run["metrics"] = metrics
        # Evidence scoring needs the stored chunk text (see evidence_eval.py for runs that lack it).
        if "chunks" in run:
            run["evidence"] = compute_evidence_metrics(usable, run["chunks"])
        path.write_text(json.dumps(run, indent=1), encoding="utf-8")
        print(f"{path.name} ({run['name'] or '-'}): hit@1 {metrics['hit'][1]}, MRR {metrics['mrr']:.2f}, "
              f"lenient MRR {metrics['lenient']['mrr']:.2f}")


if __name__ == "__main__":
    main()
