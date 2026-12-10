# rag-pipeline-lab

An evaluation-driven RAG (retrieval-augmented generation) lab over two research papers. Built from small modules, not a framework, so every pipeline change is measured before it is kept.

[Source code on GitHub](https://github.com/SeaBebop/rag-pipeline-lab) · **[Interactive dashboard](dashboard/)**: the results, the retrieved chunks and the answers, explorable in the browser (saved results, nothing recomputed)

## Highlights

- **Found and fixed a silent failure.** About a quarter of chunks exceeded the embedding model's 256-token window and were cut without warning. An audit found it; sizing chunks in model tokens fixed it.
- **Evaluation harness.** 14 hand-labeled questions, versioned runs, page-level and text-level retrieval metrics, and fixed gold labels (claims an answer must and must not make, tied to exact source phrases) with automatic scoring.
- **Predictions written before runs, failures reported.** A hybrid-retrieval gain did not reproduce across repeats, and the write-up says so.
- **Caught its own measurement errors** (page-label artefacts, refusal detection, gold-label bugs) and documented each fix.

**Headline (14 questions, one judge model, so indicative only):** a stricter answer prompt or a stronger model cut answers containing a forbidden claim from 5 to 6 down to 3 or fewer.

## Read

- [Results](results.md): every experiment, the tables, and the generator comparison
- [Lessons learned](lessons_learned.md): what the project taught me, with the evidence for each point
- [Limitations](limitations.md): what the numbers can and cannot support
- [Pipeline and run guide](pipeline.md): stages, commands and data

Built with an AI coding assistant; I designed the evaluation approach, confirmed the labels and reviewed the results.
