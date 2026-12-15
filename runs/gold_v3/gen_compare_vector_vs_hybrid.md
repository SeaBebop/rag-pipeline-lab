# Vector vs hybrid repeats of gpt-6.1-terra | strict prompt

| metric | vector (repeats) | vector median | hybrid (repeats) | hybrid median |
|---|---|---|---|---|
| answers passing | 7, 8, 8 | 8 | 10, 7, 10 | 10 |
| claim recall | 74%, 77%, 73% | 74% | 83%, 73%, 82% | 82% |
| forbidden-claim answers | 0, 0, 0 | 0 | 1, 0, 0 | 0 |
| full refusals on answerable | 2, 2, 2 | 2 | 1, 1, 2 | 1 |

Verdict per metric (ranges are min to max over the repeats):
- answers passing: vector 7 to 8, hybrid 7 to 10: medians differ by 2 but the ranges overlap: suggestive only
- claim recall: vector 73% to 77%, hybrid 73% to 83%: medians differ by 8% but the ranges overlap: suggestive only
