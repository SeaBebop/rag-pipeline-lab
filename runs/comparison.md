# Experiment comparison

| run | extractor | chunk | hit@1 | hit@5 | MRR | P@5 | R@5 | faithful |
|---|---|---|---|---|---|---|---|---|
| docling-clean-v2 | docling | 1000/150 | 5/10 | 9/10 | 0.68 | 0.40 | 0.73 | - |

## First-hit rank per question (miss = expected page not retrieved)

| id | docling-clean-v2 |
|---|---|
| q1 | 1 |
| q2 | 1 |
| q3 | 2 |
| q4 | 1 |
| q5 | 1 |
| q6 | 1 |
| q7 | 2 |
| q8 | miss |
| q9 | 2 |
| q11 | 3 |

## Retrieval failures in docling-clean-v2

- q3: poor_rank (rank 2)
- q7: poor_rank (rank 2)
- q8: retrieval_miss (rank none)
- q9: poor_rank (rank 2)
- q11: poor_rank (rank 3)
