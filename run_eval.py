"""Score retrieval on eval/questions.jsonl: does an expected page appear in the top-k?

Usage:  python run_eval.py [-k 5] [-a]
By default retrieval only (no LLM), so it is free and fast to re-run after every change.
-a also asks the LLM to answer every question (needs LLM_MODEL; costs a few cents) and puts each answer
in the report for you to review.
Hit rate and MRR use answerable questions only; unanswerable ones just show what was retrieved.
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from ingest import CHUNK_SIZE, OVERLAP, read_index_info
from query import build_prompt, generate, retrieve
from store import EMBED_MODEL

QUESTIONS = Path("eval/questions.jsonl")
RUNS_DIR = Path("runs")
CUTOFFS = (1, 3, 5, 10)


def expected_of(q: dict) -> list[dict]:
    """Normalise to [{"source": ..., "pages": [...]}]; older questions use source + expected_pages."""
    if q.get("expected"):
        return q["expected"]
    return [{"source": q["source"], "pages": q["expected_pages"]}] if q.get("expected_pages") else []


def first_hit_rank(hits: list[dict], expected: list[dict]) -> int | None:
    for rank, h in enumerate(hits, 1):
        if any(h["source"] == e["source"] and h["page"] in e["pages"] for e in expected):
            return rank
    return None


def precision_at(hits: list[dict], expected: list[dict], k: int) -> float:
    """Share of the top-k chunks that come from an expected page."""
    relevant = sum(any(h["source"] == e["source"] and h["page"] in e["pages"] for e in expected) for h in hits[:k])
    return relevant / k


def recall_at(hits: list[dict], expected: list[dict], k: int) -> float:
    """Share of the expected pages that appear in the top-k chunks."""
    wanted = {(e["source"], p) for e in expected for p in e["pages"]}
    found = {(h["source"], h["page"]) for h in hits[:k]} & wanted
    return len(found) / len(wanted)


def failure_type(rank: int | None) -> str:
    if rank is None:
        return "retrieval_miss"
    return "poor_rank" if rank > 1 else "ok"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-k", type=int, default=5, help="how many chunks to show per question in the report")
    parser.add_argument("-a", "--answers", action="store_true", help="also generate an LLM answer per question")
    parser.add_argument("--name", default="", help="label for this run, e.g. docling-clean-v2")
    args = parser.parse_args()
    if args.answers and not os.environ.get("LLM_MODEL"):
        parser.error("-a needs LLM_MODEL set (and OPENAI_API_KEY)")

    questions = [json.loads(line) for line in QUESTIONS.read_text(encoding="utf-8").splitlines() if line.strip()]
    max_k = max(CUTOFFS + (args.k,))

    rows, answers = [], {}
    for q in questions:
        hits = retrieve(q["question"], max_k)
        rank = first_hit_rank(hits, expected_of(q)) if q["answerable"] else None
        rows.append((q, hits, rank))
        if args.answers:
            answers[q["id"]] = generate(build_prompt(q["question"], hits[: args.k]))

    scored = [r for r in rows if r[0]["answerable"]]
    summary = [
        f"- hit@{k}: {sum(1 for _, _, rank in scored if rank and rank <= k)}/{len(scored)}" for k in CUTOFFS
    ]
    mrr = sum(1 / rank for _, _, rank in scored if rank) / len(scored)
    summary.append(f"- MRR: {mrr:.2f}")
    # Precision/recall are page-level and low by design: few pages are relevant per question.
    mean_p = {k: sum(precision_at(h, expected_of(q), k) for q, h, _ in scored) / len(scored) for k in CUTOFFS}
    mean_r = {k: sum(recall_at(h, expected_of(q), k) for q, h, _ in scored) / len(scored) for k in CUTOFFS}
    summary += [f"- precision@{k}: {mean_p[k]:.2f}" for k in CUTOFFS]
    summary += [f"- recall@{k}: {mean_r[k]:.2f}" for k in CUTOFFS]

    failures = [
        f"| {q['id']} | {failure_type(rank)} | {rank or '-'} | {', '.join(f'p{h['page']}' for h in hits[:args.k])} |"
        for q, hits, rank in scored
        if failure_type(rank) != "ok"
    ]
    failure_section = (
        "\n\n## Retrieval failures (answerable questions)\n\n| id | type | first hit rank | top pages |\n|---|---|---|---|\n"
        + "\n".join(failures)
        if failures
        else ""
    )

    table = ["| id | difficulty | answerable | expected | first hit rank | top-1 distance | top pages |", "|---|---|---|---|---|---|---|"]
    for q, hits, rank in rows:
        pages = ", ".join(f"p{h['page']}" for h in hits[: args.k])
        expected = "; ".join(f"{e['source'][:6]} {min(e['pages'])}-{max(e['pages'])}" for e in expected_of(q)) or "-"
        shown_rank = (rank or "miss") if q["answerable"] else "n/a"
        table.append(
            f"| {q['id']} | {q['difficulty']} | {q['answerable']} | {expected} | {shown_rank} | {hits[0]['distance']:.3f} | {pages} |"
        )

    details = []
    for q, hits, rank in rows:
        chunks = "\n\n".join(
            f"**[{i}] {h['source']} p.{h['page']} (distance {h['distance']:.3f})**\n\n````text\n{h['text']}\n````"
            for i, h in enumerate(hits[: args.k], 1)
        )
        checklist = "".join(f"- [ ] {item}\n" for item in q.get("checklist", []))
        answer = (
            f"**LLM answer ({os.environ['LLM_MODEL']})**\n\n{answers[q['id']]}\n\n"
            "My review: faithful (y/n): ; refused when sources lack it (y/n/na): ; notes: \n\n"
            if q["id"] in answers
            else ""
        )
        details.append(
            f"### {q['id']}: {q['question']}\n\n{q['notes'] and 'Note: ' + q['notes']}\n\n"
            f"{checklist and 'Good answer must:' + chr(10) + checklist + chr(10)}{answer}{chunks}"
        )

    now = datetime.now()
    RUNS_DIR.mkdir(exist_ok=True)
    path = RUNS_DIR / f"eval_{now:%Y-%m-%d_%H%M%S}.md"
    info = read_index_info()
    path.write_text(
        f"# Retrieval eval {now:%Y-%m-%d %H:%M:%S}\n\n"
        f"## Settings\n\n- run name: {args.name or '-'}\n- extractor: {info.get('extractor', 'unknown')}\n"
        f"- chunking: {info.get('chunking', 'page')}\n"
        f"- chunk size / overlap: {info.get('chunk_size', CHUNK_SIZE)} / {info.get('overlap', OVERLAP)} characters\n"
        f"- embedding model: {EMBED_MODEL}\n"
        f"- k shown: {args.k}\n- LLM: {os.environ.get('LLM_MODEL') if args.answers else 'not used'}\n"
        f"- questions: {len(questions)} ({len(scored)} answerable)\n\n"
        f"## Summary (answerable questions)\n\n" + "\n".join(summary) + failure_section + "\n\n"
        "## Per question\n\n" + "\n".join(table) + "\n\n## Retrieved chunks\n\n" + "\n\n".join(details) + "\n",
        encoding="utf-8",
    )

    # Machine-readable copy for compare.py.
    path.with_suffix(".json").write_text(
        json.dumps(
            {
                "name": args.name,
                "report": path.name,
                "timestamp": now.isoformat(timespec="seconds"),
                "index": info,
                "llm": os.environ.get("LLM_MODEL") if args.answers else None,
                "metrics": {
                    "n_answerable": len(scored),
                    "hit": {k: sum(1 for _, _, rank in scored if rank and rank <= k) for k in CUTOFFS},
                    "mrr": mrr,
                    "precision": mean_p,
                    "recall": mean_r,
                },
                "questions": [
                    {
                        "id": q["id"],
                        "answerable": q["answerable"],
                        "rank": rank,
                        "failure": failure_type(rank) if q["answerable"] else "n/a",
                        "pages": [[h["source"], h["page"]] for h in hits],
                    }
                    for q, hits, rank in rows
                ],
            },
            indent=1,
        ),
        encoding="utf-8",
    )

    print("\n".join(summary))
    print()
    print("\n".join(table))
    print(f"\nReport saved: {path}")
