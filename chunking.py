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


def _group_sections(pages: list[dict]) -> list[list[tuple[int, str]]]:
    """Paragraphs grouped by markdown heading, as [(page, paragraph), ...] per section."""
    sections: list[list[tuple[int, str]]] = []
    for page in pages:
        for para in (p for p in page["text"].split("\n\n") if p.strip()):
            starts_section = para.lstrip().startswith("#") or not sections
            if starts_section and sections and all(p.startswith("#") for _, p in sections[-1]):
                starts_section = False  # previous section is only headings so far
            if starts_section:
                sections.append([])
            sections[-1].append((page["page"], para.strip()))
    return sections


def split_sections(pages: list[dict], chunk_size: int = 1000, overlap: int = 150) -> list[tuple[int, str]]:
    """Chunk by section (markdown headings) across page breaks. Returns [(page, text)].

    A section is every paragraph from one "#" heading to the next, even when it crosses a page.
    A heading directly followed by another heading has no body of its own, so it is kept with the next section
    instead of becoming a chunk that holds only a title.
    Paragraphs are packed whole into chunks of at most chunk_size and never mixed across sections.
    A chunk is cited to the page where it starts. A paragraph longer than chunk_size falls back to
    split_text (with overlap); otherwise there is no overlap, because chunks end at paragraph breaks.
    """
    chunks = []
    for section in _group_sections(pages):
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


def _fit_pieces(text: str, budget: int, count) -> list[str]:
    """Split text into pieces of at most `budget` tokens, preferring line, then sentence, then word breaks."""
    if count(text) <= budget:
        return [text]
    sep = next((s for s in ("\n", ". ", " ") if s in text), None)
    if sep is None:
        from tokens import cut_to_tokens

        return cut_to_tokens(text, budget)
    pieces, current = [], ""
    for part in text.split(sep):
        candidate = f"{current}{sep}{part}" if current else part
        if count(candidate) <= budget:
            current = candidate
            continue
        if current:
            pieces.append(current)
            current = ""
        if count(part) <= budget:
            current = part
        else:
            pieces.extend(_fit_pieces(part, budget, count))  # part has no `sep`, so this uses a finer break
    if current:
        pieces.append(current)
    return pieces


def _join_lead_ins(section, max_tokens, count, oversize_ok: set) -> list[tuple[int, str]]:
    """Merge each display equation ("$$ ...") with the paragraph before it that introduces it.

    The pair is packed as one unit so a chunk never starts with an equation whose label words are in the previous chunk.
    Pairs over max_tokens are recorded in oversize_ok and kept whole. A lead-in that is a heading, another equation,
    or too long to fit by itself is not merged.
    """
    out = []
    for page_no, para in section:
        lead = out[-1] if out else None
        if (
            para.startswith("$$")
            and lead
            and not lead[1].startswith(("#", "$$"))
            and "\n\n$$" not in lead[1]  # already a pair; a second equation is not introduced by it
            and count(lead[1]) <= max_tokens
        ):
            merged = f"{lead[1]}\n\n{para}"
            out[-1] = (lead[0], merged)
            if count(merged) > max_tokens:
                oversize_ok.add(merged)
        else:
            out.append((page_no, para))
    return out


def split_sections_tokens(pages: list[dict], max_tokens: int = 256, join_lead_ins: bool = True) -> list[tuple[int, str]]:
    """Section chunking (see split_sections) with chunk size measured in embedding-model tokens.

    The embedding model reads at most 256 tokens and silently drops the rest, and equations in LaTeX use many
    tokens per character, so a character limit lets equation-heavy chunks run over. Here every chunk is measured
    with the model's own tokenizer and stays within max_tokens, so nothing is cut off before embedding.
    Same rules as split_sections otherwise: paragraphs packed whole, a bare heading kept with the text after it,
    chunks cited to the page they start on. There is no overlap, including inside paragraphs that must be split.
    A display equation is kept with the paragraph that introduces it (see _join_lead_ins); that one pair may exceed
    max_tokens, which accepts a small cut-off of the equation tail at embedding time. join_lead_ins=False gives the
    behaviour before that rule (every chunk within max_tokens), used to show the before and after.
    """
    from tokens import count_tokens

    chunks, oversize_ok = [], set()
    for section in _group_sections(pages):
        current, start_page = "", section[0][0]
        queue = _join_lead_ins(section, max_tokens, count_tokens, oversize_ok) if join_lead_ins else list(section)
        while queue:
            page_no, para = queue.pop(0)
            if para in oversize_ok:
                # A lead-in plus its equation is one unit even if it runs past the limit; the embedder cuts the tail.
                if current:
                    chunks.append((start_page, current))
                chunks.append((page_no, para))
                current = ""
                continue
            if count_tokens(para) > max_tokens:
                queue[:0] = [(page_no, p) for p in _fit_pieces(para, max_tokens, count_tokens)]
                continue
            candidate = f"{current}\n\n{para}" if current else para
            if count_tokens(candidate) <= max_tokens:
                if not current:
                    start_page = page_no
                current = candidate
            elif current and all(p.startswith("#") for p in current.split("\n\n")):
                # A bare heading stays with the text after it, so fit the first part of that text beside the heading.
                budget = max_tokens - count_tokens(current) + 2
                while True:
                    first, *rest = _fit_pieces(para, budget, count_tokens)
                    if count_tokens(f"{current}\n\n{first}") <= max_tokens or budget <= 16:
                        break
                    budget -= 8
                current = f"{current}\n\n{first}"
                queue[:0] = [(page_no, p) for p in rest]
            else:
                chunks.append((start_page, current))
                current, start_page = para, page_no
        if current:
            chunks.append((start_page, current))

    # Final guard: re-tokenizing a cut piece can differ slightly, so make sure nothing is over the limit.
    guarded = []
    for page_no, text in chunks:
        if text in oversize_ok:
            guarded.append((page_no, text))
            continue
        guarded += [(page_no, p) for p in _fit_pieces(text, max_tokens, count_tokens)]
    return guarded
