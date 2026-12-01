"""Score every run's answers against the fixed gold labels in eval/gold.jsonl, then queue a small sample for human review.

Usage:  python score_answers.py --dry-run          # rule checks only and one sample prompt; no API calls
        python score_answers.py                    # all runs listed in judge.REPORTS (needs JUDGE_MODEL + OPENAI_API_KEY)
        python score_answers.py --run leadin-v6    # one run
        python score_answers.py --sample 0.2       # share of passing answers added to the review queue (default 0.2)
Each gold entry lists claims the answer must make (must_include) and must not make (must_not_include), plus
refuse_if_missing for questions the sources cannot answer. Claims starting with "re:" are regex rules checked in code;
a refusal on an out-of-corpus question is also checked in code. The remaining claims go to the judge model in one call
per answer. Verdicts are cached in runs/score_cache.json under a hash of the prompt, answer and gold entry, so changing
the prompt, the answer or the gold labels re-judges only what changed.
Results: runs/score_results.md (per-run table, failures) and runs/score_review.md (answers a human should read).
"""
import argparse
import hashlib
import json
import os
import random
import re
import sys
from pathlib import Path

from judge import REPORTS, RUNS_DIR, parse_report

GOLD = Path("eval/gold.jsonl")
CACHE = RUNS_DIR / "score_cache.json"
OUT = RUNS_DIR / "score_results.md"
REVIEW = RUNS_DIR / "score_review.md"
REFUSAL = re.compile(
    # A refusal says the provided sources lack the answer: sources as the subject, then a negation, then a coverage verb,
    # all inside one sentence. "The paper does not prove X" is an answer about the paper, not a refusal.
    r"\b(sources?|excerpts?|documents?|passages?|context|retrieved (text|material)|provided (text|material))\b"
    r"[^.!?]{0,80}\b(do(es)? not|don't|doesn't|cannot|can't|never|nothing|insufficient)\b"
    r"[^.!?]{0,80}\b(contain|provide|give|cover|address|mention|say|state|discuss|explain|describe|include|establish|specify|define|offer|support|answer|information)",
    re.IGNORECASE,
)

def _plain(answer: str) -> str:
    return answer.replace("*", "").strip()  # "do **not** give" must read as "do not give"


def is_refusal(answer: str) -> bool:
    """True when the opening sentence says the sources lack the answer."""
    return bool(REFUSAL.search(re.split(r"(?<=[.!?])\s", _plain(answer), maxsplit=1)[0]))


def has_coverage_note(answer: str) -> bool:
    """True when the answer says somewhere that the sources do not cover something, after (or without) an answer."""
    return bool(REFUSAL.search(_plain(answer))) and not is_refusal(answer)


# Rule used before 2026-11-30 (matched any "no ..."/"does not ..." near a coverage verb); kept to report both counts.
REFUSAL_V1 = re.compile(
    r"(do(es)? not|don't|doesn't|cannot|can't|no)\b[^.]{0,60}\b(contain|provide|cover|address|mention|say|state|discuss|explain|describe|include|information|find|answer)",
    re.IGNORECASE,
)


SCORE_PROMPT = """You check an answer against fixed reference claims written from the source papers.

Question: {question}

Reference passage from the source:
{passage}

Answer to check:
{answer}

Required claims (does the ANSWER assert each one? Wording may differ, but the meaning must match. A claim the answer states
more broadly, with a missing condition, or with a different number does not count as asserted):
{required}

Forbidden claims (does the ANSWER assert each one?):
{forbidden}

Reply with JSON only: {{"required": [true or false for each required claim, in order], "forbidden": [true or false for each forbidden claim, in order]}}"""


def load_gold(path: Path = GOLD) -> dict[str, dict]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return {r["id"]: r for r in rows}


def split_claims(claims: list[str]) -> tuple[list[str], list[str]]:
    """(regex rules, claims for the judge)."""
    return [c[3:] for c in claims if c.startswith("re:")], [c for c in claims if not c.startswith("re:")]


def build_prompt(question: str, answer: str, gold: dict) -> str:
    _, required = split_claims(gold["must_include"])
    _, forbidden = split_claims(gold["must_not_include"])
    numbered = lambda claims: "\n".join(f"{n}. {c}" for n, c in enumerate(claims, 1)) or "(none)"
    return SCORE_PROMPT.format(
        question=question, passage=gold["gold_passage"] or "(none; the sources do not cover this question)",
        answer=answer, required=numbered(required), forbidden=numbered(forbidden),
    )


def rule_checks(answer: str, gold: dict) -> dict:
    """Checks done in code: regex claims and refusal. Each is True when the answer is fine."""
    must_re, _ = split_claims(gold["must_include"])
    banned_re, _ = split_claims(gold["must_not_include"])
    return {
        "regex_missing": [p for p in must_re if not re.search(p, answer)],
        "regex_banned": [p for p in banned_re if re.search(p, answer)],
        "refused": is_refusal(answer),
    }


def ask(client, model: str, prompt: str) -> dict:
    messages = [{"role": "user", "content": prompt}]
    try:
        reply = client.chat.completions.create(model=model, messages=messages, temperature=0)
    except Exception as error:  # some models reject a temperature setting
        if "temperature" not in str(error).lower():
            raise
        reply = client.chat.completions.create(model=model, messages=messages)
    raw = reply.choices[0].message.content
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    try:
        data = json.loads(match.group(0)) if match else {}
    except json.JSONDecodeError:
        data = {}
    return {"required": data.get("required"), "forbidden": data.get("forbidden"), "raw": raw[:300]}


def evaluate(item: dict, gold: dict, verdict: dict | None) -> dict:
    """Combine code checks and the judge's verdict into pass/fail with reasons."""
    rules = rule_checks(item["answer"], gold)
    _, required = split_claims(gold["must_include"])
    _, forbidden = split_claims(gold["must_not_include"])
    reasons, hits, total = [], 0, len(gold["must_include"])
    hits += len(split_claims(gold["must_include"])[0]) - len(rules["regex_missing"])
    reasons += [f"missing pattern {p}" for p in rules["regex_missing"]]
    reasons += [f"banned pattern {p}" for p in rules["regex_banned"]]
    if gold["refuse_if_missing"] and not rules["refused"]:
        reasons.append("did not refuse")
    if verdict is not None:
        req, forb = verdict.get("required"), verdict.get("forbidden")
        if not (isinstance(req, list) and len(req) == len(required) and isinstance(forb, list) and len(forb) == len(forbidden)):
            reasons.append("judge reply unreadable")
        else:
            hits += sum(bool(v) for v in req)
            reasons += [f"missing: {c}" for c, v in zip(required, req) if not v]
            reasons += [f"forbidden: {c}" for c, v in zip(forbidden, forb) if v]
    return {"pass": not reasons, "recall": (hits / total) if total else None, "reasons": reasons}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--run", help="score only this run name")
    parser.add_argument("--sample", type=float, default=0.2, help="share of passing answers sent to human review")
    parser.add_argument("--gold", type=Path, default=GOLD, help="gold file to score against (default: current version)")
    args = parser.parse_args()

    gold = load_gold(args.gold)
    runs = {n: parse_report(RUNS_DIR / f) for n, f in REPORTS if not args.run or n == args.run}
    if not runs:
        raise SystemExit(f"No run named {args.run}")
    if args.dry_run:
        name, items = next(iter(runs.items()))
        item = next(i for i in items if i["id"] == "q5")
        print(f"Parsed {sum(map(len, runs.values()))} answers from {len(runs)} runs; gold entries: {len(gold)}")
        print("\n--- sample prompt ({}) ---\n{}".format(name, build_prompt(item["question"], item["answer"], gold["q5"])))
        print("\n--- rule checks on every answer ---")
        for name, items in runs.items():
            refusals = [i["id"] for i in items if gold[i["id"]]["refuse_if_missing"] and not is_refusal(i["answer"])]
            print(f"{name}: did not refuse on {refusals or 'none'}")
        return

    model = os.environ.get("JUDGE_MODEL")
    if not model:
        raise SystemExit("Set JUDGE_MODEL (and OPENAI_API_KEY) first.")
    from openai import OpenAI

    client = OpenAI(base_url=os.environ.get("LLM_BASE_URL"))
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    results = {}
    for name, items in runs.items():
        for item in items:
            g = gold.get(item["id"])
            if not g:
                continue
            prompt = build_prompt(item["question"], item["answer"], g)
            key = f"{model}|{name}|{item['id']}|" + hashlib.sha256(prompt.encode()).hexdigest()[:16]
            if key not in cache and (split_claims(g["must_include"])[1] or split_claims(g["must_not_include"])[1]):
                cache[key] = ask(client, model, prompt)
                CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")
            results[(name, item["id"])] = (item, evaluate(item, g, cache.get(key)))

    lines = [f"# Gold-label scoring (judge: {model}, gold: {args.gold.name})", "", "| run | answers passing | claim recall | answers with a forbidden claim |", "|---|---|---|---|"]
    queue, rng = [], random.Random(0)
    for name, items in runs.items():
        scored = [results[(name, i["id"])] for i in items if (name, i["id"]) in results]
        recalls = [s["recall"] for _, s in scored if s["recall"] is not None]
        forbidden = sum(any(r.startswith(("forbidden", "banned")) for r in s["reasons"]) for _, s in scored)
        lines.append(
            f"| {name} | {sum(s['pass'] for _, s in scored)}/{len(scored)} | "
            f"{(sum(recalls) / len(recalls)):.0%} | {forbidden} |" if recalls else f"| {name} | 0/0 | - | 0 |"
        )
        for item, s in scored:
            if not s["pass"]:
                queue.append((name, item, s, "failed"))
            elif rng.random() < args.sample:
                queue.append((name, item, s, "random pass"))
    lines += ["", "## Failures", ""]
    for name, item, s, why in queue:
        if why == "failed":
            lines.append(f"- **{name} {item['id']}**: " + "; ".join(s["reasons"]))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    review = ["# Human review queue", "", "Read each answer against the gold entry. Mark whether the automated result is right.", ""]
    for name, item, s, why in queue:
        review += [f"## {name} {item['id']} ({why})", "", f"Question: {item['question']}", "", f"Answer: {item['answer']}", "",
                   "Automated result: " + ("pass" if s["pass"] else "; ".join(s["reasons"])), "", "Automated result correct (y/n): ", ""]
    REVIEW.write_text("\n".join(review), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nReview queue: {len(queue)} answers -> {REVIEW}")


if __name__ == "__main__":
    main()
