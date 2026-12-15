"""Light checks for the static dashboard: run after every change to build_dashboard.py or docs/dashboard/*.

Usage:  python check_dashboard.py
No API calls. Exit code 1 if anything fails, with one line per failure.
Layers: (1) data.json contract, (2) pinned numbers from eval/dashboard_golden.json, (3) internal consistency,
(4) static page checks (no external resources, tabs present, JavaScript parses), (5) safety.
The pinned numbers are copied from the README and docs/results.md, not computed by the builder, so a bug in the
builder's metric code shows up here. This does not test how the page looks; open it in a browser for that.
JavaScript syntax: uses node if installed, else the esprima package (pip install esprima), else prints a WARNING.
"""
import json
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

DASH = Path("docs/dashboard")
DATA = DASH / "data.json"
GOLDEN = Path("eval/dashboard_golden.json")
MAX_KB = 600
TABS = ["decisions", "scoreboard", "explorer", "grid", "repeats"]
problems: list[str] = []
warnings: list[str] = []


def check(ok: bool, message: str):
    if not ok:
        problems.append(message)


def close(a, b, tol=0.006):
    return a is not None and abs(a - b) <= tol


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    if not DATA.exists():
        print(f"FAIL: {DATA} does not exist; run python build_dashboard.py")
        return 1
    raw = DATA.read_bytes()
    data = json.loads(raw)

    # 1. contract
    check(len(raw) / 1024 <= MAX_KB, f"data.json is {len(raw) / 1024:.0f} KB, budget {MAX_KB} KB")
    check(len(data.get("questions", [])) == golden["counts"]["questions"], "question count wrong")
    for q in data.get("questions", []):
        for mode in ("vector", "hybrid"):
            chunks = q.get("retrieval", {}).get(mode, [])
            check(len(chunks) == golden["counts"]["chunks_per_mode"], f"{q['id']} {mode}: {len(chunks)} chunks")
            check(all(c.get("text") and c.get("source") for c in chunks), f"{q['id']} {mode}: empty chunk text or source")
            for c in chunks:
                for s, e in c.get("marks", []):
                    n16 = len(c["text"].encode("utf-16-le")) // 2  # the page slices in UTF-16 units
                    check(0 <= s < e <= n16, f"{q['id']} {mode}: bad highlight span {s}-{e}")
    for mode in ("vector", "hybrid"):
        grid = data.get("grid", {}).get(mode, {})
        check(len(grid.get("summary", {})) == 4, f"grid {mode}: {len(grid.get('summary', {}))} summary cells, expected 4")
        check(len(grid.get("answers", {})) == 4, f"grid {mode}: {len(grid.get('answers', {}))} answer cells, expected 4")
        for cell, per_q in grid.get("answers", {}).items():
            check(len(per_q) == 14, f"grid {mode} {cell}: {len(per_q)} answers")
            check(all(v.get("answer") for v in per_q.values()), f"grid {mode} {cell}: empty answer")

    # 2. pinned numbers
    board = {r["version"]: r for r in data.get("scoreboard", [])}
    for version, want in golden["scoreboard"].items():
        got = board.get(version)
        if not got:
            problems.append(f"scoreboard missing {version}")
            continue
        check(got["hit1"] == want["hit1"] and got["hit5"] == want["hit5"], f"{version}: hit@1/@5 {got['hit1']}/{got['hit5']}, pinned {want['hit1']}/{want['hit5']}")
        check(close(got["page_mrr"], want["page_mrr"]), f"{version}: page MRR {got['page_mrr']}, pinned {want['page_mrr']}")
        check(close(got["evidence_mrr"], want["evidence_mrr"]), f"{version}: evidence MRR {got['evidence_mrr']}, pinned {want['evidence_mrr']}")
    for mode, cells in golden["grid"].items():
        for key_name, tag in (("grid", "v4"), ("grid_v3", "v3")):
            summary = data.get(key_name, {}).get(mode, {}).get("summary", {})
            for cell, want in golden[key_name][mode].items():
                got = summary.get(cell)
                if not got:
                    problems.append(f"{key_name} {mode}: missing cell {cell}")
                    continue
                for key, pinned in want.items():
                    value = round(got["recall"] * 100) if key == "recall_pct" else got[key]
                    check(value == pinned, f"{key_name} {mode} {cell}: {key} {value}, pinned {pinned} ({tag})")
    for key_name in ("repeats", "repeats_v3"):
        for mode in ("vector", "hybrid"):
            rep = data.get(key_name, {}).get(mode, {})
            want = golden[key_name][mode]
            check(rep.get("passing") == want["passing"], f"{key_name} {mode}: passing {rep.get('passing')}, pinned {want['passing']}")
            check(rep.get("forbidden") == want["forbidden"], f"{key_name} {mode}: forbidden {rep.get('forbidden')}, pinned {want['forbidden']}")
            check([round(v * 100) for v in rep.get("recall", [])] == want["recall_pct"], f"{key_name} {mode}: recall {rep.get('recall')}, pinned {want['recall_pct']}")
        check(data.get(key_name, {}).get("verdicts") == golden[key_name]["verdicts"], f"{key_name} verdicts {data.get(key_name, {}).get('verdicts')}")
        for q, want in golden[key_name]["matrix_pins"].items():
            for mode, pinned in want.items():
                got = data.get(key_name, {}).get("matrix", {}).get(mode, {}).get(q)
                check(got == pinned, f"{key_name} matrix {q} {mode}: {got}, pinned {pinned}")
    # The correction changes verdicts, never answers; the change list must equal the diff of the two frozen gold files.
    corr = data.get("gold_correction", {})
    check(corr.get("answers_identical") == golden["gold_correction"]["answers_identical"] == corr.get("answers_total"), f"answers identical under both scorings: {corr.get('answers_identical')}/{corr.get('answers_total')}")
    check([c["id"] for c in corr.get("changes", [])] == golden["gold_correction"]["changed_questions"], f"gold correction touches {[c['id'] for c in corr.get('changes', [])]}")
    rows = lambda p: {json.loads(l)["id"]: json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()}
    old, new = rows("eval/gold_v3.jsonl"), rows("eval/gold.jsonl")
    diff = sorted(q for q in new if old[q] != new[q])
    check(diff == golden["gold_correction"]["changed_questions"], f"eval/gold.jsonl differs from gold_v3.jsonl in {diff}")
    for c in corr.get("changes", []):
        check(c["removed_required"] == [x for x in old[c["id"]]["must_include"] if x not in new[c["id"]]["must_include"]], f"{c['id']}: removed claims in data.json differ from the gold files")
    for mode in ("vector", "hybrid"):
        grid3 = data.get("grid_v3", {}).get(mode, {})
        check(len(grid3.get("summary", {})) == 4 and all("answer" not in a for per_q in grid3.get("answers", {}).values() for a in per_q.values()), f"grid_v3 {mode}: expected 4 cells of verdicts only")
    dec = data.get("decisions", {})
    check(dec.get("chars", {}).get("chunks") == golden["decisions"]["chars"]["chunks"], f"character chunks {dec.get('chars', {}).get('chunks')}")
    check(dec.get("chars", {}).get("over_limit") == golden["decisions"]["chars"]["over_limit"], f"character over-limit {dec.get('chars', {}).get('over_limit')}")
    check(dec.get("tokens", {}).get("chunks") == golden["decisions"]["tokens"]["chunks"], f"token chunks {dec.get('tokens', {}).get('chunks')}")
    check(dec.get("tokens", {}).get("over_limit") == 0, f"token over-limit {dec.get('tokens', {}).get('over_limit')}")
    check(dec.get("current", {}).get("chunks") == golden["decisions"]["current"]["chunks"] and dec.get("current", {}).get("over_limit") == golden["decisions"]["current"]["over_limit"],
          f"current index chunks/over-limit {dec.get('current', {}).get('chunks')}/{dec.get('current', {}).get('over_limit')}, pinned 335/18")
    check(dec.get("q8_target_rank") == golden["decisions"]["q8_target_rank"], f"q8 target rank {dec.get('q8_target_rank')}")

    # 3. consistency
    integrity = data.get("integrity", {})
    want_n = golden["counts"]["prompt_hash_matches"]
    check(integrity.get("prompt_hash_matches") == want_n and integrity.get("prompt_hash_total") == want_n,
          f"prompt hashes matched {integrity.get('prompt_hash_matches')}/{integrity.get('prompt_hash_total')} (shown chunks must be the ones the models saw)")
    check(integrity.get("answer_matches") == golden["counts"]["answer_matches"] and integrity.get("answer_total") == golden["counts"]["answer_matches"],
          f"displayed answers matched the cache {integrity.get('answer_matches')}/{integrity.get('answer_total')}")
    # Independent of the builder's own counts: every displayed grid answer must be a string the generator cache really holds.
    cache_answers = set(json.loads(Path("runs/gen_compare_cache.json").read_text(encoding="utf-8")).values())
    shown = [v["answer"] for mode in ("vector", "hybrid") for per_q in data.get("grid", {}).get(mode, {}).get("answers", {}).values() for v in per_q.values()]
    check(len(shown) == want_n and all(a in cache_answers for a in shown), f"{sum(a not in cache_answers for a in shown)} of {len(shown)} displayed answers are not in the generator cache")
    q8 = next((q for q in data.get("questions", []) if q["id"] == "q8"), None)
    check(bool(q8) and all(c["source"].startswith("Bates") for c in q8["retrieval"]["vector"]),
          "the page says all five vector results for q8 are from the first paper; the data disagrees")
    check(dec.get("q8_target_source", "").startswith("2017_Benavoli") and dec.get("q8_target_page") == 3, f"q8 target {dec.get('q8_target_source')} p.{dec.get('q8_target_page')}, expected Benavoli p.3")
    story = dec.get("prompt_example", {})
    check(bool(story.get("current", {}).get("forbidden")) and not story.get("strict", {}).get("forbidden"), "featured prompt example no longer shows a forbidden claim only in the current-prompt answer")
    check(bool(data.get("meta", {}).get("git_commit")) and data["meta"].get("inputs"), "meta lacks git commit or input hashes")

    # 4. static page
    index, js, css = DASH / "index.html", DASH / "app.js", DASH / "style.css"
    for f in (index, js, css):
        check(f.exists(), f"{f} missing")
    if index.exists():
        html = index.read_text(encoding="utf-8")
        for tab in TABS:
            check(f'data-tab="{tab}"' in html and f'id="panel-{tab}"' in html, f"index.html lacks tab/panel '{tab}'")
        check("indicative only" in html.lower(), "index.html lacks the 'indicative only' note")
        check("gold_changelog.md" in html and "scoring correction" in html.lower(), "index.html lacks the visible scoring-correction note with the changelog link")
    for f in (index, js, css):
        if f.exists():
            text = re.sub(r"<a\s[^>]*>", "", f.read_text(encoding="utf-8"))  # links the reader may click are not resources the page loads
            external = re.findall(r"""(?:src|href)=["']https?://|@import\s+url\(["']?https?://|fetch\(["']https?://""", text)
            check(not external, f"{f.name} loads an external resource")
            check("innerHTML" not in text or f.name != "app.js" or "escapeHtml" in text, "app.js uses innerHTML without an escape helper")
    if js.exists():
        node = shutil.which("node")
        if node:
            result = subprocess.run([node, "--check", str(js)], capture_output=True, text=True)
            check(result.returncode == 0, f"app.js does not parse: {result.stderr.strip()[:200]}")
        else:
            try:
                import esprima  # pip install esprima (dev only; understands ES2017, so avoid ?? and ?. in app.js)

                try:
                    esprima.parseScript(js.read_text(encoding="utf-8"))
                except Exception as error:  # noqa: BLE001
                    problems.append(f"app.js does not parse: {error}")
            except ImportError:
                warnings.append("app.js syntax was NOT checked: neither node nor the esprima package is available (pip install esprima)")

    # 5. safety
    blob = raw.decode("utf-8")
    check(not re.search(r"sk-[A-Za-z0-9]{20,}", blob), "something that looks like an API key is in data.json")
    check("pilot_review" not in blob, "data.json mentions the private pilot review")

    for w in warnings:
        print("WARNING:", w)
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(" -", p)
        return 1
    print(f"dashboard checks passed ({len(raw) / 1024:.0f} KB data, {len(data['questions'])} questions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
