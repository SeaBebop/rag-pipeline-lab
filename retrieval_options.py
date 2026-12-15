"""Retrieval-only diagnostic: how many gold phrases reach the generator under each retrieval option?

Usage:  python retrieval_options.py
Options: k=5 (current), k=8, k=10, and neighbours (top 5 plus the chunk directly before and after each hit).
Modes: vector and hybrid. No API calls. Counts only answerable questions (those with gold phrases).
"""
import json
import re
import sys
from pathlib import Path

from hybrid import retrieve_hybrid
from store import embed, get_collection

norm = lambda text: re.sub(r"\s+", " ", text)


def order_key(chunk_id: str):
    match = re.match(r"(.*)-p(\d+)-c(\d+)$", chunk_id)
    return match.group(1), int(match.group(2)), int(match.group(3))


def neighbours(top: list[str], ids: list[str]) -> list[str]:
    """Top-5 hits first, then each hit's previous and next chunk (de-duplicated, order kept)."""
    position = {i: n for n, i in enumerate(ids)}
    out = list(top)
    for cid in top:
        for j in (position[cid] - 1, position[cid] + 1):
            if 0 <= j < len(ids) and ids[j] not in out:
                out.append(ids[j])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    gold = {}
    for line in Path("eval/gold.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            gold[row["id"]] = row
    questions = {}
    for line in Path("eval/questions.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            questions[row["id"]] = row["question"]
    scored = [q for q, g in gold.items() if g.get("gold_phrases")]

    collection = get_collection()
    data = collection.get(include=["documents"])
    ids = sorted(data["ids"], key=order_key)
    text = {i: norm(d) for i, d in zip(data["ids"], data["documents"])}
    by_text = {}
    for i, d in zip(data["ids"], data["documents"]):
        by_text.setdefault(d, i)

    def ranking(question: str, mode: str) -> list[str]:
        if mode == "vector":
            return collection.query(query_embeddings=embed([question]), n_results=len(ids))["ids"][0]
        return [by_text[h["text"]] for h in retrieve_hybrid(question, len(ids))]

    options = {
        "k=5 (current)": lambda r: r[:5],
        "k=8": lambda r: r[:8],
        "k=10": lambda r: r[:10],
        "top 5 + neighbours": lambda r: neighbours(r[:5], ids),
    }
    print(f"{len(scored)} questions with gold phrases: {', '.join(scored)}\n")
    print("| mode | option | questions fully covered | phrase share | mean chunks | newly covered vs k=5 |")
    print("|---|---|---|---|---|---|")
    for mode in ("vector", "hybrid"):
        ranked = {q: ranking(questions[q], mode) for q in scored}
        base_covered = set()
        for name, pick in options.items():
            covered, shares, sizes = set(), [], []
            for q in scored:
                context = [text[c] for c in pick(ranked[q])]
                phrases = gold[q]["gold_phrases"]
                present = [any(norm(p) in chunk for chunk in context) for p in phrases]
                shares.append(sum(present) / len(phrases))
                sizes.append(len(context))
                if all(present):
                    covered.add(q)
            if name.startswith("k=5"):
                base_covered = covered
            gained = sorted(covered - base_covered, key=lambda s: int(s[1:]))
            lost = sorted(base_covered - covered, key=lambda s: int(s[1:]))
            note = ", ".join(gained) + (f" (lost {', '.join(lost)})" if lost else "") if (gained or lost) else "-"
            print(f"| {mode} | {name} | {len(covered)}/{len(scored)} | {sum(shares) / len(shares):.0%} | {sum(sizes) / len(sizes):.1f} | {note} |")


if __name__ == "__main__":
    main()
