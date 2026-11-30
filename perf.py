"""Latency, token and cost summaries for an eval run."""
import json
import statistics
from pathlib import Path

PRICING = Path("pricing.json")


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round(pct / 100 * (len(ordered) - 1)))]


def estimate_cost(model: str | None, prompt_tokens: int | None, completion_tokens: int | None) -> float | None:
    """USD for one call, or None if prices are not filled in pricing.json."""
    if not (model and PRICING.exists() and prompt_tokens is not None and completion_tokens is not None):
        return None
    price = json.loads(PRICING.read_text(encoding="utf-8")).get(model) or {}
    if price.get("input_per_mtok") is None or price.get("output_per_mtok") is None:
        return None
    return (prompt_tokens * price["input_per_mtok"] + completion_tokens * price["output_per_mtok"]) / 1_000_000


def summarize(retrieval_ms: list[float], generations: list[dict], model: str | None) -> dict:
    out = {
        "retrieval_ms_median": statistics.median(retrieval_ms),
        "retrieval_ms_p95": percentile(retrieval_ms, 95),
    }
    if generations:
        costs = [estimate_cost(model, g["prompt_tokens"], g["completion_tokens"]) for g in generations]
        out |= {
            "generation_s_median": statistics.median(g["seconds"] for g in generations),
            "generation_s_p95": percentile([g["seconds"] for g in generations], 95),
            "prompt_tokens_avg": statistics.mean(g["prompt_tokens"] or 0 for g in generations),
            "completion_tokens_avg": statistics.mean(g["completion_tokens"] or 0 for g in generations),
            "cost_per_query_usd": statistics.mean(costs) if None not in costs else None,
        }
    return out
