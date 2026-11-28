"""Offline: PDFs -> chunks -> embeddings -> vector DB. Safe to re-run; it rebuilds the collection."""
import sys

from chunking import split_text
from extract import PAPERS_DIR, extract_pages
from store import embed, get_collection

CHUNK_SIZE = 1000  # characters
OVERLAP = 150


def main():
    pdfs = sorted(PAPERS_DIR.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"No PDFs found in {PAPERS_DIR}")

    ids, texts, metas = [], [], []
    for pdf in pdfs:
        for page in extract_pages(pdf):
            # Chunking per page keeps every chunk tied to one exact page for citations.
            for i, chunk in enumerate(split_text(page["text"], CHUNK_SIZE, OVERLAP)):
                ids.append(f"{pdf.stem}-p{page['page']}-c{i}")
                texts.append(chunk)
                metas.append({"source": pdf.name, "page": page["page"], "doc_type": "source"})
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


if __name__ == "__main__":
    main()
