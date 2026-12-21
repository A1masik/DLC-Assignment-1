# Model Comparison and Error Analysis

## 1. Model Comparison

We tested three machine learning models: Logistic Regression,
Histogram Gradient Boosting, and MLP.

| Model | PR-AUC | F1-score | Precision | Recall | FPR |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.9681 | 0.9070 | 0.9270 | 0.8879 | 0.01262 |
| Gradient Boosting | 0.9999 | 0.9973 | 0.9981 | 0.9964 | 0.00034 |
| MLP | 0.9977 | 0.9812 | 0.9792 | 0.9832 | 0.00377 |

All three models showed good results. However, Gradient
Boosting had the best results. Logistic Regression had
the lowest recall and the highest false positive rate.

### Parameter Tuning

We tested three parameter values for Logistic Regression:
0.1, 1, and 10. The best value was 10.

For Gradient Boosting, we tested 15, 31, and 63 maximum
leaf nodes. The best value was 63.

We selected these values using the validation dataset.

## 2. Best Model

Histogram Gradient Boosting was the best model.

It achieved a PR-AUC of 99.99% and a recall of 99.64%.
It also had the lowest false positive rate of 0.034%.

Its training time was 26.45 seconds, compared to 162 seconds
for MLP.

However, Gradient Boosting needed more time to make
predictions than the other two models.

## 3. Evaluation Metrics

- Precision shows how many predicted attacks are real attacks.
- Recall shows how many real attacks the model detects.
- F1-score shows the balance between precision and recall.
- FPR shows how often normal traffic is classified as an attack.
- PR-AUC measures model performance across different thresholds.

PR-AUC is important because our dataset contains more
normal traffic than attack traffic. Accuracy alone is
not enough to evaluate the model.

## 4. Error Analysis

The confusion matrix of Gradient Boosting shows:

- True Negatives: 279,352
- True Positives: 50,245
- False Positives: 95
- False Negatives: 182

The model detected most attacks, but it had problems
with some attack types.

| Attack | Detected | Total |
|---|---:|---:|
| Bot | 115 | 210 |
| Infiltration | 1 | 6 |
| SQL Injection | 2 | 3 |
| DDoS | 19,200 | 19,202 |

The model detected only 54.76% of Bot attacks.
It missed 95 Bot flows.

Infiltration and SQL Injection also had detection problems.
However, these attacks had very few test samples, so
we cannot make strong conclusions about them.

In cybersecurity, missed attacks are dangerous because
they can remain undetected.

For a SOC with one million flows per day and the same
traffic distribution, the model would generate about
288 false alarms per day.

## 5. Conclusion

Gradient Boosting was the best model for our dataset.

It detected most attacks, produced fewer false alarms,
and required less training time than MLP.

However, the model is not perfect. It still misses some
attacks, especially Bot attacks.

High accuracy does not mean that a security system
can detect every attack.

More testing on independent network traffic is needed.
