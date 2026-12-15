"""Build the static dashboard data (docs/dashboard/data.json) from saved results. No API calls.

Usage:  python build_dashboard.py      then      python check_dashboard.py
Needs the local index (chroma_db, the 335-chunk leadin-v6 index) and the cached Docling extraction in out/docling/.
It recomputes the top-5 chunks for vector and hybrid retrieval and verifies, through the generation cache's prompt
hashes, that they are exactly the chunks the answer models saw. Rerun it after any change to runs/ or eval/.
"""
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("EXTRACTOR", "docling")
os.environ.setdefault("CHUNKING", "section_tokens")
sys.path.insert(0, ".")

from chunking import split_sections, split_sections_tokens  # noqa: E402
from compare_generators import repeat_stats  # noqa: E402
from extract import PAPERS_DIR, extract_pages  # noqa: E402
from query import PROMPT, PROMPT_STRICT, build_prompt, retrieve  # noqa: E402
from score_answers import has_coverage_note, is_refusal, load_gold  # noqa: E402
from tokens import count_tokens, visible_end  # noqa: E402

RUNS = Path("runs")
OUT = Path("docs/dashboard/data.json")
VERSIONS = {
    "baseline-v0": "PyMuPDF, 1000-character page chunks, vector search",
    "docling-v1": "Docling extractor (equations as LaTeX)",
    "docling-clean-v2": "+ text cleaning (footnotes, ligatures)",
    "section-v3": "+ section-based chunking",
    "hybrid-v4": "+ hybrid retrieval (vector + BM25)",
    "tokens-v5": "chunks sized in tokens (256 max), vector search",
    "tokens-hybrid-v5": "same chunks, hybrid retrieval",
    "leadin-v6": "+ display equation kept with its lead-in, vector search",
}
Q8_KEY = "heuristic to choose the correlation parameter"
BEST_CELL = "gpt-6.1-terra | strict prompt"
FEATURED_Q = "q5"
FORBIDDEN = ("forbidden", "banned")


def jload(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def is_forbidden(reasons) -> bool:
    return any(r.startswith(FORBIDDEN) for r in reasons)


def recall_of(reasons, gold_q):
    total = len(gold_q["must_include"])
    if total == 0 or "judge reply unreadable" in reasons:
        return None
    return (total - sum(r.startswith("missing") for r in reasons)) / total


def u16(text, index):
    """Position in UTF-16 code units, which is what JavaScript's slice() counts (Python counts code points)."""
    return len(text[:index].encode("utf-16-le")) // 2


def phrase_marks(text, phrases):
    spans = []
    for phrase in phrases:
        pattern = r"\s+".join(re.escape(w) for w in phrase.split())
        spans += [[m.start(), m.end()] for m in re.finditer(pattern, text)]
    merged = []
    for s, e in sorted(spans):
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [[u16(text, s), u16(text, e)] for s, e in merged]


def scoreboard(extra):
    rows = []
    for version, change in VERSIONS.items():
        files = sorted(f for f in RUNS.glob("eval_*.json") if jload(f).get("name") == version)
        r = jload(files[-1])
        m, e = r["metrics"], r["evidence"]
        rows.append({
            "version": version, "change": change, "retrieval": r.get("retrieval", "vector"), "n_answerable": m["n_answerable"],
            "hit1": m["hit"]["1"], "hit3": m["hit"]["3"], "hit5": m["hit"]["5"],
            "page_mrr": round(m["mrr"], 2), "evidence_mrr": round(e["mrr"], 2), "evidence_cov5": round(e["coverage"]["5"], 2),
            "latency_ms": (round(r["performance"]["retrieval_ms_median"]) if r.get("performance") else None), "faithful": extra.get(version, {}), "run": files[-1].name,
        })
    return rows


def grid_for(path, gold):
    cells = jload(path)
    answers, summary = {}, {}
    for cell, per_q in cells.items():
        answers[cell] = {}
        rec, forb, full, noted, ooc, passing = [], 0, 0, 0, 0, 0
        for qid, v in per_q.items():
            g = gold[qid]
            rc = recall_of(v["reasons"], g)
            if "recall" in v and v["recall"] is not None and rc is not None:
                assert abs(v["recall"] - rc) < 1e-9, f"recall mismatch {path} {cell} {qid}"
            answers[cell][qid] = {"answer": v["answer"], "pass": v["pass"], "recall": rc, "reasons": v["reasons"]}
            passing += bool(v["pass"])
            if rc is not None:
                rec.append(rc)
            forb += is_forbidden(v["reasons"])
            if g["refuse_if_missing"]:
                ooc += is_refusal(v["answer"])
            else:
                full += is_refusal(v["answer"])
                noted += has_coverage_note(v["answer"])
        summary[cell] = {"passing": passing, "recall": sum(rec) / len(rec), "forbidden": forb, "full_refusals": full, "noted": noted, "ooc_refused": ooc}
    return {"summary": summary, "answers": answers}


def slim(grid):
    """Verdicts only (no answer text): the original-scoring copy of a grid, whose answers are identical to the current one."""
    return {"summary": grid["summary"], "answers": {c: {q: {k: v for k, v in a.items() if k != "answer"} for q, a in per_q.items()} for c, per_q in grid["answers"].items()}}


def gold_correction(old, new):
    """What gold v4 changed relative to v3, computed from the two frozen files."""
    changes = []
    for qid in new:
        o, n = old[qid], new[qid]
        removed = [c for c in o["must_include"] if c not in n["must_include"]]
        added = [c for c in n["must_include"] if c not in o["must_include"]]
        passage = o["gold_passage"] != n["gold_passage"]
        if removed or added or passage or o["must_not_include"] != n["must_not_include"]:
            changes.append({"id": qid, "removed_required": removed, "added_required": added, "passage_extended": passage})
    return changes


def repeats_block(gold, runs_dir=RUNS):
    out = {}
    matrices = {}
    for mode, suffix in (("vector", ""), ("hybrid", "_hybrid")):
        stats = repeat_stats(suffix, BEST_CELL, gold, runs_dir)
        out[mode] = {"passing": stats["answers passing"], "recall": stats["claim recall"], "forbidden": stats["forbidden-claim answers"], "refusals": stats["full refusals on answerable"]}
        files = sorted(runs_dir.glob(f"gen_compare_answers{suffix}_r*.json"))
        runs = [jload(f)[BEST_CELL] for f in files]
        matrices[mode] = {f"q{i}": "".join("P" if r[f"q{i}"]["pass"] else "-" for r in runs) for i in range(1, 15)}
    out["matrix"] = matrices

    def verdict(vec, hyb, step):
        if min(hyb) > max(vec) or max(hyb) < min(vec):
            return "a change"
        return "suggestive only" if abs(statistics.median(hyb) - statistics.median(vec)) >= step else "no change beyond the spread"

    out["verdicts"] = {
        "answers passing": verdict(out["vector"]["passing"], out["hybrid"]["passing"], 2),
        "claim recall": verdict(out["vector"]["recall"], out["hybrid"]["recall"], 0.05),
    }
    out["rule"] = "A change = ranges (min to max over three repeats) do not overlap. Suggestive only = medians differ by 2+ answers (5+ recall points) but ranges overlap."
    return out


def histogram(chunks):
    # Bin i holds 32*i+1 .. 32*i+32 tokens, so a 256-token chunk is in an OK bin and 257 is the first over-limit bin.
    edges = list(range(0, 480, 32))
    counts = [0] * (len(edges) + 1)
    for _, c in chunks:
        n = count_tokens(c)
        counts[min((n - 1) // 32, len(edges))] += 1
    labels = [f"{e + 1}-{e + 32}" for e in edges] + ["481+"]
    return {"labels": labels, "counts": counts, "limit_bin": 8}


def chunk_stats(chunks):
    over = [c for _, c in chunks if count_tokens(c) > 256]
    return {"chunks": len(chunks), "over_limit": len(over), "chars_total": sum(len(c) for _, c in chunks), "chars_cut": sum(len(c) - visible_end(c) for c in over), "histogram": histogram(chunks)}


def decisions(scoreboard_rows, grids, reps, questions, gold):
    pages = {p.name: extract_pages(p) for p in sorted(PAPERS_DIR.glob("*.pdf"))}
    chars = [c for ps in pages.values() for c in split_sections(ps, 1000, 150)]
    toks = [c for ps in pages.values() for c in split_sections_tokens(ps, 256, join_lead_ins=False)]
    toks_now = [c for ps in pages.values() for c in split_sections_tokens(ps, 256)]
    over = [(count_tokens(c), len(c) - visible_end(c), c) for _, c in chars if count_tokens(c) > 256 and "$$" in c and c[:1].isalpha()]
    n_tok, lost, text = max(over, key=lambda t: t[1])
    example = {"text": text, "tokens": n_tok, "cut_at": u16(text, visible_end(text)), "chars_cut": lost}

    by = {r["version"]: r for r in scoreboard_rows}
    q8 = next(q for q in questions if q["id"] == "q8")["question"]
    ranks = {}
    for mode in ("vector", "hybrid"):
        os.environ["RETRIEVAL"] = mode
        hits = retrieve(q8, 100)
        ranks[mode] = next(i for i, h in enumerate(hits, 1) if Q8_KEY in h["text"])
        if mode == "vector":
            target = next(h for h in hits if Q8_KEY in h["text"])
    count = lambda mode, q: reps["matrix"][mode][q].count("P")
    qtext = next(q["question"] for q in questions if q["id"] == FEATURED_Q)
    cur = grids["vector"]["answers"]["gpt-5.4-mini | current prompt"][FEATURED_Q]
    strict = grids["vector"]["answers"]["gpt-5.4-mini | strict prompt"][FEATURED_Q]
    mini = lambda mode, p: grids[mode]["summary"][f"gpt-5.4-mini | {p} prompt"]["forbidden"]
    return {
        "chars": chunk_stats([("", c) for _, c in chars]), "tokens": chunk_stats([("", c) for _, c in toks]), "current": chunk_stats([("", c) for _, c in toks_now]), "example": example,
        "hybrid_evidence_mrr": {"before": by["hybrid-v4"]["evidence_mrr"], "after": by["tokens-hybrid-v5"]["evidence_mrr"]},
        "hybrid_page_mrr": {"before": by["hybrid-v4"]["page_mrr"], "after": by["tokens-hybrid-v5"]["page_mrr"]},
        "q8_target_rank": ranks, "q8_target_text": target["text"], "q8_target_source": target["source"], "q8_target_page": target["page"], "q8_question": q8,
        "q8_passes": {"vector": count("vector", "q8"), "hybrid": count("hybrid", "q8")},
        "q7_passes": {"vector": count("vector", "q7"), "hybrid": count("hybrid", "q7")},
        "q6_passes": {"vector": count("vector", "q6"), "hybrid": count("hybrid", "q6")},
        "q11_passes": {"vector": count("vector", "q11"), "hybrid": count("hybrid", "q11")},
        "prompt_example": {"question": qtext, "qid": FEATURED_Q, "current": {"answer": cur["answer"], "reasons": cur["reasons"], "forbidden": is_forbidden(cur["reasons"])},
                           "strict": {"answer": strict["answer"], "reasons": strict["reasons"], "forbidden": is_forbidden(strict["reasons"])}},
        "prompt_forbidden": {"vector": {"current": mini("vector", "current"), "strict": mini("vector", "strict")}, "hybrid": {"current": mini("hybrid", "current"), "strict": mini("hybrid", "strict")}},
        "leadin": {"evidence_mrr_before": by["tokens-v5"]["evidence_mrr"], "evidence_mrr_after": by["leadin-v6"]["evidence_mrr"]},
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    info = jload("chroma_db/index_info.json")
    if info.get("chunking") != "section_tokens" or info.get("n_chunks") != 335:
        raise SystemExit(f"The local index is not the 335-chunk leadin-v6 index: {info}")
    gold = load_gold()
    gold_v3 = load_gold(Path("eval/gold_v3.jsonl"))
    questions = [json.loads(l) for l in Path("eval/questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    extra = jload("eval/dashboard_extra.json")
    gen_cache = jload(RUNS / "gen_compare_cache.json")

    grids = {"vector": grid_for(RUNS / "gen_compare_answers.json", gold), "hybrid": grid_for(RUNS / "gen_compare_answers_hybrid.json", gold)}
    v3_dir = RUNS / "gold_v3"
    grids_v3 = {"vector": grid_for(v3_dir / "gen_compare_answers.json", gold_v3), "hybrid": grid_for(v3_dir / "gen_compare_answers_hybrid.json", gold_v3)}
    # The correction must not touch any answer: every original-scoring answer has to equal the current one.
    same = total_same = 0
    for mode in grids:
        for cell, per_q in grids[mode]["answers"].items():
            for qid, v in per_q.items():
                total_same += 1
                same += grids_v3[mode]["answers"][cell][qid]["answer"] == v["answer"]
    if same != total_same:
        raise SystemExit(f"The original and corrected scorings do not cover the same answers ({same}/{total_same}); not writing data.json.")
    models = sorted({c.split(" | ")[0] for c in grids["vector"]["summary"]})

    changed = {c["id"]: c for c in gold_correction(gold_v3, gold)}
    qblocks, matches, total, digests = [], 0, 0, {}
    for q in questions:
        g = gold[q["id"]]
        block = {"id": q["id"], "question": q["question"], "difficulty": q["difficulty"], "answerable": q["answerable"],
                 "gold_phrases": g.get("gold_phrases", []), "must_include": g["must_include"], "must_not_include": g["must_not_include"],
                 "refuse_if_missing": g["refuse_if_missing"], "retrieval": {}}
        if q["id"] in changed:
            block["gold_v3_must_include"] = gold_v3[q["id"]]["must_include"]
        for mode in ("vector", "hybrid"):
            os.environ["RETRIEVAL"] = mode
            hits = retrieve(q["question"], 5)
            block["retrieval"][mode] = [
                {"source": h["source"], "page": h["page"], "text": h["text"], "distance": round(h["distance"], 3), **({"rrf": round(h["rrf"], 4)} if "rrf" in h else {}),
                 "marks": phrase_marks(h["text"], g.get("gold_phrases", []))} for h in hits]
            for tname, template in (("current", PROMPT), ("strict", PROMPT_STRICT)):
                digest = hashlib.sha256(build_prompt(q["question"], hits, template).encode()).hexdigest()[:16]
                digests[(mode, q["id"], tname)] = digest
                for model in models:
                    total += 1
                    matches += f"{model}|{digest}" in gen_cache
        qblocks.append(block)

    # Each displayed answer must be exactly what the cache holds for the prompt (chunks included) that produced it.
    answer_matches = answer_total = 0
    for mode, grid in grids.items():
        for cell, per_q in grid["answers"].items():
            model, pname = cell.split(" | ")
            tname = "current" if pname.startswith("current") else "strict"
            for qid, v in per_q.items():
                answer_total += 1
                answer_matches += gen_cache.get(f"{model}|{digests[(mode, qid, tname)]}") == v["answer"]
    if matches != total or answer_matches != answer_total:
        raise SystemExit(f"Integrity failure: prompt hashes {matches}/{total}, answers {answer_matches}/{answer_total}. The chunks shown would not be the ones the models saw; not writing data.json.")

    sb = scoreboard(extra)
    reps = repeats_block(gold)
    reps_v3 = repeats_block(gold_v3, v3_dir)
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip())
    inputs_list = ["eval/questions.jsonl", "eval/gold.jsonl", "eval/gold_v3.jsonl", "eval/dashboard_extra.json", "runs/gen_compare_answers.json", "runs/gen_compare_answers_hybrid.json", "runs/gen_compare_cache.json"]
    inputs_list += [str(f).replace("\\", "/") for f in sorted(RUNS.glob("gen_compare_answers*_r*.json"))] + [f"runs/{r['run']}" for r in sb]
    inputs_list += [str(f).replace("\\", "/") for f in sorted(v3_dir.glob("gen_compare_answers*.json"))]
    data = {
        "meta": {"built": time.strftime("%Y-%m-%d %H:%M"), "git_commit": commit + ("+uncommitted changes" if dirty else ""), "index": info, "inputs": {p: sha(p) for p in inputs_list},
                 "note": "Indicative only: 14 questions (10 answerable), one judge model, one reviewer. Everything here is a saved result; nothing is recomputed in your browser."},
        "faithful_footnote": extra["_footnote"], "scoreboard": sb, "questions": qblocks, "grid": grids, "repeats": reps,
        "grid_v3": {m: slim(g) for m, g in grids_v3.items()}, "repeats_v3": reps_v3,
        "gold_correction": {"original": "v3", "current": "v4", "date": "2026-12-14", "changes": list(changed.values()), "answers_identical": same, "answers_total": total_same},
        "integrity": {"prompt_hash_matches": matches, "prompt_hash_total": total, "answer_matches": answer_matches, "answer_total": answer_total},
    }
    data["decisions"] = decisions(sb, grids, reps, questions, gold)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB); prompt hashes matched {matches}/{total}")


if __name__ == "__main__":
    main()
