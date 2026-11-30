"""Compare eval runs side by side and write runs/comparison.md.

Usage:  python compare.py            # only runs that were given a name (run_eval.py --name ...)
        python compare.py --all      # every run that has a .json file
Faithfulness comes from your "My review" lines in each run's Markdown report.
"""
import argparse
import json
import re
from pathlib import Path

RUNS_DIR = Path("runs")
REVIEW = re.compile(r"My review: faithful \(y/n\):\s*([yn])", re.IGNORECASE)


def faithfulness(report: Path) -> str:
    if not report.exists():
        return "-"
    marks = REVIEW.findall(report.read_text(encoding="utf-8"))
    return f"{sum(m.lower() == 'y' for m in marks)}/{len(marks)}" if marks else "-"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    runs = [json.loads(p.read_text(encoding="utf-8")) for p in RUNS_DIR.glob("eval_*.json")]
    runs.sort(key=lambda r: r.get("review_report", r["report"]))
    # A re-run with the same name replaces the earlier one.
    runs = list({(r["name"] or r["report"]): r for r in runs}.values())
    runs = [r for r in runs if args.all or r["name"]]
    if not runs:
        raise SystemExit("No runs found. Run `python run_eval.py --name my-experiment` first.")

    def label(r):
        return r["name"] or r["report"].removesuffix(".md")

    lines = [
        "# Experiment comparison\n",
        "| run | extractor | chunk | retrieval | hit@1 | hit@5 | MRR | P@5 | R@5 | lenient MRR | lenient P@5 | faithful | retr. ms (median) | gen s (median) | tokens/query |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in runs:
        m, idx, n = r["metrics"], r["index"], r["metrics"]["n_answerable"]
        review = RUNS_DIR / r.get("review_report", r["report"])
        len_m = m.get("lenient")
        lenient = f"{len_m['mrr']:.2f} | {len_m['precision']['5']:.2f}" if len_m else "- | -"
        perf = r.get("performance", {})
        retr_ms = f"{perf['retrieval_ms_median']:.0f}" if "retrieval_ms_median" in perf else "-"
        gen_s = f"{perf['generation_s_median']:.1f}" if "generation_s_median" in perf else "-"
        tokens = f"{perf['prompt_tokens_avg'] + perf['completion_tokens_avg']:.0f}" if "prompt_tokens_avg" in perf else "-"
        lines.append(
            f"| {label(r)} | {idx.get('extractor', '?')} | {idx.get('chunking', 'page')} {idx.get('chunk_size', '?')}/{idx.get('overlap', '?')} "
            f"| {r.get('retrieval', 'vector')} "
            f"| {m['hit']['1']}/{n} | {m['hit']['5']}/{n} | {m['mrr']:.2f} "
            f"| {m['precision']['5']:.2f} | {m['recall']['5']:.2f} | {lenient} | {faithfulness(review)} "
            f"| {retr_ms} | {gen_s} | {tokens} |"
        )

    lines += ["", "## First-hit rank per question (miss = expected page not retrieved)", ""]
    lines += ["| id | " + " | ".join(label(r) for r in runs) + " |", "|---|" + "---|" * len(runs)]
    by_id = [{q["id"]: q for q in r["questions"]} for r in runs]
    for qid in by_id[0]:
        if not by_id[0][qid]["answerable"]:
            continue
        cells = [str(d[qid]["rank"] or "miss") if qid in d else "-" for d in by_id]
        lines.append(f"| {qid} | " + " | ".join(cells) + " |")

    latest = runs[-1]
    failing = [q for q in latest["questions"] if q["failure"] not in ("ok", "n/a")]
    lines += ["", f"## Retrieval failures in {label(latest)}", ""]
    lines += [f"- {q['id']}: {q['failure']} (rank {q['rank'] or 'none'})" for q in failing] or ["- none"]

    out = RUNS_DIR / "comparison.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
