"""Confirm the gold labels against the source text by exact phrase, not by page number.

Usage:  python check_gold.py
Each gold entry with a gold_source is confirmed by its own gold_phrases: every phrase must appear verbatim
(whitespace-normalised) in the extracted text of gold_source.file, on any page. An entry with a source but no phrases fails.
gold_source.page_hint is only a human-readable pointer; a different page is reported but never fails the check.
Entries with "absent_phrases" (out-of-corpus questions) fail if any of those phrases appears in any paper.
Exit code 1 if anything fails, so it can gate a run. When a phrase does not match because extraction changed the text
(hyphens, ligatures, Greek letters, fractions), shorten it to the part that does match.
"""
import json
import os
import re
import sys

os.environ.setdefault("EXTRACTOR", "docling")  # gold phrases were written against the docling extraction
from extract import PAPERS_DIR, extract_pages

norm = lambda text: re.sub(r"\s+", " ", text)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    gold = {r["id"]: r for r in map(json.loads, open("eval/gold.jsonl", encoding="utf-8").read().splitlines()) if r}
    pages = {p.name: [(pg["page"], norm(pg["text"])) for pg in extract_pages(p)] for p in PAPERS_DIR.glob("*.pdf")}
    problems = 0
    for qid, g in gold.items():
        source = g.get("gold_source")
        hint = source and source.get("page_hint")
        if source and not g.get("gold_phrases"):
            print(f"{qid}: has a gold_source but no gold_phrases")
            problems += 1
        for phrase in g.get("gold_phrases", []):
            found = [pg for pg, text in pages.get(source["file"], []) if norm(phrase) in text] if source else []
            if not found:
                print(f"{qid}: MISSING phrase {phrase!r} in {source['file'][:20] if source else 'no source'}")
                problems += 1
            elif hint and hint not in found:
                print(f"{qid}: note: {phrase!r} is on page {found}, page_hint says {hint} (not a failure)")
        for phrase in g.get("absent_phrases", []):
            where = [(name[:20], pg) for name, doc in pages.items() for pg, text in doc if phrase.lower() in text.lower()]
            if where:
                print(f"{qid}: phrase {phrase!r} should be absent but appears at {where[:3]}")
                problems += 1
    print(f"{len(gold)} gold entries checked, {problems} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
