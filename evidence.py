"""Evidence-based retrieval scoring: is the text that answers the question inside a retrieved chunk?

Independent of chunking and page numbers, so every pipeline version is scored the same way.
Each question has `evidence`: short verbatim fragments from the paper, each with its source file.
A chunk "contains" a fragment when the fragment appears in it after normalisation (lowercase,
punctuation removed, whitespace collapsed) and the chunk comes from the fragment's source.
"""
import re

CUTOFFS = (1, 3, 5, 10)


def norm_text(text: str) -> str:
    text = text.replace("\ufb01", "fi").replace("\ufb02", "fl")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9% ]+", " ", text.lower())).strip()


def fragments_in(chunk: dict, evidence: list[dict]) -> set[int]:
    """Indices of the evidence fragments contained in one chunk ({"source", "text"})."""
    text = norm_text(chunk["text"])
    return {i for i, e in enumerate(evidence) if e["source"] == chunk["source"] and norm_text(e["phrase"]) in text}


def compute_evidence_metrics(questions: list[dict], chunks_by_id: dict[str, list[dict]]) -> dict:
    """Hit@k, MRR and fragment coverage@k over answerable questions that have evidence."""
    per_question, scored = [], []
    for q in questions:
        evidence = q.get("evidence")
        if not evidence:
            continue
        found = [fragments_in(c, evidence) for c in chunks_by_id[q["id"]]]
        rank = next((r for r, f in enumerate(found, 1) if f), None)
        coverage = {k: len(set().union(*found[:k])) / len(evidence) for k in CUTOFFS}
        per_question.append({"id": q["id"], "answerable": q["answerable"], "rank": rank, "coverage": coverage})
        if q["answerable"]:
            scored.append((rank, coverage))
    n = len(scored)
    chunks = [c for q in questions if q.get("evidence") and q["answerable"] for c in chunks_by_id[q["id"]][:5]]
    return {
        "n_answerable": n,
        "hit": {k: sum(1 for r, _ in scored if r and r <= k) for k in CUTOFFS},
        "mrr": sum(1 / r for r, _ in scored if r) / n,
        "coverage": {k: sum(c[k] for _, c in scored) / n for k in CUTOFFS},
        "avg_chunk_chars_top5": sum(len(c["text"]) for c in chunks) / len(chunks),
        "questions": per_question,
    }
