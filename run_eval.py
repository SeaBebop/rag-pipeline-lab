"""Score retrieval on eval/questions.jsonl: does an expected page appear in the top-k?

Usage:  python run_eval.py [-k 5] [-a]
By default retrieval only (no LLM), so it is free and fast to re-run after every change.
-a also asks the LLM to answer every question (needs LLM_MODEL) and puts each answer
in the report for you to review.
Hit rate and MRR use answerable questions only; unanswerable ones just show what was retrieved.
"""
import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path

from evidence import compute_evidence_metrics
from ingest import CHUNK_SIZE, OVERLAP, read_index_info
from perf import summarize
from query import build_prompt, generate_timed, retrieve
from scoring import CUTOFFS, compute_metrics, expected_of, failure_type
from store import EMBED_MODEL

QUESTIONS = Path("eval/questions.jsonl")
RUNS_DIR = Path("runs")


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

    retrieve(questions[0]["question"], max_k)  # warm-up: first call loads the embedding model, not representative
    all_hits, answers, retrieval_ms, generations = {}, {}, [], []
    for q in questions:
        start = time.perf_counter()
        all_hits[q["id"]] = retrieve(q["question"], max_k)
        retrieval_ms.append((time.perf_counter() - start) * 1000)
        if args.answers:
            result = generate_timed(build_prompt(q["question"], all_hits[q["id"]][: args.k]))
            answers[q["id"]] = result["text"]
            generations.append(result)
    performance = summarize(retrieval_ms, generations)
    chunks_by_id = {i: [{"source": h["source"], "page": h["page"], "text": h["text"]} for h in hs] for i, hs in all_hits.items()}
    evidence_metrics = compute_evidence_metrics(questions, chunks_by_id)
    metrics = compute_metrics(questions, {i: [(h["source"], h["page"]) for h in hs] for i, hs in all_hits.items()})
    ranks = {r["id"]: r["rank"] for r in metrics["questions"]}
    rows = [(q, all_hits[q["id"]], ranks[q["id"]]) for q in questions]
    scored = [r for r in rows if r[0]["answerable"]]
    n = metrics["n_answerable"]

    # Precision/recall are page-level and low by design: few pages are relevant per question.
    summary = [f"- hit@{k}: {metrics['hit'][k]}/{n}" for k in CUTOFFS] + [f"- MRR: {metrics['mrr']:.2f}"]
    summary += [f"- precision@{k}: {metrics['precision'][k]:.2f}" for k in CUTOFFS]
    summary += [f"- recall@{k}: {metrics['recall'][k]:.2f}" for k in CUTOFFS]
    len_m = metrics["lenient"]
    summary += ["", "Lenient (expected + supporting pages count as relevant):"]
    summary += [f"- hit@{k}: {len_m['hit'][k]}/{n}" for k in (1, 5)] + [f"- MRR: {len_m['mrr']:.2f}"]
    summary += [f"- precision@5: {len_m['precision'][5]:.2f}"]
    ev = evidence_metrics
    summary += ["", "Evidence-based (an answer fragment from the paper appears in a retrieved chunk):"]
    summary += [f"- hit@{k}: {ev['hit'][k]}/{ev['n_answerable']}" for k in (1, 3, 5)]
    summary += [f"- MRR: {ev['mrr']:.2f}", f"- fragment coverage@5: {ev['coverage'][5]:.2f}"]
    p = performance
    summary += ["", "Performance:", f"- retrieval latency: median {p['retrieval_ms_median']:.0f} ms, p95 {p['retrieval_ms_p95']:.0f} ms"]
    if "generation_s_median" in p:
        summary += [
            f"- generation latency: median {p['generation_s_median']:.1f} s, p95 {p['generation_s_p95']:.1f} s",
            f"- tokens per query: {p['prompt_tokens_avg']:.0f} prompt, {p['completion_tokens_avg']:.0f} completion",
        ]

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
    retrieval_mode = os.environ.get("RETRIEVAL", "vector")
    RUNS_DIR.mkdir(exist_ok=True)
    path = RUNS_DIR / f"eval_{now:%Y-%m-%d_%H%M%S}.md"
    info = read_index_info()
    path.write_text(
        f"# Retrieval eval {now:%Y-%m-%d %H:%M:%S}\n\n"
        f"## Settings\n\n- run name: {args.name or '-'}\n- extractor: {info.get('extractor', 'unknown')}\n"
        f"- chunking: {info.get('chunking', 'page')}\n- retrieval: {retrieval_mode}\n"
        f"- chunk size / overlap: {info.get('chunk_size', CHUNK_SIZE)} / {info.get('overlap', OVERLAP)} {info.get('chunk_unit', 'characters')}\n"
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
                "retrieval": retrieval_mode,
                "performance": performance,
                "evidence": evidence_metrics,
                "chunks": chunks_by_id,
                "llm": os.environ.get("LLM_MODEL") if args.answers else None,
                "metrics": {k: v for k, v in metrics.items() if k != "questions"},
                "questions": metrics["questions"],
            },
            indent=1,
        ),
        encoding="utf-8",
    )

    print("\n".join(summary))
    print()
    print("\n".join(table))
    print(f"\nReport saved: {path}")
