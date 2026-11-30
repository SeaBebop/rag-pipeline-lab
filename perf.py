"""Latency and token summaries for an eval run."""
import statistics


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round(pct / 100 * (len(ordered) - 1)))]


def summarize(retrieval_ms: list[float], generations: list[dict]) -> dict:
    out = {
        "retrieval_ms_median": statistics.median(retrieval_ms),
        "retrieval_ms_p95": percentile(retrieval_ms, 95),
    }
    if generations:
        out |= {
            "generation_s_median": statistics.median(g["seconds"] for g in generations),
            "generation_s_p95": percentile([g["seconds"] for g in generations], 95),
            "prompt_tokens_avg": statistics.mean(g["prompt_tokens"] or 0 for g in generations),
            "completion_tokens_avg": statistics.mean(g["completion_tokens"] or 0 for g in generations),
        }
    return out
