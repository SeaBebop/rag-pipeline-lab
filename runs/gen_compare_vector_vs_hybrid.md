# Vector vs hybrid repeats of gpt-6.1-terra | strict prompt

| metric | vector (repeats) | vector median | hybrid (repeats) | hybrid median |
|---|---|---|---|---|
| answers passing | 10, 11, 10 | 10 | 12, 9, 11 | 11 |
| claim recall | 79%, 82%, 74% | 79% | 86%, 78%, 83% | 83% |
| forbidden-claim answers | 0, 0, 0 | 0 | 1, 0, 0 | 0 |
| full refusals on answerable | 2, 2, 2 | 2 | 1, 1, 2 | 1 |

Verdict per metric (ranges are min to max over the repeats):
- answers passing: vector 10 to 11, hybrid 9 to 12: no change beyond the spread
- claim recall: vector 74% to 82%, hybrid 78% to 86%: no change beyond the spread
