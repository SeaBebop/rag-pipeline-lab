# Experiment comparison

| run | extractor | chunk | retrieval | hit@1 | hit@5 | MRR | P@5 | R@5 |         lenient MRR | lenient P@5 | faithful (original) | faithful (strict re-review) | hard errors | retr. ms (median) | gen s (median) | tokens/query |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline-v0 | pymupdf | page 1000/150 | vector | 6/10 | 9/10 | 0.73 | 0.40 | 0.71 | 0.93 | 0.54 | 13/14 | 11/14 | 2 | - | - | - |
| docling-v1 | docling | page 1000/150 | vector | 4/10 | 9/10 | 0.63 | 0.38 | 0.61 | 0.83 | 0.52 | 13/14 | 12/14 | 1 | - | - | - |
| docling-clean-v2 | docling | page 1000/150 | vector | 5/10 | 9/10 | 0.68 | 0.40 | 0.73 | 0.88 | 0.50 | 13/14 | 10/14 | 3 | - | - | - |
| section-v3 | docling | section 1000/150 | vector | 5/10 | 9/10 | 0.61 | 0.30 | 0.75 | 0.82 | 0.54 | 14/14 | 10/14 | 2 | - | - | - |
| hybrid-v4 | docling | section 1000/150 | hybrid | 5/10 | 10/10 | 0.70 | 0.38 | 0.76 | 0.87 | 0.60 | 14/14 | 9/14 | 2 | 128 | 1.6 | 1232 |
| section-v3b | docling | section 1000/150 | vector | 5/10 | 9/10 | 0.61 | 0.30 | 0.75 | 0.82 | 0.54 | - | - | - | 171 | - | - |
| hybrid-v4b | docling | section 1000/150 | hybrid | 5/10 | 10/10 | 0.70 | 0.38 | 0.76 | 0.87 | 0.60 | - | - | - | 147 | - | - |
| tokens-v5 | docling | section_tokens 256/0 | vector | 4/10 | 9/10 | 0.54 | 0.34 | 0.66 | 0.71 | 0.48 | 7/14 | 7/14 | 2 | 126 | 1.7 | 1168 |
| tokens-hybrid-v5 | docling | section_tokens 256/0 | hybrid | 5/10 | 9/10 | 0.65 | 0.42 | 0.67 | 0.83 | 0.60 | - | - | - | 154 | - | - |
| leadin-v6 | docling | section_tokens 256/0 | vector | 4/10 | 9/10 | 0.55 | 0.34 | 0.66 | 0.69 | 0.48 | - | - | - | 157 | - | - |

## Evidence-based retrieval (answer fragments from the paper found in retrieved chunks)

Scored by text, so it does not depend on page numbers or chunk size. Coverage = share of a question's fragments found in the top 5.

| run | hit@1 | hit@3 | hit@5 | MRR | coverage@5 | avg chunk chars (top 5) |
|---|---|---|---|---|---|---|
| baseline-v0 | 3/10 | 6/10 | 8/10 | 0.48 | 0.57 | 830 |
| docling-v1 | 2/10 | 5/10 | 6/10 | 0.39 | 0.34 | 828 |
| docling-clean-v2 | 3/10 | 5/10 | 7/10 | 0.44 | 0.47 | 837 |
| section-v3 | 4/10 | 4/10 | 7/10 | 0.48 | 0.48 | 732 |
| hybrid-v4 | 4/10 | 9/10 | 9/10 | 0.60 | 0.64 | 784 |
| section-v3b | 4/10 | 4/10 | 7/10 | 0.48 | 0.48 | 777 |
| hybrid-v4b | 4/10 | 9/10 | 9/10 | 0.60 | 0.64 | 784 |
| tokens-v5 | 4/10 | 5/10 | 7/10 | 0.51 | 0.55 | 795 |
| tokens-hybrid-v5 | 5/10 | 8/10 | 10/10 | 0.66 | 0.78 | 817 |
| leadin-v6 | 3/10 | 5/10 | 7/10 | 0.42 | 0.55 | 783 |

Evidence first-hit rank per question (miss = no fragment in the top 10):

| id | baseline-v0 | docling-v1 | docling-clean-v2 | section-v3 | hybrid-v4 | section-v3b | hybrid-v4b | tokens-v5 | tokens-hybrid-v5 | leadin-v6 |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 | 1 | 1 | 1 | 1 | 2 | 1 | 2 | 1 | 1 | 1 |
| q2 | 5 | miss | miss | 5 | 3 | 5 | 3 | 5 | 3 | 5 |
| q3 | miss | miss | miss | miss | miss | miss | miss | 7 | 4 | miss |
| q4 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| q5 | 3 | 6 | 5 | 4 | 1 | 4 | 1 | 3 | 1 | 3 |
| q6 | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| q7 | 2 | 2 | 2 | 5 | 2 | 5 | 2 | 4 | 3 | 5 |
| q8 | miss | miss | miss | miss | 3 | miss | 3 | miss | 2 | miss |
| q9 | 1 | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 3 |
| q11 | 4 | 5 | 5 | 7 | 3 | 7 | 3 | 6 | 5 | 6 |

## First-hit rank per question (miss = expected page not retrieved)

| id | baseline-v0 | docling-v1 | docling-clean-v2 | section-v3 | hybrid-v4 | section-v3b | hybrid-v4b | tokens-v5 | tokens-hybrid-v5 | leadin-v6 |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 | 1 | 1 | 1 | 1 | 2 | 1 | 2 | 1 | 1 | 1 |
| q2 | 1 | 1 | 1 | 5 | 3 | 5 | 3 | 5 | 3 | 5 |
| q3 | 2 | 2 | 2 | 4 | 3 | 4 | 3 | 5 | 3 | 1 |
| q4 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| q5 | 3 | 2 | 1 | 3 | 1 | 3 | 1 | 2 | 1 | 2 |
| q6 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| q7 | 2 | 2 | 2 | 5 | 2 | 5 | 2 | 4 | 3 | 5 |
| q8 | miss | miss | miss | 1 | 1 | 1 | 1 | miss | miss | miss |
| q9 | 1 | 2 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 3 |
| q11 | 1 | 3 | 3 | 7 | 3 | 7 | 3 | 4 | 2 | 4 |

## Retrieval failures in leadin-v6

- q2: poor_rank (rank 5)
- q5: poor_rank (rank 2)
- q7: poor_rank (rank 5)
- q8: retrieval_miss (rank none)
- q9: poor_rank (rank 3)
- q11: poor_rank (rank 4)
