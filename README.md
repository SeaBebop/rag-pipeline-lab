# rag-pipeline-lab

An evaluation-driven RAG (retrieval-augmented generation) lab. It answers questions over research papers with cited sources, and every pipeline change is measured against a hand-labeled question set before it is kept.

The goal is less "build a chatbot" and more "learn what actually moves retrieval quality, with numbers to show it."

## Approach

- **Built from parts, not a framework.** PDF extraction, chunking, embedding, storage, retrieval and prompting are separate small modules, so each can be swapped and tested alone.
- **Independent ground truth.** Questions and expected source pages are written by hand before any retrieval results are seen, so labels are not tuned to the system.
- **One change at a time.** Each experiment re-runs the same eval, and every run is saved as a report in `runs/`.
- **Grounded answers.** The LLM is told to answer only from the numbered sources and to refuse when they don't contain the answer. Answers are checked for faithfulness, including the refusal cases.

## Results

| Version | hit@1 | hit@5 | MRR | Answer faithfulness |
|---|---|---|---|---|
| `baseline-v0` | 6/10 | 9/10 | 0.73 | 13/14 |

Reports: [`runs/eval_2026-11-27_195808.md`](runs/eval_2026-11-27_195808.md)

## What the baseline showed

- **Math-heavy pages extract badly.** Equations come out garbled, and the LLM then answered unfaithfully (q6). The problem starts in extraction, not in the model.
- **One retrieval miss (q8):** the right page was not in the top 5. It is a candidate for query rewriting.
- **Right page, wrong rank (q3, q5, q7):** the right chunk was retrieved but not first. Cleaning and chunk boundaries are the likely levers.

## Roadmap

Each item is run as its own experiment, and the table above gets a new row.

1. Compare PDF extractors on equation-heavy pages
2. Remove headers and footers, fix ligatures and accent characters
3. Split on headings instead of fixed size
4. Query rewriting
5. Prompt change so partial answers are allowed
6. Add conversation documents (Q&A-pair chunking) and hybrid search

## Pipeline

| Stage | File | Notes |
|---|---|---|
| Extract | `extract.py` | PyMuPDF, per-page blocks, cleanup |
| Chunk | `chunking.py` | Recursive splitter (paragraph, sentence, word), 1000 chars, 150 overlap |
| Index | `ingest.py`, `store.py` | `all-MiniLM-L6-v2` embeddings (local), Chroma store |
| Query | `query.py` | Top-k retrieval, prompt, optional LLM call, report written to `runs/` |
| Evaluate | `run_eval.py` | hit@k and MRR over `eval/questions.jsonl`; `-a` adds LLM answers |

## Run it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python ingest.py                       # build the index from data/docs/Research Paper/
python query.py "your question" -k 5   # one question, report saved in runs/
python run_eval.py                     # retrieval metrics
python run_eval.py -a                  # plus LLM answers
```

The PDFs are not included (copyrighted), so add your own to `data/docs/Research Paper/`. The eval questions are specific to the original papers.

LLM answers are optional. Set `OPENAI_API_KEY` and `LLM_MODEL`; without `LLM_MODEL` only retrieval runs. `LLM_BASE_URL` can point at a compatible endpoint.
