# Repeats of gpt-6.1-terra | strict prompt (retrieval: hybrid), 3 runs

| metric | per repeat | min | median | max |
|---|---|---|---|---|
| answers passing | 10, 7, 10 | 7 | 10 | 10 |
| claim recall | 83%, 73%, 82% | 73% | 82% | 83% |
| forbidden-claim answers | 1, 0, 0 | 0 | 0 | 1 |
| full refusals on answerable | 1, 1, 2 | 1 | 1 | 2 |

Criterion: the worst repeat must still beat the vector terra + strict cell (7/14 passing, 74% recall, 0 forbidden; forbidden may be at most 1 higher). **Not met: the hybrid gain is not established.**
