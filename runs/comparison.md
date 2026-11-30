# Experiment comparison

| run | extractor | chunk | hit@1 | hit@5 | MRR | P@5 | R@5 | lenient MRR | lenient P@5 | faithful |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline-v0 | pymupdf | page 1000/150 | 6/10 | 9/10 | 0.73 | 0.40 | 0.71 | 0.93 | 0.54 | 13/14 |
| docling-v1 | docling | page 1000/150 | 4/10 | 9/10 | 0.63 | 0.38 | 0.61 | 0.83 | 0.52 | 13/14 |
| docling-clean-v2 | docling | page 1000/150 | 5/10 | 9/10 | 0.68 | 0.40 | 0.73 | 0.88 | 0.50 | 13/14 |
| section-v3 | docling | section 1000/150 | 5/10 | 9/10 | 0.61 | 0.30 | 0.75 | 0.82 | 0.54 | 14/14 |

## First-hit rank per question (miss = expected page not retrieved)

| id | baseline-v0 | docling-v1 | docling-clean-v2 | section-v3 |
|---|---|---|---|---|
| q1 | 1 | 1 | 1 | 1 |
| q2 | 1 | 1 | 1 | 5 |
| q3 | 2 | 2 | 2 | 4 |
| q4 | 1 | 1 | 1 | 1 |
| q5 | 3 | 2 | 1 | 3 |
| q6 | 1 | 1 | 1 | 1 |
| q7 | 2 | 2 | 2 | 5 |
| q8 | miss | miss | miss | 1 |
| q9 | 1 | 2 | 2 | 1 |
| q11 | 1 | 3 | 3 | 7 |

## Retrieval failures in section-v3

- q2: poor_rank (rank 5)
- q3: poor_rank (rank 4)
- q5: poor_rank (rank 3)
- q7: poor_rank (rank 5)
- q11: poor_rank (rank 7)
