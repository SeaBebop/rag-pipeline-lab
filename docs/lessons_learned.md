# Lessons learned

What this project taught me, in the order the lessons showed up. Each one names the evidence in this repo and what I would do differently. Numbers are from a 14-question set (10 answerable), so read them as examples of the lessons, not as findings about RAG in general. Details are in [results.md](results.md).

## In short

1. **Measure before you change anything.** The first retrieval numbers looked fine until page labels broke on section chunks; every version was re-scored by text match before comparisons were trusted.
2. **Check the tokenizer, not just the chunk size.** A 1000-character limit looked safe, but about a quarter of chunks exceeded the embedding model's 256-token window and were silently cut. Counting tokens directly changed the diagnosis.
3. **A retrieval fix is not an answer fix.** Hybrid retrieval raised evidence-based MRR (0.48 to 0.60 on the same chunks), but faithfulness did not improve, and in later runs it changed which questions pass without changing how many. Measure retrieval and generation separately.
4. **Gold labels can contradict themselves.** My required and forbidden claims double-penalised the same error, and one required claim bundled several ideas. I found this only by reading failures, so the changelog says so.
5. **Write the prediction first, and report the misses.** The hybrid prediction missed three of six criteria and half-met a fourth, and a hybrid "win" in one cell did not survive three repeats. Reporting that is what makes the rest credible.
6. **Repeat before you believe a difference.** With 14 questions, one cell varied by 3 answers across repeats, so single-run gaps of one to three answers are noise.
7. **Know when to stop.** Once the configuration list was frozen, I stopped adding variants, because each one is another chance for a lucky winner. The unsolved q9 is recorded as a retrieval limit and not chased with a new variant.

## Measuring

**1. Score by text, not by page number.** Page labels are the first thing you can write down and the first thing that breaks. Section chunks span pages and are credited to the page they start on, so page and text-evidence scoring ranked the versions differently (the baseline led on page MRR, hybrid on evidence MRR). Later a page-rank "miss" for q8 turned out to be a label artefact: the right chunk was in the top 5, but the expected page was 4 and the text sat on extracted page 3. *Next time:* use exact phrases as the confirming evidence and keep the page as a hint only.

**2. A metric that changes standard cannot be compared across runs.** My faithfulness marks were looser for the first runs and strict from `tokens-v5`, so "13/14 down to 7/14" mostly measured my standard changing. Re-reading only the answers where the judge disagreed (15 of 70 marks) corrected those marks, not the whole series. *Next time:* fix the standard before the first run, or rescore everything under one rule.

**3. Fix the labels once, then score automatically.** Marking every answer in every run does not scale, and at 40 questions it would be unworkable. Gold labels (claims an answer must and must not make, tied to exact source phrases) let every run be scored the same way, with a small human review of failures and a sample of passes.

**4. The gold labels have bugs too.** Reading the first failures next to their answers showed three kinds of defect: a required claim that duplicated a forbidden claim (so one answer was penalised twice), a bundled claim that mixed several ideas, and a claim the question never asked for. The judge was right in all three cases I checked; the labels were wrong. *Rules I ended up with:* one idea per claim, no required claim that repeats a forbidden one, nothing beyond what the question asks, change gold only for a logic defect and never because an answer fails it, freeze each version and keep a changelog. A later hand review of the 19 claims the judge marked missing found the same defect again (three required claims the question did not ask for, q4 to q6), which became gold v4; it raised pass counts without changing any answer, so it is reported as a scoring correction beside the original numbers.

**5. Check the scorer against the data before trusting it.** My first refusal rule counted correct answers that began "No." as refusals. After fixing that, reading all 56 opening sentences found a second bug: Markdown bold ("do **not** give") hid two real refusals. I kept the old rule's counts beside the new ones. *Next time:* read a full sample of the scorer's decisions, in both directions, before using its totals.

## Noise and honesty

**6. With a small question set, single runs are noise.** One cell (terra + strict, hybrid) scored 10, 7 and 10 of 14 across three repeats under the original gold v3 (9 to 12 under the corrected v4). The first single run (10/14) looked like a win and was the favourable end of the spread. Every pass-count difference of one to three answers in the single-run tables is within that spread. *Next time:* repeat before believing, report min, median and max, and decide in advance what counts as a change. Note that gpt-6.1-terra rejects `temperature=0`, so its runs vary by design; I did not repeat any temperature-0 run, so I do not know how much a temperature-0 model would vary here.

**7. Write predictions and decision rules before the run, and report the misses.** The hybrid prediction missed three of its six criteria (recall, passing answers, and q11 failing everywhere) and only half-met a fourth (q8 and q9 refusals), and the log says so. Without the written rule it would have been easy to call the best cell a win. A registry of every configuration tried, with a freeze, guards against the quiet multiple-comparisons problem: 8 cells on 14 questions will produce a best cell by chance.

**8. Compare like with like.** I first tested hybrid's best repeats against a single vector run. That was lopsided: the reference was itself one draw. The fix was three repeats on both sides and a rule that needs the ranges not to overlap.

**9. Don't change the rules after seeing the numbers without saying so.** I changed the gold labels (twice) and the refusal rule after seeing results. Each was a logic or measurement fix, and each is logged as such, but they are still choices made with results in view, and the README lists them as a limitation.

**9b. Know when to stop.** After the repeats, I froze the list of configurations on this question set and recorded the show-8-chunks test as not run, because it depended on a result that did not materialise. Every extra variant is another comparison on 14 questions and another chance for a lucky winner. q9 stays recorded as a retrieval limit (its assumptions chunk is beyond rank 30 in both modes) and is left for a new question set.

## The pipeline

**10. Know your model's limits.** The embedding model reads at most 256 tokens and silently drops the rest. A character limit (1000) let 25% of chunks run over, mostly equation-heavy LaTeX. Only an audit that counted tokens showed it. *Next time:* measure in the unit the model uses, and audit for silent truncation early.

**11. Diagnose before changing the index.** For q8 I could have rebuilt the index with other chunk sizes. A cheap probe showed the target chunk was 154 tokens and not truncated, spelling of the author names made no difference, and the question's own wording pulled the embedding toward a different section. That pointed at keyword matching, not at chunking. One probe variant was built from the target chunk's own words, so I labelled it as leaked and did not count it.

**12. Retrieving the chunk is not the same as answering correctly.** Hybrid retrieval put q8's chunk at fused rank 3, and the answer passed in only 1 of 3 repeats. Retrieval and generation fail separately and need separate scores.

**13. A fix for one question can break another.** Hybrid fixed q6 (0 of 3 to 3 of 3) and broke q7 (2 of 3 to 0 of 3) by pushing the right chunk out of the top 5, so the totals nearly cancelled. Keeping equations with their lead-in paragraph removed most orphan equation chunks (45 to 7) and did not improve retrieval. Report per-question changes, not just totals.

**14. The generator side matters as much as retrieval.** A stricter prompt or a stronger model cut answers with a forbidden claim from 5 or 6 to 3 or fewer, under both retrievals. Caveat: the strict prompt's rules were written from the same observed failures the forbidden claims describe, so some of the effect may be teaching to the test. A model that rejects `temperature=0` also stops being repeatable, which matters for comparisons.

## Process

**15. Verify what you write against the output.** I made edits that dropped a line of code, produced an indentation error, and recorded a wrong count in my own log. Compiling, diffing and rereading the output caught each one. I also read a retrieval result from the page-rank table and reported it as a failure; the evidence table said otherwise. Claims in a log should be checked against the saved output.

**16. Caches and environment variables can silently mislabel runs.** A run saved as `tokens-hybrid-v5` was really vector retrieval because `RETRIEVAL=hybrid` was not set in that terminal. Cache keys have to include everything that changes the result (prompt hash, repeat number), or a rerun replays old answers.

**17. Work with an AI assistant, and keep the decisions yours.** Much of the code, the claim wording and the analysis here was drafted with an AI assistant. It was useful for speed and for surfacing options, and it also made the mistakes above. The decisions that mattered were human ones: what counts as correct, which phrases confirm an entry, and when a result was not good enough to claim.

## What I would do next

- Measure how often the judge agrees with a human on a sample; this calibration is not done.
- Score retrieval by whether each required claim is supported by the retrieved chunks, separately from the answer score.
- Grow the question set before running more configurations, since 14 questions cannot separate small effects.
- q9's assumptions claim is out of reach for both retrievers (the chunk is beyond rank 30), so it needs a retrieval or chunking change evaluated on new questions.
- A prioritised list of automation ideas and a study path are in [todo_and_study_guide.md](todo_and_study_guide.md).

## References

Each entry says why I am keeping it. I opened every link except where marked; I did not verify that any video exists, so none is listed.

**Evaluating RAG and building evals (lessons 1 to 5, 7)**
- Hamel Husain, "Your AI Product Needs Evals": https://hamel.dev/blog/posts/evals/. *Why:* it makes the case for error analysis and for iterating on evaluation, debugging and changes together, which is what this project turned into.
- Husain and Shankar, "AI Evals: Everything You Need to Know": https://hamel.dev/blog/posts/evals-faq/. *Why:* practical questions on analysing failures and improving retrieval. It links to a paid course I have not looked at.
- Es et al., "Ragas: Automated Evaluation of Retrieval Augmented Generation": https://arxiv.org/abs/2309.15217, docs at https://docs.ragas.io/en/stable/. *Why:* the published reference-free framework to compare my gold-label approach against. This project did not use Ragas.
- Eugene Yan, "Patterns for Building LLM-based Systems & Products": https://eugeneyan.com/writing/llm-patterns/. *Why:* places evals, RAG, caching and guardrails in one overview.
- Chen et al., "Benchmarking Large Language Models in Retrieval-Augmented Generation": https://arxiv.org/abs/2309.01431. *Why:* a RAG benchmark paper to learn what else should be tested besides retrieval, such as refusals. I confirmed the title and authors but have not read it.

**Judge reliability (lessons 3, 4, 5 and the missing calibration)**
- Hamel Husain, "Using LLM-as-a-Judge For Evaluation: A Complete Guide": https://hamel.dev/blog/posts/llm-judge/. *Why:* a step-by-step guide to building a judge and validating it against human labels, the step not yet done here.
- Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena": https://arxiv.org/abs/2306.05685. *Why:* judge biases and agreement with humans; the calibration step not yet done.
- scikit-learn `cohen_kappa_score`: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html. *Why:* the standard way to report judge-human agreement as one number.

**Chunking, tokens and embeddings (lesson 10)**
- Pinecone, "Chunking Strategies for LLM Applications": https://www.pinecone.io/learn/chunking-strategies/. *Why:* chunk size and method trade-offs.
- Model card for all-MiniLM-L6-v2: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2. *Why:* where the 256-token limit comes from. I did not confirm the exact sentence, so look for the maximum sequence length note.

**Retrieval and evaluation theory (lessons 1, 12, 13)**
- Cormack, Clarke and Büttcher, "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods" (SIGIR 2009): https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf. *Why:* explains the k = 60 constant behind the hybrid fusion. The file exists; I could not read it from here.
- Manning, Raghavan and Schütze, *Introduction to Information Retrieval*, https://nlp.stanford.edu/IR-book/. *Why:* precision, recall, MRR and BM25. **Not verified:** two fetches failed with network errors.

**Statistics and experiment design (lessons 6 to 9)** (no links checked; search these terms)
- "Paired bootstrap significance test information retrieval evaluation", Sakai's IR statistics papers. *Why:* a principled alternative to eyeballing a 1 to 3 answer gap.
- The multiple-comparisons problem, and the Open Science Framework's pre-registration guides. *Why:* the formal version of the registry and decision rules I used informally. The Center for Open Science's page, https://www.cos.io/initiatives/prereg, was opened and describes specifying the plan in advance.
- Hamel Husain, "A Field Guide to Rapidly Improving AI Products": https://hamel.dev/blog/posts/field-guide/. *Why:* the case for spending effort on measurement and iteration rather than on adding tools and variants.
