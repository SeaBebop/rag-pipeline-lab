# Gold label changelog

`gold_v1.jsonl` and `gold_v2.jsonl` are frozen: v1 is the gold used for the first scoring of `leadin-v6`, v2 for the first all-runs scoring. Do not edit them.
`gold.jsonl` is the current version (v4). `gold_v1.jsonl`, `gold_v2.jsonl` and `gold_v3.jsonl` are frozen. Score an older version with `python score_answers.py --gold eval/gold_v3.jsonl`.

Rules for changing gold: change an entry only for a logical defect (a contradiction, a bundled claim, a claim more general than the paper states, or a forbidden claim for a mistake that is wrong by the paper). Never change one because an answer fails it. Each line below says which defect it fixes and what in the paper or an earlier review backs it.

## v4 (2026-12-14)

Found by a hand review of the 19 non-passing claims of gpt-6.1-terra + strict prompt (`runs/missing_review.md`, a local file that is not in the repo; rebuild the blank sheet with `build_missing_review.py`). Of 19: 11 retrieval (R), 5 gold wording (L), 1 generator (G, borderline), 1 judge (J, borderline), 1 undecided. v4 changes the L items only. The judge was applying the claims as written; the claims were the defect. This is a measurement fix: it raises pass counts without changing any answer.

- **q4** removed the required claim "The too-small variance estimate gives poor coverage". Defect: the question asks why the estimate is too small and what a1 to a3 are, not about coverage, and the gold passage never mentions coverage, so the claim was not backed by the reference the judge sees.
- **q5** removed the required claim "So a1, a2 and a3 cannot be estimated from a single run of cross-validation". Defect: the question does not use a1 to a3, and the claim is a notation-level consequence of the kept claims; two answers were failed for not using symbols the question never mentioned. The reviewer marked this one borderline on the hybrid copy.
- **q6** removed the required claim "Each of the estimates of (a) and (b) is unbiased". Defect: a side note in the paper's passage; the question asks how the MSE is estimated and why the terms are separate.
- **q9** the gold passage now also includes the Bayesian correlated t-test text (the MVN model and the covariance structure) and the sentence that the statistic follows a Student distribution with n - 1 degrees of freedom, both quoted from the paper. Defect: required claims 2 and 4 point at text the judge was never shown. No claim changed. `check_gold.py` passes.

Not changed, though discussed: the hybrid q7 forbidden-claim verdict (reviewer: judge error, borderline). It is a judge error, not a gold defect, so it stays and counts against the judge. q1's missing claim (reviewer G, borderline; spot-check leaned judge-strict) is also unchanged.

Not audited: the other questions' claims were not checked against their passages for the same defects.

The original (v3) run outputs are kept in `runs/gold_v3/` so both scorings can be shown side by side; the dashboard builds both from those files and verifies that every answer is identical in the two.

Not changed: q1 to q3, q7, q8, q10 to q14.

## v3 (2026-11-30)

Found by reading the leadin-v6 q1, q3 and q10 failures next to their answers. Logic fixes only; the judge was right in every case checked.

- **q1** required claim 1 no longer carries the OLS condition. Defect: in v2 it duplicated the forbidden claim, so an unconditioned answer was penalised twice. The OLS condition is now tested only by the forbidden claim.
- **q3** required claim 3 loses "proved for the special case of the linear model", same duplication; the forbidden claim keeps it. Required claim 1 loses "it is random and depends on the training data". Defect: bundled, and the question asks only for the difference between the two quantities.
- **q10** removed the required claim that the paper reports cases where CV and NCV struggle (n = 50). Defect: the question asks whether the paper proves nominal coverage, not for the failing cases. The `n = 50` phrase stays in `gold_phrases` as source confirmation.

Not changed: q2, q4-q9, q11-q14.

## v2 (2026-11-30)

- **q1** required claim 1 now carries the OLS limit ("for the linear model fit by ordinary least squares, the paper proves..."). Defect: the v1 claim was general while the forbidden claim penalised the same generality, so an answer could not satisfy both. Backed by the abstract ("We prove that this is not the case for the linear model fit by ordinary least squares").
- **q3** required claim 3 now says "proved for the special case of the linear model". Same defect and same backing (Bates p5: "for the special case of the linear model").
- **q4** the bundled claim "a2 and a3 typically positive, so variance exceeds a1/n, so naive is too small, giving poor coverage" is split into three claims. Defect: bundled.
- **q5** the two bundled claims are split into four single-idea claims (no unbiased estimator; so a1-a3 cannot be estimated from one run; something beyond usual CV is needed; this does not imply other approaches are impossible). Defect: bundled.
- **q6** the two bundled claims are split into four (averaged over splits; subtracted; both estimable from data; each unbiased). Defect: bundled.
- **q10** both claims reworded. Claim 1 no longer starts with "No:"; claim 2 changes "not always achieved" to "not guaranteed in every setting" with n = 50 as an example. Defect: v1 claim 2 required a detail (n = 50) the question does not ask for.
- **q11** added a forbidden claim: recommending the signed-rank test on per-dataset mean differences for this single 5-fold comparison. Backing: earlier hand review (`faithfulness_review.json`, hybrid-v4 q11 and section-v3 q11: "wrong procedure") and Benavoli, where the signed-rank test compares classifiers across multiple datasets.

Not changed: q2, q7, q8, q9, q12, q13, q14.
