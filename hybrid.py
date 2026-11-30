"""Hybrid retrieval: vector similarity + BM25 keyword scores, merged with reciprocal rank fusion (RRF).

Why: vector search matches meaning but can miss exact terms (names, symbols, "Theorem 3");
BM25 matches exact words but not paraphrases. RRF merges the two rankings using ranks only, so the
different score scales never have to be compared.
Enable with RETRIEVAL=hybrid. The corpus is small, so every chunk is scored directly (no ANN index).
"""
import math
import re
from collections import Counter

import numpy as np

from store import embed, get_collection

RRF_K = 60  # standard RRF constant; larger values flatten the difference between ranks
BM25_K1, BM25_B = 1.5, 0.75
STOPWORDS = set("a an and are as at be by for from how in is it of on or that the this to was what when which why with".split())

_corpus = None


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


def _load():
    global _corpus
    if _corpus is None:
        data = get_collection().get(include=["documents", "metadatas", "embeddings"])
        vectors = np.array(data["embeddings"], dtype=float)
        vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
        tokens = [tokenize(d) for d in data["documents"]]
        doc_freq = Counter(t for toks in tokens for t in set(toks))
        n = len(tokens)
        _corpus = {
            "docs": data["documents"],
            "metas": data["metadatas"],
            "vectors": vectors,
            "tf": [Counter(toks) for toks in tokens],
            "len": np.array([len(toks) for toks in tokens], dtype=float),
            "idf": {t: math.log(1 + (n - df + 0.5) / (df + 0.5)) for t, df in doc_freq.items()},
        }
    return _corpus


def _bm25(query_tokens: list[str], c: dict) -> np.ndarray:
    avg_len = c["len"].mean()
    scores = np.zeros(len(c["docs"]))
    for i, tf in enumerate(c["tf"]):
        norm = BM25_K1 * (1 - BM25_B + BM25_B * c["len"][i] / avg_len)
        for t in set(query_tokens):
            if t in tf:
                scores[i] += c["idf"][t] * tf[t] * (BM25_K1 + 1) / (tf[t] + norm)
    return scores


def _ranks(scores: np.ndarray) -> np.ndarray:
    """1-based rank of every chunk (1 = highest score)."""
    ranks = np.empty(len(scores), dtype=int)
    ranks[np.argsort(-scores, kind="stable")] = np.arange(1, len(scores) + 1)
    return ranks


def retrieve_hybrid(question: str, k: int) -> list[dict]:
    c = _load()
    query_vec = np.array(embed([question])[0])
    query_vec /= np.linalg.norm(query_vec)
    similarity = c["vectors"] @ query_vec
    keyword = _bm25(tokenize(question), c)

    fused = 1 / (RRF_K + _ranks(similarity))
    # A chunk sharing no word with the question gets no keyword vote.
    fused += np.where(keyword > 0, 1 / (RRF_K + _ranks(keyword)), 0.0)

    top = np.argsort(-fused, kind="stable")[:k]
    return [
        {"text": c["docs"][i], "distance": float(1 - similarity[i]), "rrf": float(fused[i]), **c["metas"][i]}
        for i in top
    ]
