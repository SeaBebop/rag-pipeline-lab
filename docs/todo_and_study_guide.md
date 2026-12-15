# Automation todo and study guide

Two parts: what to automate next (in priority order, each tied to something that went wrong or cost time in this project), and how to study what was built, concept by concept.

## Part 1: automation todo

Priority is by how much each item would have saved or prevented. Each item says what triggers it.

**Do first**

- [ ] **Judge calibration script.** Sample N judge verdicts (both "supported" and "not supported"), write a sheet for a human to mark, and compute percent agreement and Cohen's kappa. *Why:* the biggest unfinished step; every faithfulness number depends on a judge no human has checked. Kappa is a few lines to implement; `sklearn.metrics.cohen_kappa_score` also works.
- [ ] **Run manifest.** Write the environment into every run's JSON (`RETRIEVAL`, `LLM_MODEL`, `JUDGE_MODEL`, index info, gold version, prompt name) and refuse to compare runs with mismatched manifests. *Why:* `tokens-hybrid-v5` was really vector retrieval because one environment variable was unset.
- [ ] **One command for the whole loop.** `check_gold` (gate) then `run_eval -a`, `score_answers`, `compare`, with the manifest printed first. *Why:* I ran these by hand with different environments and edited report lists in `judge.py` for every new run.
- [ ] **Discover runs by name.** `score_answers.py` reads the run list from `judge.REPORTS`, which has to be edited by hand. Let it find `runs/eval_*.json` by `--run`. *Why:* a recurring friction and an easy place to score the wrong file.

**Do next**

- [ ] **Repeat runner.** `--repeats N` that loops generation, scores each repeat, and writes min, median and max. *Why:* repeats were run as separate commands, and the summary file was a separate step.
- [ ] **Paired bootstrap over questions.** For two cells, resample the 14 questions and report a confidence interval for the difference in passing answers. *Why:* a principled replacement for "the ranges overlap". It is cheap because everything is already cached.
- [ ] **Gold linter.** Fail if a required claim is a substring of, or restates, a forbidden claim; flag claims containing "and" or ";" as possibly bundled; check every entry has phrases and every phrase matches. *Why:* these are exactly the defects found by hand in v2.
- [ ] **Generate results tables from the JSON.** Build the tables in `docs/results.md` and the prediction scorecard from the saved files instead of typing them. *Why:* I mis-typed a refusal count in the log; a generator cannot.
- [ ] **Unit tests for the fragile rules.** Cases for the refusal detector (opening "No.", Markdown bold, "et al." sentence splitting), `_join_lead_ins`, and token counting. *Why:* each of these had a bug.

**Larger**

- [ ] **Claim-support retrieval check (`--retrieval`).** For each required claim, ask the judge whether the top-5 chunks support it, without showing the answer. Split failures into retrieval misses and generation failures. *Why:* this is the missing separation behind lesson 12.
- [ ] **LLM-assisted question drafting.** Draft candidate questions and gold claims from each paper, require every claim to be confirmed by an exact phrase, and have a human approve. *Why:* 14 questions cannot separate small effects, and writing questions by hand is the bottleneck.
- [ ] **Cheap CI.** Run the unit tests, the gold linter and a syntax check on each push (not the paid or slow steps). *Why:* it would have caught an indentation error and a dropped line before I did.
- [ ] **Cost and latency log per run,** so a better score can be weighed against a slower or more expensive one.

**Not automation, but open**

- [ ] q9's assumptions chunk is beyond rank 30 in both retrievals (rank 132 hybrid, 254 vector); test a retrieval or chunking change on a new question set, not this one.
- [ ] **Chunker: keep an equation with its trailing "where ..." definitions.** q9's model equation (p10-c40) and its definitions (`v ~ MVN`, p10-c41) are separate chunks, and the definitions chunk is symbol-heavy and ranks far down. The lead-in rule only joins an equation with the paragraph before it. Token counts may block the join (the two chunks are about 240 words with LaTeX), so check that first.
- [ ] **Reranker over a wider pool (top 30 to 50, return 5).** Targets for q7 (hybrid rank 14) and q8 (vector rank 24) are inside that pool; q9's assumptions chunk is not. Pre-register it before running.
- [ ] **Judge noise estimate.** Re-asking changed prompts moved a cell by one answer without any claim being edited (gold v4 rescoring). Repeat the judge call on a fixed set of answers to measure that spread directly.

## Part 2: how to study what was done here

A suggested path: read the files in this order, then use the questions to test yourself. For each concept, try to answer from memory first, then check the file.

**Reading order:** `README.md` (the picture), `docs/results.md` (the experiments, in order), `docs/lessons_learned.md` (what they meant), then code: `extract.py`, `chunking.py`, `tokens.py`, `ingest.py`, `store.py`, `query.py`, `hybrid.py`, `run_eval.py`, `scoring.py`, `evidence.py`, then `eval/gold.jsonl`, `check_gold.py`, `score_answers.py`, `compare_generators.py`, and `eval/predictions/generator_experiments.md`.

### Key concepts, in the order they mattered

1. **The RAG pipeline as separate stages.** Extract, chunk, embed, store, retrieve, generate. Each stage can fail on its own. *Where:* the Pipeline table in the README. *Test yourself:* for q6 (the Lemma 3 equation), name the stage where the failure started and the stage where it showed.
2. **Embeddings and cosine distance.** A chunk and a question become vectors; "close" means a small angle. Distances in this corpus sat in a narrow band (0.54 to 0.63), so small wording differences moved ranks a lot. *Where:* `store.py`, `query.py`. *Test yourself:* why does a question full of general words rank sample-size sections above the chunk with the author's name?
3. **Tokens, tokenizers and silent truncation.** The embedding model reads 256 tokens, counted by its own tokenizer, and drops the rest. LaTeX uses many tokens per character. *Where:* `tokens.py`, `audit_truncation.py`, results.md (tokens-v5). *Test yourself:* why does a character limit not protect you, and what does the LLM still see that the embedder does not?
4. **Chunking choices.** Page, section, token-sized, overlap or none, and keeping an equation with its lead-in. *Where:* `chunking.py`. *Test yourself:* what did each change fix and what did it cost (q2 boundary, 18 over-limit chunks)?
5. **BM25 and reciprocal rank fusion.** BM25 scores words by frequency and rarity (idf); RRF merges two rankings using only ranks, with `1 / (60 + rank)`. *Where:* `hybrid.py`. *Test yourself:* why did a BM25 rank-1 hit lift q8 from vector rank 24 to fused rank 3, and why did the same fusion push q7's chunk out of the top 5?
6. **Retrieval metrics.** hit@k, MRR, precision and recall at k, evidence coverage. MRR averages 1/rank, so with 10 questions one rank change moves it about 0.05. *Where:* `scoring.py`, `evidence.py`. *Test yourself:* compute MRR for ranks 1, 3, miss, 2 by hand.
7. **Page-based versus evidence-based scoring.** Pages break when chunks span pages or extraction renumbers them; verbatim phrases do not. *Where:* `evidence.py`, `check_gold.py`. *Test yourself:* explain the q8 "miss" that was not a miss.
8. **Faithfulness and groundedness.** An answer is faithful if every claim is supported by the retrieved chunks; overreach (a recommendation stated as a requirement, a dropped condition, an invented "because") counts. *Where:* `eval/faithfulness_review.json`. *Test yourself:* classify the five severity values with one example each.
9. **LLM-as-judge and calibration.** A judge is a model with biases; you need a human-labelled sample and an agreement statistic such as Cohen's kappa. *Where:* `judge.py`, `score_answers.py`. *Test yourself:* why is "the judge was right on the three I read" not calibration?
10. **Gold labels and their bugs.** Required and forbidden claims, one idea per claim, no duplication between them, nothing beyond the question; versions frozen with a changelog. *Where:* `eval/gold*.jsonl`, `eval/gold_changelog.md`. *Test yourself:* spot the defect in a required claim that restates a forbidden one.
11. **Experiment design.** One change at a time; repeats; ranges, not single numbers; decide the rule before the run. *Where:* `eval/predictions/generator_experiments.md`. *Test yourself:* why was comparing hybrid repeats to a single vector run lopsided?
12. **Noise and multiple comparisons.** With 14 questions and 8 cells, a best cell appears by chance; one cell varied by 3 answers across repeats. *Where:* the Generator experiments section of results.md. *Test yourself:* if you test 20 configurations at a 5% error rate, how many "wins" do you expect from chance alone?
13. **Error analysis by reading failures.** The q1, q3 and q10 review found label bugs; the refusal review found two scorer bugs. *Where:* lessons 4 and 5. *Test yourself:* what did you look at that a pass count would not show?
14. **Reproducibility.** Cache keys must include everything that changes the result; environment variables can silently relabel a run; models that reject `temperature=0` are not repeatable. *Where:* `compare_generators.py`, lesson 16. *Test yourself:* what goes wrong if a repeat reuses a cached answer?
15. **Retrieval and generation fail separately.** q8's chunk reached the top 5 and the answer still failed in 2 of 3 repeats. *Test yourself:* which two numbers would you need to tell a retrieval miss from a generation failure?

### Exercises

1. Recompute the evidence-based MRR for `leadin-v6` from `runs/eval_2026-11-30_185717.json` and check it against 0.42.
2. Rebuild the q8 probe (`rank` of the Benavoli p3 chunk under vector, BM25 and fused) from `hybrid.py` without looking at the earlier output.
3. Write three new gold entries for a question the corpus can and cannot answer, and run the gold linter idea by hand on them.
4. Take one failing answer from `runs/gen_compare_answers_hybrid_r2.json`, decide by hand whether it is a retrieval miss or a generation failure, and write down how you decided.
5. Predict, in a file, the result of one small change before running it, then score your prediction.
