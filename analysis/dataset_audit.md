# Task 1 — Dataset audit

## Dataset description

CIC-IDS2017 contains labelled network-flow records representing ordinary network activity and simulated attacks. The goal of this project is binary intrusion detection: BENIGN flows are class 0, while flows with an attack label are class 1. The original attack categories are preserved for later error analysis.

## Dataset structure

| Item | Value |
| --- | ---: |
| Capture days | 5 |
| CSV files | 8 |
| Original flows | 2,830,743 |
| Numerical features | 78 |
| Original label categories | 15 |
| Flows after cleaning | 2,199,160 |

The features describe properties such as packet lengths, packet counts, flow duration, inter-arrival times, flags and traffic rates. The source filename is retained for analysis and is excluded from the model inputs.

## Label distribution

| Day | Benign | Attack |
| --- | ---: | ---: |
| Monday | 529,918 | 0 |
| Tuesday | 432,074 | 13,835 |
| Wednesday | 440,031 | 252,672 |
| Thursday | 456,752 | 2,216 |
| Friday | 414,322 | 288,923 |
| **Total** | **2,273,097** | **557,646** |

Approximately 80.30% of the original flows are benign and 19.70% are attacks. DoS Hulk (231,073), PortScan (158,930) and DDoS (128,027) are the most frequent attack labels. Heartbleed (11), SQL Injection (21) and Infiltration (36) have very small support. Monday contains only normal traffic, which is useful for understanding background network activity and possible false alarms.

The imbalance explains why accuracy alone is insufficient. A detector that always predicts BENIGN would already achieve 80.30% raw-data accuracy while detecting no attacks.

## Data quality

The following counts come from the executed audit, before cleaning.

| Finding | Count | Why it matters |
| --- | ---: | --- |
| Additional exact duplicates | 331,200 | Copies can cross split boundaries and inflate performance. |
| Rows with conflicting labels | 7,144 | The same feature vector can have incompatible labels. |
| NaN cells | 1,358 | Missing values require training-only imputation. |
| Infinity cells | 4,376 | Infinite values must be converted to missing data. |
| Negative cells | 2,446,321 | Negative values must be interpreted according to the feature. |
| Constant features | 8 | They provide no variation for classification. |
| Redundant identical columns | 14 | Repeated features add unnecessary dimensions. |
| Web-attack label encoding issues | 2,180 | Label strings require normalization. |

All 1,358 NaN cells occurred in Flow Bytes/s. Infinity occurred in Flow Bytes/s (1,509) and Flow Packets/s (2,867). The two initial TCP window fields account for 2,442,741 of the negative cells. The project retains the -1 window sentinel and clips invalid negative values in other fields.

The audit counts extra copies separately from rows involved in conflicting feature groups. These quantities have different definitions and should not be added together to calculate the cleaned dataset size.

## Conclusion

Cleaning is essential for a reliable evaluation. Removing redundant columns, resolving ambiguous examples, and deduplicating before splitting prevent exact cleaned feature vectors from crossing the train, validation and test sets. The median imputer, feature filter and scaler must learn from the training partition only.

The repository records zero overlaps before fitted preprocessing. After float32 transformation, 61 train/validation, 62 train/test and 26 validation/test hash collisions remain. The diagnostic attributes them to numerical rounding. These are a limitation of the current experiment and should be disclosed when judging split independence.

## Evidence and verification

- [Audit summary](../results/audit_summary.csv)
- [Per-column audit](../results/audit_columns.csv)
- [Label distribution by capture session](../results/labels_by_day.csv)
- [Split class counts](../results/split_counts.csv)
- [Executed notebook, Task 1 cells 2–4](../notebooks/executed_assignment.ipynb)
- [Evidence checklist](../report/EVIDENCE_CHECKLIST.md)
- [Preprocessing overlap check](../results/clean_overlap.json)
- [Transformed overlap check](../results/transformed_overlap.json)
- [Rounding diagnostic](../results/transformed_overlap_causes.csv)

ChatGPT assisted with checking the repository's current audit outputs, aggregating label counts and drafting this document. Abylaikhan Sapargaliuly should review the figures and update this disclosure with his actual personal verification before submission.
