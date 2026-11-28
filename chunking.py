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
