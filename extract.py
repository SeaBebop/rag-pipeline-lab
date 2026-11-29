"""Stage 1: PDF -> text per page.

Run `python extract.py` to dump each paper's raw text to out/ and read it yourself.
"""
import itertools
import json
import os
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


LIGATURES = ("fi", "fl", "ff", "ffi", "ffl")
PUA_WORD = re.compile(r"[A-Za-z\ue000-\uf8ff]*[\ue000-\uf8ff][A-Za-z\ue000-\uf8ff]*")
PUA_CHAR = re.compile(r"[\ue000-\uf8ff]")
FOOTNOTE_START = ("∗", "†", "‡", "§", "¶")
EMAIL = re.compile(r"\S+@\S+\.\w+")
_spell = None


def _fix_ligature_word(match: re.Match) -> str:
    """Words like 'con\ue004dence' have the PDF font's private code where 'fi'/'ff'/... should be.

    Each font uses its own code, so try every ligature and keep the one that makes a real word.
    """
    global _spell
    if _spell is None:
        from spellchecker import SpellChecker

        _spell = SpellChecker()
    token = match.group(0)
    parts = PUA_CHAR.split(token)
    if len(parts) > 4:  # too many unknowns to guess
        return token
    for combo in itertools.product(LIGATURES, repeat=len(parts) - 1):
        candidate = parts[0] + "".join(lig + part for lig, part in zip(combo, parts[1:]))
        if _spell.known([candidate.lower()]):
            return candidate
    return token


def clean_docling(text: str) -> str:
    # Image placeholders carry no text.
    text = re.sub(r"(?m)^[ \t]*<!-- image -->[ \t]*\n?", "", text)
    # Docling puts page footnotes (author affiliations, emails) inline in the body; they add noise to chunks.
    paragraphs = [
        p for p in text.split("\n\n")
        if not (p.lstrip().startswith(FOOTNOTE_START) or (EMAIL.search(p) and len(p) < 300))
    ]
    text = "\n\n".join(paragraphs)
    # The PDF font builds the ï in "naïve" from a diaeresis plus a dotless i.
    text = re.sub(r"([Nn])a\s*¨\s*ı\s*ve", r"\1aïve", text)
    text = PUA_WORD.sub(_fix_ligature_word, text)
    return text.strip()


def extract_pages_docling(pdf_path: Path) -> list[dict]:
    """Docling pages (math as LaTeX), cleaned. The cache holds raw text, so rules can change without re-extracting."""
    pages = []
    for page in _docling_raw_pages(pdf_path):
        text = clean_docling(page["text"])
        if text:
            pages.append({"page": page["page"], "text": text})
    return pages


def _docling_raw_pages(pdf_path: Path) -> list[dict]:
    """Raw Docling output per page.

    Docling is slow on CPU, so the result is cached in out/docling/ and reused.
    Delete the cache file to force a re-extract.
    """
    cache = OUT_DIR / "docling" / f"{pdf_path.stem}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))

    # Imported here so the default extractor works without Docling installed.
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    options = PdfPipelineOptions()
    options.do_formula_enrichment = True  # without this, equations are not turned into LaTeX
    converter = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
    doc = converter.convert(str(pdf_path)).document

    pages = []
    for number in sorted(doc.pages):
        text = doc.export_to_markdown(page_no=number).strip()
        if text:
            pages.append({"page": number, "text": text})

    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    return pages


def extract_pages(pdf_path: Path, extractor: str | None = None) -> list[dict]:
    """Return [{"page": 1, "text": "..."}, ...] with 1-based page numbers.

    The extractor comes from the argument or the EXTRACTOR env var: "pymupdf" (default) or "docling".
    """
    extractor = extractor or os.environ.get("EXTRACTOR", "pymupdf")
    if extractor == "docling":
        return extract_pages_docling(pdf_path)
    if extractor == "pymupdf":
        return extract_pages_pymupdf(pdf_path)
    raise ValueError(f"Unknown extractor: {extractor}")


def extract_pages_pymupdf(pdf_path: Path) -> list[dict]:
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
