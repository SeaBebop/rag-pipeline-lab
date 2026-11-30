# Judge disagreements: my review sheet

Judge: gpt-6-luna. 15 answers where the judge said unfaithful and my original mark was faithful.
Your original "My review" lines in the run reports are not changed. Fill in the blanks under each case.

**Rule to apply:** for each claim in the answer, point at a chunk that supports it. If you can't, or you need outside
knowledge to connect them, it's unfaithful. Narrow findings stated more broadly also count as unfaithful.

Verdict values: `y` = faithful, `n` = unfaithful, `keep` = I stay with my original mark. Cases are ordered by priority.

| # | run | question | my original | judge | my new verdict |
|---|---|---|---|---|---|
| 1 | docling-clean-v2 | q6 | y | n | |
| 2 | section-v3 | q11 | y | n | |
| 3 | hybrid-v4 | q6 | y | n | |
| 4 | hybrid-v4 | q7 | y | n | |
| 5 | section-v3 | q7 | y | n | |
| 6 | section-v3 | q6 | y | n | |
| 7 | baseline-v0 | q3 | y | n | |
| 8 | baseline-v0 | q8 | y | n | |
| 9 | docling-clean-v2 | q1 | y | n | |
| 10 | docling-clean-v2 | q8 | y | n | |
| 11 | docling-v1 | q5 | y | n | |
| 12 | hybrid-v4 | q11 | y | n | |
| 13 | hybrid-v4 | q5 | y | n | |
| 14 | hybrid-v4 | q8 | y | n | |
| 15 | section-v3 | q5 | y | n | |

## 1. docling-clean-v2 q6

Report: `runs/eval_2026-11-29_142205.md`

**Question:** How does nested cross-validation estimate the MSE of the ordinary cross-validation estimator? Explain the holdout MSE identity and why the two terms are estimated separately.

**Answer given:**

> Nested cross-validation estimates the MSE of the ordinary cross-validation estimator by repeatedly splitting the data into a training set and a fresh holdout set, then using the training set to compute an inner cross-validation estimate of prediction error and the holdout set to assess how far that estimate is from performance on unseen data [1][5].
>
> The key idea is the holdout MSE identity: the MSE of an error estimator can be decomposed into two parts by adding and subtracting the true prediction error for the training sample, \(Err_{\tilde X \tilde Y}\), inside the squared error term. This yields two components, labeled (a) and (b), with the cross-term vanishing under a nested conditional expectation argument [5]. Because of this decomposition, the MSE can be estimated by estimating the two terms separately rather than trying to estimate the full squared error directly [1][5].
>
> In practice, nested CV does this as follows:
> 1. Split the data into an inner-training portion and an outer holdout portion.
> 2. Run ordinary cross-validation on the inner-training portion to get \(\widehat{Err}_{\tilde X \tilde Y}\).
> 3. Use the outer holdout points to compute their average loss \(\bar e^{(out)}\).
> 4. Estimate term (a) with \((\widehat{Err}_{\tilde X \tilde Y} - \bar e^{(out)})^2\).
> 5. Estimate term (b) with the empirical variance of the outer holdout losses divided by the holdout size.
> 6. Repeat over many random splits and average the estimates to obtain \(\widehat{MSE}^{(NCV)}\) [5][2].
>
> The two terms are estimated separately because they represent different sources of variability: term (a) measures the discrepancy between the inner CV estimate and the outer holdout performance, while term (b) accounts for the sampling variability of the holdout losses themselves. Estimating them separately makes each component accessible from the data and allows their combination to form an estimate of the MSE [5][1].

**Judge's reason:** It says to average the estimates to obtain the MSE, but the source says to take their difference after averaging across splits.

**My original mark:** faithful = y. **My original note:** **[1] Bates.pdf p.13 (distance 0.314)**

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.13**

````text
from the computations already carried out to estimate the MSE (Section 4.3.3).

## 4.3 A nested CV estimate of MSE

## 4.3.1 A holdout MSE identity

We now give a generic decomposition of the mean-squared error of an estimate of prediction error, which will enable use to estimate MSEK,n. Consider a single split of the data into a training set and holdout set, i.e., we partition I = {1, . . . , n} into I(train) and I(out) calling the training set ( ˜X, ˜ Y ). Using only ( ˜X, ˜ Y ), we use our fitting procedure to obtain estimated parameters ˆ θ(train) = A( ˜X, ˜ Y ), and further assume we have some estimate of ̂ Err ˜X ˜ Y of the prediction error Err ˜X ˜ Y defined in (13). Here, ̂ Err ˜X ˜ Y is any estimator of Err ˜X ˜ Y based only on ( ˜X, ˜ Y ), such as cross-validation using only ( ˜X, ˜ Y ). Let {e(out) i }i∈I(out) be the losses of the fitted model ˆ f(·, ˆ θ(train) ) on the holdout set, and let ¯ e(out) be their average. The MSE of ̂ Err ˜X ˜ Y can be written as follows:
````

**[2] Bates.pdf p.14**

````text
Figure 8: Visualization of nested CV. Using only the folds on left of the vertical line, we perform the usual cross-validation by holding out one fold at a time (the dark grey fold) and then fitting on the remaining folds (the light grey folds). The fresh holdout points (the blue fold) are never used in the inner CV step.


## 4.3.2 The MSE estimator

Building from Lemma 3, we now turn to our proposed estimate of MSE, the heart of this section. We follow the estimation strategy described above, using (K - 1)-fold CV as the estimator ̂ Err ˜X ˜ Y . This gives an estimate of (a) and (b), and hence an estimate for the MSE, as described above. We also get a point estimate of error by taking the empirical mean of ̂ Err ˜X ˜ Y across the many splits. See Figure 8 for a visualization of the nested CV sample splitting, and see Algorithm 1 for a detailed description. We denote the resulting estimate of mean squared error by ̂ MSE(NCV) and the point estimate for prediction error ̂ Err(NCV) .
````

**[3] Bates.pdf p.15**

````text
error estimate and MSE estimate procedure inner crossval(X, Y, {I1, . . . , IK-1}) fl inner cross-validation subroutine e(in) ← [] for k ∈ {1, . . . , K - 1} do ˆ θ ← A fl(Xi, Yi)i∈I1∪···∪IK-1\Ik fl e(temp) ← fl`( ˆ f(Xi, ˆ θ), Yi)i∈Ik e(in) ← append(e(in) , e(temp) ) return: e(in) Output: nested crossval(X, Y )
```
````

**[4] Bates.pdf p.12**

````text
estimating the mean-squared error (MSE) of cross-validation:

Definition 2. For a sample of size n split into K folds, the cross-validation MSE is

$$M S E _ { K , n } \colon = \mathbb { E } \left [ \left ( \widehat { E } r ^ { ( C V ) } - E r r _ { X Y } \right ) ^ { 2 } \right ] .$$

In particular, we define MSE with respect to ErrXY and thus will calibrate our test intervals to cover the quantity ErrXY . At this point, the reader should wonder why we define the MSE with respect to ErrXY in view of the results from Section 3 that show that ̂ Err(CV) is a more precise estimate of Err than of ErrXY , and we will next discuss this issue carefully.
````

**[5] Bates.pdf p.13**

````text
follows from adding and subtracting Err ˜X ˜ Y within term (a) then showing the cross-term is zero with a nested conditional expectation argument.

This identity is of interest, since both (a) and (b) can be estimated from the data, which leads to an estimate of the MSE term. Specifically, we propose the following estimation strategy:

1. Repeatedly split the data into I(train) and I(out), and for each split, do the following:
2. (i) Apply cross-validation to I(train) to obtain ̂ Err ˜X ˜ Y and use I(out) to obtain ¯ e(out) , and then estimate (a) with (̂ Err ˜X ˜ Y - ¯ e(out) )2 .
3. (ii) Estimate (b) with empirical variance of {ei}i∈I(out) divided by the size of I(out).
2. Average together estimates of (a) and (b) across all random splits and take their difference as in (11) to obtain an estimate of MSE.
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*I agree, I  focused too much on the correctness of the concept* 

---

## 2. section-v3 q11

Report: `runs/eval_2026-11-29_191008.md`

**Question:** I'm comparing two machine learning algorithms using 5-fold cross-validation. Algorithm A has an average accuracy of 92%, while Algorithm B has 90%. Can I conclude that Algorithm A is statistically significantly better based on the fold-wise accuracy scores? How should I account for uncertainty in this comparison?

**Answer given:**

> Not from the average accuracies alone. The sources say that for comparing classifiers with cross-validation, you should first compute the mean difference in accuracy for each dataset/fold run, and then apply a statistical test to those differences; the usual NHST approach is to test whether the classifiers differ significantly, often with a signed-rank test in this setting [3]. They also note that fold accuracies are correlated, so the usual variance estimate is too small, and a nested cross-validation scheme can be used to estimate variance more accurately and get intervals with approximately correct coverage [2].  
>
> So, based only on “92% vs 90%,” you cannot conclude statistical significance; you need the fold-wise results and an appropriate uncertainty estimate/test [3][2].

**Judge's reason:** It says to test differences for each dataset/fold run, but source [3] says to average the cross-validation run differences within each dataset before testing across datasets.

**My original mark:** faithful = y. **My original note:** strong rebuttal

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.26**

````text
k-fold cross-validation results for each dataset and returns as output a statistical decision about which classifier is better in all the datasets. The usual NHST procedure that is employed for performing such analysis has two steps: (1) compute the mean difference of accuracy for each dataset ¯xi; (2) perform a NHST to establish if the two classifiers have different performance or not based on these mean differences of accuracy. This discards two pieces of information: the correlation ρ and sample standard deviation ˆσi in each dataset. The standard deviation is informative about the accuracy of ¯xi as an estimator of µi. The standard deviation can largely vary across data sets, as a result of each data set having its own size and complexity.
````

**[2] Bates.pdf p.1**

````text
both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small. We introduce a nested cross-validation scheme to estimate this variance more accurately, and we show empirically that this modification leads to intervals with approximately correct coverage in many examples where traditional cross-validation intervals fail.
````

**[3] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.18**

````text
## 4.1 The frequentist approach

There is no direct NHST able to perform such statistical comparison, i.e., one that takes as inputs the m runs of the k-fold cross-validation differences of accuracy for each dataset and returns as output a statistical decision about which classifier is better in all the datasets. The usual NHST procedure that is employed for performing such an analysis has two steps:

1. compute the mean difference of accuracy for each dataset (averaging the differences of accuracies obtained in the m runs of the k-fold cross-validation);

2. perform a NHST to establish if the two classifiers have different performance or not based on these mean differences of accuracy.

For our case study, nbc vs. aode, the mean differences of accuracy in each dataset computed from Table 1 are shown in Table 7. We denote these measures generically with z = {z1, . . . , zq} (in our case q = 54). The recommended NHST for this task is the signedrank test (Demˇsar, 2006).
````

**[4] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.2**

````text
## 2. Frequentist analysis of experimental results

Why do we need to go beyond the frequentist analysis of experimental results? To answer this question, we will focus on a practical case: the comparison of the accuracy of classifiers on different datasets. We initially consider two classifiers: naive Bayes (nbc) and averaged one-dependence estimator (aode). A description of these algorithms with exhaustive references is given in the book by Witten et al. (2011). Assume that our aim is to compare nbc versus aode. These are the steps we must follow:

1. choose a comparison metric;
2. select a group of datasets to evaluate the algorithms;
3. perform m runs of k-fold cross-validation for each classifier on each dataset.

We have performed these steps in WEKA, choosing accuracy as metric, on a collection of 54 data sets downloaded from the the WEKA website1 and with 10 runs of 10-fold cross-validation. Table 1 reports the accuracies obtained on each dataset by each classifier.
````

**[5] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.2**

````text
outperform the other approaches." This is wrong. The stated 90% confidence level is not the probability of one classifier outperforming another. The NHST computes the probability of getting the observed (or a larger) difference between classifiers if the null hypothesis of equivalence was true, which is not the probability of one classifier being more accurate than another, given the observed empirical results. Another common problem is that the claimed statistical significance might have no practical impact. Indeed, the common usage of NHST relies on the wrong assumptions that the p-value is a reasonable proxy for the probability of the null hypothesis and that statistical significance implies practical significance.
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The earlier answer said to test per-fold differences with a signed-rank test. The paper's signed-rank test is for comparing classifiers across multiple datasets, after averaging differences within each dataset.* 

---

## 3. hybrid-v4 q6

Report: `runs/eval_2026-11-29_194722.md`

**Question:** How does nested cross-validation estimate the MSE of the ordinary cross-validation estimator? Explain the holdout MSE identity and why the two terms are estimated separately.

**Answer given:**

> Nested cross-validation estimates the MSE of the ordinary cross-validation estimator by using an outer holdout split to assess how well an inner cross-validation estimate predicts the true prediction error. The key result is that the MSE of a prediction-error estimator can be decomposed into two parts via the holdout MSE identity: one term for the variance of the estimator and one term for the squared bias of the estimator relative to the true error [1]. Nested CV estimates these two components separately by repeatedly splitting the data, fitting the model on the inner training set, and using the outer holdout set to evaluate the resulting losses [1][3].
>
> More specifically, the paper says nested CV uses \((K-1)\)-fold CV as the estimator of prediction error on the inner training data, and then uses the outer split to estimate the MSE of that CV estimate [3]. The reason the two terms are estimated separately is that the holdout MSE identity expresses MSE as a sum of a variability term and a squared-bias term, and each depends on different quantities: the variability comes from the losses on the holdout set, while the bias term depends on the difference between the average holdout loss and the estimated prediction error [1]. Nested CV therefore uses the extra holdout data to estimate how accurate the inner CV estimate is, rather than just estimating prediction error itself [4][5].

**Judge's reason:** The supplied excerpts do not state that the identity’s terms are variance and squared bias or specify the claimed quantities used to estimate them.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.13**

````text
## 4.3.1 A holdout MSE identity

We now give a generic decomposition of the mean-squared error of an estimate of prediction error, which will enable use to estimate MSEK,n. Consider a single split of the data into a training set and holdout set, i.e., we partition I = {1, . . . , n} into I(train) and I(out) calling the training set ( ˜X, ˜ Y ). Using only ( ˜X, ˜ Y ), we use our fitting procedure to obtain estimated parameters ˆ θ(train) = A( ˜X, ˜ Y ), and further assume we have some estimate of ̂ Err ˜X ˜ Y of the prediction error Err ˜X ˜ Y defined in (13). Here, ̂ Err ˜X ˜ Y is any estimator of Err ˜X ˜ Y based only on ( ˜X, ˜ Y ), such as cross-validation using only ( ˜X, ˜ Y ). Let {e(out) i }i∈I(out) be the losses of the fitted model ˆ f(·, ˆ θ(train) ) on the holdout set, and let ¯ e(out) be their average. The MSE of ̂ Err ˜X ˜ Y can be written as follows:

Lemma 3 (Holdout MSE identity). In the setting above
````

**[2] Bates.pdf p.11**

````text
## 4 Confidence intervals with nested cross-validation

In this section, we develop an estimator for the MSE of the cross-validation point estimate. Our ultimate goal is then to use the estimated MSE to give confidence intervals for prediction error with approximately valid coverage.
````

**[3] Bates.pdf p.14**

````text
## 4.3.2 The MSE estimator

Building from Lemma 3, we now turn to our proposed estimate of MSE, the heart of this section. We follow the estimation strategy described above, using (K - 1)-fold CV as the estimator ̂ Err ˜X ˜ Y . This gives an estimate of (a) and (b), and hence an estimate for the MSE, as described above. We also get a point estimate of error by taking the empirical mean of ̂ Err ˜X ˜ Y across the many splits. See Figure 8 for a visualization of the nested CV sample splitting, and see Algorithm 1 for a detailed description. We denote the resulting estimate of mean squared error by ̂ MSE(NCV) and the point estimate for prediction error ̂ Err(NCV) .

In view of Lemme 3, we see that the estimator ̂ MSE(NCV) is targeting the MSE of ̂ Err(CV) as an estimate of ErrXY , as we record formally next.

Theorem 3 (Estimand of nested CV). For a nested CV with a sample of size n,
````

**[4] Bates.pdf p.15**

````text
Remark 4 (The sample size difference and the target of inference.). Note that the estimator ̂ Err(NCV) uses models fit on with n(K - 2)/K data points, whereas the target of inference in Theorem 3, MSEK-1,n′ , is defined with respect to the prediction accuracy of a model fit with n(K - 1)/K points. How can the former be used to estimate the latter? The answer is that the nested CV procedure relies also on fits of size n(K -1)/K, see the definition of ˆ θ in the "nested crossval" subroutine of Algorithm 1. Nested CV compares the predicted accuracy on the models from n(K-2)/K data points to the estimated accuracy of the models with n(K-1)/K data points, using the extra holdout data to asses this accuracy.
````

**[5] Bates.pdf p.14**

````text
$$\mathbb { E } \left [ \widehat { M S E } ^ { ( N C V ) } \right ] = M S E _ { K - 1 , n ^ { \prime } } ,$$

where n′ = n(K - 1)/K.

This result shows that ̂ MSE(NCV) obtained by nested CV is estimating the MSE of (K - 1)-fold crossvalidation on a sample of size n(K - 1)/K. Since nested CV uses an inner loop with samples of size n(K - 1)/K, we recommend re-scaling to obtain an estimate for a sample of size n by instead taking ̂ MSE = (K - 1)/K · ̂ MSE(NCV) (although this re-scaled version is not guaranteed to be exactly unbiased for MSEK,n). As a minor detail, in practice we also restrict fl̂ MSE to fall between fl se (the estimated standard error if one had n independent points) and √K · fl se (the estimated standard error if one had only n/K independent points). This is a minor implementation detail prevents implausible values of ̂ MSE from arising. After adjusting the point estimate ̂ Err(NCV) with a bias correction discussed next, we form our final confidence intervals as in (10).
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The answer said the MSE is a sum of a variance term and a squared-bias term. That's wrong. Lemma 3 says MSE = (a) − (b), a difference, and neither term is labeled variance or squared bias. Okay I see that my issue is that I focus too much on 1 truth rather and assume the rest is right.* 

---

## 4. hybrid-v4 q7

Report: `runs/eval_2026-11-29_194722.md`

**Question:** What does Theorem 3 establish about the estimand of nested cross-validation, and why does the authors' proposed procedure require a rescaling by \((K-1)/K\)?

**Answer given:**

> Theorem 3 establishes that nested cross-validation targets the mean squared error of the cross-validation error estimator, i.e. \( \widehat{\mathrm{MSE}}(\mathrm{NCV}) \) is estimating the MSE of \( \widehat{\mathrm{Err}}(\mathrm{CV}) \) as an estimator of \( \mathrm{Err}_{XY} \) [2]. More specifically, the nested CV procedure compares the prediction accuracy of models fit on \(n(K-2)/K\) data points to the accuracy of models fit on \(n(K-1)/K\) data points, using extra holdout data to estimate the latter [1].
>
> The rescaling by \((K-1)/K\) is needed because the inner CV error estimate is computed using models trained on only \(n(K-2)/K\) observations, while the target estimand in Theorem 3 is defined for models trained on \(n(K-1)/K\) observations [1]. So the procedure must adjust for this sample-size mismatch to align the estimated error with the intended target [1].

**Judge's reason:** The sources do not say the procedure requires a rescaling by \((K-1)/K\); they describe nested CV using extra holdout data to assess accuracy at the larger training size.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.15**

````text
Remark 4 (The sample size difference and the target of inference.). Note that the estimator ̂ Err(NCV) uses models fit on with n(K - 2)/K data points, whereas the target of inference in Theorem 3, MSEK-1,n′ , is defined with respect to the prediction accuracy of a model fit with n(K - 1)/K points. How can the former be used to estimate the latter? The answer is that the nested CV procedure relies also on fits of size n(K -1)/K, see the definition of ˆ θ in the "nested crossval" subroutine of Algorithm 1. Nested CV compares the predicted accuracy on the models from n(K-2)/K data points to the estimated accuracy of the models with n(K-1)/K data points, using the extra holdout data to asses this accuracy.
````

**[2] Bates.pdf p.14**

````text
## 4.3.2 The MSE estimator

Building from Lemma 3, we now turn to our proposed estimate of MSE, the heart of this section. We follow the estimation strategy described above, using (K - 1)-fold CV as the estimator ̂ Err ˜X ˜ Y . This gives an estimate of (a) and (b), and hence an estimate for the MSE, as described above. We also get a point estimate of error by taking the empirical mean of ̂ Err ˜X ˜ Y across the many splits. See Figure 8 for a visualization of the nested CV sample splitting, and see Algorithm 1 for a detailed description. We denote the resulting estimate of mean squared error by ̂ MSE(NCV) and the point estimate for prediction error ̂ Err(NCV) .

In view of Lemme 3, we see that the estimator ̂ MSE(NCV) is targeting the MSE of ̂ Err(CV) as an estimate of ErrXY , as we record formally next.

Theorem 3 (Estimand of nested CV). For a nested CV with a sample of size n,
````

**[3] Bates.pdf p.8**

````text
The asymptotic theory perfectly predicts the experimental results presented in Figure 5; we see that even for moderate sample size, the scalings is exactly as anticipated. The main conclusion is that for a linearly invariant estimate of prediction error that has precision 1/√n, our results show that asymptotically one has lower estimation error when estimating Err compared to ErrXY . Similarly, the correlation between a linearly invariant estimate and ErrXY goes to zero. These theoretical predictions are also corroborated by the experimental results presented in Figure F.6. Thus, cross-validation is estimating the average error Err more so than the specific error ErrXY .

Remark 2. Note that the results in this section apply both to K-fold cross-validation with fixed K, and leaveone-out cross validation where K = n. Formally, the results require only that one is using some sequence of linearly invariant estimators.
````

**[4] Bates.pdf p.42**

````text
## I Connection with results about the k-fold test error

Another estimand considered in the cross-validation literature is the k-fold test error: the average accuracy of the k submodels fit during cross-validation (e.g., Bayle et al., 2020). Formally, this quantity is defined as

$$E r r _ { k \text {fold} } = \frac { 1 } { K } \sum _ { k = 1 } ^ { K } \mathbb { E } \left [ \ell ( \hat { f } ( X _ { n + 1 } , \hat { \theta } ^ { ( - k ) } ) , Y _ { n + 1 } ) \, | \, ( X , Y ) \right ] ,$$

where the expectation is over a fresh test point (Xn+1, Yn+1) ∼ P with the training data held fixed. This quantity has earned recognition because of its technical properties. For example, Bayle et al. (2020) prove a far-reaching central limit theorem for (̂ Err(CV) - Errk-fold). (Note that the expected value of this quantity is zero. One might say that ̂ Err(CV) is unbiased for Errk-fold, with the tacit understanding that the latter quantity is random.)
````

**[5] Bates.pdf p.15**

````text
error estimate and MSE estimate procedure inner crossval(X, Y, {I1, . . . , IK-1}) fl inner cross-validation subroutine e(in) ← [] for k ∈ {1, . . . , K - 1} do ˆ θ ← A fl(Xi, Yi)i∈I1∪···∪IK-1\Ik fl e(temp) ← fl`( ˆ f(Xi, ˆ θ), Yi)i∈Ik e(in) ← append(e(in) , e(temp) ) return: e(in) Output: nested crossval(X, Y )
```
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The judge said the answer presented the (K−1)/K rescaling as a required fix for a sample-size mismatch, and that the sources don't say the procedure requires it. Okay I think the problem could be the questions are complex and I don't have a professional to confirm the statements but I see how I can improve here. Its a similar issue as before where I saw a truth or two and ignored the rest.* 

---

## 5. section-v3 q7

Report: `runs/eval_2026-11-29_191008.md`

**Question:** What does Theorem 3 establish about the estimand of nested cross-validation, and why does the authors' proposed procedure require a rescaling by \((K-1)/K\)?

**Answer given:**

> Theorem 3 establishes that nested cross-validation targets the MSE of the cross-validation point estimate as an estimator of the prediction error \(Err_{XY}\) [5]. In other words, \(\widehat{MSE}(\mathrm{NCV})\) is aimed at estimating the MSE of \(\widehat{Err}(\mathrm{CV})\) for \(Err_{XY}\) [5].
>
> The need for the \((K-1)/K\) rescaling comes from the fact that the nested CV procedure uses models fit on different sample sizes: the estimator \(\widehat{Err}(\mathrm{NCV})\) uses models fit on \(n(K-2)/K\) points, while the target in Theorem 3 is defined for a model fit on \(n(K-1)/K\) points [1]. Nested CV addresses this by also fitting models on \(n(K-1)/K\) points and using extra holdout data to assess their accuracy, so the comparison requires adjusting for this sample-size difference via the \((K-1)/K\) factor [1].

**Judge's reason:** The sources do not say the sample-size difference requires rescaling by \((K-1)/K\); they only describe the nested fits and extra holdout data.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.15**

````text
Remark 4 (The sample size difference and the target of inference.). Note that the estimator ̂ Err(NCV) uses models fit on with n(K - 2)/K data points, whereas the target of inference in Theorem 3, MSEK-1,n′ , is defined with respect to the prediction accuracy of a model fit with n(K - 1)/K points. How can the former be used to estimate the latter? The answer is that the nested CV procedure relies also on fits of size n(K -1)/K, see the definition of ˆ θ in the "nested crossval" subroutine of Algorithm 1. Nested CV compares the predicted accuracy on the models from n(K-2)/K data points to the estimated accuracy of the models with n(K-1)/K data points, using the extra holdout data to asses this accuracy.
````

**[2] Bates.pdf p.8**

````text
The asymptotic theory perfectly predicts the experimental results presented in Figure 5; we see that even for moderate sample size, the scalings is exactly as anticipated. The main conclusion is that for a linearly invariant estimate of prediction error that has precision 1/√n, our results show that asymptotically one has lower estimation error when estimating Err compared to ErrXY . Similarly, the correlation between a linearly invariant estimate and ErrXY goes to zero. These theoretical predictions are also corroborated by the experimental results presented in Figure F.6. Thus, cross-validation is estimating the average error Err more so than the specific error ErrXY .

Remark 2. Note that the results in this section apply both to K-fold cross-validation with fixed K, and leaveone-out cross validation where K = n. Formally, the results require only that one is using some sequence of linearly invariant estimators.
````

**[3] Bates.pdf p.11**

````text
## 4 Confidence intervals with nested cross-validation

In this section, we develop an estimator for the MSE of the cross-validation point estimate. Our ultimate goal is then to use the estimated MSE to give confidence intervals for prediction error with approximately valid coverage.
````

**[4] Bates.pdf p.15**

````text
## 4.3.3 Estimation of bias

The nested CV computations also yield a convenient estimate of the bias of the NCV point estimate of error, ̂ Err(NCV) . They key idea is that nested CV considers both models fit with n(K - 2)/K data points and with n(K - 1)/K data points, and comparing their these models gives an estimate of bias; see Appendix C. This aspect of nested CV is not critical-the MSE estimation above is the core of our proposal.
````

**[5] Bates.pdf p.14**

````text
## 4.3.2 The MSE estimator

Building from Lemma 3, we now turn to our proposed estimate of MSE, the heart of this section. We follow the estimation strategy described above, using (K - 1)-fold CV as the estimator ̂ Err ˜X ˜ Y . This gives an estimate of (a) and (b), and hence an estimate for the MSE, as described above. We also get a point estimate of error by taking the empirical mean of ̂ Err ˜X ˜ Y across the many splits. See Figure 8 for a visualization of the nested CV sample splitting, and see Algorithm 1 for a detailed description. We denote the resulting estimate of mean squared error by ̂ MSE(NCV) and the point estimate for prediction error ̂ Err(NCV) .

In view of Lemme 3, we see that the estimator ̂ MSE(NCV) is targeting the MSE of ̂ Err(CV) as an estimate of ErrXY , as we record formally next.

Theorem 3 (Estimand of nested CV). For a nested CV with a sample of size n,
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*It says the rescaling is required by the sample-size difference. The paper gives it as a recommendation for targeting the full sample n. It doesn't say the method fails without it. Hmmm does this mean baseline was actually stronger than the future ones? Also why does the agents keep overstepping and saying things without confirmation? This isnt a chunk issue? Is there a way to effect confidence? Or have the agent cross exam themselves? Or is this the quality of the agent?* 

---

## 6. section-v3 q6

Report: `runs/eval_2026-11-29_191008.md`

**Question:** How does nested cross-validation estimate the MSE of the ordinary cross-validation estimator? Explain the holdout MSE identity and why the two terms are estimated separately.

**Answer given:**

> Nested cross-validation estimates the MSE of the ordinary cross-validation estimator by using an outer train/holdout split and then applying cross-validation only inside the outer training set. The goal is to estimate the MSE of the CV point estimate of prediction error, and the paper says this is the “heart” of the section on the MSE estimator [3].  
>
> The key idea comes from the **holdout MSE identity**: for a single split into training and holdout sets, the MSE of an estimator of prediction error can be decomposed into two parts, corresponding to the variability of the estimator and its bias relative to the true prediction error [1]. In this setup, the fitted model is trained on the training set, and the holdout losses are computed on the holdout set; their average is the holdout estimate of error [1]. The identity shows that the MSE can be written in terms of quantities based on the training data and the holdout losses [1].  
>
> Nested CV uses this decomposition by estimating the two terms separately:  
> 1. **The variability term** is estimated from the holdout losses across outer splits.  
> 2. **The bias term** is estimated by using an inner \((K-1)\)-fold CV procedure on the outer training set to get an estimate of prediction error for that split [3].  
>
> So, nested CV repeatedly creates outer splits, computes an inner CV estimate on the training portion, and compares it to the outer holdout performance. Averaging over many such splits gives the nested CV MSE estimate \(\hat{\mathrm{MSE}}_{\mathrm{NCV}}\), while averaging the inner CV estimates gives the nested CV point estimate \(\hat{\mathrm{Err}}_{\mathrm{NCV}}\) [3].  
>
> The reason the two terms are estimated separately is that the MSE decomposition separates the error into distinct components, and each component depends on different data summaries: one on the holdout losses and one on the inner CV estimate from the training set [1][3].

**Judge's reason:** The sources do not specify that the two terms are a holdout-loss variability term and an inner-CV bias term, or that inner estimates are compared with outer holdout performance.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.13**

````text
## 4.3.1 A holdout MSE identity

We now give a generic decomposition of the mean-squared error of an estimate of prediction error, which will enable use to estimate MSEK,n. Consider a single split of the data into a training set and holdout set, i.e., we partition I = {1, . . . , n} into I(train) and I(out) calling the training set ( ˜X, ˜ Y ). Using only ( ˜X, ˜ Y ), we use our fitting procedure to obtain estimated parameters ˆ θ(train) = A( ˜X, ˜ Y ), and further assume we have some estimate of ̂ Err ˜X ˜ Y of the prediction error Err ˜X ˜ Y defined in (13). Here, ̂ Err ˜X ˜ Y is any estimator of Err ˜X ˜ Y based only on ( ˜X, ˜ Y ), such as cross-validation using only ( ˜X, ˜ Y ). Let {e(out) i }i∈I(out) be the losses of the fitted model ˆ f(·, ˆ θ(train) ) on the holdout set, and let ¯ e(out) be their average. The MSE of ̂ Err ˜X ˜ Y can be written as follows:

Lemma 3 (Holdout MSE identity). In the setting above
````

**[2] Bates.pdf p.11**

````text
## 4 Confidence intervals with nested cross-validation

In this section, we develop an estimator for the MSE of the cross-validation point estimate. Our ultimate goal is then to use the estimated MSE to give confidence intervals for prediction error with approximately valid coverage.
````

**[3] Bates.pdf p.14**

````text
## 4.3.2 The MSE estimator

Building from Lemma 3, we now turn to our proposed estimate of MSE, the heart of this section. We follow the estimation strategy described above, using (K - 1)-fold CV as the estimator ̂ Err ˜X ˜ Y . This gives an estimate of (a) and (b), and hence an estimate for the MSE, as described above. We also get a point estimate of error by taking the empirical mean of ̂ Err ˜X ˜ Y across the many splits. See Figure 8 for a visualization of the nested CV sample splitting, and see Algorithm 1 for a detailed description. We denote the resulting estimate of mean squared error by ̂ MSE(NCV) and the point estimate for prediction error ̂ Err(NCV) .

In view of Lemme 3, we see that the estimator ̂ MSE(NCV) is targeting the MSE of ̂ Err(CV) as an estimate of ErrXY , as we record formally next.

Theorem 3 (Estimand of nested CV). For a nested CV with a sample of size n,
````

**[4] Bates.pdf p.13**

````text
## 4.3 A nested CV estimate of MSE
````

**[5] Bates.pdf p.15**

````text
error estimate and MSE estimate procedure inner crossval(X, Y, {I1, . . . , IK-1}) fl inner cross-validation subroutine e(in) ← [] for k ∈ {1, . . . , K - 1} do ˆ θ ← A fl(Xi, Yi)i∈I1∪···∪IK-1\Ik fl e(temp) ← fl`( ˆ f(Xi, ˆ θ), Yi)i∈Ik e(in) ← append(e(in) , e(temp) ) return: e(in) Output: nested crossval(X, Y )
```
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The answer treats the MSE decomposition as a bias-variance split, meaning the error of the estimator is partly random noise and partly systematic. But the paper's identity isn't that. It says the MSE of the CV estimate equals one expected squared gap minus another expected quantity, because the holdout average is a noisy stand-in for the true training-sample error. Hmmmm is the agent using outside knowledge for help after a certain distance threshold? If so why?* 

---

## 7. baseline-v0 q3

Report: `runs/eval_2026-11-27_195808.md`

**Question:** What is the difference between the prediction error of a specific fitted model (\(\mathrm{Err}_{XY}\)) and the average prediction error across possible training datasets (\(\mathrm{Err}\))? Which one does cross-validation estimate more reliably?

**Answer given:**

> \(\mathrm{Err}_{XY}\) is the prediction error of the model fit on the specific training data \((X,Y)\), while \(\mathrm{Err}\) is the average prediction error over many possible training datasets drawn from the same population [2][5]. Cross-validation estimates the average prediction error more reliably than the error of the specific fitted model \(\mathrm{Err}_{XY}\) [1][4][5].

**Judge's reason:** The sources establish that CV estimates the average more reliably specifically for the linear-model setting, but the answer states this without that qualification.

**My original mark:** faithful = y. **My original note:** this is clear and correct. interestingly enough it was able to match the math symbols too. once again it used a page that is outside the answer but it seems to be to confirm a concept rather then to derail. unsure if this is good or bad since it seems to use it to make sense out of the answer.

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.1**

````text
Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, t to the training data. We prove that this is not the case for the linear model t by ordinary least squares; rather it estimates the average prediction error of models t on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow’s Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level.
````

**[2] Bates.pdf p.5**

````text
Err ErrXY

ErrX

instance-specic error average over X,Y

average over Y

Figure 2: Possible targets of inference for cross-validation. Here, (X, Y ) is the training data and ErrXY is the average error of the model t on (X, Y ) on a test data set of innite size. From left to right, the random variables above are a constant, a function of X only, and a function of (X, Y ).

3 What prediction error are we estimating?

We next discuss targets of inference when assessing prediction accuracy. We discuss both Err and ErrXY , and also introduce an intermediate quantity ErrX that explains the connection between these two. While cross-validation is our focus, our results hold identically for other estimates of prediction error: covariance penalties (Section 3.5), data splitting (Section 3.4), and bootstrap (Appendix A).

3.1 ErrX: a dierent target of inference
````

**[3] Bates.pdf p.7**

````text
Remark 1. Theorem 1 can be restated in an evocative way. Suppose we have two data sets (X, Y ) and (X, Y ′) that share the same feature matrix X. Let ErrXY and ErrXY ′ be the true errors of the model t with these two data sets, respectively. Next, suppose we perform cross-validation on (X, Y ) to get an estimatê ErrXY and do the same on (X, Y ′) to get an estimatê ErrXY ′. Then, (5) is equivalent to

.



 d=



ErrXY ,̂ ErrXY

ErrXY ,̂ ErrXY ′

This means that for the purpose of estimating ErrXY , we have no reason to prefer using the cross-validation estimate with (X, Y ) to using the cross-validation estimate with a dierent data set (X, Y ′), even though we wish to estimate the error of the model t on (X, Y ).

3.2 Relationship with average error
````

**[4] Bates.pdf p.1**

````text
Cross-validation (CV) is a widely-used approach for these two tasks, but in spite of its seeming simplicity, its operating properties remain opaque. Considering rst estimation, it turns out be challenging to precisely state the estimand corresponding to the cross-validation point estimate. In this work, we show that the the estimand of CV is not the accuracy of the model t on the data at hand, but is instead the average accuracy over many hypothetical data sets. Specically, we show that the CV estimate of error has larger mean squared error (MSE) when estimating the prediction error of the nal model than when estimating the average prediction error of models across many unseen data sets for the special case of linear regression. Turning to condence intervals for prediction error, we show that na¨ıve intervals based on CV can fail badly, giving coverage far below the nominal level; we provide a simple example soon in Section 1.1.
````

**[5] Bates.pdf p.7**

````text
with a dierent data set (X, Y ′), even though we wish to estimate the error of the model t on (X, Y ).

3.2 Relationship with average error

The results of the previous section suggest that ErrX is a more natural target of inference than ErrXY . Next, we examine the relationship between Err and ErrX, showing that ErrX is close to Err, in that the variance of ErrX (which has mean Err) is small compared with the variance of ErrXY (which also has mean Err). Combined with the results of the previous section, this gives a formal statement that cross-validation is a better estimator for Err than for ErrXY .

To make this precise, consider the conditional variance decomposition of the variance of ErrXY ,

. (6)

+ var(ErrX)    var due to X

var(ErrXY ) = EX [var(ErrXY | X)]    var due to Y | X

To quantify the relative contribution of the two terms in the right-hand side of (6), we will use a proportional asymptotic limit, where

n > p, n, p →∞, n/p →λ > 1. (7)
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*This one im very mixed in and wanted to do keep but the chunks doesnt prove it. The proof is actually on the appendix. But none of the chunk is there. admittedly both the supporting and evidence given doesnt say that either so it should be a n. Either way, if thats the case how did the agent get the answer perfectly without using the appendix or have the chunks given?* 

---

## 8. baseline-v0 q8

Report: `runs/eval_2026-11-27_195808.md`

**Question:** How is the Nadeau–Bengio corrected variance estimator derived, and why does it use the ratio of test-set size to training-set size?

**Answer given:**

> The sources say the Nadeau–Bengio correction comes from the dependence induced by cross-validation: each observation is used for both training and testing, so the fold errors are not independent [1]. Bates et al. note that the covariance matrix of the fold errors can be summarized by three quantities, including within-fold and between-fold covariances, and that this structure leads to a formula for the variance of the average CV error [1].  
>
> The corrected variance estimator is therefore derived by estimating that variance under the dependence structure rather than treating fold errors as independent [1]. The ratio of test-set size to training-set size appears because the amount of dependence between training and test errors depends on how much data is held out versus used for fitting; the correction scales the naive variance estimate to reflect the smaller test set and larger training set in each fold [1].  
>
> The provided sources do not give the full derivation formula for the Nadeau–Bengio estimator itself, only this dependence-based motivation and variance structure [1].

**Judge's reason:** The sources do not say that the test-to-training-size ratio measures dependence or that it scales the naive variance estimate in the way described.

**My original mark:** faithful = y. **My original note:** it was clear that it doesnt give all the requirements to answer the question but all the retrivals seem to be for bates and not ben. it was still able to use good sources to answer half the question that is expected to be answered but the sourced used was unexpected. not sure why ben wasnt used however. the sourced used for page 11 bates was definitely good enough. im just not sure if it cut early or if this is a shorten chunk.

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.11**

````text
less information than an independent sample since each point is used for both training and testing, which induces dependence among these terms.

In particular, the covariance matrix of the errors e1, . . . , en has the block structure shown in Figure 7. As such, it is parameterized by only three numbers: a1 := var(e1), a2 := cov(ei, ej) for i, j in the same fold, and a3 := cov(ei, ej) for i, j in dierent folds (Bengio and Grandvalet, 2004). It is easy to see that the variance of ¯e is

var(¯e) = 1

na1 + n/K −1

n a2 + n −n/K

n a3;

11
````

**[2] Bates.pdf p.12**

````text
We turn to details of our proposed procedure next.

an estimator that empirically estimates the variance of̂ Err

4.2 Our target of inference

In this section, our primary goal will be to give condence intervals for test accuracy by estimating the mean-squared error (MSE) of cross-validation:

Denition 2. For a sample of size n split into K folds, the cross-validation MSE is

Err

. (9)

MSEK,n := E

(CV) −ErrXY

̂

2

In particular, we dene MSE with respect to ErrXY and thus will calibrate our test intervals to cover the quantity ErrXY . At this point, the reader should wonder why we dene the MSE with respect to ErrXY in

(CV) is a more precise estimate of Err than of ErrXY , and we will next discuss this issue carefully.

view of the results from Section 3 that show that̂ Err
````

**[3] Bates.pdf p.9**

````text
where K = n. Formally, the results require only that one is using some sequence of linearly invariant estimators.

3.3 The bias of cross-validation

Up until this point, we have not explicitly mentioned the bias in the CV point estimatê Err that comes from the dierence in sample size. That is,̂ Err uses models of size n(K−1)/K, whereas Err and ErrXY are dened for models t on data of size n, so E[̂Err] is typically smaller than Err = E[ErrXY ]. We now pause for a few remarks about this bias. First, notice that Corollary 3 sidesteps the bias issue by considering dierences between two mean squared error quantities. The bias is important, however, if we wish to understand absolute quantities such as E[(̂Err −Err)2]. To this end, the bias exhibits dierent behavior in dierent regimes1:
````

**[4] Bates.pdf p.3**

````text
theoretical results establish the asymptotic normality of the CV estimate in more general cases (Austern and Zhou, 2020; Bayle et al., 2020). The former considers the average prediction error across training sets (similar to our goal herein), and introduces an asymptotically valid estimate of the standard error; see Appendix F.9 for an experiment with this estimator. The latter estimates a dierent estimand: the average prediction error of the models t on the subsamples, and introduces a valid estimate of standard error for this quantity. We explain this estimand and the proposed standard error estimator in more detail in Appendix I. Both use arguments relying on notions of algorithmic stability (Kumar et al., 2013; Kale et al., 2011; Celisse and Guedj, 2016).
````

**[5] Bates.pdf p.25**

````text
(13)

ˆf(Xn+1, ˆθ(train)), Yn+1

We dene ˜ X = (Xi)i∈I(train) and ˜Y = (Yi)i∈I(train). Then̂ Err

Err ˜ X ˜Y := E

[





]

| ( ˜ X, ˜Y )

where the expectation is only over a fresh test point (Xn+1, Yn+1). The advantage of this approach is that one can accurately estimate the prediction error and provide valid inference. A rst disadvantage is the prediction error and standard error estimates are valid for the model trained only on the subset I(train). Secondly, the estimates of prediction error have reduced precision because they rely only on the subset I(out). Thus, condence intervals for prediction error may be much wider than those from CV. We conrm this in experiments in Section 5.

B.2 Data splitting with retting

A slightly dierent form of data splitting is also commonly used, which we will refer to as data splitting

with retting. In this approach, one follows the same steps as above to obtain the estimator̂ Err
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*Ohhh this is a big miss actually.The correction is from Nadeau and Bengio (2003), presented in Benavoli et al. (1606.04316), not Bates et al.* 

---

## 9. docling-clean-v2 q1

Report: `runs/eval_2026-11-29_142205.md`

**Question:** What are the two main problems with using standard cross-validation to estimate prediction error and construct confidence intervals?

**Answer given:**

> The two main problems are:
>
> 1. **Cross-validation does not estimate the prediction error of the final model fit on the observed data**; instead, it estimates the average prediction error of models fit on other unseen training sets from the same population [1][3].  
> 2. **Standard cross-validation confidence intervals can have much too low coverage** because the usual variance estimate is too small due to dependence among fold errors, since each data point is used for both training and testing [2][5].

**Judge's reason:** The first claim states the result categorically for cross-validation, while the sources establish it specifically for ordinary least squares and the special case of linear regression.

**My original mark:** faithful = y. **My original note:** good,noticed the chunks are alot cleaner

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.1**

````text
## Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

## Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, fit to the training data. We prove that this is not the case for the linear model fit by ordinary least squares; rather it estimates the average prediction error of models fit on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow's Cp. Next, the standard confidence intervals for prediction error derived from cross-validation may have coverage far below the desired level.
````

**[2] Bates.pdf p.1**

````text
Cp. Next, the standard confidence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small. We introduce a nested cross-validation scheme to estimate this variance more accurately, and we show empirically that this modification leads to intervals with approximately correct coverage in many examples where traditional cross-validation intervals fail.

## 1 Introduction

When deploying a predictive model, it is important to understand its prediction accuracy on future test points, so both good point estimates and accurate confidence intervals for prediction error are essential. Cross-validation (CV) is a widely-used approach for these two tasks, but in spite of its seeming simplicity, its operating properties remain opaque.
````

**[3] Bates.pdf p.1**

````text
Cross-validation (CV) is a widely-used approach for these two tasks, but in spite of its seeming simplicity, its operating properties remain opaque. Considering first estimation, it turns out be challenging to precisely state the estimand corresponding to the cross-validation point estimate. In this work, we show that the the estimand of CV is not the accuracy of the model fit on the data at hand, but is instead the average accuracy over many hypothetical data sets. Specifically, we show that the CV estimate of error has larger mean squared error (MSE) when estimating the prediction error of the final model than when estimating the average prediction error of models across many unseen data sets for the special case of linear regression. Turning to confidence intervals for prediction error, we show that naïve intervals based on CV can fail badly, giving coverage far below the nominal level; we provide a simple example soon in Section 1.1.
````

**[4] Bates.pdf p.2**

````text
1. The intervals need to be made larger by a factor of about 1.6 to obtain coverage at the desired level in this case.

## 1.2 Related work

Cross-validation is used ubiquitously to estimate the prediction error of a model (Allen, 1974; Geisser, 1975; Stone, 1977). The enduring popularity of CV is due to the fact that it is a conceptually simple improvement over a one-time train-test split (Blum et al., 1999). CV is part of a broader landscape of resampling techniques to estimate prediction error, with bootstrap-based techniques as the most common alternative (Efron, 1983, 1986; Efron and Tibshirani, 1997, 1993). The other main category of prediction error estimates are based on analytic adjustments such as Mallow's Cp (Mallows, 1973), AIC (Akaike, 1974), BIC (Schwarz, 1978), and general covariance penalties (Stein, 1981; Efron, 2004). The present work is primarily concerned with CV, but also addresses the properties of bootstrap, data splitting and covariance penalty methods.
````

**[5] Bates.pdf p.11**

````text
the estimated MSE to give confidence intervals for prediction error with approximately valid coverage.

## 4.1 Dependence structure of CV errors

Before developing our estimator for the cross-validation MSE, we pause here to build up intuition for why the naïve CV confidence intervals for prediction error can fail, as seen previously in our example in Section 1.1. The naïve CV intervals are too small, on average, because the true sampling variance of ̂ Err(CV) is larger than the naïve estimate fl se would suggest. In particular, this estimate of the variance of the CV point estimate assumes that the observed errors e1, . . . , en are independent. This is not true-the observed errors have less information than an independent sample since each point is used for both training and testing, which induces dependence among these terms.
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The first point is right but isn't faithful. The paper doesnt treat it as a fact.* 

---

## 10. docling-clean-v2 q8

Report: `runs/eval_2026-11-29_142205.md`

**Question:** How is the Nadeau–Bengio corrected variance estimator derived, and why does it use the ratio of test-set size to training-set size?

**Answer given:**

> The sources say the Nadeau–Bengio correction comes from accounting for the dependence among cross-validation errors: each observation is used for both training and testing, so the error terms have a block covariance structure with three variance/covariance components, and the variance of the mean error can be written in terms of those components [1]. The corrected variance estimator is therefore derived by estimating this dependence structure rather than treating fold errors as independent [1].
>
> It uses the ratio of test-set size to training-set size because the amount of dependence between fold estimates is driven by how much the training sets overlap relative to the size of the held-out test sets. In the nested-CV discussion, the relevant sample-size mismatch is explicitly between models fit on smaller training sets and the full-sample target, and the correction is based on the sample-size relationship between the two regimes [5]. However, the sources provided do not give the exact Nadeau–Bengio formula or a direct derivation of the specific ratio term, only the general variance-dependence motivation [1].

**Judge's reason:** The sources do not support the claim that the correction uses the test-to-training-size ratio because of training-set overlap, or that it estimates the stated covariance structure.

**My original mark:** faithful = y. **My original note:** still uses bates. interestingly enough the distance is high for all of them. i wonder if ben would be lower but its fine for now

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.11**

````text
less information than an independent sample since each point is used for both training and testing, which induces dependence among these terms.

In particular, the covariance matrix of the errors e1, . . . , en has the block structure shown in Figure 7. As such, it is parameterized by only three numbers: a1 := var(e1), a2 := cov(ei, ej) for i, j in the same fold, and a3 := cov(ei, ej) for i, j in different folds (Bengio and Grandvalet, 2004). It is easy to see that the variance of ¯ e is

$$v a _ { \tilde { e } } = \frac { 1 } { n } a _ { 1 } + \frac { n / K - 1 } { n } a _ { 2 } + \frac { n - n / K } { n } a _ { 3 } ;$$
````

**[2] Bates.pdf p.13**

````text
$$\left ( \widehat { \text {Err} } ^ { ( N C V ) } - \widehat { \text {bias} } - z _ { 1 - \alpha / 2 } \cdot \sqrt { \widehat { \text {MSE} } } , \quad \widehat { \text {Err} } ^ { ( N C V ) } - \widehat { \text {bias} } + z _ { 1 - \alpha / 2 } \cdot \sqrt { \widehat { \text {MSE} } } \right ) .$$

Above, ̂ Err(NCV) is similar to the CV estimate of error except across many random splits, and ̂ MSE is our estimator for MSE-the heart of this section. In addition, we allow for the possibility of correcting for the sample size bias with an estimator ̂ bias; we use one that arises naturally from the computations already carried out to estimate the MSE (Section 4.3.3).

## 4.3 A nested CV estimate of MSE

## 4.3.1 A holdout MSE identity
````

**[3] Bates.pdf p.7**

````text
= \Theta ( 1 / n )$$

$$v a r ( E r r _ { X } ) = \mathbb { E } ( E r r _ { X } - E r r ) ^ { 2 } = \Theta ( 1 / n ^ { 2 } ) ,$$

and

as n, p → ∞.

We summarize the asymptotic relationship among the various estimands in Figure 4. We see that the randomness caused by Y given X is of a larger order than that due to the randomness in X. This explains why in Figure 3, the coverage and MSE of cross-validation is similar when estimating either Err or ErrX, but is significantly different when estimating ErrXY . As a result, ErrX and ErrXY are asymptotically uncorrelated, and moreover, combining this with Theorem 1 shows that ̂ Err(CV) is asymptotically uncorrelated with ErrXY , as stated next.

Corollary 2. In the setting of Theorem 2,

$$c o r ( E r r _ { X Y } , E r r _ { X } ) \to 0 \ \ a s \ n , p \to \infty .$$

Moreover, for any linearly invariant estimator ̂ Err (such as ̂ Err(CV) using OLS as the fitting algorithm),
````

**[4] Bates.pdf p.9**

````text
Remark 2. Note that the results in this section apply both to K-fold cross-validation with fixed K, and leaveone-out cross validation where K = n. Formally, the results require only that one is using some sequence of linearly invariant estimators.

## 3.3 The bias of cross-validation

Up until this point, we have not explicitly mentioned the bias in the CV point estimate ̂ Err that comes from the difference in sample size. That is, ̂ Err uses models of size n(K -1)/K, whereas Err and ErrXY are defined for models fit on data of size n, so E[̂ Err] is typically smaller than Err = E[ErrXY ]. We now pause for a few remarks about this bias. First, notice that Corollary 3 sidesteps the bias issue by considering differences between two mean squared error quantities. The bias is important, however, if we wish to understand absolute quantities such as E[(̂ Err - Err)2 ]. To this end, the bias exhibits different behavior in different regimes1 :

- The parametric regime.
````

**[5] Bates.pdf p.26**

````text
## C Bias estimation

The NCV estimate of prediction error is unbiased for Err for the procedure with a reduced sample size of n(K - 2)/K, but this will be typically be slightly biased upwards for Err with the full sample size. This discrepancy can be estimated by running both the usual K-fold CV and nested CV. An unbiased estimated for the difference in Err at a sample of size n(K - 2)/K (the sample size used in nested CV) to a sample of size n(K - 1)/K (the sample size used in standard CV) is

$$\widehat { E r r } ^ { ( N C V ) } - \widehat { E r r } ^ { ( C V ) } .$$

Now, since we expect that prediction error scales as a + b/n in n for some unknown constants a and b (the parametric rate), an estimator for the difference in in Err at a sample of size n to Err at a sample of size n(K - 2)/K (the sample size of each model used in nested CV) is then:
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*Source is wrong. This is something I need to think on fixing, this is a pattern that question 8 keeps citing bates instead of the the right source.* 

---

## 11. docling-v1 q5

Report: `runs/eval_2026-11-28_213641.md`

**Question:** Why does the paper state that there is no unbiased estimator of the variance of the cross-validation estimate based on a single run of cross-validation? What implication does this have for estimating confidence intervals?

**Answer given:**

> The paper says there is no unbiased estimator of the variance of the cross-validation estimate from a single run because the fold errors are not independent: each observation is used in both training and testing, which induces dependence among the CV errors, so the usual naive variance estimate is biased downward [2]. More generally, the paper notes that “no unbiased estimator of the variance of k-fold cross-validation” exists [5].
>
> The implication is that standard confidence intervals built from the naive CV variance estimate can be too narrow and have coverage far below the nominal level [2][4]. The paper therefore motivates using an estimated MSE designed to give confidence intervals with approximately valid coverage [2].

**Judge's reason:** The sources link dependence to the naive variance estimate being too small, but do not establish that dependence is why no unbiased single-run variance estimator exists.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.9**

````text
Remark 2. Note that the results in this section apply both to K-fold cross-validation with xed K, and leaveone-out cross validation where K = n. Formally, the results require only that one is using some sequence of linearly invariant estimators.

## 3.3 The bias of cross-validation

Up until this point, we have not explicitly mentioned the bias in the CV point estimate ̂ Err that comes from the dierence in sample size. That is, ̂ Err uses models of size n(K -1)/K, whereas Err and ErrXY are dened for models t on data of size n, so E[̂ Err] is typically smaller than Err = E[ErrXY ]. We now pause for a few remarks about this bias. First, notice that Corollary 3 sidesteps the bias issue by considering dierences between two mean squared error quantities. The bias is important, however, if we wish to understand absolute quantities such as E[(̂ Err - Err)2 ]. To this end, the bias exhibits dierent behavior in dierent regimes1 :

- The parametric regime.
````

**[2] Bates.pdf p.11**

````text
use the estimated MSE to give condence intervals for prediction error with approximately valid coverage.

## 4.1 Dependence structure of CV errors

Before developing our estimator for the cross-validation MSE, we pause here to build up intuition for why the na¨ıve CV condence intervals for prediction error can fail, as seen previously in our example in Section 1.1. The na¨ıve CV intervals are too small, on average, because the true sampling variance of ̂ Err(CV) is larger than the na¨ıve estimate  se would suggest. In particular, this estimate of the variance of the CV point estimate assumes that the observed errors e1, . . . , en are independent. This is not true-the observed errors have less information than an independent sample since each point is used for both training and testing, which induces dependence among these terms.
````

**[3] Bates.pdf p.32**

````text
{var} ( E r r _ { X } ) \cdot \text {var} ( E r r _ { \bar { X } } ) } = O ( n ^ { - 2 } ) ,$$

where in the last equality we applied Theorem 2.

## F Further simulation results

## F.1 The bias of CV in the proportional asymptotic regime.

In the setting of Figure 5, we report on the variance and bias squared of cross-validation in Figure F.1. We nd that for the values of n we consider, the variance is much larger than the bias. We see, however, that for larger n, the constant bias would overtake the variance as the leading issue. (One way to address this issue is to have the number of folds grow appropriately.)

## F.2 Compute times

In Table F.5, we report on the runtime of CV and NCV for our experiments.

## F.3 Additional details on experiments from Section 5

This section reports additional results from the set of experiments in Section 5.

## F.4 Number of folds
````

**[4] Bates.pdf p.1**

````text
## Cross-validation: what does it estimate and how well does it do it?

Stephen Bates∗, Trevor Hastie†, and Robert Tibshirani‡

July 19, 2022

## Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, t to the training data. We prove that this is not the case for the linear model t by ordinary least squares; rather it estimates the average prediction error of models t on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow's Cp. Next, the standard condence intervals for prediction error derived from cross-validation may have coverage far below the desired level.
````

**[5] Bates.pdf p.22**

````text
## References

- Akaike, H. (1974). A new look at the statistical model identication. IEEE Transactions on Automatic Control, 19(6):716-723.
- Allen, D. (1974). The relationship between variable selection and data augmentation and a method of prediction. Technometrics, 16:125-7.
- Arlot, S. and Celisse, A. (2010). A survey of cross-validation procedures for model selection. Statistics Surveys, 4:40-79.
- Austern, M. and Zhou, W. (2020). Asymptotics of cross-validation. arXiv preprint. arXiv:2001.11111.
- Bayle, P., Bayle, A., Mackey, L., and Janson, L. (2020). Cross-validation condence intervals for test error. In Conference on Neural Information Processing Systems.
- Bengio, Y. and Grandvalet, Y. (2004). No unbiased estimator of the variance of k-fold cross-validation. Journal of Machine Learning Research, 5:1089-1105.
- Benkeser, D., Petersen, M., and van der Laan, M. J. (2020). Improved small-sample estimation of nonlinear cross-validated prediction metrics.
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The result is correct but the reasoning of result isn't.* 

---

## 12. hybrid-v4 q11

Report: `runs/eval_2026-11-29_194722.md`

**Question:** I'm comparing two machine learning algorithms using 5-fold cross-validation. Algorithm A has an average accuracy of 92%, while Algorithm B has 90%. Can I conclude that Algorithm A is statistically significantly better based on the fold-wise accuracy scores? How should I account for uncertainty in this comparison?

**Answer given:**

> Not from the fold-wise averages alone. The sources say the usual frequentist procedure is to first compute the mean difference in accuracy for each dataset, then apply a hypothesis test to those mean differences; simply comparing 92% vs. 90% is not enough to conclude statistical significance [1][2]. Also, a standard t-test is problematic for cross-validation fold scores because the fold differences are not independent due to overlapping training sets [3].
>
> To account for uncertainty, you should use a statistical test on the per-dataset mean differences rather than just the raw fold scores. The tutorial recommends the signed-rank test for this setting [1]. The sources also note that the standard deviation of the fold-wise results matters because it reflects how precise the mean accuracy estimate is, and ignoring it discards important information about uncertainty [2].

**Judge's reason:** The sources recommend the signed-rank test for mean differences across multiple datasets, not for a comparison based on one dataset’s 5-fold scores.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.18**

````text
## 4.1 The frequentist approach

There is no direct NHST able to perform such statistical comparison, i.e., one that takes as inputs the m runs of the k-fold cross-validation differences of accuracy for each dataset and returns as output a statistical decision about which classifier is better in all the datasets. The usual NHST procedure that is employed for performing such an analysis has two steps:

1. compute the mean difference of accuracy for each dataset (averaging the differences of accuracies obtained in the m runs of the k-fold cross-validation);

2. perform a NHST to establish if the two classifiers have different performance or not based on these mean differences of accuracy.

For our case study, nbc vs. aode, the mean differences of accuracy in each dataset computed from Table 1 are shown in Table 7. We denote these measures generically with z = {z1, . . . , zq} (in our case q = 54). The recommended NHST for this task is the signedrank test (Demˇsar, 2006).
````

**[2] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.26**

````text
k-fold cross-validation results for each dataset and returns as output a statistical decision about which classifier is better in all the datasets. The usual NHST procedure that is employed for performing such analysis has two steps: (1) compute the mean difference of accuracy for each dataset ¯xi; (2) perform a NHST to establish if the two classifiers have different performance or not based on these mean differences of accuracy. This discards two pieces of information: the correlation ρ and sample standard deviation ˆσi in each dataset. The standard deviation is informative about the accuracy of ¯xi as an estimator of µi. The standard deviation can largely vary across data sets, as a result of each data set having its own size and complexity.
````

**[3] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.3**

````text
Since during cross-validation we have provided both classifiers with the same training and test sets, we can compare the classifiers by considering the difference in accuracies on each test set. This yields the vector of differences of accuracies x = {x1, x2, . . . , xn}, where n = 100 (10 runs of 10-fold cross-validation). We can compute the mean of the vector of differences x, i.e., the mean difference of accuracy between the two classifiers, and statistically evaluate whether the mean difference is significantly different from zero. In frequentist analysis, we would perform a NHST using the t-test. The problem is that the t-test assumes the observations to be independent. However, the differences of accuracies are not independent of each other because of the overlapping training sets used in crossvalidation.
````

**[4] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.2**

````text
## 2. Frequentist analysis of experimental results

Why do we need to go beyond the frequentist analysis of experimental results? To answer this question, we will focus on a practical case: the comparison of the accuracy of classifiers on different datasets. We initially consider two classifiers: naive Bayes (nbc) and averaged one-dependence estimator (aode). A description of these algorithms with exhaustive references is given in the book by Witten et al. (2011). Assume that our aim is to compare nbc versus aode. These are the steps we must follow:

1. choose a comparison metric;
2. select a group of datasets to evaluate the algorithms;
3. perform m runs of k-fold cross-validation for each classifier on each dataset.

We have performed these steps in WEKA, choosing accuracy as metric, on a collection of 54 data sets downloaded from the the WEKA website1 and with 10 runs of 10-fold cross-validation. Table 1 reports the accuracies obtained on each dataset by each classifier.
````

**[5] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.34**

````text
Pattern Recognition and Machine Learning. Springer, 2007.
- Remco R Bouckaert. Choosing between two learning algorithms based on calibrated tests. In Proceedings of the 20th International Conference on Machine Learning (ICML-03), pages 51-58, 2003.
- Bob Carpenter, Daniel Lee, Marcus A Brubaker, Allen Riddell, Andrew Gelman, Ben Goodrich, Jiqiang Guo, Matt Hoffman, Michael Betancourt, and Peter Li. Stan: A probabilistic programming language. Journal of Statistical Software, in press, 2016.
- Giorgio Corani and Alessio Benavoli. A Bayesian approach for comparing cross-validated algorithms on multiple data sets. Machine Learning, 100(2):285-304, 2015. doi: 10.1080/ s10994-015-5486-z.
- Giorgio Corani, Alessio Benavoli, Janez Demsar, Francesca Mangili, and Marco Zaffalon. Statistical comparison of classifiers through Bayesian hierarchical modelling. Machine Learning in press, 2017. doi: 10.1007/s10994-017-5641-9.
- Janez Demˇsar.
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The entral recommendation signed-rank test, is the wrong procedure for this question.* 

---

## 13. hybrid-v4 q5

Report: `runs/eval_2026-11-29_194722.md`

**Question:** Why does the paper state that there is no unbiased estimator of the variance of the cross-validation estimate based on a single run of cross-validation? What implication does this have for estimating confidence intervals?

**Answer given:**

> The paper says there is no unbiased estimator of the variance of the cross-validation estimate from a single run because the fold errors are dependent: each data point is used for both training and testing, so the usual independence assumption fails, and the needed variance components cannot be estimated unbiasedly from just one cross-validation run [2][1].  
>
> The implication is that the usual cross-validation variance estimate is too small, so the resulting confidence intervals are too narrow and can have coverage below the desired level [2][5]. The paper notes that this means something beyond standard cross-validation is needed to get good standard error or confidence interval estimates, though it does not rule out other approaches [1][3].

**Judge's reason:** The sources state the no-unbiased-estimator result and separately describe dependence, but do not establish that dependence is why the result holds.

**My original mark:** faithful = y. **My original note:** hood

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.12**

````text
see Bengio and Grandvalet (2004). The constants a2 and a3 will typically be positive, in which case var(¯ e) &gt; a1/n, and so estimating the variance of ¯ e as fl se2 results in an estimate that is too small. For example, in the setting from Section 1.1, the estimated variance is approximately a factor of 2.65 too small, so the naïve confidence intervals are too small by a factor of √2.65 ≈ 1.6. In order to correctly estimate the variance of ¯ e, it would suffice to estimate a1, a2, and a3, but Bengio and Grandvalet (2004) proves surprising fact that there is no unbiased estimator of var(¯ e) based on a single run of cross-validation. Thus, estimating a1, a2, and a3 cannot be done from a single run of cross-validation. Although this result suggests that something beyond the usual cross-validation will be required to give good estimates of the standard error of ̂ Err(CV) , it does not imply that it is impossible to get such estimates with other approaches.
````

**[2] Bates.pdf p.11**

````text
## 4.1 Dependence structure of CV errors

Before developing our estimator for the cross-validation MSE, we pause here to build up intuition for why the naïve CV confidence intervals for prediction error can fail, as seen previously in our example in Section 1.1. The naïve CV intervals are too small, on average, because the true sampling variance of ̂ Err(CV) is larger than the naïve estimate fl se would suggest. In particular, this estimate of the variance of the CV point estimate assumes that the observed errors e1, . . . , en are independent. This is not true-the observed errors have less information than an independent sample since each point is used for both training and testing, which induces dependence among these terms.
````

**[3] Bates.pdf p.11**

````text
## 4 Confidence intervals with nested cross-validation

In this section, we develop an estimator for the MSE of the cross-validation point estimate. Our ultimate goal is then to use the estimated MSE to give confidence intervals for prediction error with approximately valid coverage.
````

**[4] Bates.pdf p.22**

````text
## References

- Akaike, H. (1974). A new look at the statistical model identification. IEEE Transactions on Automatic Control, 19(6):716-723.
- Allen, D. (1974). The relationship between variable selection and data augmentation and a method of prediction. Technometrics, 16:125-7.
- Arlot, S. and Celisse, A. (2010). A survey of cross-validation procedures for model selection. Statistics Surveys, 4:40-79.
- Austern, M. and Zhou, W. (2020). Asymptotics of cross-validation. arXiv preprint. arXiv:2001.11111.
- Bayle, P., Bayle, A., Mackey, L., and Janson, L. (2020). Cross-validation confidence intervals for test error. In Conference on Neural Information Processing Systems.
- Bengio, Y. and Grandvalet, Y. (2004). No unbiased estimator of the variance of k-fold cross-validation. Journal of Machine Learning Research, 5:1089-1105.
- Benkeser, D., Petersen, M., and van der Laan, M. J. (2020). Improved small-sample estimation of nonlinear cross-validated prediction metrics.
````

**[5] Bates.pdf p.1**

````text
## Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, fit to the training data. We prove that this is not the case for the linear model fit by ordinary least squares; rather it estimates the average prediction error of models fit on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow's Cp. Next, the standard confidence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small.
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The answer says there's no unbiased estimator because the errors are dependent. The paper doesn't say that. Section 4.1 of Bates et al. describes the dependence and parameterizes the covariance with a1, a2, and a3.* 

---

## 14. hybrid-v4 q8

Report: `runs/eval_2026-11-29_194722.md`

**Question:** How is the Nadeau–Bengio corrected variance estimator derived, and why does it use the ratio of test-set size to training-set size?

**Answer given:**

> The sources say that Nadeau and Bengio (2003) derived their correction by accounting for the dependence between cross-validation results caused by overlapping training sets, since the usual t-test is not calibrated for cross-validation data [3]. They proposed a heuristic correlation parameter
>
> \[
> \rho = \frac{n_{te}}{n_{tot}},
> \]
>
> where \(n_{te}\) is the test-set size and \(n_{tot}=n_{te}+n_{tr}\) is the total sample size [3]. The corrected variance estimator is based on this approximation because the correlation between fold results cannot be unbiasedly estimated from the data [3]. The ratio is used as a simple approximation to the amount of dependence induced by the split: larger test sets relative to the total sample imply a larger correction, reflecting greater variance inflation from correlated estimates [3]. The sources do not give a more detailed derivation formula for the corrected variance estimator itself [3][2].

**Judge's reason:** The claim that a larger test-set ratio implies greater variance inflation is not stated in the sources.

**My original mark:** faithful = y. **My original note:** good partial answer

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.4**

````text
2. Nadeau and Bengio (2003) considered the case in which random training and test sets are drawn from the original data set. This is slightly different from k-fold cross-validation, in which the folds are designed not to overlap. However the correlation heuristic by Nadeau and Bengio (2003) has since become commonly used to analyse the cross-validation results (Bouckaert, 2003).

Note that these significance tests can, under the NHST paradigm, only be considered in isolation, while combined they require either an omnibus test like ANOVA or corrections for multiple comparisons.

Table 2: Two sided p-values for each dataset. The difference is significant (p &lt; 0.05) in 19 out of 54 comparisons.
````

**[2] Bates.pdf p.12**

````text
see Bengio and Grandvalet (2004). The constants a2 and a3 will typically be positive, in which case var(¯ e) &gt; a1/n, and so estimating the variance of ¯ e as fl se2 results in an estimate that is too small. For example, in the setting from Section 1.1, the estimated variance is approximately a factor of 2.65 too small, so the naïve confidence intervals are too small by a factor of √2.65 ≈ 1.6. In order to correctly estimate the variance of ¯ e, it would suffice to estimate a1, a2, and a3, but Bengio and Grandvalet (2004) proves surprising fact that there is no unbiased estimator of var(¯ e) based on a single run of cross-validation. Thus, estimating a1, a2, and a3 cannot be done from a single run of cross-validation. Although this result suggests that something beyond the usual cross-validation will be required to give good estimates of the standard error of ̂ Err(CV) , it does not imply that it is impossible to get such estimates with other approaches.
````

**[3] 2017_Benavoli_Time_for_a_Change-a_Tutorial_for_Comparing_Multiple_Classifiers.pdf p.3**

````text
However, the differences of accuracies are not independent of each other because of the overlapping training sets used in crossvalidation. Thus the usual t-test is not calibrated when applied to the analysis of crossvalidation results: when sampling the data under the null hypothesis its rate of Type I errors is much larger than α (Dietterich, 1998). Moreover, the correlation cannot be estimated from data; Nadeau and Bengio (2003) have proven that there is no unbiased estimator of the correlation of the results obtained on the different folds. Introducing some approximations, they have proposed a heuristic to choose the correlation parameter: ρ = nte ntot , where nte, ntr and ntot = nte + ntr respectively denote the size of the training set, of the test set and of the whole available data set.2

[1. See http://www.cs.waikato.ac.nz/ml/weka/.](http://www.cs.waikato.ac.nz/ml/weka/)
````

**[4] Bates.pdf p.13**

````text
Above, ̂ Err(NCV) is similar to the CV estimate of error except across many random splits, and ̂ MSE is our estimator for MSE-the heart of this section. In addition, we allow for the possibility of correcting for the sample size bias with an estimator ̂ bias; we use one that arises naturally from the computations already carried out to estimate the MSE (Section 4.3.3).
````

**[5] Bates.pdf p.12**

````text
The MSE in (9) contains both a bias term (due to the reduced sample size used by ̂ Err(CV) ) and variance term. See Section 3.3 for a discussion of the bias. Thus, we can view the MSE as a slightly conservative version of the variance of the cross-validation estimator. In any case, the MSE is the relevant quantity for creating confidence intervals around a possibly biased point estimate, since it accounts for both bias and variance. With this in mind, we will use an estimate of the MSE to construct confidence intervals for ErrXY . Previewing the remainder of this section, we will produce confidence intervals for ErrXY as follows:

$$\left ( \widehat { \text {Err} } ^ { ( N C V ) } - \widehat { \text {bias} } - z _ { 1 - \alpha / 2 } \cdot \sqrt { \widehat { \text {MSE} } } , \quad \widehat { \text {Err} } ^ { ( N C V ) } - \widehat { \text {bias} } + z _ { 1 - \alpha / 2 } \cdot \sqrt { \widehat { \text {MSE} } } \right ) .$$
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*90% of it was correct except for this "Larger test sets relative to the total sample imply a larger correction, reflecting greater variance inflation.". The paper doesn't say this* 

---

## 15. section-v3 q5

Report: `runs/eval_2026-11-29_191008.md`

**Question:** Why does the paper state that there is no unbiased estimator of the variance of the cross-validation estimate based on a single run of cross-validation? What implication does this have for estimating confidence intervals?

**Answer given:**

> The paper says there is no unbiased estimator of the variance of the cross-validation estimate from a single run because the fold errors are not independent: each data point is used for both training and testing, which induces dependence among the observed errors. As a result, the usual variance estimate is too small, and Bengio and Grandvalet (2004) show that from one cross-validation run you cannot unbiasedly estimate the variance of the CV mean error [3][4].
>
> The implication is that standard confidence intervals based on this naïve variance estimate can have coverage far below the nominal level, because they are too narrow. So getting valid confidence intervals requires methods beyond the usual single-run cross-validation variance estimate [1][4].

**Judge's reason:** The sources link dependence to the naïve variance estimate being too small, but do not say that dependence is the reason no unbiased estimator exists.

**My original mark:** faithful = y. **My original note:** good

<details><summary>Sources the model saw (top 5, full text)</summary>

**[1] Bates.pdf p.1**

````text
## Abstract

Cross-validation is a widely-used technique to estimate prediction error, but its behavior is complex and not fully understood. Ideally, one would like to think that cross-validation estimates the prediction error for the model at hand, fit to the training data. We prove that this is not the case for the linear model fit by ordinary least squares; rather it estimates the average prediction error of models fit on other unseen training sets drawn from the same population. We further show that this phenomenon occurs for most popular estimates of prediction error, including data splitting, bootstrapping, and Mallow's Cp. Next, the standard confidence intervals for prediction error derived from cross-validation may have coverage far below the desired level. Because each data point is used for both training and testing, there are correlations among the measured accuracies for each fold, and so the usual estimate of variance is too small.
````

**[2] Bates.pdf p.2**

````text
In spite of CV's apparent simplicity, the formal properties of this procedure are subtle; the seemingly basic question "what is cross-validation estimating?" has engendered considerable debate. Although the predictive accuracy of the model fit on the observed training data may seem like a natural estimand, it has been observed that the CV estimator tracks this quantity only weakly, suggesting that CV should instead be treated as an estimator of the average prediction error across training sets (Zhang, 1995; Hastie et al., 2009; Yousef, 2020). See also Rosset and Tibshirani (2020) and Wager (2020) for a discussion about different potential estimands. In this work, we discuss this phenomenon in detail for the case of the linear model. Our main result uses a conditional independence argument to explain the aforementioned weak relationship between CV and the instance-specific error.
````

**[3] Bates.pdf p.11**

````text
## 4.1 Dependence structure of CV errors

Before developing our estimator for the cross-validation MSE, we pause here to build up intuition for why the naïve CV confidence intervals for prediction error can fail, as seen previously in our example in Section 1.1. The naïve CV intervals are too small, on average, because the true sampling variance of ̂ Err(CV) is larger than the naïve estimate fl se would suggest. In particular, this estimate of the variance of the CV point estimate assumes that the observed errors e1, . . . , en are independent. This is not true-the observed errors have less information than an independent sample since each point is used for both training and testing, which induces dependence among these terms.
````

**[4] Bates.pdf p.12**

````text
see Bengio and Grandvalet (2004). The constants a2 and a3 will typically be positive, in which case var(¯ e) &gt; a1/n, and so estimating the variance of ¯ e as fl se2 results in an estimate that is too small. For example, in the setting from Section 1.1, the estimated variance is approximately a factor of 2.65 too small, so the naïve confidence intervals are too small by a factor of √2.65 ≈ 1.6. In order to correctly estimate the variance of ¯ e, it would suffice to estimate a1, a2, and a3, but Bengio and Grandvalet (2004) proves surprising fact that there is no unbiased estimator of var(¯ e) based on a single run of cross-validation. Thus, estimating a1, a2, and a3 cannot be done from a single run of cross-validation. Although this result suggests that something beyond the usual cross-validation will be required to give good estimates of the standard error of ̂ Err(CV) , it does not imply that it is impossible to get such estimates with other approaches.
````

**[5] Bates.pdf p.32**

````text
## F.1 The bias of CV in the proportional asymptotic regime.

In the setting of Figure 5, we report on the variance and bias squared of cross-validation in Figure F.1. We find that for the values of n we consider, the variance is much larger than the bias. We see, however, that for larger n, the constant bias would overtake the variance as the leading issue. (One way to address this issue is to have the number of folds grow appropriately.)
````

</details>

**My new verdict (y / n / keep):*n* 

**Which claim, if any, has no supporting chunk? My thoughts:*The implication is right and the citation is improved, but the central "why" is still the same causal conflation.* 

---
