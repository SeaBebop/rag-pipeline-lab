# Why are naive cross-validation confidence intervals too narrow?

Run: 2026-11-27 17:35:23

## Answer

Naive cross-validation confidence intervals are too narrow because the usual variance estimate is too small: each data point is used for both training and testing, which creates correlations among the fold-wise accuracy estimates, and the standard interval calculation does not account for that dependence [3][5].

## Settings

- k: 5
- chunk size / overlap: 1000 / 150 characters
- embedding model: all-MiniLM-L6-v2
- LLM: gpt-5.4-mini

## Retrieved chunks (lower distance = more similar)

### [1] Bates.pdf - page 1 (distance 0.412)

````text
for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small.or both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small. We introduce a nested cross-validation scheme to estimate this variance more accurately, and we show empirically that this modication leads to intervals with approximately correct coverage in many examples where traditional cross-validation intervals fail..1 Introduction

arXiv:2104.00673v4 [stat.ME] 18 Jul 2022
````

### [2] Bates.pdf - page 26 (distance 0.413)

````text
, the estimate is too small asymptotically (due to the middle term on the right-hand side of (14)). The standard error estimate  se

estimate (̂Err

(split) −ErrXY )2; see Proposition 3 in Appendix E. In Figure F.9, we verify with an experiment that the data splitting intervals do not have coverage approaching the nominal level, even as n and p grow. (Na¨ıve cross-validation has a similar miscoverage problem—see Figure F.7 and Figure F.8.) We emphasize, however, that the data splitting without replacement intervals have coverage much closer to the nominal level than cross-validation because they do not suer from the data re-use (i.e., correlation across folds) problem; see again Figure F.9 and Figure F.7. The fact that data splitting with retting produces intervals that are slightly too small is an interesting theoretical occurrence, but, based on our simulations, the magnitude of the bias is small enough that it is not a major worry in practice.
````

### [3] Bates.pdf - page 1 (distance 0.438)

````text
of the nal model than when estimating the average prediction error of models across many unseen data sets for the special case of linear regression.of the nal model than when estimating the average prediction error of models across many unseen data sets for the special case of linear regression. Turning to condence intervals for prediction error, we show that na¨ıve intervals based on CV can fail badly, giving coverage far below the nominal level; we provide a simple example soon in Section 1.1. The source of this behavior is the estimation of the variance used to compute the width of the interval: it does not account for the correlation between the error estimates in dierent folds, which arises because each data point is used for both training and testing. As a result, the estimate of variance is too small and the intervals are too narrow. To address this issue, we develop a modication of cross-validation, nested cross-validation (NCV), that achieves coverage near the nominal level, even in challenging cases where the usual cross-validation intervals have miscoverage rates two to three times larger than the nominal rate..
````

### [4] Bates.pdf - page 1 (distance 0.454)

````text
l level, even in challenging cases where the usual cross-validation intervals have miscoverage rates two to three times larger than the nominal rate..1.1 A simple illustration

As a motivating example where na¨ıve cross-validation condence intervals fail, we consider a sparse logistic regression model

P(Yi = 1 | Xi = xi) = 1 1 + exp{−x> i θ} i = 1, . . . , n, (1)

∗Depts. of Statistics and EECS, Univ. of California, Berkeley; stephenbates@berkeley.edu †Depts. of Statistics and Biomedical Data Science, Stanford Univ.; hastie@stanford.edu ‡Depts. of Biomedical Data Science and Statistics, Stanford Univ.; tibs@stanford.edu

1
````

### [5] Bates.pdf - page 1 (distance 0.456)

````text
Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, t to the training data. We prove that this is not the case for the linear model t by ordinary least squares; rather it estimates the average prediction error of models t on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow’s Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small.
````

## My review

- Expected page(s): not predicted
- Right page in top-k? (y/n): not predicted
- Faithful to sources? (y/n): y
- Citations support the claims? (y/n): y 
- Complete? (y/n): y
- Notes: All the chunks seem relevent. The answer was also correct. Parsing isnt correct as there are missing text or incorrect text such as t or Na¨ıve. Figures werent translated correctly. 

<details><summary>Full prompt sent to the LLM</summary>

````text
Answer the question using ONLY the numbered sources below.
Cite sources inline like [1] or [2]. If the sources do not contain the answer, say so.

Sources:
[1] (Bates.pdf, p.1)
for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small.or both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small. We introduce a nested cross-validation scheme to estimate this variance more accurately, and we show empirically that this modication leads to intervals with approximately correct coverage in many examples where traditional cross-validation intervals fail..1 Introduction

arXiv:2104.00673v4 [stat.ME] 18 Jul 2022

[2] (Bates.pdf, p.26)
, the estimate is too small asymptotically (due to the middle term on the right-hand side of (14)). The standard error estimate  se

estimate (̂Err

(split) −ErrXY )2; see Proposition 3 in Appendix E. In Figure F.9, we verify with an experiment that the data splitting intervals do not have coverage approaching the nominal level, even as n and p grow. (Na¨ıve cross-validation has a similar miscoverage problem—see Figure F.7 and Figure F.8.) We emphasize, however, that the data splitting without replacement intervals have coverage much closer to the nominal level than cross-validation because they do not suer from the data re-use (i.e., correlation across folds) problem; see again Figure F.9 and Figure F.7. The fact that data splitting with retting produces intervals that are slightly too small is an interesting theoretical occurrence, but, based on our simulations, the magnitude of the bias is small enough that it is not a major worry in practice.

[3] (Bates.pdf, p.1)
of the nal model than when estimating the average prediction error of models across many unseen data sets for the special case of linear regression.of the nal model than when estimating the average prediction error of models across many unseen data sets for the special case of linear regression. Turning to condence intervals for prediction error, we show that na¨ıve intervals based on CV can fail badly, giving coverage far below the nominal level; we provide a simple example soon in Section 1.1. The source of this behavior is the estimation of the variance used to compute the width of the interval: it does not account for the correlation between the error estimates in dierent folds, which arises because each data point is used for both training and testing. As a result, the estimate of variance is too small and the intervals are too narrow. To address this issue, we develop a modication of cross-validation, nested cross-validation (NCV), that achieves coverage near the nominal level, even in challenging cases where the usual cross-validation intervals have miscoverage rates two to three times larger than the nominal rate..

[4] (Bates.pdf, p.1)
l level, even in challenging cases where the usual cross-validation intervals have miscoverage rates two to three times larger than the nominal rate..1.1 A simple illustration

As a motivating example where na¨ıve cross-validation condence intervals fail, we consider a sparse logistic regression model

P(Yi = 1 | Xi = xi) = 1 1 + exp{−x> i θ} i = 1, . . . , n, (1)

∗Depts. of Statistics and EECS, Univ. of California, Berkeley; stephenbates@berkeley.edu †Depts. of Statistics and Biomedical Data Science, Stanford Univ.; hastie@stanford.edu ‡Depts. of Biomedical Data Science and Statistics, Stanford Univ.; tibs@stanford.edu

1

[5] (Bates.pdf, p.1)
Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, t to the training data. We prove that this is not the case for the linear model t by ordinary least squares; rather it estimates the average prediction error of models t on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow’s Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small.

Question: Why are naive cross-validation confidence intervals too narrow?
Answer:
````

</details>
