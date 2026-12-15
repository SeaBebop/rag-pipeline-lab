# Results log

One entry per experiment. Each change is evaluated on the same hand-labeled question set (`eval/questions.jsonl`). Raw reports are in [`runs/`](https://github.com/SeaBebop/rag-pipeline-lab/tree/main/runs).

## Summary

| Version | Change | hit@1 | hit@5 | MRR | Faithful (original) | Faithful (strict re-review) | Report |
|---|---|---|---|---|---|---|---|
| `baseline-v0` | Starting pipeline: PyMuPDF, recursive chunking (1000/150), MiniLM embeddings | 6/10 | 9/10 | 0.73 | 13/14 | 11/14 | [eval_2026-11-27_195808](https://github.com/SeaBebop/rag-pipeline-lab/blob/main/runs/eval_2026-11-27_195808.md) |
| `docling-v1` | Extractor: Docling with formula-to-LaTeX | 4/10 | 9/10 | 0.63 | 13/14 | 12/14 | [eval_2026-11-28_213641](https://github.com/SeaBebop/rag-pipeline-lab/blob/main/runs/eval_2026-11-28_213641.md) |
| `docling-clean-v2` | Docling + cleaning (footnotes, image markers, ligatures, naïve) | 5/10 | 9/10 | 0.68 | 13/14 | 10/14 | [eval_2026-11-29_142205](https://github.com/SeaBebop/rag-pipeline-lab/blob/main/runs/eval_2026-11-29_142205.md) |
| `section-v3` | Section-based chunking on cleaned Docling text | 5/10 | 9/10 | 0.61 | 14/14 | 10/14 | [eval_2026-11-29_191008](https://github.com/SeaBebop/rag-pipeline-lab/blob/main/runs/eval_2026-11-29_191008.md) |
| `hybrid-v4` | Hybrid retrieval (vector + BM25, RRF) on section chunks | 5/10 | 10/10 | 0.70 | 14/14 | 9/14 | [eval_2026-11-29_194722](https://github.com/SeaBebop/rag-pipeline-lab/blob/main/runs/eval_2026-11-29_194722.md) |

"Faithful (original)" is the first hand review of each report. "Faithful (strict re-review)" applies a stricter support-per-claim rule after an LLM judge disagreed on 15 answers; see [Faithfulness re-review](#faithfulness-re-review). The original-column figures in the experiment sections below are the first reviews.

## Retrieval results by version

Questions: 10 answerable, 4 not answerable from the sources. Metrics: hit@k, MRR and precision/recall@k at page level, evidence-based hit@k and MRR (is the answer text inside a retrieved chunk), and hand-reviewed answer faithfulness.

**Page-level scoring** (the original labels):

| Version | Change | hit@1 | hit@3 | hit@5 | MRR | Faithful (first review) | Faithful (strict re-review) |
|---|---|---|---|---|---|---|---|
| `baseline-v0` | PyMuPDF, 1000-char chunks, vector search | 6/10 | 9/10 | 9/10 | 0.73 | 13/14 | 11/14 |
| `docling-v1` | Docling extractor (equations as LaTeX) | 4/10 | 9/10 | 9/10 | 0.63 | 13/14 | 12/14 |
| `docling-clean-v2` | + text cleaning (footnotes, ligatures) | 5/10 | 9/10 | 9/10 | 0.68 | 13/14 | 10/14 |
| `section-v3` | + section-based chunking | 5/10 | 6/10 | 9/10 | 0.61 | 14/14 | 10/14 |
| `hybrid-v4` | + hybrid retrieval (vector + BM25) | 5/10 | 10/10 | 10/10 | 0.70 | 14/14 | 9/14 |
| `tokens-v5` | section chunks sized in tokens (256 max), vector search | 4/10 | 5/10 | 9/10 | 0.54 | 7/14 (strict from the start) | 7/14 |
| `tokens-hybrid-v5` | same chunks with hybrid retrieval | 5/10 | 9/10 | 9/10 | 0.65 | not reviewed | not reviewed |
| `leadin-v6` | + display equation kept with its lead-in paragraph, vector search | 4/10 | 6/10 | 9/10 | 0.55 | scored against gold labels instead (see below) | |

**Evidence-based scoring** (same runs, re-scored by whether verbatim answer fragments from the paper appear in the retrieved chunks, independent of page numbers and chunk size):

| Version | hit@1 | hit@3 | hit@5 | MRR | Fragment coverage@5 |
|---|---|---|---|---|---|
| `baseline-v0` | 3/10 | 6/10 | 8/10 | 0.48 | 0.57 |
| `docling-v1` | 2/10 | 5/10 | 6/10 | 0.39 | 0.34 |
| `docling-clean-v2` | 3/10 | 5/10 | 7/10 | 0.44 | 0.47 |
| `section-v3` | 4/10 | 4/10 | 7/10 | 0.48 | 0.48 |
| `hybrid-v4` | 4/10 | 9/10 | 9/10 | 0.60 | 0.64 |
| `tokens-hybrid-v5` | 5/10 | 8/10 | 10/10 | 0.66 | 0.78 |
| `leadin-v6` (vector) | 3/10 | 5/10 | 7/10 | 0.42 | 0.55 |

Page labels were the first scoring method. They break down for section chunks, which can span pages and are credited to one page, so every version was re-scored by text. The two methods disagree on the ranking: the baseline leads on page-level MRR, and hybrid leads on evidence-based MRR.

What the experiments showed:

- **Equation handling is mixed.** Docling's LaTeX output gave a correct q6 answer in `docling-v1`, but under the strict re-review the later versions again described the identity in the wrong form. Math questions remain the weakest area.
- **A chunk boundary broke q2.** The answer paragraph was split across a page break. Section-based chunking fixed it.
- **Hybrid search is the best retrieval setup under evidence scoring** (MRR 0.60 against 0.48 for the baseline, hit@3 9/10 against 6/10), with no meaningful latency cost (about 128 ms retrieval). Under page scoring the gain is smaller: it recovers to about the baseline.
- **Raw Docling hurt retrieval under both scoring methods,** and cleaning recovered only part of it.
- **A quarter of the chunks ran over the embedding model's 256-token limit** and were silently cut before embedding (equation-heavy text is the main cause). Sizing chunks in tokens removed the cut-off and improved evidence-based retrieval (hybrid MRR 0.60 to 0.66, coverage 0.64 to 0.78), while page-based scores dropped slightly. See [the 256-token section](#the-256-token-cut-off-audit-and-token-sized-chunks-tokens-v5).
- **Keeping an equation with its lead-in paragraph did not improve retrieval** (`leadin-v6`: evidence MRR 0.42 against 0.51 for `tokens-v5`). It removed most chunks that start with a bare equation (45 to 7) at the cost of 18 chunks over the token limit by design.
- **Better retrieval did not make answers more faithful.** An LLM judge disagreed with 15 of my 70 faithfulness marks, always on the strict side. After re-reading those 15 against the chunks, faithfulness is 11/14 for the baseline and 9/14 for `hybrid-v4`. The answer model often adds causal reasoning or the wrong procedure that no retrieved chunk states.
- **Generator side: a stricter answer prompt or a stronger model reduces that overreach.** On the 14 questions, scored against gold labels, `gpt-5.4-mini` with the original prompt gave 5 to 6 answers containing a forbidden claim; every other prompt, model and retrieval combination gave 3 or fewer, and `gpt-6.1-terra` with the strict prompt gave 0 in three vector repeats. Hybrid retrieval changed which questions pass (it fixed q6 and broke q7) but not how many, and the difference was within the run-to-run spread, so it is not reported as an improvement. One cell varied by 3 of 14 answers across repeats, so single runs here are noisy. Method, predictions fixed in advance and the full list of configurations tried: [the generator experiments section](#generator-experiments-prompt-model-and-retrieval) and `../eval/predictions/generator_experiments.md`.

Side-by-side table with precision, recall and latency: [runs/comparison.md](https://github.com/SeaBebop/rag-pipeline-lab/blob/main/runs/comparison.md). Raw reports: [runs/](https://github.com/SeaBebop/rag-pipeline-lab/tree/main/runs). Caveats: [limitations.md](limitations.md).

## baseline-v0

What the baseline showed:

- **Math-heavy pages extract badly.** Equations come out garbled, and the LLM then answered unfaithfully (q6). The problem starts in extraction, not in the model.
- **One retrieval miss (q8):** the right page was not in the top 5. It is a candidate for query rewriting.
- **Right page, wrong rank (q3, q5, q7):** the right chunk was retrieved but not first. Cleaning and chunk boundaries are the likely levers.
- All refusals were correct (the model declined when the sources lacked the answer).

## docling-v1: Docling extractor

**Question:** does a model-based extractor (Docling, with formula-to-LaTeX) fix the garbled equations behind the q6 failure?

**Setup:** only the extractor changed (`EXTRACTOR=docling python ingest.py`). Chunking, embeddings and prompt are the same. Docling extraction is slow on CPU (about 36 min for Benavoli, about 1h 48m for Bates, 43 pages) but cached in `out/docling/`, so it runs once per paper.

**Result:**

- **q6 fixed.** The answer used the holdout MSE identity correctly (MSE = (a) - (b)). q4, also math-heavy, was reviewed as "equation was very good".
- **q2 regressed** (faithful, then not). Docling places page footnotes inline, so the p1 chunk ended in author affiliations and emails, and the sentence with the answer fell outside the retrieved chunks. The model mixed up two examples.
- **Retrieval metrics dropped.** hit@1 went from 6/10 to 4/10 and MRR from 0.73 to 0.63, while hit@5 stayed at 9/10. q9 moved from rank 1 to 2 and q11 from 1 to 3; q5 improved from 3 to 2. With 10 questions, one rank change is a large swing.
- Docling also leaves `<!-- image -->` markers and table fragments in the text.

**Decision:** keep Docling as the extractor for math, since it fixes the problem it was chosen for. It is not a clean win, because noise in the text now hurts q2 and retrieval ranks. Next: strip the noise (footnotes, emails, image markers) and try section-based chunking. Marker is not needed for now.

**Open question:** whether the retrieval drop comes from LaTeX-heavy chunks embedding differently or from the noise. Experiment 2 should show which.

## docling-clean-v2: cleaning the Docling text

**Question:** is the retrieval drop in `docling-v1` caused by noise in the extracted text?

**Setup:** cleaning runs on the cached raw Docling text (`clean_docling` in `extract.py`), so no re-extraction. Rules: remove `<!-- image -->` markers, drop footnote paragraphs (author affiliations, emails), rewrite "na¨ıve" to "naïve", and restore ligatures lost in the PDF font (private-use characters such as the one in "con?dence"). Ligatures are fixed by trying fi/fl/ff/ffi/ffl and keeping the choice that forms a real word (`pyspellchecker`). Of 363 broken characters in Bates, 11 remain unresolved, for example in "misclassification" and "Eykhoff".

**Result:**

- Retrieval recovered part of the loss: hit@1 4/10 to 5/10, MRR 0.63 to 0.68, recall@5 0.61 to 0.73. It is still below the baseline (6/10, 0.73), so noise explains part of the drop, not all of it. The remaining gap may come from LaTeX-heavy chunks embedding differently.
- q5 improved to rank 1 (from 3 at baseline). The q6 fix held (faithful).
- **q2 still fails, with a different cause.** The p1 chunk is now clean but ends before the paragraph that contains "31% miscoverage" and the 1.6x widening, so the model answers from the wrong passage. This is a chunk-boundary problem, so experiment 3 (section-based chunking) targets it.
- q8 is still a retrieval miss (Benavoli p4 is never retrieved). q9 and q11 are still poorly ranked. These look like query/page wording mismatches, so query rewriting is the likely fix.
- New in the eval: precision@k, recall@k, per-run JSON, and `compare.py` for the table across runs.

**Decision:** keep the cleaning. Next: section-based chunking for q2, then query rewriting for q8/q9/q11.

## section-v3: section-based chunking

**Question:** does keeping whole sections together (across page breaks) fix q2, where the answer paragraph was split by a chunk boundary?

**Setup:** `CHUNKING=section` splits the Docling text at `#` headings and packs whole paragraphs into chunks of at most 1000 characters (`split_sections` in `chunking.py`). A chunk is cited to the page where it starts. There is no overlap between chunks, since they end at paragraph breaks. Retrieval is still plain vector search (not hybrid). The extractor and cleaning are the same as `docling-clean-v2`.

**Result:**

- **Faithfulness 14/14 on the first review** (9 to 10 of 14 under the strict re-review, see below). q2 is now correct: the paragraph with "31% miscoverage" and the widening factor sits in one chunk.
- **Ranking got worse on paper.** MRR 0.68 to 0.61 and precision@5 0.40 to 0.30. q2, q3, q7 and q11 moved down, while q8 and q9 moved up (q8 went from a miss to rank 1).
- **Strict versus lenient.** Lenient precision@5 is 0.54, level with the baseline. The chunks are often on useful pages that are not the labeled answer page, which the strict metric counts as misses.
- **Retrieval rank and answer quality disagree.** q2's answer chunk ranked 5th by distance, but the LLM sees all top-5 chunks and used it correctly. Rank matters less when k is large enough to include the answer.

**Decision:** keep section chunking for the q2 chunk-boundary fix, even though strict ranking did not improve. Under the later strict re-review its faithfulness is 10/14, not better than the baseline.

**Caveat:** the supporting labels were written after seeing retrieval results, so strict metrics are the headline and lenient is secondary. Only 10 answerable questions, page-level labels, one labeler.



## hybrid-v4: hybrid retrieval

**Question:** does adding keyword search to vector search fix the questions where the right page ranks low or is missed (q8, q9, q11)?

**Setup:** `RETRIEVAL=hybrid` (`hybrid.py`). Every chunk gets a vector rank and a BM25 keyword rank, and the two are merged with reciprocal rank fusion (k=60). Chunks with no keyword overlap get no keyword vote. Same section-chunked Docling index as `section-v3`; only retrieval changed.

**Result:**

- Every answer page is now in the top 3 (hit@3 6/10 to 10/10) and hit@5 reached 10/10. MRR recovered from 0.61 to 0.70, near the baseline's 0.73. Lenient MRR is 0.87.
- q8 and q9 (Benavoli) are at rank 1. q4 and q5 are at rank 1.
- hit@1 is unchanged at 5/10, and q1, q2 and q3 ranked a little lower. With 10 answerable questions these shifts are within noise.
- Answers: 14/14 faithful on the first review, 9/14 under the strict re-review.
- **Cost of the change is negligible:** retrieval median 128 ms (vector was about 126 ms). The corpus is small, so every chunk is scored directly.
- Generation: median 1.6 s, about 1,080 prompt and 150 completion tokens per query.

**Decision:** keep hybrid as the final retrieval mode. It is the best on hit@5 and hit@3 and close to the baseline on MRR, but the evidence is modest, because of the small eval and because hit@1 did not improve.

## Evidence-based re-scoring

**Why:** page labels can't fairly score section chunks. A chunk that spans pages is credited to one page, and Docling and PyMuPDF sometimes attribute the same text to different pages. Every version was re-scored by text instead.

**Method:** for each answerable question, `evidence` in `eval/questions.jsonl` holds 2 to 4 short verbatim fragments from the paper, each tied to its source file. A retrieved chunk counts when it contains a fragment (lowercase, punctuation removed). Hit@k and MRR use "any fragment in the top k". Coverage@k is the share of a question's fragments found in the top k. This is independent of chunk size and page numbers. Each version's index was rebuilt and retrieval re-run (no LLM calls). For every version, the retrieved pages matched the saved run for all answerable questions, so the rebuilds are faithful. The only difference was q13 (out-of-corpus) in the baseline, where the order of results differed.

| Version | hit@1 | hit@3 | hit@5 | MRR | coverage@5 | page-based MRR |
|---|---|---|---|---|---|---|
| `baseline-v0` | 3/10 | 6/10 | 8/10 | 0.48 | 0.57 | 0.73 |
| `docling-v1` | 2/10 | 5/10 | 6/10 | 0.39 | 0.34 | 0.63 |
| `docling-clean-v2` | 3/10 | 5/10 | 7/10 | 0.44 | 0.47 | 0.68 |
| `section-v3` | 4/10 | 4/10 | 7/10 | 0.48 | 0.48 | 0.61 |
| `hybrid-v4` | 4/10 | 9/10 | 9/10 | 0.60 | 0.64 | 0.70 |

**What changed in the picture**

- **Hybrid is clearly ahead under evidence scoring.** MRR 0.60 against 0.48 for the baseline, hit@3 9/10 against 6/10, and the best coverage. Under page scoring the baseline looked best on MRR, so this is the largest difference between the two views.
- **Section chunking looks better than the page numbers suggested.** Its MRR ties the baseline (0.48) and hit@1 is higher (4/10 against 3/10), where page-based scoring had it lowest (0.61 against 0.73). That is consistent with part of its earlier drop being a start-page artifact. Its hit@3 is lower (4/10), so it is not a clean improvement.
- **Raw Docling is the weakest version under both views** (MRR 0.39 against 0.48), and cleaning recovers part of it (0.44). The math fix for q6 still came at some retrieval cost.
- **Evidence scoring is stricter overall.** Page-based MRR is higher in every version, because a chunk can be on the right page without containing the answer.

**Caveats**

- q3 has no evidence fragment in the top 10 for any version, even though its expected pages are retrieved at rank 2 or 3. Either the fragments are narrower than the passages that answer the question, or the answer text is split across chunks. I haven't resolved which.
- The baseline loses q5's second fragment ("something beyond the usual"): PyMuPDF's reading order splits that phrase across two paragraphs, so no chunk contains it. This is a real extraction difference, but it affects only that one fragment.
- Fragments were written after the answers had been reviewed, so they are not blind labels. 10 questions, one labeler.
- The fragment "coverage far below" (q1) appears in 4 chunks on page 1, so it is weak evidence on its own.

## Faithfulness re-review

**Why:** faithfulness had been judged by one person, and the later versions all scored 13/14 or 14/14. A second model (`gpt-6-luna`) was asked to judge each of the 70 answers (14 questions, 5 versions) against the exact chunks the answer model saw, and its verdicts were compared with the hand marks (`judge.py`, `runs/judge_results.md`).

**Judge versus hand review:** 55/70 agreed. All 15 disagreements went one way: the judge said unfaithful where the hand mark said faithful. The judge never called faithful an answer that was marked unfaithful.

**A bug found on the way:** the baseline report displayed chunks cut to 400 characters, although the model saw the full 1000-character chunks (q2's answer quoted numbers that appear only in the full chunk). The first judge run used the truncated text, giving 5/14 agreement on the baseline. After the judge was given the full chunks, agreement was 12/14. The baseline hand review had also been done on the truncated display, so it deserves slightly less weight.

**Re-review:** each of the 15 disagreements was re-read against the chunks with a strict rule: every claim must be supported by a retrieved chunk, and inference beyond the text, wrong procedures and wrong attributions count as unfaithful. All 15 were changed to unfaithful, and tagged by severity in `eval/faithfulness_review.json`. The original marks remain in each run report. The answers where the judge and the hand mark agreed were not re-read.

| Version | Original | Strict re-review | Hard errors (wrong or misattributed) |
|---|---|---|---|
| `baseline-v0` | 13/14 | 11/14 | 2 |
| `docling-v1` | 13/14 | 12/14 | 1 |
| `docling-clean-v2` | 13/14 | 10/14 | 3 |
| `section-v3` | 14/14 | 10/14 | 2 |
| `hybrid-v4` | 14/14 | 9/14 | 2 |

**What it shows**

- **The earlier claim that faithfulness improved from 13/14 to 14/14 does not hold.** Under the strict rule there is no improvement and, if anything, a drift downward (11 to 9). The differences are 1 to 2 answers out of 14, so this is weak evidence either way.
- **The q6 fix did not hold under the strict rule.** Only `docling-v1` passes q6. `docling-clean-v2`, `section-v3` and `hybrid-v4` were all flagged for describing the holdout identity in the wrong form (a sum, or a bias-variance split, where Lemma 3 gives a difference). The earlier "q6 fixed" statements in the sections above reflect the first review.
- **Answer length does not explain it:** median answer length is 114 to 128 words in every version.
- **The failure types are consistent.** Many are causal or procedural overreach on "why" questions (q5, q7), statements of the identity in the wrong form (q6), and q8 citing Bates for a claim that comes from Benavoli. Several answers were right in outcome but supported by reasoning no chunk contains (baseline q3, docling-v1 q5).
- **Distance does not reach the model:** the prompt contains only the source name, page and chunk text, so nothing in the prompt depends on retrieval distance.
- The severity tags for the three originally unfaithful answers (baseline q6, docling-v1 q2, docling-clean-v2 q2) were drafted by the assistant. The other 15 come from the reviewer's notes.

## section-v3b and hybrid-v4b: heading fix

**Question:** the chunk inspector showed heading-only chunks (for example `## B Data splitting`, 19 characters). Do they matter?

**Change:** in `split_sections`, a heading with no body of its own is kept with the text that follows, instead of becoming a chunk that holds only a title. 334 chunks became 324, none of them heading-only. Five chunks are now slightly over 1000 characters (max 1046), because a bare heading stays with a long next paragraph.

**Result:** no change in any retrieval metric. Page-based hit@1 5/10, MRR 0.61 (section) and 0.70 (hybrid); evidence-based MRR 0.48 and 0.60; identical to `section-v3` and `hybrid-v4`. It is a tidiness fix and the originals remain the reference rows. Faithfulness was not re-reviewed for these runs.

**Still open:** 29 of 76 appendix chunks are over the embedding model's 256-token limit, mostly equation-heavy proofs, so only the first part of each is embedded.

## The 256-token cut-off: audit and token-sized chunks (tokens-v5)

**Problem:** the embedding model (`all-MiniLM-L6-v2`) reads at most 256 tokens per chunk, counting its two special tokens, and drops the rest without warning. Chunk size was set in characters (1000), and equations written in LaTeX use many tokens per character, so a quarter of the chunks ran over.

**Audit of the `section-v3b` index** (`audit_truncation.py`, 324 chunks):

| | Chunks | Over 256 tokens | Lost share of an over-limit chunk (median / mean / max) | Lost characters overall |
|---|---|---|---|---|
| Whole index | 324 | 81 (25%) | 19% / 23% / 57% | 7.4% |
| Bates appendix | 69 | 27 (39%) | 32% / 32% / 52% | 16.1% |

- **Distribution:** of the 81 over-limit chunks, 13 lose under 10% of their text, 33 lose 10-25%, 29 lose 25-50% and 6 lose over 50%. The median chunk loses 59 tokens, the worst 246.
- **LaTeX is the main cause:** 45 of 81 LaTeX-containing chunks were over the limit against 36 of 243 others (56% against 15%). In the appendix, 23 of 35 LaTeX chunks were over, against 4 of 34 others.
- **What is lost in the appendix:** of the 27 over-limit chunks, 21 lose equation text, 3 lose table rows and 3 lose prose. They are the proofs on pages 26 to 32 and a few results tables (pages 33, 38). The largest losses are about half of a chunk: table rows on p33 and p38 (51-52%) and proof steps on p27-p29 (45-46%).
- **Answer evidence:** of 28 evidence-fragment occurrences in the index, 27 were visible to the embedder and 1 was hidden in a lost tail: q3's "across possible training sets" in `Bates-p4-c18` (275 tokens). q3 was the one question with no evidence hit in any earlier version, so the cut-off is one possible cause, but its other fragment was visible, so it is not the whole explanation.
- The LLM still sees the full chunk once it is retrieved, and BM25 in hybrid search reads the full text. Only the vector side is affected.

**Change:** `CHUNKING=section_tokens` (`split_sections_tokens` in `chunking.py`, token counting in `tokens.py`). Same section chunking as `section-v3b`, but each chunk is measured with the embedding model's own tokenizer and kept within 256 tokens. Long paragraphs are split at line, sentence or word breaks, and a bare heading stays with the text after it. Two differences besides the unit: there is no overlap inside split paragraphs (the character version had 150 characters), and the unit of chunk size is tokens. Result: 342 chunks (324 before), maximum 256 tokens, median 211, none over the limit, none heading-only. Seven chunks are under 40 tokens, for example a one-line acknowledgement and a heading with a short paragraph.

**Result:**

| Version | page hit@1 / @3 / @5 | page MRR | evidence hit@1 / @3 / @5 | evidence MRR | coverage@5 |
|---|---|---|---|---|---|
| `section-v3b` (vector) | 5 / 6 / 9 | 0.61 | 4 / 4 / 7 | 0.48 | 0.48 |
| `tokens-v5` (vector) | 4 / 5 / 9 | 0.54 | 4 / 5 / 7 | 0.51 | 0.55 |
| `hybrid-v4b` | 5 / 10 / 10 | 0.70 | 4 / 9 / 9 | 0.60 | 0.64 |
| `tokens-hybrid-v5` | 5 / 9 / 9 | 0.65 | 5 / 8 / 10 | 0.66 | 0.78 |

- **Evidence-based scoring improved.** The hybrid version reaches evidence MRR 0.66 (from 0.60), coverage@5 0.78 (from 0.64) and hit@5 10/10. q3 gets its first evidence hit (rank 4 in hybrid, 7 in vector) and q8 moves from rank 3 to 2.
- **Page-based scoring got worse** (MRR 0.61 to 0.54 for vector, 0.70 to 0.65 for hybrid; hit@3 dropped from 10/10 to 9/10 for hybrid). The two views disagree again. A likely reason is that smaller chunks put more of the same page's text into the top 5, and a chunk is credited only to its starting page, but this was not tested.
- With 10 questions, these differences are a handful of rank changes, and hit@3 for hybrid is lower under both views. I would call this suggestive for evidence retrieval, not a clear win.
- Retrieval latency is unchanged (median 154 ms against 147 ms).
- **Faithfulness (`tokens-v5`, vector retrieval): 7/14.** This run was reviewed under the strict support-per-claim rule from the start, so all 14 answers were read that way, unlike the earlier runs, where a first review was followed by a strict re-read of only the judge disagreements. Unfaithful: q1, q3, q5, q6, q7, q8, q9. Compare with 10/14 for `section-v3` (vector, character chunks) under the earlier procedure. Several notes point at overstatement (q1, q3, q5, q7), which fits chunks that are smaller and carry less of the surrounding qualification (for example the "ordinary least squares" condition for q3), but that explanation was not tested. A judge check on this run is pending (`judge.py` now includes it).
- **Label correction:** the answered run was first saved as `tokens-hybrid-v5`, but its settings show vector retrieval (its metrics are identical to the retrieval-only `tokens-v5` run), because `RETRIEVAL=hybrid` was not set in the terminal that ran it. It was renamed `tokens-v5`. Answers for `tokens-hybrid-v5` do not exist yet.
- **q6 finding: the Lemma 3 equation is in its own chunk.** With 256-token chunks and no overlap, the equation (214 tokens of LaTeX) cannot sit beside the paragraph "Lemma 3 (Holdout MSE identity). In the setting above" (81 tokens, the previous chunk), so it became a chunk containing only LaTeX (`Bates-p13-c66`). That chunk shares almost no words with the question, so neither vector nor hybrid retrieval puts it in the top 8, while the chunks that name Lemma 3 and the holdout identity do rank (1st, 3rd and 8th with hybrid). The answer model therefore saw the identity's label but not its formula. The character-based chunks of `section-v3` could keep the label and equation together.

## leadin-v6: keep a display equation with its lead-in

**Problem:** with 256-token chunks and no overlap, a display equation can land in a chunk of its own, away from the sentence that names it (the q6 finding above).

**Change:** `_join_lead_ins` in `chunking.py`. A `$$` paragraph is merged with the paragraph before it and the pair is packed as one unit. A pair over 256 tokens is kept whole and accepted as a small cut-off of the equation tail at embedding time (the LLM still sees the whole chunk). A heading, another equation, or a lead-in already over 256 tokens is not merged.

**Index:** 335 chunks (342 before). Chunks that start with an equation fell from 45 to 7. 18 chunks are over 256 tokens, the accepted cut-offs, mostly proofs on Bates pages 27-32.

**Result (vector retrieval, against `tokens-v5`):** no gain. Evidence hit@1 3/10 (was 4), evidence MRR 0.42 (was 0.51), coverage@5 0.55 (unchanged). Page rank improved for q3 (5 to 1) and got worse for q9 (1 to 3); the rest are unchanged. The q6 identity chunk was still not in the top 5. I would not claim the rule helps retrieval; it removes orphan equation chunks and costs 18 over-limit chunks.

## Gold labels and automated scoring

**Why:** hand-marking "faithful y/n" on every answer of every run does not scale, and the marks changed standard between runs (looser for `baseline-v0` to `hybrid-v4`, strict from `tokens-v5`), so they cannot be compared across versions.

**Method:** gold labels written once per question in `eval/gold.jsonl`: claims the answer must make (`must_include`), claims it must not make (`must_not_include`), and `refuse_if_missing` for out-of-corpus questions. Entries are tied to the paper by exact phrases (`gold_phrases`), checked verbatim against the extracted text by `check_gold.py`; the page is only a hint (`page_hint`). 21 phrases were checked and 20 matched exactly; one math fraction was shortened to its prose part. `score_answers.py` checks rule-based claims and refusals in code and sends the rest to a judge model (gpt-6-luna) in one call per answer, cached on a hash of the prompt. Failures plus a random 20% of passes go to a human review queue (`runs/score_review.md`).

**Versions:** v1 (first), v2 (bundled claims split, contradictions fixed), v3 (after reading the q1, q3 and q10 failures next to their answers). v1 and v2 are frozen copies; every change and its reason is in `eval/gold_changelog.md`. The rule: change an entry only for a logical defect, never because an answer fails it.

**First scoring (gold v2, all seven saved runs):** answers passing were 4 or 5 of 14 in every run, so per-run scores did not separate the versions. Reading `leadin-v6` q1, q3 and q10 next to their answers: the answers for q1 and q3 did overstate, and the judge was right or defensible in all three; the problem was in the gold (a required claim that duplicated a forbidden claim in q1 and q3, a bundled claim in q3, and a detail the question did not ask for in q10). That led to v3. The seven runs were not rescored under v3.

## Generator experiments: prompt, model and retrieval

**Question:** with retrieval held at `leadin-v6`, does a stricter generator prompt or a stronger generator model reduce overreach, and does hybrid retrieval change that?

**Setup:** `compare_generators.py` runs a 2x2 of prompt (current, strict; `PROMPT_STRICT` in `query.py`) by generator (gpt-5.4-mini, gpt-6.1-terra) on the same retrieved chunks, scored against gold v3 by the same judge. Predictions and decision rules were written to `eval/predictions/generator_experiments.md` before each run, with a registry of every configuration tried (12 runs over 8 distinct cells) and a freeze on adding more. gpt-6.1-terra rejects `temperature=0`, so it runs at its default temperature and varies between runs.

**Single run per cell (answers passing /14, claim recall, answers with a forbidden claim):**

| Generator | Prompt | Vector | Hybrid |
|---|---|---|---|
| gpt-5.4-mini | current | 5, 60%, 5 | 5, 67%, 6 |
| gpt-5.4-mini | strict | 8, 71%, 1 | 7, 68%, 3 |
| gpt-6.1-terra | current | 7, 77%, 1 | 6, 75%, 3 |
| gpt-6.1-terra | strict | 7, 74%, 0 | 10, 83%, 1 |

**Three repeats of terra + strict (the only cell repeated):**

| | Vector | Hybrid |
|---|---|---|
| answers passing | 7, 8, 8 | 10, 7, 10 |
| claim recall | 74%, 77%, 73% | 83%, 73%, 82% |
| answers with a forbidden claim | 0, 0, 0 | 1, 0, 0 |

**Findings:**

- **Overreach falls with a stricter prompt or a stronger model.** gpt-5.4-mini with the current prompt gives 5 (vector) and 6 (hybrid) answers with a forbidden claim; every other cell gives 3 or fewer, and terra + strict gives 0 in all three vector repeats. This is the best-supported result: it appears under both retrievals.
- **Hybrid retrieval changes which questions pass, not how many.** By the rule fixed beforehand, the difference is "suggestive only" (medians 8 against 10 passing, ranges 7-8 against 7-10 overlap), so hybrid is not reported as changing the cell. Per question over the three repeats: q6 passes 0/3 in vector and 3/3 in hybrid, q7 passes 2/3 and 0/3 (hybrid pushes the page-14 chunk out of the top 5), q11 0/3 and 2/3, q8 0/3 and 1/3.
- **The first single hybrid run (10/14) was the favourable end of a wide spread.** One cell varied by 3 answers across repeats, so single-run differences of 1 to 3 answers in the table above are noise.
- **q8 is a vocabulary problem, not a size problem.** The Benavoli p3 chunk with the Nadeau-Bengio heuristic is 154 tokens and not truncated, but the question's words ("derived", "variance estimator", "ratio of sizes") sit closer to Bates sample-size sections: vector rank 24, BM25 rank 1, hybrid rank 3. Spelling (en-dash against "and") made no difference; shortening the question made it worse (rank 84). The BM25 tokenizer splits the dash correctly and RRF lets a rank-1 keyword hit reach the top 5. Retrieving the chunk did not reliably produce a passing answer (1 of 3 hybrid repeats).
- **q9 is still unsolved.** It fails in all six repeats. The formula chunk ranks 6th under hybrid and 12th under vector, and the chunk with the assumptions (`v ∼ MVN(0, Σ)`) is beyond rank 30 in both.
- **Page ranks hid a hybrid success.** An earlier reading of the comparison table took `tokens-hybrid-v5` as a q8 miss; its top 5 did contain the chunk (evidence coverage 1.0). q8's expected page is Benavoli p4 and the text sits on extracted p3. Phrase evidence is the better measure.

**Method notes:** a refusal is detected from "the sources do not contain the answer" wording in the opening sentence; the first rule counted answers beginning "No." as refusals and Markdown bold hid two real ones, both fixed after reading the 56 opening sentences (logged in the prediction file). The show-8-chunks test was not run, because it depended on hybrid showing a clear change.

## Reviewing the missing claims, gold v4, and a retrieval-depth check

**Review.** For terra + strict (both retrievals), the 19 claims the judge marked missing or forbidden were labelled by hand against the answer, the gold passage and the retrieved chunks (`runs/missing_review.md`, a local file that is not in the repo; `build_missing_review.py` rebuilds the blank sheet): 11 retrieval misses (the gold phrases were not in the top 5; the answers correctly said so), 5 claims the gold should not have asked for, 1 generator omission (borderline), 1 judge error (borderline) and 1 undecided. One labeller, one cell, 8 questions: a direction, not a calibrated judge precision.

**Gold v4** (`eval/gold_changelog.md`) removes three required claims that the question did not ask for (q4 coverage, q5 the a1 to a3 consequence, q6 unbiasedness) and adds the missing reference text to q9's passage. It is a scoring correction, not a pipeline improvement: the answers did not change, and the generation cache was untouched. The earlier tables above are gold v3; do not compare them with the v4 numbers as if the system got better.

**Rescored on v4 (answers passing /14, claim recall, forbidden-claim answers):**

| Generator | Prompt | Vector | Hybrid |
|---|---|---|---|
| gpt-5.4-mini | current | 5, 63%, 5 | 6, 69%, 6 |
| gpt-5.4-mini | strict | 9, 75%, 1 | 8, 70%, 3 |
| gpt-6.1-terra | current | 9, 82%, 2 | 8, 79%, 3 |
| gpt-6.1-terra | strict | 10, 79%, 0 | 12, 86%, 1 |

Three repeats of terra + strict: vector 10, 11, 10 passing; hybrid 12, 9, 11. By the same pre-registered rule hybrid is "no change beyond the spread" for passing answers and claim recall (it was "suggestive only" on v3). The judge re-asked the changed prompts, and three cells moved by one answer from claims that were not edited, so about one answer per cell is judge noise. q4, q5 and q6 now pass in all repeats; what still fails is the retrieval set (q8, q9, q11 in vector, q7, q8, q9 in hybrid).

**Is q9 a chunk-boundary problem, and would overlap help?** `check_adjacent.py`: no gold phrase of any answerable question is split across two chunks, so overlap was not run. q9's formula chunk is intact but ranks 12th (vector) and 6th (hybrid); its assumptions are in the chunk after the model equation (rank 254 and 132), a split by meaning, which overlap would not fix.

**Retrieval depth and neighbours** (`retrieval_options.py`, retrieval only): questions whose gold phrases are all in the retrieved text, of 11. Vector: k=5 6, k=8 7, k=10 7, top 5 plus neighbours 6. Hybrid: 7, 7, 7, 8. The rule fixed beforehand required a gain of 2 questions to justify a generation run; the best gain was 1, so none was made. The missing targets rank 14, 24, 132 and 254, far beyond any reasonable k. The same 14 questions were used to choose and to judge, so this is a hint for a new question set. Next candidates, each needing its own pre-registration: a reranker over a wider pool, a chunker change that keeps an equation with its definitions.

## Limitations

- 10 answerable questions, so one rank change moves MRR by about 0.05. Differences between versions are suggestive, not conclusive.
- Page-level labels from one labeler. The `supporting` labels were added after seeing retrieval results, so strict metrics are the headline and lenient ones are secondary.
- Only two papers, so results may not transfer to other documents.
- Faithfulness judgements are by one reviewer plus one LLM judge. The strict re-review covered only the 15 answers where they disagreed, so answers that both marked faithful may still contain overreach. The baseline review was done on truncated chunk displays.
- Latency is measured on one CPU machine, with a warm-up call excluded.
- The generator experiments use 14 questions, one judge model, and gold labels whose wording I drafted from the papers and then corrected after reading failures (v1 to v3); the gold was checked by exact phrase but not independently reviewed. Eight cells were compared, so a best cell appears by chance fairly often; only terra + strict was repeated. gpt-6.1-terra runs at its default temperature, so its runs vary.
- q9's assumptions claim is out of reach for both retrievers, so no cell can fully pass q9.
