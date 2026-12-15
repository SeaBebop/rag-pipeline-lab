# Generator comparison (judge: gpt-6-luna, gold: gold.jsonl, retrieval: hybrid, 2026-12-14 19:58)

One run per cell: differences of one or two answers are noise. A model that rejects temperature 0 runs at its default temperature, so its answers can vary between runs.

| generator | prompt | answers passing /14 | claim recall | forbidden-claim answers | full refusals on answerable /11 | answers noting something uncovered /11 | refusals on out-of-corpus /3 | old-rule refusals /11 (before 2026-11-30, kept for comparison) |
|---|---|---|---|---|---|---|---|---|
| gpt-5.4-mini | current prompt | 6 | 69% | 6 | 1 | 0 | 3 | 1 |
| gpt-5.4-mini | strict prompt | 8 | 70% | 3 | 1 | 4 | 3 | 4 |
| gpt-6.1-terra | current prompt | 8 | 79% | 3 | 1 | 2 | 3 | 2 |
| gpt-6.1-terra | strict prompt | 12 | 86% | 1 | 1 | 4 | 3 | 3 |
