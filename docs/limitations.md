# Limitations

Read the results in [results.md](results.md) with these in mind.

- Only 10 answerable questions (14 in total), so one rank change moves MRR by about 0.05. Differences between versions are suggestive, not conclusive.
- Labels come from one person. The `supporting` page labels and the evidence fragments were written after seeing retrieval results and reviewing answers, so neither is a blind label. Page-based strict metrics and evidence metrics are reported side by side.
- Evidence matching counts a chunk only if it contains a fragment, so an answer split across two chunks can score as a miss (q3 is one such case in every version).
- Faithfulness is judged by one reviewer plus one LLM judge. The strict re-review covered only the 15 answers where they disagreed. The baseline was first reviewed on chunk displays truncated to 400 characters. See [results.md](results.md#faithfulness-re-review). The judge was never calibrated against human labels on the gold-label scoring.
- Two papers only, so results may not transfer to other documents.
- Docling extraction is slow on CPU (over 2 hours for both papers), so it is cached in `out/docling/`.
- The generator experiments use one judge model and gold labels whose wording was drafted with an AI assistant from the papers and corrected after reading failures (the exact confirming phrases were supplied and checked by me; three versions, all kept in `eval/`). Eight configurations were compared on 14 questions and only one was repeated, so a best cell appears by chance fairly often. `gpt-6.1-terra` rejects `temperature=0`, so its runs vary.
