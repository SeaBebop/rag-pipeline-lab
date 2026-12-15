# Pipeline, approach and how to run it

## Approach

- **Built from parts, not a framework.** PDF extraction, chunking, embedding, storage, retrieval and prompting are separate small modules, so each can be swapped and tested alone.
- **Hand-labeled ground truth.** Questions and expected source pages were written by hand. Answers were first reviewed by hand for faithfulness and cross-checked by an LLM judge. Later runs are scored automatically against fixed gold labels (claims an answer must and must not make, tied to exact source phrases), with a human check on a sample. Labels for the 14 questions are in `eval/questions.jsonl` and `eval/gold.jsonl`.
- **One change at a time.** Each experiment re-runs the same eval, every run is saved in `runs/` (Markdown report plus JSON), and each version is a git tag.
- **Grounded answers.** The LLM is told to answer only from the numbered sources and to refuse when they don't contain the answer. Refusal cases are part of the eval.
- **Failures are diagnosed, not just counted.** Each report lists retrieval misses and poorly ranked questions, and the write-up traces failures to causes.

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
| Dashboard | `build_dashboard.py`, `check_dashboard.py`, `docs/dashboard/` | Static page built from the saved results (no backend, no API key). The builder recomputes the top-5 chunks for vector and hybrid retrieval and verifies against the generation cache that they are the chunks the models saw; the checker pins known numbers and fails on any mismatch |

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
python build_missing_review.py           # hand-review sheet of the claims the judge marked missing (runs/missing_review.md)
python check_adjacent.py q9              # where each gold phrase lives, its rank, and whether a neighbour or overlap would help
python retrieval_options.py              # retrieval-only: gold-phrase coverage at k=5/8/10 and with neighbours (no API key)
python build_dashboard.py                # rebuild docs/dashboard/data.json (needs the local 335-chunk index; no API key)
python check_dashboard.py                # checks on the dashboard data and page (run after every rebuild)
python -m http.server 8765 --directory docs\dashboard   # view it at http://127.0.0.1:8765/
```

To reproduce the best retrieval configuration of the early experiments (requires Docling, which is large):

```powershell
$env:EXTRACTOR = "docling"; $env:CHUNKING = "section"; python ingest.py
$env:RETRIEVAL = "hybrid"; python run_eval.py --name hybrid-v4
```

The two papers used by the eval are included in `data/docs/Research Paper/` so the results can be reproduced: Bates, Hastie and Tibshirani, "Cross-validation: what does it estimate and how well does it do it?", and Benavoli et al. (2017), "Time for a Change: a Tutorial for Comparing Multiple Classifiers". They remain the work of their authors; check the publishers' terms before redistributing them. The eval questions are specific to these papers, so to use other documents add your own PDFs to that folder and write new questions.

LLM answers are optional. Set `OPENAI_API_KEY` and `LLM_MODEL`; without `LLM_MODEL` only retrieval runs. `LLM_BASE_URL` can point at a compatible endpoint.
