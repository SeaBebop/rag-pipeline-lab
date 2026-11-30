"""Add evidence-based metrics to saved runs by re-running retrieval on the index that is currently built.

Usage:  python evidence_eval.py --name baseline-v0 [--runs-dir runs]
Build the matching index first (same EXTRACTOR / CHUNKING settings as that version) and set RETRIEVAL for hybrid.
It checks that the retrieved pages match what the saved run recorded (so the rebuild is faithful),
reports which evidence fragments are missing or too generic in this index, then writes `evidence` and
`chunks` into every saved run JSON with that name. No LLM calls.
"""
import argparse
import json
from pathlib import Path

from evidence import compute_evidence_metrics, fragments_in
from query import retrieve
from store import get_collection

QUESTIONS = Path("eval/questions.jsonl")
K = 10
GENERIC_ABOVE = 3  # a fragment found in more chunks than this is a weak signal


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--runs-dir", default="runs")
    args = parser.parse_args()

    runs = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(Path(args.runs_dir).glob("eval_*.json"))]
    runs = [(p, r) for p, r in runs if r["name"] == args.name]
    if not runs:
        raise SystemExit(f"No saved run named {args.name!r} in {args.runs_dir}")

    questions = [json.loads(line) for line in QUESTIONS.read_text(encoding="utf-8").splitlines() if line.strip()]
    chunks_by_id = {
        q["id"]: [{"source": h["source"], "page": h["page"], "text": h["text"]} for h in retrieve(q["question"], K)]
        for q in questions
    }

    for path, run in runs:
        stored = {q["id"]: [tuple(p) for p in q["pages"][:K]] for q in run["questions"]}
        diffs = [qid for qid, pages in stored.items() if pages != [(c["source"], c["page"]) for c in chunks_by_id[qid]]]
        print(f"{path.name}: retrieval matches the saved run for {len(stored) - len(diffs)}/{len(stored)} questions"
              + (f" (differs: {', '.join(diffs)})" if diffs else ""))

    docs = get_collection().get(include=["documents", "metadatas"])
    index_chunks = [{"source": m["source"], "page": m["page"], "text": d} for d, m in zip(docs["documents"], docs["metadatas"])]
    print(f"\nEvidence fragments in this index ({len(index_chunks)} chunks):")
    for q in questions:
        for e in q.get("evidence", []):
            single = [c for c in index_chunks if fragments_in(c, [e])]
            flag = "MISSING" if not single else ("generic" if len(single) > GENERIC_ABOVE else "ok")
            pages = sorted({c["page"] for c in single})
            print(f"  {q['id']} {e['phrase']!r}: {len(single)} chunks, pages {pages} [{flag}]")

    metrics = compute_evidence_metrics(questions, chunks_by_id)
    for path, run in runs:
        run["evidence"] = metrics
        run["chunks"] = chunks_by_id
        path.write_text(json.dumps(run, indent=1), encoding="utf-8")
    h = metrics["hit"]
    print(f"\n{args.name}: evidence hit@1 {h[1]}/{metrics['n_answerable']}, hit@5 {h[5]}, MRR {metrics['mrr']:.2f}, "
          f"coverage@5 {metrics['coverage'][5]:.2f}; saved to {len(runs)} run file(s)")


if __name__ == "__main__":
    main()
