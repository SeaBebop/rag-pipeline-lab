"""Where does each gold phrase live in the index, how does it rank, and would neighbours or overlap help?

Usage:  python check_adjacent.py [q7 q8 q9 q11 ...]     (default: every answerable question)
For each gold phrase it reports:
  - the chunk(s) containing it (id), or SPLIT when it appears only across two consecutive chunks (an overlap would help);
  - the rank of that chunk under vector and hybrid retrieval (1 = best);
  - NEIGHBOUR-k when a chunk in the top k sits directly before or after it (neighbour expansion would help).
Read-only; needs the built index and no API key.
"""
import json
import re
import sys
from pathlib import Path

from hybrid import retrieve_hybrid
from store import embed, get_collection

K = 5
norm = lambda text: re.sub(r"\s+", " ", text)


def order_key(chunk_id: str):
    match = re.match(r"(.*)-p(\d+)-c(\d+)$", chunk_id)
    return match.group(1), int(match.group(2)), int(match.group(3))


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
    wanted = sys.argv[1:] or [q for q, g in gold.items() if not g["refuse_if_missing"]]

    collection = get_collection()
    data = collection.get(include=["documents"])
    ids = sorted(data["ids"], key=order_key)
    text = {i: norm(d) for i, d in zip(data["ids"], data["documents"])}
    position = {i: n for n, i in enumerate(ids)}
    by_text = {}
    for i, d in zip(data["ids"], data["documents"]):
        by_text.setdefault(d, i)

    def ranking(question: str, mode: str) -> list[str]:
        if mode == "vector":
            result = collection.query(query_embeddings=embed([question]), n_results=len(ids))
            return result["ids"][0]
        return [by_text[h["text"]] for h in retrieve_hybrid(question, len(ids))]

    for qid in wanted:
        question = questions[qid]
        ranks = {mode: {cid: n for n, cid in enumerate(ranking(question, mode), 1)} for mode in ("vector", "hybrid")}
        top = {mode: {cid for cid, n in ranks[mode].items() if n <= K} for mode in ranks}
        print(f"\n{qid}: {question[:110]}")
        for phrase in gold[qid].get("gold_phrases", []):
            target = norm(phrase)
            holders = [i for i in ids if target in text[i]]
            label = phrase if len(phrase) < 70 else phrase[:67] + "..."
            if not holders:
                split = [(a, b) for a, b in zip(ids, ids[1:]) if target in text[a] + " " + text[b]]
                where = f"SPLIT across {split[0][0].split('-')[-2:]} and {split[0][1].split('-')[-2:]}" if split else "not found"
                print(f"  - {label}\n      {where}")
                continue
            for cid in holders:
                n = position[cid]
                near = [ids[j] for j in (n - 1, n + 1) if 0 <= j < len(ids)]
                notes = []
                for mode in ("vector", "hybrid"):
                    hit = [x for x in near if x in top[mode]]
                    notes.append(f"{mode} rank {ranks[mode][cid]}" + (" (NEIGHBOUR in top 5)" if hit and cid not in top[mode] else ""))
                print(f"  - {label}\n      {'-'.join(cid.split('-')[-2:])}: " + "; ".join(notes))


if __name__ == "__main__":
    main()
