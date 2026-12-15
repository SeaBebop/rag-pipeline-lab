# Generator comparison (judge: gpt-6-luna, gold: gold.jsonl, retrieval: hybrid, 2026-11-30 21:22)

One run per cell: differences of one or two answers are noise. A model that rejects temperature 0 runs at its default temperature, so its answers can vary between runs.

| generator | prompt | answers passing /14 | claim recall | forbidden-claim answers | full refusals on answerable /11 | answers noting something uncovered /11 | refusals on out-of-corpus /3 | old-rule refusals /11 (before 2026-11-30, kept for comparison) |
|---|---|---|---|---|---|---|---|---|
| gpt-6.1-terra | strict prompt | 10 | 83% | 1 | 1 | 4 | 3 | 3 |
