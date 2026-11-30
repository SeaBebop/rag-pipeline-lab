# rag-pipeline-lab

An evaluation-driven RAG (retrieval-augmented generation) lab. It answers questions over research papers with cited sources, and every pipeline change is measured against a hand-labeled question set before it is kept.

The goal is less "build a chatbot" and more "learn what actually moves retrieval quality, with numbers to show it."

## Approach

- **Built from parts, not a framework.** PDF extraction, chunking, embedding, storage, retrieval and prompting are separate small modules, so each can be swapped and tested alone.
- **Hand-labeled ground truth.** Questions and expected source pages were written by hand, and answers are reviewed by hand for faithfulness. Page labels for the 14 questions are in `eval/questions.jsonl`.
- **One change at a time.** Each experiment re-runs the same eval, every run is saved in `runs/` (Markdown report plus JSON), and each version is a git tag.
- **Grounded answers.** The LLM is told to answer only from the numbered sources and to refuse when they don't contain the answer. Refusal cases are part of the eval.
- **Failures are diagnosed, not just counted.** Each report lists retrieval misses and poorly ranked questions, and the write-up traces failures to causes.

## Results

Questions: 10 answerable, 4 not answerable from the sources. Metrics: hit@k, MRR and precision/recall@k at page level, plus hand-reviewed answer faithfulness.

| Version | Change | hit@1 | hit@5 | MRR | Faithful |
|---|---|---|---|---|---|
| `baseline-v0` | PyMuPDF, 1000-char chunks, vector search | 6/10 | 9/10 | 0.73 | 13/14 |
| `docling-v1` | Docling extractor (equations as LaTeX) | 4/10 | 9/10 | 0.63 | 13/14 |
| `docling-clean-v2` | + text cleaning (footnotes, ligatures) | 5/10 | 9/10 | 0.68 | 13/14 |
| `section-v3` | + section-based chunking | 5/10 | 9/10 | 0.61 | 14/14 |
| `hybrid-v4` | + hybrid retrieval (vector + BM25) | 5/10 | 10/10 | 0.70 | 14/14 |

What the experiments showed:

- **Equations were the main answer failure.** Garbled math in the PDF text made the model misuse a formula (q6). Docling's LaTeX output fixed it.
- **A chunk boundary broke q2.** The answer paragraph was split across a page break. Section-based chunking fixed it.
- **Hybrid search put every answer page in the top 3** (hit@3 from 6/10 to 10/10) with no meaningful latency cost (about 128 ms retrieval).
- **Ranking metrics did not clearly beat the baseline.** MRR ended slightly below it, and hit@1 did not improve. Answer faithfulness improved from 13/14 to 14/14.

Details and per-experiment analysis: [docs/results.md](docs/results.md). Side-by-side table with precision, recall and latency: [runs/comparison.md](runs/comparison.md). Raw reports: [runs/](runs).

### Limitations

- Only 10 answerable questions, so one rank change moves MRR by about 0.05. Differences between versions are suggestive, not conclusive.
- Labels come from one person at page level. The `supporting` labels (extra helpful pages, used for the lenient metrics) were added after seeing retrieval results, so strict metrics are the headline.
- Two papers only, so results may not transfer to other documents.
- Docling extraction is slow on CPU (over 2 hours for both papers), so it is cached in `out/docling/`.
- Dollar cost per query is not computed until prices are set in `pricing.json`.

## Pipeline

| Stage | File | Notes |
|---|---|---|
| Extract | `extract.py` | PyMuPDF (default) or Docling (`EXTRACTOR=docling`), with cleaning and a cache |
| Chunk | `chunking.py` | Per-page recursive splitter, or section-based (`CHUNKING=section`) |
| Index | `ingest.py`, `store.py` | `all-MiniLM-L6-v2` embeddings (local), Chroma store |
| Retrieve | `query.py`, `hybrid.py` | Vector search, or hybrid with BM25 and rank fusion (`RETRIEVAL=hybrid`) |
| Evaluate | `run_eval.py`, `scoring.py` | hit@k, MRR, precision/recall@k (strict and lenient), latency, tokens, cost |
| Compare | `compare.py`, `rescore.py` | Comparison table across runs; re-score saved runs after label changes |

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
```

To reproduce the best configuration (requires Docling, which is large):

```powershell
$env:EXTRACTOR = "docling"; $env:CHUNKING = "section"; python ingest.py
$env:RETRIEVAL = "hybrid"; python run_eval.py --name hybrid-v4
```

The PDFs are not included (copyrighted), so add your own to `data/docs/Research Paper/`. The eval questions are specific to the original papers.

LLM answers are optional. Set `OPENAI_API_KEY` and `LLM_MODEL`; without `LLM_MODEL` only retrieval runs. `LLM_BASE_URL` can point at a compatible endpoint. Per-token prices for cost estimates go in `pricing.json`.
