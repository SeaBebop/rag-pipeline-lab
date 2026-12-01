# rag-pipeline-lab

An evaluation-driven RAG (retrieval-augmented generation) lab. It answers questions over research papers with cited sources, and every pipeline change is measured against a hand-labeled question set before it is kept.

The goal is less "build a chatbot" and more "learn what actually moves retrieval quality, with numbers to show it."

## Approach

- **Built from parts, not a framework.** PDF extraction, chunking, embedding, storage, retrieval and prompting are separate small modules, so each can be swapped and tested alone.
- **Hand-labeled ground truth.** Questions and expected source pages were written by hand. Answers were first reviewed by hand for faithfulness and cross-checked by an LLM judge. Later runs are scored automatically against fixed gold labels (claims an answer must and must not make, tied to exact source phrases), with a human check on a sample. Labels for the 14 questions are in `eval/questions.jsonl` and `eval/gold.jsonl`.
- **One change at a time.** Each experiment re-runs the same eval, every run is saved in `runs/` (Markdown report plus JSON), and each version is a git tag.
- **Grounded answers.** The LLM is told to answer only from the numbered sources and to refuse when they don't contain the answer. Refusal cases are part of the eval.
- **Failures are diagnosed, not just counted.** Each report lists retrieval misses and poorly ranked questions, and the write-up traces failures to causes.

## Results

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
| `leadin-v6` | + display equation kept with its lead-in paragraph, vector search | 4/10 | 6/10 | 9/10 | 0.55 | scored against gold labels instead (below) | |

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
- **A quarter of the chunks ran over the embedding model's 256-token limit** and were silently cut before embedding (equation-heavy text is the main cause). Sizing chunks in tokens removed the cut-off and improved evidence-based retrieval (hybrid MRR 0.60 to 0.66, coverage 0.64 to 0.78), while page-based scores dropped slightly. See [docs/results.md](docs/results.md#the-256-token-cut-off-audit-and-token-sized-chunks-tokens-v5).
- **Keeping an equation with its lead-in paragraph did not improve retrieval** (`leadin-v6`: evidence MRR 0.42 against 0.51 for `tokens-v5`). It removed most chunks that start with a bare equation (45 to 7) at the cost of 18 chunks over the token limit by design.
- **Better retrieval did not make answers more faithful.** An LLM judge disagreed with 15 of my 70 faithfulness marks, always on the strict side. After re-reading those 15 against the chunks, faithfulness is 11/14 for the baseline and 9/14 for `hybrid-v4`. The answer model often adds causal reasoning or the wrong procedure that no retrieved chunk states.
- **Generator side: a stricter answer prompt or a stronger model reduces that overreach.** On the 14 questions, scored against gold labels, `gpt-5.4-mini` with the original prompt gave 5 to 6 answers containing a forbidden claim; every other prompt, model and retrieval combination gave 3 or fewer, and `gpt-6.1-terra` with the strict prompt gave 0 in three vector repeats. Hybrid retrieval changed which questions pass (it fixed q6 and broke q7) but not how many, and the difference was within the run-to-run spread, so it is not reported as an improvement. One cell varied by 3 of 14 answers across repeats, so single runs here are noisy. Method, predictions fixed in advance and the full list of configurations tried: [docs/results.md](docs/results.md#generator-experiments-prompt-model-and-retrieval) and `eval/predictions/generator_experiments.md`.

Details and per-experiment analysis: [docs/results.md](docs/results.md). What the project taught me, with the evidence for each point: [docs/lessons_learned.md](docs/lessons_learned.md). Side-by-side table with precision, recall and latency: [runs/comparison.md](runs/comparison.md). Raw reports: [runs/](runs).

### Limitations

- Only 10 answerable questions, so one rank change moves MRR by about 0.05. Differences between versions are suggestive, not conclusive.
- Labels come from one person. The `supporting` page labels and the evidence fragments were written after seeing retrieval results and reviewing answers, so neither is a blind label. Page-based strict metrics and evidence metrics are reported side by side.
- Evidence matching counts a chunk only if it contains a fragment, so an answer split across two chunks can score as a miss (q3 is one such case in every version).
- Faithfulness is judged by one reviewer plus one LLM judge. The strict re-review covered only the 15 answers where they disagreed. The baseline was first reviewed on chunk displays truncated to 400 characters. See [docs/results.md](docs/results.md#faithfulness-re-review).
- Two papers only, so results may not transfer to other documents.
- Docling extraction is slow on CPU (over 2 hours for both papers), so it is cached in `out/docling/`.
- The generator experiments use one judge model and gold labels whose wording was drafted with an AI assistant from the papers and corrected after reading failures (the exact confirming phrases were supplied and checked by me; three versions, all kept in `eval/`). Eight configurations were compared on 14 questions and only one was repeated, so a best cell appears by chance fairly often. `gpt-6.1-terra` rejects `temperature=0`, so its runs vary.

## Pipeline

| Stage | File | Notes |
|---|---|---|
| Extract | `extract.py` | PyMuPDF (default) or Docling (`EXTRACTOR=docling`), with cleaning and a cache |
| Chunk | `chunking.py`, `tokens.py` | Per-page recursive splitter, section-based (`CHUNKING=section`), or section-based sized in embedding-model tokens (`CHUNKING=section_tokens`, which also keeps a display equation with its lead-in paragraph) |
| Index | `ingest.py`, `store.py` | `all-MiniLM-L6-v2` embeddings (local), Chroma store |
| Retrieve | `query.py`, `hybrid.py` | Vector search, or hybrid with BM25 and rank fusion (`RETRIEVAL=hybrid`) |
| Evaluate | `run_eval.py`, `scoring.py`, `evidence.py` | Page-based hit@k, MRR, precision/recall@k (strict and lenient); evidence-based hit@k, MRR, coverage; latency, tokens |
| Compare | `compare.py`, `rescore.py`, `evidence_eval.py` | Comparison table across runs; re-score saved runs after label changes; add evidence scores to older runs |
| Inspect | `inspect_chunks.py`, `audit_truncation.py` | Browse chunks with token counts; measure text lost to the 256-token embedding limit |
| Judge | `judge.py` | LLM-as-judge faithfulness check against the hand reviews (`JUDGE_MODEL`); strict re-review record in `eval/faithfulness_review.json` |
| Gold scoring | `eval/gold.jsonl`, `check_gold.py`, `score_answers.py` | Fixed must-include / must-not-include claims per question (current version v3; v1, v2 and `eval/gold_changelog.md` kept). `check_gold.py` confirms each entry by exact phrase; `score_answers.py` scores saved runs and writes a small human review queue |
| Generator comparison | `compare_generators.py`, `eval/predictions/` | Prompt x model x retrieval grid on the current index, repeats and vector-vs-hybrid comparison; predictions and decision rules are written before each run |

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt          # Docling is optional; see requirements.txt

python ingest.py                         # build the index from data/docs/Research Paper/
python query.py "your question" -k 5     # one question, report saved in runs/
python run_eval.py --name my-run         # retrieval metrics
python run_eval.py -a --name my-run      # plus LLM answers to review
python compare.py                        # comparison table in runs/comparison.md
python check_gold.py                     # confirm the gold labels against the extracted text
python score_answers.py --run my-run     # score a saved run's answers against the gold labels (needs JUDGE_MODEL)
python compare_generators.py             # prompt x model grid on the current index (needs LLM_MODEL, JUDGE_MODEL)
```

To reproduce the best configuration (requires Docling, which is large):

```powershell
$env:EXTRACTOR = "docling"; $env:CHUNKING = "section"; python ingest.py
$env:RETRIEVAL = "hybrid"; python run_eval.py --name hybrid-v4
```

The two papers used by the eval are included in `data/docs/Research Paper/` so the results can be reproduced: Bates, Hastie and Tibshirani, "Cross-validation: what does it estimate and how well does it do it?", and Benavoli et al. (2017), "Time for a Change: a Tutorial for Comparing Multiple Classifiers". They remain the work of their authors; check the publishers' terms before redistributing them. The eval questions are specific to these papers, so to use other documents add your own PDFs to that folder and write new questions.

LLM answers are optional. Set `OPENAI_API_KEY` and `LLM_MODEL`; without `LLM_MODEL` only retrieval runs. `LLM_BASE_URL` can point at a compatible endpoint.
