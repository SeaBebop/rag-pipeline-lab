"""Stage 2: split page text into chunks with a simple recursive splitter."""

# Try the biggest natural break first; fall back to smaller ones only when needed.
SEPARATORS = ["\n\n", ". ", " "]


def _pieces(text: str, chunk_size: int, separators: list[str]) -> list[str]:
    """Break text into pieces of at most chunk_size, keeping each separator so no text is lost."""
    if len(text) <= chunk_size:
        return [text]
    sep = next((s for s in separators if s in text), None)
    if sep is None:
        return [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]

    parts = text.split(sep)
    rest = separators[separators.index(sep) + 1 :]
    pieces = []
    for i, part in enumerate(parts):
        part = part if i == len(parts) - 1 else part + sep
        pieces.extend(_pieces(part, chunk_size, rest) if len(part) > chunk_size else [part])
    return pieces


def split_text(text: str, chunk_size: int = 1000, overlap: int = 150, separators=SEPARATORS) -> list[str]:
    chunks, current = [], ""
    for piece in _pieces(text, chunk_size, separators):
        if current and len(current) + len(piece) > chunk_size:
            chunks.append(current.strip())
            # Overlap is added only here, once, and trimmed to start on a word boundary.
            tail = current[-min(overlap, max(chunk_size - len(piece), 0)) :] if overlap else ""
            tail = tail[tail.find(" ") + 1 :] if " " in tail else ""
            current = tail + piece
        else:
            current += piece
    if current.strip():
        chunks.append(current.strip())
    return chunks


def split_sections(pages: list[dict], chunk_size: int = 1000, overlap: int = 150) -> list[tuple[int, str]]:
    """Chunk by section (markdown headings) across page breaks. Returns [(page, text)].

    A section is every paragraph from one "#" heading to the next, even when it crosses a page.
    A heading directly followed by another heading has no body of its own, so it is kept with the next section
    instead of becoming a chunk that holds only a title.
    Paragraphs are packed whole into chunks of at most chunk_size and never mixed across sections.
    A chunk is cited to the page where it starts. A paragraph longer than chunk_size falls back to
    split_text (with overlap); otherwise there is no overlap, because chunks end at paragraph breaks.
    """
    sections: list[list[tuple[int, str]]] = []
    for page in pages:
        for para in (p for p in page["text"].split("\n\n") if p.strip()):
            starts_section = para.lstrip().startswith("#") or not sections
            if starts_section and sections and all(p.startswith("#") for _, p in sections[-1]):
                starts_section = False  # previous section is only headings so far
            if starts_section:
                sections.append([])
            sections[-1].append((page["page"], para.strip()))

    chunks = []
    for section in sections:
        current, start_page = "", section[0][0]
        for page_no, para in section:
            pieces = [para] if len(para) <= chunk_size else split_text(para, chunk_size, overlap)
            for piece in pieces:
                heading_only = all(p.startswith("#") for p in current.split("\n\n"))
                # A bare heading stays with the text that follows, even if that makes the chunk slightly over size.
                if current and not heading_only and len(current) + len(piece) + 2 > chunk_size:
                    chunks.append((start_page, current))
                    current = ""
                if not current:
                    start_page = page_no
                current = f"{current}\n\n{piece}" if current else piece
        if current:
            chunks.append((start_page, current))
    return chunks
