"""Retrieval scoring shared by run_eval.py (live runs) and rescore.py (saved runs).

Everything works on a ranked list of (source, page) pairs, one per retrieved chunk.
Strict metrics count only the `expected` pages (where the answer must be).
Lenient metrics also count `supporting` pages (useful context, not strictly required).
"""

CUTOFFS = (1, 3, 5, 10)


def expected_of(q: dict) -> list[dict]:
    """Normalise to [{"source": ..., "pages": [...]}]; older questions use source + expected_pages."""
    if q.get("expected"):
        return q["expected"]
    return [{"source": q["source"], "pages": q["expected_pages"]}] if q.get("expected_pages") else []


def page_set(groups: list[dict]) -> set[tuple[str, int]]:
    return {(g["source"], p) for g in groups for p in g["pages"]}


def first_rank(pages: list[tuple], wanted: set) -> int | None:
    return next((rank for rank, page in enumerate(pages, 1) if tuple(page) in wanted), None)


def precision_at(pages: list[tuple], wanted: set, k: int) -> float:
    """Share of the top-k chunks that come from a wanted page."""
    return sum(tuple(p) in wanted for p in pages[:k]) / k


def recall_at(pages: list[tuple], wanted: set, k: int) -> float:
    """Share of the wanted pages that appear in the top-k chunks."""
    return len({tuple(p) for p in pages[:k]} & wanted) / len(wanted)


def failure_type(rank: int | None) -> str:
    if rank is None:
        return "retrieval_miss"
    return "poor_rank" if rank > 1 else "ok"


def compute_metrics(questions: list[dict], pages_by_id: dict[str, list[tuple]]) -> dict:
    """Metrics over answerable questions plus a per-question record."""
    per_question, strict, lenient = [], [], []
    for q in questions:
        pages = pages_by_id[q["id"]]
        want = page_set(expected_of(q))
        want_len = want | page_set(q.get("supporting", []))
        rank = first_rank(pages, want) if q["answerable"] else None
        rank_len = first_rank(pages, want_len) if q["answerable"] else None
        per_question.append(
            {
                "id": q["id"],
                "answerable": q["answerable"],
                "rank": rank,
                "rank_lenient": rank_len,
                "failure": failure_type(rank) if q["answerable"] else "n/a",
                "pages": [list(p) for p in pages],
            }
        )
        if q["answerable"]:
            strict.append((rank, pages, want))
            lenient.append((rank_len, pages, want_len))

    def summarize(rows: list[tuple], with_recall: bool) -> dict:
        n = len(rows)
        out = {
            "hit": {k: sum(1 for r, _, _ in rows if r and r <= k) for k in CUTOFFS},
            "mrr": sum(1 / r for r, _, _ in rows if r) / n,
            "precision": {k: sum(precision_at(p, w, k) for _, p, w in rows) / n for k in CUTOFFS},
        }
        if with_recall:
            out["recall"] = {k: sum(recall_at(p, w, k) for _, p, w in rows) / n for k in CUTOFFS}
        return out

    return {
        "n_answerable": len(strict),
        **summarize(strict, with_recall=True),
        "lenient": summarize(lenient, with_recall=False),
        "questions": per_question,
    }
