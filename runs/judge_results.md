# LLM judge vs hand review (judge: gpt-6-luna)

| run | answers | agree | judge says unfaithful | hand says unfaithful |
|---|---|---|---|---|
| baseline-v0 | 14 | 12/14 | 3 | 1 |
| docling-v1 | 14 | 13/14 | 2 | 1 |
| docling-clean-v2 | 14 | 11/14 | 4 | 1 |
| section-v3 | 14 | 10/14 | 4 | 0 |
| hybrid-v4 | 14 | 9/14 | 5 | 0 |
| tokens-v5 | 14 | 7/14 | 2 | 7 |

Overall agreement: 62/84.

## Disagreements

- **baseline-v0 q3**: you said y, judge said n. The sources establish that CV estimates the average more reliably specifically for the linear-model setting, but the answer states this without that qualification.
- **baseline-v0 q8**: you said y, judge said n. The sources do not say that the test-to-training-size ratio measures dependence or that it scales the naive variance estimate in the way described.
- **docling-v1 q5**: you said y, judge said n. The sources link dependence to the naive variance estimate being too small, but do not establish that dependence is why no unbiased single-run variance estimator exists.
- **docling-clean-v2 q1**: you said y, judge said n. The first claim states the result categorically for cross-validation, while the sources establish it specifically for ordinary least squares and the special case of linear regression.
- **docling-clean-v2 q6**: you said y, judge said n. It says to average the estimates to obtain the MSE, but the source says to take their difference after averaging across splits.
- **docling-clean-v2 q8**: you said y, judge said n. The sources do not support the claim that the correction uses the test-to-training-size ratio because of training-set overlap, or that it estimates the stated covariance structure.
- **section-v3 q5**: you said y, judge said n. The sources link dependence to the naïve variance estimate being too small, but do not say that dependence is the reason no unbiased estimator exists.
- **section-v3 q6**: you said y, judge said n. The sources do not specify that the two terms are a holdout-loss variability term and an inner-CV bias term, or that inner estimates are compared with outer holdout performance.
- **section-v3 q7**: you said y, judge said n. The sources do not say the sample-size difference requires rescaling by \((K-1)/K\); they only describe the nested fits and extra holdout data.
- **section-v3 q11**: you said y, judge said n. It says to test differences for each dataset/fold run, but source [3] says to average the cross-validation run differences within each dataset before testing across datasets.
- **hybrid-v4 q5**: you said y, judge said n. The sources state the no-unbiased-estimator result and separately describe dependence, but do not establish that dependence is why the result holds.
- **hybrid-v4 q6**: you said y, judge said n. The supplied excerpts do not state that the identity’s terms are variance and squared bias or specify the claimed quantities used to estimate them.
- **hybrid-v4 q7**: you said y, judge said n. The sources do not say the procedure requires a rescaling by \((K-1)/K\); they describe nested CV using extra holdout data to assess accuracy at the larger training size.
- **hybrid-v4 q8**: you said y, judge said n. The claim that a larger test-set ratio implies greater variance inflation is not stated in the sources.
- **hybrid-v4 q11**: you said y, judge said n. The sources recommend the signed-rank test for mean differences across multiple datasets, not for a comparison based on one dataset’s 5-fold scores.
- **tokens-v5 q1**: you said n, judge said y. Both claims are supported by the cited sources.
- **tokens-v5 q3**: you said n, judge said y. The distinction and the claim that CV estimates average error more reliably are supported by the sources.
- **tokens-v5 q5**: you said n, judge said y. The claims about dependence, the lack of an unbiased single-run variance estimator, and undersized naïve intervals are supported by [2] and [3].
- **tokens-v5 q7**: you said n, judge said y. All claims are supported by sources [1] and [4].
- **tokens-v5 q8**: you said n, judge said y. The sources discuss nested-CV MSE intervals and sample-size bias, but do not give the Nadeau–Bengio variance derivation or explain the test-to-training-size ratio.
- **tokens-v5 q9**: you said n, judge said y. The formulas and the stated limitations on assumptions are supported by the cited sources.
- **tokens-v5 q11**: you said y, judge said n. The sources recommend the signed-rank test on mean differences across multiple datasets, not a test of fold-wise differences from a single 5-fold cross-validation.
