"""Audit the 256-token cut-off in the current index: how much text is lost, what it is, and whether answer evidence is hidden.

Usage:  python audit_truncation.py
Reads the index that is currently built. The embedding model reads at most 256 tokens per chunk and drops the rest, so
(1) the share of each over-limit chunk that is never embedded, (2) what kind of text sits in those lost tails, mainly in
the Bates appendix, and (3) whether any evidence fragment from eval/questions.jsonl sits only in a lost tail.
"""
import json
import re
import statistics
from collections import Counter
from pathlib import Path

from evidence import norm_text
from store import get_collection
from tokens import MODEL_LIMIT, count_tokens, visible_end

APPENDIX_FALLBACK_PAGE = 24  # the Bates appendix starts on this page, after the references


def kind(tail: str) -> str:
    lines = [ln for ln in tail.splitlines() if ln.strip()]
    if sum(ln.lstrip().startswith("|") for ln in lines) >= max(1, len(lines) // 2):
        return "table rows"
    if "$$" in tail or tail.count("\\") > 8:
        return "equations (LaTeX)"
    if re.search(r"\(\d{4}\)\.|Journal|Proceedings|arXiv|pp\.", tail):
        return "references"
    return "prose"


def bins(shares):
    edges = [(0, 0.10, "<10%"), (0.10, 0.25, "10-25%"), (0.25, 0.50, "25-50%"), (0.50, 1.01, "50%+")]
    return {label: sum(lo <= s < hi for s in shares) for lo, hi, label in edges}


def main():
    data = get_collection().get(include=["documents", "metadatas"])
    rows = [
        {"id": i, "source": m["source"], "page": m["page"], "n": int(re.search(r"-c(\d+)$", i).group(1)), "text": d}
        for i, d, m in zip(data["ids"], data["documents"], data["metadatas"])
    ]
    for r in rows:
        r["tokens"] = count_tokens(r["text"])
        r["cut"] = visible_end(r["text"])
        r["over"] = r["tokens"] > MODEL_LIMIT
        r["lost_chars"] = len(r["text"]) - r["cut"]
        r["lost_share"] = r["lost_chars"] / len(r["text"])
    bates = sorted((r for r in rows if r["source"].startswith("Bates")), key=lambda r: r["n"])
    start = next((r["n"] for r in bates if r["text"].lstrip().startswith("## A ")), None)
    for r in rows:
        r["appendix"] = r["source"].startswith("Bates") and (r["n"] >= start if start is not None else r["page"] >= APPENDIX_FALLBACK_PAGE)

    print("=== 1. Distribution of lost text (over-limit chunks only) ===")
    for label, subset in (("whole index", rows), ("Bates appendix", [r for r in rows if r["appendix"]])):
        over = [r for r in subset if r["over"]]
        if not over:
            print(f"{label}: 0/{len(subset)} chunks over the limit")
            continue
        shares = [r["lost_share"] for r in over]
        total = sum(len(r["text"]) for r in subset)
        lost = sum(r["lost_chars"] for r in over)
        print(f"{label}: {len(over)}/{len(subset)} over | lost share median {statistics.median(shares):.0%}, "
              f"mean {statistics.mean(shares):.0%}, max {max(shares):.0%} | by bin {bins(shares)}")
        print(f"   tokens beyond the limit: median {statistics.median(r['tokens'] - MODEL_LIMIT for r in over):.0f}, "
              f"max {max(r['tokens'] - MODEL_LIMIT for r in over)} | lost characters: {lost} of {total} ({lost / total:.1%})")

    print("\n=== 2. Appendix audit: what is in the lost tails ===")
    over_app = [r for r in rows if r["appendix"] and r["over"]]
    print(f"{len(over_app)} over-limit appendix chunks; tail content: {dict(Counter(kind(r['text'][r['cut']:]) for r in over_app))}")
    print("pages:", sorted(Counter(r["page"] for r in over_app).items()))
    for r in sorted(over_app, key=lambda r: -r["lost_share"])[:6]:
        print(f"  {r['id']} p{r['page']}: {r['tokens']} tokens, {r['lost_share']:.0%} lost ({kind(r['text'][r['cut']:])}); "
              f"first lost words: {r['text'][r['cut']:][:110]!r}")

    print("\n=== 3. Evidence fragments hidden by the cut-off (present in a chunk, but only in its lost tail) ===")
    questions = [json.loads(line) for line in Path("eval/questions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    hidden = visible = 0
    for q in questions:
        for e in q.get("evidence", []):
            frag = norm_text(e["phrase"])
            for r in (r for r in rows if r["source"] == e["source"] and frag in norm_text(r["text"])):
                if frag in norm_text(r["text"][: r["cut"]]):
                    visible += 1
                else:
                    hidden += 1
                    print(f"  HIDDEN {q['id']} {e['phrase']!r} in {r['id']} (p{r['page']}, {r['tokens']} tokens)")
    print(f"fragment occurrences visible to the embedder: {visible}, hidden in the lost tail: {hidden}")


if __name__ == "__main__":
    main()
