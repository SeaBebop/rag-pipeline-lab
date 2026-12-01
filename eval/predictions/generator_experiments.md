# Generator experiments: predictions and decision rules

Written BEFORE any run in each experiment. Do not edit an experiment's prediction after its first run; add a dated note below it instead.

## Fixed for every experiment

- Gold: `eval/gold.jsonl` (v3). Index: `leadin-v6`. Retrieval: vector, k = 5. Judge model and judge prompt: unchanged from the baseline.
- Only one thing changes per experiment (generator prompt, or generator model). Baseline generator: `gpt-5.4-mini` with the current `PROMPT` in `query.py`.
- Each configuration is run 3 times (`<name>-r1`, `-r2`, `-r3`) and scored with `score_answers.py`.
- **Aggregation rule: the median of the three repeats is used for every criterion.** One outlier run must not decide the result. Also report the min and max (the spread). A difference smaller than the spread counts as no change.
- Generation is at temperature 0, so repeats may be nearly identical. Identical repeats mean low variance, not proof of no noise.

## Registry of configurations and freeze (written 2026-11-30 21:5x)

Rule: on this 14-question set, every configuration tried is listed here and reported, including null and negative results. No new generator or retrieval configuration is added after this entry. A new idea needs a new question set or an explicit new section here that counts it as an extra comparison.

Generator-side configurations run so far (14 questions, gold v3 unless noted):
1. Vector retrieval x {gpt-5.4-mini, gpt-6.1-terra} x {current, strict prompt}: 4 cells, one run each.
2. Hybrid retrieval, same 4 cells, one run each.
3. Hybrid, terra + strict: 3 runs (Experiment 3b). Result: criterion not met.
4. Vector, terra + strict: 3 runs (Experiment 3c). Pending; this is the last configuration in the freeze.
Total: 4 + 4 + 2 extra repeats + 2 extra repeats = 12 runs over 8 distinct cells.

Earlier retrieval-side configurations on the same questions (retrieval metrics only, from before this file): baseline-v0, docling-v1, docling-clean-v2, section-v3, hybrid-v4, tokens-v5, tokens-hybrid-v5, leadin-v6 (plus b-variants of section-v3 and hybrid-v4). One diagnostic probe on q8 only: 5 fixed query variants.

Changes made after seeing results (disclosed, each a logic or measurement fix, none chosen to favour a configuration): gold v2 and v3 (see `eval/gold_changelog.md`), and two refusal-rule fixes (see the Notes section).

Not planned and not run: the show-8-chunks test. It is conditional on 3c showing "A change" in answers passing; if it is ever run, it counts as an additional comparison.

Multiple-comparison caveat: with 8 cells and 14 questions, a best cell by chance is likely. Report all cells, not only the best, and treat any single-run difference of 1 to 3 answers as noise (a single cell varied by 3 answers across repeats).

## Metrics (per run, from `runs/score_results.md`)

1. Forbidden-claim hits (answers with at least one forbidden claim).
2. Claim recall.
3. Answers passing.
4. Refusals on answerable questions (guardrail, not a success measure). Out-of-corpus refusals are the control and must stay correct.
5. Answer pass rate restricted to retrieval-supported claims (needs `--retrieval`; until it exists, use evidence coverage@5 as a rough stand-in).

## Baseline (fill in after the v3 rescore of the current generator, 3 repeats, medians)

| metric | median | min | max |
|---|---|---|---|
| forbidden-claim hits | | | |
| claim recall | | | |
| answers passing | | | |
| refusals on answerable questions | | | |

## Minimal design (supersedes the 3-repeat plan; written 2026-11-30 before any run)

One command, `python compare_generators.py`: 2x2 of prompt (current, strict) x generator model (baseline `LLM_MODEL` = gpt-5.4-mini, stronger = gpt-6.1-terra), one run per cell, same index, retrieval and judge. Differences of one or two answers are noise, so no medians.

Predictions:
1. Strict prompt: fewer forbidden-claim answers (at least 3 fewer in the baseline-model column) with recall within 5 points and no rise in refusals on answerable questions.
2. Stronger model: recall up by 5 points or more; forbidden-claim answers flat or up by up to 2.
3. Any other pattern, especially fewer forbidden hits together with more refusals, is reported as a trade-off and not as an improvement.

The strict prompt text is `PROMPT_STRICT` in `query.py`; do not change it after the first run.

## Experiment 1: strict generator prompt (model gpt-5.4-mini)

Date written: ____ (fill in before the first run)

Prediction: a stricter prompt ("state only what the sources say; keep conditions and qualifiers; do not give reasons the sources do not give") lowers forbidden-claim hits, mainly on q1, q3 and q5, without lowering claim recall.

Counts as a real improvement only if, on the medians:
- forbidden-claim hits fall by at least 3 against the baseline, AND
- claim recall drops by no more than 5 points (roughly one or two claims), AND
- refusals on answerable questions do not rise, AND
- the out-of-corpus questions still refuse correctly.

If forbidden hits fall but refusals rise, report it as a trade-off and not an improvement.

## Experiment 2: stronger generator model (current prompt)

Date written: ____ (fill in before the first run; model name: ____)

Prediction, both directions:
- Claim recall: the stronger model raises recall by at least 5 points (median), because it uses the retrieved text more completely.
- Forbidden-claim hits: the stronger model may state more and so overreach more. Prediction: forbidden hits do not fall, and may rise by up to 2.

Counts as a real gain only if recall rises by at least 5 points AND forbidden hits do not rise by more than 2 AND refusals on answerable questions do not rise. A recall gain with more forbidden hits is a trade-off, not a gain.

## Experiment 3: hybrid retrieval (vector + BM25, RRF) with the same 2x2 generator grid

Written 2026-11-30 21:0x, before any hybrid run. Command: `RETRIEVAL=hybrid python compare_generators.py`; compare each cell with the same cell in the vector table (`runs/gen_compare.md`). Same index (`leadin-v6`), same gold (v3), same judge, same prompts and models. Only the retrieval mode changes.

Why: for q8 the needed Benavoli p3 chunk is at vector rank 24 but BM25 rank 1 and fused rank 3 (probe, 2026-11-30). q9's formula chunk is at vector rank 12.

What hybrid should change:
- **q8 and q9 full refusals drop.** In at least 3 of the 4 cells, neither q8 nor q9 is a full refusal (vector table: q8 refused in 4/4 cells, q9 in 2/4).
- **Claim recall rises.** q8 and q9 are 2 of the 11 questions with claims, so the most it can add is about 18 points. Prediction: recall is up by 4 points or more in at least 3 of 4 cells, and not more than about 12 points from q8 and q9 alone.

What hybrid should not change:
- **Forbidden-claim answers stay within +/-2** of the same vector cell. Hybrid changes which chunks are shown, not how the generator behaves. A rise of more than 2 would mean hybrid brings misleading chunks.
- **Out-of-corpus refusals stay 3/3.** BM25 gives no vote to a chunk sharing no word with the question, so out-of-corpus questions should not gain support from it. Any drop would be a failure of this prediction.
- **q11 still fails in every cell.** Its problem is the generator recommending the signed-rank test, not missing chunks.
- **Answers passing rises by at most 1 or 2 per cell.** q8 and q9 need every required claim to pass.
- The gap between prompts and models seen in the vector table (strict prompt and the stronger model both fixing most of the overreach) should keep its direction. If hybrid reverses it, the vector conclusion depended on retrieval.

How to read the outcomes:
- If q8 is still a full refusal with the target chunk in the top 5, retrieval was not the bottleneck: the generator ignores the chunk. Check the saved answers before changing anything else.
- Hybrid changes the top 5 for every question, so a change on q1-q7 is possible and is reported as a side effect, not hidden.
- Single run per cell, so a one- or two-answer difference elsewhere is noise.

### 2026-11-30: Experiment 3 result (hybrid vs vector, same 2x2 grid, one run per cell)

Scorecard against the prediction above:
- q8 and q9 not full refusals in at least 3 of 4 cells: half met. q8 refusal gone in 4/4; q9 still a full refusal in 4/4.
- Recall up 4+ points in at least 3 of 4 cells: missed (+7, -3, -2, +9).
- Forbidden-claim answers within +/-2: met (+1, +2, +2, +1), though all four rose.
- Out-of-corpus refusals 3/3: met.
- q11 fails in every cell: wrong. It passes in both gpt-6.1-terra cells under hybrid.
- Passing answers up by at most 1 or 2: missed (0, -1, -1, +3).
- Passing answers, vector -> hybrid: 5->5, 8->7, 7->6, 7->10. Claim recall: 60->67, 71->68, 77->75, 74->83.

Why (chunk checks on the current index): q8's target chunk is at fused rank 3 under hybrid, so q8 stops being refused (passes only in terra + strict). q7 regresses: the p14 "we recommend re-scaling" chunk is at vector rank 5 and outside the hybrid top 5. q9: the formula chunk ("modified Student") is at vector rank 12 and hybrid rank 6 (still outside the top 5), and the assumptions chunk (MVN) is beyond rank 30 in both modes.

Corrections to earlier statements: `tokens-hybrid-v5` did not miss q8 (target chunk in its top 5, evidence coverage 1.0); the page rank said miss because q8's expected page is Benavoli p4 and the chunk is on extracted p3. The vector-only conclusion that the strict prompt and the stronger model together add nothing does not hold under hybrid retrieval (terra + strict is the best cell, 10/14, 83% recall, 1 forbidden answer), but that is one run at terra's default temperature and has not been repeated.

### Experiment 3b: repeat of the best hybrid cell (written 2026-11-30 21:2x, before the repeats)

Cell: gpt-6.1-terra | strict prompt, RETRIEVAL=hybrid, index `leadin-v6`, gold v3, same judge. Three runs: repeat 1 is the run already in `runs/gen_compare_answers_hybrid.json` (re-scored from cache), repeats 2 and 3 are new samples (terra runs at its default temperature).

Reported: per-repeat values with min, median and max for answers passing, claim recall, forbidden-claim answers and full refusals on answerable questions.

Criterion, fixed now: the hybrid gain counts as established only if the **worst** repeat still beats the vector terra + strict cell (7/14 passing, 74% recall, 0 forbidden-claim answers), with forbidden-claim answers at most 1 higher. If the minimum does not clear that, the write-up says the hybrid gain is not established. The show-8-chunks test is not run before this, and only runs if this criterion is met.

Commands: `python compare_generators.py --only "gpt-6.1-terra | strict prompt" --repeat N` for N = 1, 2, 3 (RETRIEVAL=hybrid, same environment as before), then `--only ... --summary`.

### 2026-11-30: Experiment 3b result (3 repeats of terra + strict, hybrid)

Passing 10, 7, 10 (min 7, median 10, max 10); recall 83%, 73%, 82%; forbidden-claim answers 1, 0, 0; full refusals on answerable 1, 1, 2. Criterion NOT met: the worst repeat (7/14, 73%) does not beat the vector reference (7/14, 74%). The hybrid gain is not established. The show-8-chunks test is not run.

Per question across the repeats: stable pass q2, q3, q6, q10 and the three out-of-corpus questions; stable fail q4, q7, q9; varies q1, q5, q8 (passed only in repeat 1, the original run) and q11. The q8 gain from hybrid did not reproduce; q6 passes 3/3 under hybrid (failed in the vector cell) and q7 fails 3/3 (a regression, see above).

Caveats: noise within one cell spans 3 answers, so the single-run differences in the earlier 2x2 tables (1 to 3 answers) are provisional. The vector reference is itself one run, so the comparison was lopsided; a symmetric test needs vector repeats of the same cell. Firmer finding: gpt-5.4-mini with the current prompt gives 5 to 6 forbidden-claim answers under both retrievals, against 3 or fewer in the other cells.

### Experiment 3c: vector repeats of terra + strict, then a symmetric comparison (written 2026-11-30 21:5x, before the vector repeats)

Same cell, same index, gold v3, judge, prompt and model as 3b, with RETRIEVAL unset (vector). Three runs: repeat 1 is the run already in the first grid (re-scored from cache), repeats 2 and 3 are new samples. Commands: `python compare_generators.py --only "gpt-6.1-terra | strict prompt" --repeat N` for N = 1, 2, 3, then `--only ... --compare` (no API calls; reads both the vector and the hybrid repeats).

Rule fixed now. Per metric, ranges are min to max over the repeats:
- "A change": the ranges do not overlap (hybrid min above vector max, or hybrid max below vector min).
- "Suggestive only": the medians differ by 2 or more passing answers (5 or more recall points) but the ranges overlap.
- "No change beyond the spread": anything else.
Metrics judged: answers passing and claim recall. Forbidden-claim answers and refusals are reported but not judged.

Outcome: hybrid is reported as changing the cell only for a metric marked "A change". The show-8-chunks test stays unrun unless that holds for answers passing.

### 2026-11-30: Experiment 3c result (symmetric vector vs hybrid, terra + strict, 3 repeats each)

Vector: passing 7, 8, 8 (median 8), recall 74%, 77%, 73% (median 74%), forbidden 0, 0, 0, full refusals on answerable 2, 2, 2. Hybrid: passing 10, 7, 10 (median 10), recall 83%, 73%, 82% (median 82%), forbidden 1, 0, 0, full refusals 1, 1, 2.

Verdict by the rule fixed before the vector repeats: answers passing "suggestive only" (medians differ by 2, ranges 7-8 vs 7-10 overlap); claim recall "suggestive only" (medians differ by 8 points, ranges 73-77% vs 73-83% overlap). Hybrid is not reported as changing the cell. The show-8-chunks test is not run.

Per-question pass over the three repeats (descriptive, after the fact): q6 vector 0/3, hybrid 3/3; q7 vector 2/3, hybrid 0/3; q11 vector 0/3, hybrid 2/3; q8 vector 0/3, hybrid 1/3; q2, q3, q10 3/3 in both; q9 0/3 in both; q1, q4, q5 vary in both. Hybrid changes which questions pass, not how many: it reliably gains q6 and reliably loses q7, and the totals roughly cancel. The q8 retrieval fix does not reliably become a passing answer. The earlier single-run 10/14 for hybrid was the favourable end of a wide spread. The hybrid spread (7 to 10) is wider than the vector spread (7 to 8).

## Notes (dated, added after runs)

### 2026-11-30: refusal rule changed (measurement fix, not a result-driven change)

- **Old rule (`REFUSAL_V1`):** any "no / does not / cannot" within 60 characters of a coverage verb (contain, provide, say, state, answer, information...).
- **Problem found by reading answers:** correct answers that open with "No." were counted as refusals (q10, q11): "No. A higher average accuracy alone is not enough..." and "No. The paper ... does not claim or prove...". That is the false-positive pattern. It was found from the answer text, before looking at which cell it favoured.
- **New rule:** a refusal is a sentence with the sources/excerpts/documents as the subject, then a negation, then a coverage verb, inside one sentence. `is_refusal` requires it in the opening sentence; `has_coverage_note` records the same wording later in an answer (a partial answer that names what is not covered, which the strict prompt asks for).
- **Second fix, same day:** reading all 56 opening sentences showed that Markdown bold ("do **not** give") defeated the new rule on two q9 answers (gpt-5.4-mini and gpt-6.1-terra, current prompt). `*` is now stripped before matching.
- **Effect on the four cells' full refusals on answerable questions:** gpt-5.4-mini current 2 old (q8, q10) -> 2 new (q8, q9); strict 2 -> 1 (q8) plus notes on q6, q9; gpt-6.1-terra current 2 -> 2 (q8, q9; old rule had q8, q11); strict 4 -> 2 (q8, q9) plus notes on q5, q6, q10, q11. The old-rule count stays in the results table.
- **Known limit:** the opening sentence is cut at the first ". " , so an answer starting "Bates et al. ..." is cut after "et al.". It does not affect any refusal in these 56 answers, but the rule could miss one.
- **No cache involved:** refusal detection runs on stored answers each time, and judge verdicts are cached on the prompt hash, not on the refusal rule, so rerunning `compare_generators.py` rescores without new calls.

