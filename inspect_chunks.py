"""Inspect the chunks in the current index.

Usage:  python inspect_chunks.py --source Bates --pages 24-43 --out out/appendix.md
        python inspect_chunks.py --grep "Lemma 3"
        python inspect_chunks.py --summary          # chunks per page, with sizes
Filters combine. Output is Markdown (printed, or written to --out). Reads the index that is currently built,
so rebuild with the settings you want to look at first (EXTRACTOR / CHUNKING). Token counts use the embedding model's
tokenizer: text beyond 256 tokens is cut off before embedding, so those chunks are flagged.
"""
import argparse
import re
from pathlib import Path

from store import get_collection

MAX_TOKENS = 256


def chunk_index(chunk_id: str) -> int:
    return int(re.search(r"-c(\d+)$", chunk_id).group(1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", help="part of the file name, e.g. Bates or Benavoli")
    parser.add_argument("--pages", help="page or range, e.g. 14 or 24-43")
    parser.add_argument("--grep", help="only chunks containing this text (case-insensitive)")
    parser.add_argument("--summary", action="store_true", help="one line per page instead of the chunk text")
    parser.add_argument("--out", help="write to this file instead of printing")
    args = parser.parse_args()

    lo, hi = (None, None)
    if args.pages:
        lo, _, hi = args.pages.partition("-")
        lo, hi = int(lo), int(hi or lo)

    data = get_collection().get(include=["documents", "metadatas"])
    rows = [
        (m["source"], m["page"], chunk_index(i), i, d)
        for i, d, m in zip(data["ids"], data["documents"], data["metadatas"])
    ]
    rows = [
        r for r in rows
        if (not args.source or args.source.lower() in r[0].lower())
        and (lo is None or lo <= r[1] <= hi)
        and (not args.grep or args.grep.lower() in r[4].lower())
    ]
    rows.sort(key=lambda r: (r[0], r[2]))  # chunk number runs through the paper, so this is reading order

    from chromadb.utils.embedding_functions.onnx_mini_lm_l6_v2 import ONNXMiniLM_L6_V2

    tokenizer = ONNXMiniLM_L6_V2().tokenizer
    tokenizer.no_truncation()
    tokenizer.no_padding()  # the embedder pads every input to 256 tokens, which would hide the real length

    lines = [f"# Chunks ({len(rows)} shown of {len(data['ids'])})", ""]
    if args.summary:
        lines += ["| source | start page | chunk | chars | tokens | cut off? | starts with |", "|---|---|---|---|---|---|---|"]
        for src, page, n, _, text in rows:
            tokens = len(tokenizer.encode(text).ids)
            lines.append(f"| {src[:12]} | {page} | {n} | {len(text)} | {tokens} | {'yes' if tokens > MAX_TOKENS else ''} | {text[:50]!r} |")
    else:
        for src, page, n, cid, text in rows:
            tokens = len(tokenizer.encode(text).ids)
            flag = f", **{tokens - MAX_TOKENS} tokens beyond the embedding limit**" if tokens > MAX_TOKENS else ""
            lines += [f"## {cid}  ({src}, starts on p.{page}, {len(text)} chars, {tokens} tokens{flag})", "", "````text", text, "````", ""]

    output = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Wrote {len(rows)} chunks to {args.out}")
    else:
        print(output)


if __name__ == "__main__":
    main()
