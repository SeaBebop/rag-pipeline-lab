"""Offline: PDFs -> chunks -> embeddings -> vector DB. Safe to re-run; it rebuilds the collection."""
import json
import os
import sys
from pathlib import Path

from chunking import split_sections, split_sections_tokens, split_text
from extract import PAPERS_DIR, extract_pages
from store import DB_PATH, embed, get_collection

CHUNK_SIZE = 1000  # characters
OVERLAP = 150
MAX_TOKENS = 256  # embedding-model tokens, used when CHUNKING=section_tokens
# "page" (default), "section" (needs markdown headings, i.e. EXTRACTOR=docling), or "section_tokens"
# (section chunking sized in embedding-model tokens instead of characters)
CHUNKING = os.environ.get("CHUNKING", "page")
INDEX_INFO = Path(DB_PATH) / "index_info.json"


def main():
    pdfs = sorted(PAPERS_DIR.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDFs found in {PAPERS_DIR}")

    ids, texts, metas = [], [], []
    for pdf in pdfs:
        pages = extract_pages(pdf)
        if CHUNKING == "section_tokens":
            chunks = split_sections_tokens(pages, MAX_TOKENS)
        elif CHUNKING == "section":
            chunks = split_sections(pages, CHUNK_SIZE, OVERLAP)
        else:
            # Per page: every chunk is tied to one exact page for citations.
            chunks = [(p["page"], c) for p in pages for c in split_text(p["text"], CHUNK_SIZE, OVERLAP)]
        for i, (page_no, chunk) in enumerate(chunks):
            ids.append(f"{pdf.stem}-p{page_no}-c{i}")
            texts.append(chunk)
            metas.append({"source": pdf.name, "page": page_no, "doc_type": "source"})
        print(f"{pdf.name}: running total {len(texts)} chunks")

    collection = get_collection(reset=True)
    # Embed in batches to keep memory modest.
    for start in range(0, len(texts), 64):
        end = start + 64
        collection.add(
            ids=ids[start:end],
            documents=texts[start:end],
            metadatas=metas[start:end],
            embeddings=embed(texts[start:end]),
        )
    print(f"Stored {collection.count()} chunks in the vector DB.")
    # Record how this index was built so eval reports state it instead of guessing.
    INDEX_INFO.write_text(
        json.dumps(
            {
                "extractor": os.environ.get("EXTRACTOR", "pymupdf"),
                "chunking": CHUNKING,
                "chunk_unit": "tokens" if CHUNKING == "section_tokens" else "characters",
                "chunk_size": MAX_TOKENS if CHUNKING == "section_tokens" else CHUNK_SIZE,
                "overlap": 0 if CHUNKING == "section_tokens" else OVERLAP,
                "n_chunks": collection.count(),
            }
        ),
        encoding="utf-8",
    )


def read_index_info() -> dict:
    return json.loads(INDEX_INFO.read_text(encoding="utf-8")) if INDEX_INFO.exists() else {}


if __name__ == "__main__":
    main()
