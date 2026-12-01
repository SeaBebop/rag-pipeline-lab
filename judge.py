"""LLM-as-judge check of answer faithfulness, compared with the hand reviews.

Usage:  python judge.py --dry-run     # parse the saved reports and show one prompt; no API calls
        python judge.py               # judge every answer in the five reviewed reports (needs JUDGE_MODEL + OPENAI_API_KEY)
Set JUDGE_MODEL to a model different from the one that wrote the answers, to avoid a model favouring its own output.
It reads each saved report's answer and the top-5 chunks shown to the generator, asks the judge whether every claim
is supported by those chunks, and compares the verdict with your "My review: faithful" mark. Verdicts are cached in
runs/judge_cache.json so reruns only call the API for new items. Results go to runs/judge_results.md.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

RUNS_DIR = Path("runs")
CACHE = RUNS_DIR / "judge_cache.json"
OUT = RUNS_DIR / "judge_results.md"
REPORTS = [
    ("baseline-v0", "eval_2026-11-27_195808.md"),
    ("docling-v1", "eval_2026-11-28_213641.md"),
    ("docling-clean-v2", "eval_2026-11-29_142205.md"),
    ("section-v3", "eval_2026-11-29_191008.md"),
    ("hybrid-v4", "eval_2026-11-29_194722.md"),
    ("tokens-v5", "eval_2026-11-30_174842.md"),
    ("leadin-v6", "eval_2026-11-30_185717.md"),
]
REVIEW = re.compile(r"My review: faithful \(y/n\):\s*([yn])?", re.IGNORECASE)
CHUNK = re.compile(r"\*\*\[(\d+)\] (.+?) p\.(\d+) \(distance [\d.]+\)\*\*\n\n````text\n(.*?)\n````", re.DOTALL)

JUDGE_PROMPT = """You are checking whether an answer is faithful to the sources it was given.

Sources (numbered):
{sources}

Question: {question}

Answer to check:
{answer}

An answer is faithful if every factual claim it makes is supported by the sources above. Claims from outside knowledge,
numbers or formulas that the sources do not give, or claims that contradict the sources make it unfaithful. An answer that
says the sources do not contain the answer is faithful, because it makes no unsupported claim.

Reply with JSON only: {{"faithful": "y" or "n", "reason": "<one short sentence naming any unsupported claim>"}}"""


def parse_report(path: Path) -> list[dict]:
    """One dict per question that has an LLM answer: id, question, answer, chunks, hand verdict."""
    text = path.read_text(encoding="utf-8")
    out = []
    for block in re.split(r"(?m)^### (?=q\d+:)", text)[1:]:
        qid, rest = block.split(":", 1)
        question = rest.split("\n", 1)[0].strip()
        answer_match = re.search(r"\*\*LLM answer \([^)]*\)\*\*\n\n(.*?)\n\nMy review:", block, re.DOTALL)
        review = REVIEW.search(block)
        if not answer_match:
            continue
        out.append(
            {
                "id": qid.strip(),
                "question": question,
                "answer": answer_match.group(1).strip(),
                "chunks": [(m.group(2), int(m.group(3)), m.group(4)) for m in CHUNK.finditer(block)],
                "hand": (review.group(1) or "").lower() if review else "",
            }
        )
    return out


def cache_key(model: str, name: str, item: dict) -> str:
    # Verdicts judged on truncated report text must not be reused for the full chunks.
    return f"{model}|{name}|{item['id']}" + ("|full" if item.get("full") else "")


def full_chunks(name: str) -> dict[str, list[tuple]]:
    """Top-5 chunks with their full text from the run JSON; older Markdown reports cut chunks to 400 characters."""
    for path in sorted(RUNS_DIR.glob("eval_*.json"), reverse=True):
        run = json.loads(path.read_text(encoding="utf-8"))
        if run["name"] == name and "chunks" in run:
            return {qid: [(c["source"], c["page"], c["text"]) for c in chunks[:5]] for qid, chunks in run["chunks"].items()}
    return {}


def build_prompt(item: dict) -> str:
    sources = "\n\n".join(f"[{i}] ({src}, p.{page})\n{body}" for i, (src, page, body) in enumerate(item["chunks"], 1))
    return JUDGE_PROMPT.format(sources=sources, question=item["question"], answer=item["answer"])


def ask_judge(client, model: str, prompt: str) -> dict:
    messages = [{"role": "user", "content": prompt}]
    try:
        reply = client.chat.completions.create(model=model, messages=messages, temperature=0)
    except Exception as error:  # some models reject a temperature setting
        if "temperature" not in str(error).lower():
            raise
        reply = client.chat.completions.create(model=model, messages=messages)
    raw = reply.choices[0].message.content
    return parse_verdict(raw)


def parse_verdict(raw: str) -> dict:
    """Parse the judge's JSON, tolerating stray backslashes (LaTeX in the reason) and extra text."""
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    candidate = match.group(0) if match else ""
    for text in (candidate, re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", candidate)):
        try:
            data = json.loads(text)
            return {"faithful": str(data.get("faithful", "")).lower()[:1], "reason": str(data.get("reason", ""))}
        except json.JSONDecodeError:
            continue
    verdict = re.search(r'"faithful"\s*:\s*"([yn])"', raw, re.IGNORECASE)
    return {"faithful": verdict.group(1).lower() if verdict else "", "reason": raw[:200]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # chunks contain math symbols the Windows console codepage rejects
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    parsed = {name: parse_report(RUNS_DIR / fname) for name, fname in REPORTS}
    for name, items in parsed.items():
        full = full_chunks(name)
        for item in items:
            better = full.get(item["id"])
            # Use the full text only where it is longer than what the report shows (the baseline report truncates).
            if better and sum(len(b) for _, _, b in better) > sum(len(b) for _, _, b in item["chunks"]) + 50:
                item["chunks"], item["full"] = better, True
    total = sum(len(v) for v in parsed.values())
    print(f"Parsed {total} answers: " + ", ".join(f"{n} {len(v)}" for n, v in parsed.items()))
    missing = [(n, i["id"]) for n, v in parsed.items() for i in v if not i["chunks"] or not i["hand"]]
    if missing:
        print("Missing chunks or hand review for:", missing)
    if args.dry_run:
        print("\n--- sample prompt ---\n" + build_prompt(parsed["hybrid-v4"][1])[:1800])
        return

    model = os.environ.get("JUDGE_MODEL")
    if not model:
        raise SystemExit("Set JUDGE_MODEL (and OPENAI_API_KEY) first.")
    from openai import OpenAI

    client = OpenAI(base_url=os.environ.get("LLM_BASE_URL"))
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    for name, items in parsed.items():
        for item in items:
            key = cache_key(model, name, item)
            if key not in cache:
                cache[key] = ask_judge(client, model, build_prompt(item))
                CACHE.write_text(json.dumps(cache, indent=1), encoding="utf-8")

    lines = [f"# LLM judge vs hand review (judge: {model})", ""]
    lines += ["| run | answers judged | judge says unfaithful | hand-reviewed | agree | hand says unfaithful |", "|---|---|---|---|---|---|"]
    disagreements, agree_all, n_all = [], 0, 0
    for name, items in parsed.items():
        judged = [(i, cache[cache_key(model, name, i)]) for i in items]
        verdicts = [(i, v) for i, v in judged if i["hand"]]
        agree = sum(i["hand"] == v["faithful"] for i, v in verdicts)
        agree_all, n_all = agree_all + agree, n_all + len(verdicts)
        lines.append(
            f"| {name} | {len(judged)} | {sum(v['faithful'] == 'n' for _, v in judged)} | {len(verdicts)} "
            f"| {agree}/{len(verdicts)} | {sum(i['hand'] == 'n' for i, _ in verdicts)} |"
        )
        disagreements += [(name, i, v) for i, v in verdicts if i["hand"] != v["faithful"]]
    lines += ["", f"Overall agreement: {agree_all}/{n_all}.", "", "## Disagreements", ""]
    for name, item, verdict in disagreements:
        lines += [f"- **{name} {item['id']}**: you said {item['hand']}, judge said {verdict['faithful'] or '?'}. {verdict['reason']}"]
    if not disagreements:
        lines.append("- none")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
