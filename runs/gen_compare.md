# Generator comparison (judge: gpt-6-luna, gold: gold.jsonl, retrieval: vector, 2026-12-14 19:58)

One run per cell: differences of one or two answers are noise. A model that rejects temperature 0 runs at its default temperature, so its answers can vary between runs.

| generator | prompt | answers passing /14 | claim recall | forbidden-claim answers | full refusals on answerable /11 | answers noting something uncovered /11 | refusals on out-of-corpus /3 | old-rule refusals /11 (before 2026-11-30, kept for comparison) |
|---|---|---|---|---|---|---|---|---|
| gpt-5.4-mini | current prompt | 5 | 63% | 5 | 2 | 0 | 3 | 2 |
| gpt-5.4-mini | strict prompt | 9 | 75% | 1 | 1 | 2 | 3 | 2 |
| gpt-6.1-terra | current prompt | 9 | 82% | 2 | 2 | 2 | 3 | 2 |
| gpt-6.1-terra | strict prompt | 10 | 79% | 0 | 2 | 4 | 3 | 4 |
