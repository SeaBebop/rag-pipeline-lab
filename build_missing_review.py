"""Build a hand-review sheet of the 'missing' (and forbidden) verdicts for one generator cell.

Reads docs/dashboard/data.json (already verified against the answer cache) and writes
runs/missing_review.md. Each item asks the reviewer to label the cause:
  G = generator omitted it      J = judge wrong (the answer does cover it)
  L = gold claim too strict/wrong      R = retrieval (support not in the top 5)
"""
import argparse
import json
import re
from pathlib import Path

DATA = Path("docs/dashboard/data.json")
OUT = Path("runs/missing_review.md")


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*_`$\\]", "", text)).lower().strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cell", default="gpt-6.1-terra | strict prompt")
    parser.add_argument("--modes", nargs="+", default=["vector", "hybrid"])
    args = parser.parse_args()

    data = json.loads(DATA.read_text(encoding="utf-8"))
    questions = {q["id"]: q for q in data["questions"]}
    gold = {}
    for line in Path("eval/gold.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            gold[row["id"]] = row
    lines = [
        f"# Missing-claim review: {args.cell}",
        "",
        "For each item write one label after `Label:` and an optional note.",
        "- G = generator omitted it (support was in the chunks)",
        "- J = judge wrong (the answer does cover the claim)",
        "- L = gold claim too strict or wrong",
        "- R = retrieval (support not in the top 5 chunks)",
        "- B = borderline (hesitated about a minute or more); add the two labels you were torn between, e.g. `B (G or J)`",
        "",
    ]
    count = 0
    for mode in args.modes:
        answers = data["grid"][mode]["answers"][args.cell]
        for qid, item in answers.items():
            reasons = [r for r in item["reasons"] if r.startswith(("missing:", "forbidden:"))]
            if not reasons:
                continue
            q = questions[qid]
            chunks = q["retrieval"][mode]
            joined = norm(" ".join(c["text"] for c in chunks))
            phrases = [(p, norm(p) in joined) for p in q["gold_phrases"]]
            for reason in reasons:
                count += 1
                lines += [
                    f"## {count}. {mode} {qid} - {reason.split(':')[0]}",
                    "",
                    f"Question: {q['question']}",
                    "",
                    f"Claim judged: {reason.split(': ', 1)[1]}",
                    "",
                    "Gold phrases in the top 5: "
                    + "; ".join(f"[{'yes' if ok else 'NO'}] {p}" for p, ok in phrases),
                    "",
                    f"Gold passage (what the judge sees): {gold[qid]['gold_passage'] or '(none)'}",
                    "",
                    "Answer:",
                    "",
                    *[f"> {ln}" for ln in item["answer"].splitlines()],
                    "",
                    "Label: ",
                    "",
                ]
    lines.insert(2, f"{count} items.")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT} with {count} items")


if __name__ == "__main__":
    main()
