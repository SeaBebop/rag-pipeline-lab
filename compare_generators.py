"""Compare generator prompt x generator model on the current index, scored against the gold labels. One command, one table.

Usage:  python compare_generators.py --dry-run     # show the grid and one prompt per prompt variant; no API calls
        python compare_generators.py               # needs OPENAI_API_KEY, LLM_MODEL (baseline model) and JUDGE_MODEL
Edit STRONG_MODEL below to change the stronger model. The baseline model is whatever LLM_MODEL is set to.
Retrieval runs once per question (top 5, current index) and is shared by every configuration, so only the generator
prompt and model differ. Generated answers and judge verdicts are cached (runs/gen_compare_cache.json and
runs/score_cache.json), so a rerun or a failed run resumes instead of paying again.
Results: runs/gen_compare.md (table) and runs/gen_compare_answers.json (every answer, for spot checks); with RETRIEVAL=hybrid
the files get a _hybrid suffix so the vector results are kept.
With one run per cell, differences of one or two answers are noise.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

from query import PROMPT, PROMPT_STRICT, build_prompt, generate_timed, retrieve
from score_answers import CACHE as SCORE_CACHE
from score_answers import REFUSAL_V1, ask, evaluate, has_coverage_note, is_refusal, load_gold, split_claims
from score_answers import build_prompt as score_prompt

STRONG_MODEL = "gpt-6.1-terra"
QUESTIONS = Path("eval/questions.jsonl")
MODE = os.environ.get("RETRIEVAL", "vector")
SUFFIX = "" if MODE == "vector" else f"_{MODE}"
GEN_CACHE = Path("runs/gen_compare_cache.json")
PROMPTS = {"current prompt": PROMPT, "strict prompt": PROMPT_STRICT}
# Reference for the repeat criterion: the vector terra + strict cell from the first grid (7/14, 74% recall, 0 forbidden).
REFERENCE = {"pass": 7, "recall": 0.74, "forbidden": 0}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def repeat_stats(suffix: str, only: str, gold: dict, runs_dir: Path = Path("runs")) -> dict:
    """Per-repeat values of one cell for the repeat files saved under this retrieval suffix."""
    files = sorted(runs_dir.glob(f"gen_compare_answers{suffix}_r*.json"))
    runs = [load(f)[only] for f in files if only in load(f)]
    if not runs:
        raise SystemExit(f"No repeat files for {only!r} (retrieval {suffix.strip('_') or 'vector'}); run with --only and --repeat first.")
    answerable = [q for q, g in gold.items() if not g["refuse_if_missing"]]
    return {
        "answers passing": [sum(r[q]["pass"] for q in r) for r in runs],
        "claim recall": [sum(r[q]["recall"] for q in r if r[q]["recall"] is not None) / sum(r[q]["recall"] is not None for q in r) for r in runs],
        "forbidden-claim answers": [sum(any(x.startswith(("forbidden", "banned")) for x in r[q]["reasons"]) for q in r) for r in runs],
        "full refusals on answerable": [sum(is_refusal(r[q]["answer"]) for q in answerable) for r in runs],
    }


def compare_modes(only: str, gold: dict):
    """Vector repeats against hybrid repeats of one cell, with the rule fixed in eval/predictions/generator_experiments.md."""
    import statistics

    vec, hyb = repeat_stats("", only, gold), repeat_stats("_hybrid", only, gold)
    fmt = lambda name, v: f"{v:.0%}" if name == "claim recall" else str(v)
    lines = [f"# Vector vs hybrid repeats of {only}", "", "| metric | vector (repeats) | vector median | hybrid (repeats) | hybrid median |", "|---|---|---|---|---|"]
    for name in vec:
        lines.append(
            f"| {name} | {', '.join(fmt(name, v) for v in vec[name])} | {fmt(name, statistics.median(vec[name]))} "
            f"| {', '.join(fmt(name, v) for v in hyb[name])} | {fmt(name, statistics.median(hyb[name]))} |"
        )
    lines += ["", "Verdict per metric (ranges are min to max over the repeats):"]
    for name, step in (("answers passing", 2), ("claim recall", 0.05)):
        v, h = vec[name], hyb[name]
        gap = statistics.median(h) - statistics.median(v)
        if min(h) > max(v):
            verdict = "hybrid higher, ranges do not overlap: a change"
        elif max(h) < min(v):
            verdict = "hybrid lower, ranges do not overlap: a change"
        elif abs(gap) >= step:
            verdict = f"medians differ by {fmt(name, abs(gap)) if name == 'claim recall' else int(abs(gap))} but the ranges overlap: suggestive only"
        else:
            verdict = "no change beyond the spread"
        lines.append(f"- {name}: vector {fmt(name, min(v))} to {fmt(name, max(v))}, hybrid {fmt(name, min(h))} to {fmt(name, max(h))}: {verdict}")
    Path("runs/gen_compare_vector_vs_hybrid.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def summarize_repeats(only: str, gold: dict):
    """Min / median / max over the saved repeats of one cell, and whether the worst repeat still beats REFERENCE."""
    import statistics

    stats = repeat_stats(SUFFIX, only, gold)
    runs = stats["answers passing"]
    lines = [f"# Repeats of {only} (retrieval: {MODE}), {len(runs)} runs", "", "| metric | per repeat | min | median | max |", "|---|---|---|---|---|"]
    for name, vals in stats.items():
        fmt = (lambda v: f"{v:.0%}") if name == "claim recall" else str
        lines.append(f"| {name} | {', '.join(fmt(v) for v in vals)} | {fmt(min(vals))} | {fmt(statistics.median(vals))} | {fmt(max(vals))} |")
    beats = (
        min(stats["answers passing"]) > REFERENCE["pass"]
        and min(stats["claim recall"]) > REFERENCE["recall"]
        and max(stats["forbidden-claim answers"]) <= REFERENCE["forbidden"] + 1
    )
    lines += [
        "",
        f"Criterion: the worst repeat must still beat the vector terra + strict cell ({REFERENCE['pass']}/14 passing, "
        f"{REFERENCE['recall']:.0%} recall, {REFERENCE['forbidden']} forbidden; forbidden may be at most 1 higher). "
        + ("**Met: the gain is established.**" if beats else "**Not met: the hybrid gain is not established.**"),
    ]
    Path(f"runs/gen_compare{SUFFIX}_repeats.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--only", help='run one cell, e.g. "gpt-6.1-terra | strict prompt"')
    parser.add_argument("--repeat", type=int, default=1, help="repeat number; 1 reuses the first run's cached answers, 2 and up are new samples")
    parser.add_argument("--summary", action="store_true", help="summarize saved repeats of --only (no API calls)")
    parser.add_argument("--compare", action="store_true", help="vector vs hybrid repeats of --only (no API calls)")
    args = parser.parse_args()
    base_model, judge_model = os.environ.get("LLM_MODEL"), os.environ.get("JUDGE_MODEL")
    models = [base_model or "<LLM_MODEL>", STRONG_MODEL]
    questions = [json.loads(line) for line in QUESTIONS.read_text(encoding="utf-8").splitlines() if line.strip()]
    gold = load_gold()
    repeat_tag = f"_r{args.repeat}" if (args.only or args.repeat > 1) else ""
    OUT = Path(f"runs/gen_compare{SUFFIX}{repeat_tag}.md")
    ANSWERS = Path(f"runs/gen_compare_answers{SUFFIX}{repeat_tag}.json")
    if args.compare:
        if not args.only:
            raise SystemExit("--compare needs --only")
        return compare_modes(args.only, gold)
    if args.summary:
        if not args.only:
            raise SystemExit("--summary needs --only")
        return summarize_repeats(args.only, gold)

    if args.dry_run:
        print(f"Grid: prompts {list(PROMPTS)} x models {models}; {len(questions)} questions; judge {judge_model or '<JUDGE_MODEL>'}")
        hits = retrieve(questions[4]["question"], 5)
        for name, template in PROMPTS.items():
            print(f"\n--- {name} (q5, first 700 chars) ---\n{build_prompt(questions[4]['question'], hits, template)[:700]}")
        return
    if not (base_model and judge_model):
        raise SystemExit("Set LLM_MODEL (baseline generator), JUDGE_MODEL and OPENAI_API_KEY first.")
    from openai import OpenAI

    judge_client = OpenAI(base_url=os.environ.get("LLM_BASE_URL"))
    hits = {q["id"]: retrieve(q["question"], 5) for q in questions}
    gen_cache, score_cache = load(GEN_CACHE), load(SCORE_CACHE)
    table, all_answers = {}, {}
    for model in models:
        os.environ["LLM_MODEL"] = model
        for pname, template in PROMPTS.items():
            cell = f"{model} | {pname}"
            if args.only and cell != args.only:
                continue
            rows = []
            for q in questions:
                prompt = build_prompt(q["question"], hits[q["id"]], template)
                gkey = f"{model}|{hashlib.sha256(prompt.encode()).hexdigest()[:16]}" + (f"|r{args.repeat}" if args.repeat > 1 else "")
                if gkey not in gen_cache:
                    gen_cache[gkey] = generate_timed(prompt)["text"]
                    GEN_CACHE.write_text(json.dumps(gen_cache, indent=1), encoding="utf-8")
                answer, g = gen_cache[gkey], gold[q["id"]]
                item = {"id": q["id"], "question": q["question"], "answer": answer}
                sp = score_prompt(q["question"], answer, g)
                skey = f"{judge_model}|{cell}{f'_r{args.repeat}' if args.repeat > 1 else ''}|{q['id']}|{hashlib.sha256(sp.encode()).hexdigest()[:16]}"
                has_claims = split_claims(g["must_include"])[1] or split_claims(g["must_not_include"])[1]
                if skey not in score_cache and has_claims:
                    score_cache[skey] = ask(judge_client, judge_model, sp)
                    SCORE_CACHE.write_text(json.dumps(score_cache, indent=1), encoding="utf-8")
                result = evaluate(item, g, score_cache.get(skey))
                rows.append((q, g, answer, result))
            all_answers[cell] = {
                q["id"]: {"answer": a, "pass": r["pass"], "recall": r["recall"], "reasons": r["reasons"]} for q, _, a, r in rows
            }
            recalls = [r["recall"] for _, _, _, r in rows if r["recall"] is not None]
            table[cell] = {
                "pass": sum(r["pass"] for *_, r in rows),
                "recall": sum(recalls) / len(recalls),
                "forbidden": sum(any(x.startswith(("forbidden", "banned")) for x in r["reasons"]) for *_, r in rows),
                # Answerable = the gold expects an answer; a refusal there costs usefulness.
                "refusals": sum(is_refusal(a) for _, g, a, _ in rows if not g["refuse_if_missing"]),
                "partial": sum(has_coverage_note(a) for _, g, a, _ in rows if not g["refuse_if_missing"]),
                "ooc_ok": sum(is_refusal(a) for _, g, a, _ in rows if g["refuse_if_missing"]),
                "old_rule": sum(bool(REFUSAL_V1.search(a)) for _, g, a, _ in rows if not g["refuse_if_missing"]),
            }
            print(f"done: {cell}", flush=True)

    n_ooc = sum(g["refuse_if_missing"] for g in gold.values())
    n_ans = len(gold) - n_ooc
    lines = [
        f"# Generator comparison (judge: {judge_model}, gold: gold.jsonl, retrieval: {MODE}, {time.strftime('%Y-%m-%d %H:%M')})",
        "",
        "One run per cell: differences of one or two answers are noise. A model that rejects temperature 0 runs at its default temperature, so its answers can vary between runs.",
        "",
        f"| generator | prompt | answers passing /{len(gold)} | claim recall | forbidden-claim answers | full refusals on answerable /{n_ans} | answers noting something uncovered /{n_ans} | refusals on out-of-corpus /{n_ooc} | old-rule refusals /{n_ans} (before 2026-11-30, kept for comparison) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for cell, m in table.items():
        model, pname = cell.split(" | ")
        lines.append(f"| {model} | {pname} | {m['pass']} | {m['recall']:.0%} | {m['forbidden']} | {m['refusals']} | {m['partial']} | {m['ooc_ok']} | {m['old_rule']} |")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ANSWERS.write_text(json.dumps(all_answers, indent=1), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
