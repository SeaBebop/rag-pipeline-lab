# Experiment comparison

| run | extractor | chunk | hit@1 | hit@5 | MRR | P@5 | R@5 | faithful |
|---|---|---|---|---|---|---|---|---|
| baseline-v0 | pymupdf | 1000/150 | 6/10 | 9/10 | 0.73 | 0.40 | 0.71 | 13/14 |
| docling-v1 | docling | 1000/150 | 4/10 | 9/10 | 0.63 | 0.38 | 0.61 | 13/14 |
| docling-clean-v2 | docling | 1000/150 | 5/10 | 9/10 | 0.68 | 0.40 | 0.73 | 13/14 |

## First-hit rank per question (miss = expected page not retrieved)

| id | baseline-v0 | docling-v1 | docling-clean-v2 |
|---|---|---|---|
| q1 | 1 | 1 | 1 |
| q2 | 1 | 1 | 1 |
| q3 | 2 | 2 | 2 |
| q4 | 1 | 1 | 1 |
| q5 | 3 | 2 | 1 |
| q6 | 1 | 1 | 1 |
| q7 | 2 | 2 | 2 |
| q8 | miss | miss | miss |
| q9 | 1 | 2 | 2 |
| q11 | 1 | 3 | 3 |

## Retrieval failures in docling-clean-v2

- q3: poor_rank (rank 2)
- q7: poor_rank (rank 2)
- q8: retrieval_miss (rank none)
- q9: poor_rank (rank 2)
- q11: poor_rank (rank 3)
