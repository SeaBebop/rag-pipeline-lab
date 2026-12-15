# rag-pipeline-lab

An evaluation-driven RAG (retrieval-augmented generation) lab over two research papers. It answers questions with cited sources, and every pipeline change is measured against a hand-labeled question set before it is kept.

The goal is to learn what actually moves retrieval quality, with numbers to show it.

**[Interactive dashboard](https://seabebop.github.io/rag-pipeline-lab/dashboard/)**: the story of the main decisions, the retrieved chunks for every question, and every answer, explorable in the browser. It shows saved results; nothing runs live. Generator numbers are shown under the original (v3) and the corrected (v4) gold labels; see the [changelog](eval/gold_changelog.md).

## How it works

Extract → Chunk → Embed/Index → Retrieve → Answer → Evaluate

Each stage is a small, swappable module: PyMuPDF or Docling for extraction, per-page, section or token-sized chunking, local MiniLM embeddings with a Chroma store, and vector or hybrid (BM25 + vector) retrieval. LLM answers are optional and constrained to the retrieved sources, with refusal cases in the eval. Answers are scored against fixed gold labels (claims an answer must and must not make, tied to exact source phrases).

## Results

10 answerable questions, 4 unanswerable. "Evidence MRR" scores by whether the answer text appears in a retrieved chunk, which does not depend on page numbers. "Faithful" is the strict re-review (every claim must be supported by a retrieved chunk).

| Version | Change | hit@1 | hit@5 | Page MRR | Evidence MRR | Faithful |
|---|---|---|---|---|---|---|
| `baseline-v0` | PyMuPDF, vector search | 6/10 | 9/10 | 0.73 | 0.48 | 11/14 |
| `docling-v1` | Docling (equations to LaTeX) | 4/10 | 9/10 | 0.63 | 0.39 | 12/14 |
| `docling-clean-v2` | + text cleaning | 5/10 | 9/10 | 0.68 | 0.44 | 10/14 |
| `section-v3` | + section chunking | 5/10 | 9/10 | 0.61 | 0.48 | 10/14 |
| `hybrid-v4` | + hybrid retrieval | 5/10 | 10/10 | 0.70 | 0.60 | 9/14 |
| `tokens-hybrid-v5` | + chunks sized in tokens | 5/10 | 9/10 | 0.65 | 0.66 | not reviewed |
| `leadin-v6` | + equation kept with its lead-in (vector) | 4/10 | 9/10 | 0.55 | 0.42 | scored against gold labels |

Rows are not a straight line: `hybrid-v4` and `tokens-hybrid-v5` use hybrid retrieval, `leadin-v6` uses vector search, so compare it with `tokens-v5` (vector, evidence MRR 0.51) in [docs/results.md](docs/results.md).

**Takeaways**
- **A silent failure:** about a quarter of chunks exceeded the embedding model's 256-token window and were cut without warning. Sizing chunks in tokens fixed it.
- **Hybrid search is the best retrieval setup by evidence scoring** (MRR 0.60 against 0.48 for the baseline) at no meaningful latency cost (about 130 to 150 ms). By page scoring it only recovers to about the baseline.
- **Better retrieval did not make answers more faithful.** Under the strict re-review, faithfulness fell from 11/14 to 9/14 as retrieval improved; the answer model adds causal reasoning or wrong procedures no chunk states.
- **Generator side (14 questions, one judge):** a stricter prompt or a stronger model cut answers containing a forbidden claim from 5 to 6 down to 3 or fewer. A hybrid-retrieval gain was not established across three repeats, under either scoring below.

**Scoring correction (gold labels v3 → v4).** A hand review of the answers the judge marked as missing a claim found that three required claims asked for more than their questions did (q4, q5, q6) and that one reference passage was incomplete (q9). I fixed the labels and rescored. **No answer changed**, only the verdicts (checked for all 112 answers), so v4 is a fairer yardstick, not a better pipeline. Answers passing out of 14, original (v3) → corrected (v4); the repeat spread for terra + strict is 7 to 8 → 10 to 11 (vector) and 7 to 10 → 9 to 12 (hybrid):

| Generator | Prompt | Vector | Hybrid |
|---|---|---|---|
| gpt-5.4-mini | current | 5 → 5 | 5 → 6 |
| gpt-5.4-mini | strict | 8 → 9 | 7 → 8 |
| gpt-6.1-terra | current | 7 → 9 | 6 → 8 |
| gpt-6.1-terra | strict | 7 → 10 | 10 → 12 |

Every change and its reason: [eval/gold_changelog.md](eval/gold_changelog.md). The same side-by-side is on the dashboard.

Full analysis: [docs/results.md](docs/results.md). Lessons: [docs/lessons_learned.md](docs/lessons_learned.md). Pipeline and every command: [docs/pipeline.md](docs/pipeline.md). Raw reports: `runs/`.

## Limitations

- Only 10 answerable questions, so one rank change moves MRR by about 0.05. Treat differences as suggestive, not conclusive.
- Labels come from one person, and two papers only. The judge model was not calibrated against human labels.
- Gold-label wording was drafted with an AI assistant and checked by me; more in [docs/limitations.md](docs/limitations.md).

## Quick start

```powershell
pip install -r requirements.txt          # Docling is optional
python ingest.py                         # build the index from data/docs/Research Paper/
python run_eval.py --name my-run         # retrieval metrics (no API key needed)
```

LLM answers and gold scoring need `OPENAI_API_KEY`, `LLM_MODEL` and `JUDGE_MODEL`. The two papers used by the eval are included in `data/docs/Research Paper/` and remain the work of their authors; add your own PDFs there to use other documents.
