# Results log

One entry per experiment. Each change is evaluated on the same hand-labeled question set (`eval/questions.jsonl`). Raw reports are in [`runs/`](../runs).

## Summary

| Version | Change | hit@1 | hit@5 | MRR | Answer faithfulness | Report |
|---|---|---|---|---|---|---|
| `baseline-v0` | Starting pipeline: PyMuPDF, recursive chunking (1000/150), MiniLM embeddings | 6/10 | 9/10 | 0.73 | 13/14 | [eval_2026-11-27_195808](../runs/eval_2026-11-27_195808.md) |

## baseline-v0

What the baseline showed:

- **Math-heavy pages extract badly.** Equations come out garbled, and the LLM then answered unfaithfully (q6). The problem starts in extraction, not in the model.
- **One retrieval miss (q8):** the right page was not in the top 5. It is a candidate for query rewriting.
- **Right page, wrong rank (q3, q5, q7):** the right chunk was retrieved but not first. Cleaning and chunk boundaries are the likely levers.
- All refusals were correct (the model declined when the sources lacked the answer).
