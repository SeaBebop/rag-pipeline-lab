# Generator comparison (judge: gpt-6-luna, gold: gold.jsonl, 2026-11-30 20:39)

One run per cell: differences of one or two answers are noise. A model that rejects temperature 0 runs at its default temperature, so its answers can vary between runs.

| generator | prompt | answers passing /14 | claim recall | forbidden-claim answers | refusals on answerable /11 | refusals on out-of-corpus /3 |
|---|---|---|---|---|---|---|
| gpt-5.4-mini | current prompt | 5 | 60% | 5 | 2 | 3 |
| gpt-5.4-mini | strict prompt | 8 | 71% | 1 | 2 | 3 |
| gpt-6.1-terra | current prompt | 7 | 77% | 1 | 2 | 3 |
| gpt-6.1-terra | strict prompt | 7 | 74% | 0 | 4 | 3 |
