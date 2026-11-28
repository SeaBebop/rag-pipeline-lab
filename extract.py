"""Stage 1: PDF -> text per page.

Run `python extract.py` to dump each paper's raw text to out/ and read it yourself.
"""
import re
import sys
from pathlib import Path

import pymupdf

PAPERS_DIR = Path("data/docs/Research Paper")
OUT_DIR = Path("out")


def clean(block: str) -> str:
    # Rejoin words hyphenated across line breaks: "opti-\nmization" -> "optimization"
    block = re.sub(r"(\w)-\n(\w)", r"\1\2", block)
    # Newlines inside one block are just line wrapping.
    return re.sub(r"\s+", " ", block).strip()


def extract_pages(pdf_path: Path) -> list[dict]:
    """Return [{"page": 1, "text": "..."}, ...] with 1-based page numbers."""
    pages = []
    with pymupdf.open(pdf_path) as doc:
        for number, page in enumerate(doc, start=1):
            # Blocks are PyMuPDF's layout paragraphs (sort=True gives reading order);
            # joining them with blank lines gives the chunker real paragraph breaks.
            blocks = page.get_text("blocks", sort=True)
            paragraphs = [clean(b[4]) for b in blocks if b[6] == 0]  # b[6]==0: text, not image
            text = "\n\n".join(p for p in paragraphs if p)
            if text:
                pages.append({"page": number, "text": text})
    return pages


if __name__ == "__main__":
    OUT_DIR.mkdir(exist_ok=True)
    pdfs = sorted(PAPERS_DIR.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDFs found in {PAPERS_DIR}")
    for pdf in pdfs:
        pages = extract_pages(pdf)
        out_file = OUT_DIR / f"{pdf.stem}.txt"
        out_file.write_text(
            "\n\n".join(f"===== PAGE {p['page']} =====\n{p['text']}" for p in pages),
            encoding="utf-8",
        )
        print(f"{pdf.name}: {len(pages)} pages -> {out_file}")
