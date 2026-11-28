# Why are naive cross-validation confidence intervals too narrow?

Run: 2026-11-27 18:17:10

## Answer

Naive cross-validation confidence intervals are too narrow because the variance estimate used to compute their width does not account for the correlation between error estimates across folds. This correlation arises since each data point is used for both training and testing, so the variance is underestimated and the intervals end up too narrow [1][3].

## Settings

- k: 5
- chunk size / overlap: 1000 / 150 characters
- embedding model: all-MiniLM-L6-v2
- LLM: gpt-5.4-mini

## Retrieved chunks (lower distance = more similar)

### [1] Bates.pdf - page 1 (distance 0.401)

````text
show that na¨ıve intervals based on CV can fail badly, giving coverage far below the nominal level; we provide a simple example soon in Section 1.1. The source of this behavior is the estimation of the variance used to compute the width of the interval: it does not account for the correlation between the error estimates in dierent folds, which arises because each data point is used for both training and testing. As a result, the estimate of variance is too small and the intervals are too narrow. To address this issue, we develop a modication of cross-validation, nested cross-validation (NCV), that achieves coverage near the nominal level, even in challenging cases where the usual cross-validation intervals have miscoverage rates two to three times larger than the nominal rate.

1.1 A simple illustration

As a motivating example where na¨ıve cross-validation condence intervals fail, we consider a sparse logistic regression model
````

### [2] Bates.pdf - page 26 (distance 0.418)

````text
Figure F.9, we verify with an experiment that the data splitting intervals do not have coverage approaching the nominal level, even as n and p grow. (Na¨ıve cross-validation has a similar miscoverage problem—see Figure F.7 and Figure F.8.) We emphasize, however, that the data splitting without replacement intervals have coverage much closer to the nominal level than cross-validation because they do not suer from the data re-use (i.e., correlation across folds) problem; see again Figure F.9 and Figure F.7. The fact that data splitting with retting produces intervals that are slightly too small is an interesting theoretical occurrence, but, based on our simulations, the magnitude of the bias is small enough that it is not a major worry in practice.
````

### [3] Bates.pdf - page 1 (distance 0.446)

````text
Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small. We introduce a nested cross-validation scheme to estimate this variance more accurately, and we show empirically that this modication leads to intervals with approximately correct coverage in many examples where traditional cross-validation intervals fail.

1 Introduction

arXiv:2104.00673v4 [stat.ME] 18 Jul 2022

When deploying a predictive model, it is important to understand its prediction accuracy on future test points, so both good point estimates and accurate condence intervals for prediction error are essential. Cross-validation (CV) is a widely-used approach for these two tasks, but in spite of its seeming simplicity, its operating properties remain opaque.
````

### [4] Bates.pdf - page 1 (distance 0.467)

````text
Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, t to the training data. We prove that this is not the case for the linear model t by ordinary least squares; rather it estimates the average prediction error of models t on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow’s Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level.
````

### [5] Bates.pdf - page 19 (distance 0.472)

````text
F.10. We look forward to future work explaining the behavior of cross-validation and other estimates of prediction error in these settings.

Second, we discussed inference for cross-validation, deriving an estimator for the MSE of the CV point estimate, nested CV. The nested CV scheme has consistently superior coverage compared to na¨ıve crossvalidation condence intervals, which makes it an appealing choice for providing condence intervals for prediction error. Nonetheless, we wish to be clear that nested CV is more computationally intensive than

19
````

## My review

- Expected page(s): page 1
- Right page in top-k? (y/n): y 
- Faithful to sources? (y/n): y
- Citations support the claims? (y/n): y 
- Complete? (y/n): y
- Notes: Parse is wrong and from what I can tell, no dups

<details><summary>Full prompt sent to the LLM</summary>

````text
Answer the question using ONLY the numbered sources below.
Cite sources inline like [1] or [2]. If the sources do not contain the answer, say so.

Sources:
[1] (Bates.pdf, p.1)
show that na¨ıve intervals based on CV can fail badly, giving coverage far below the nominal level; we provide a simple example soon in Section 1.1. The source of this behavior is the estimation of the variance used to compute the width of the interval: it does not account for the correlation between the error estimates in dierent folds, which arises because each data point is used for both training and testing. As a result, the estimate of variance is too small and the intervals are too narrow. To address this issue, we develop a modication of cross-validation, nested cross-validation (NCV), that achieves coverage near the nominal level, even in challenging cases where the usual cross-validation intervals have miscoverage rates two to three times larger than the nominal rate.

1.1 A simple illustration

As a motivating example where na¨ıve cross-validation condence intervals fail, we consider a sparse logistic regression model

[2] (Bates.pdf, p.26)
Figure F.9, we verify with an experiment that the data splitting intervals do not have coverage approaching the nominal level, even as n and p grow. (Na¨ıve cross-validation has a similar miscoverage problem—see Figure F.7 and Figure F.8.) We emphasize, however, that the data splitting without replacement intervals have coverage much closer to the nominal level than cross-validation because they do not suer from the data re-use (i.e., correlation across folds) problem; see again Figure F.9 and Figure F.7. The fact that data splitting with retting produces intervals that are slightly too small is an interesting theoretical occurrence, but, based on our simulations, the magnitude of the bias is small enough that it is not a major worry in practice.

[3] (Bates.pdf, p.1)
Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small. We introduce a nested cross-validation scheme to estimate this variance more accurately, and we show empirically that this modication leads to intervals with approximately correct coverage in many examples where traditional cross-validation intervals fail.

1 Introduction

arXiv:2104.00673v4 [stat.ME] 18 Jul 2022

When deploying a predictive model, it is important to understand its prediction accuracy on future test points, so both good point estimates and accurate condence intervals for prediction error are essential. Cross-validation (CV) is a widely-used approach for these two tasks, but in spite of its seeming simplicity, its operating properties remain opaque.

[4] (Bates.pdf, p.1)
Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, t to the training data. We prove that this is not the case for the linear model t by ordinary least squares; rather it estimates the average prediction error of models t on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow’s Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level.

[5] (Bates.pdf, p.19)
F.10. We look forward to future work explaining the behavior of cross-validation and other estimates of prediction error in these settings.

Second, we discussed inference for cross-validation, deriving an estimator for the MSE of the CV point estimate, nested CV. The nested CV scheme has consistently superior coverage compared to na¨ıve crossvalidation condence intervals, which makes it an appealing choice for providing condence intervals for prediction error. Nonetheless, we wish to be clear that nested CV is more computationally intensive than

19

Question: Why are naive cross-validation confidence intervals too narrow?
Answer:
````

</details>
