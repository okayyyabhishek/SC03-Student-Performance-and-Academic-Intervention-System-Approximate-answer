# SC03 Step 3 — Artificial Neural Network (ANN) Model

## 1. Goal & Synthetic Benchmark Disclosure
Train a feed-forward Artificial Neural Network (ANN) using backpropagation to learn the relationship between five continuous academic indicators and the intervention risk label (`low`, `medium`, `high`).

> **Synthetic Benchmark Notice:** All **12,000 records and ground-truth `risk_label` values** (`train.csv`, `validation.csv`, `test.csv`) are **100% synthetically generated** via parametric latent rules (`src/pipeline/build_dataset.py`, seed 42). They are **not empirical observations of real students** and do not prove live institutional outcomes.

## 2. Inputs and Output
### Inputs (5 indicators)
1. `attendance_pct` — Lecture and lab session attendance percentage (0.0 to 100.0%)
2. `assessment_pct` — Continuous internal assessment and quiz score percentage (0.0 to 100.0%)
3. `assignment_pct` — Homework problem sets and lab assignment percentage (0.0 to 100.0%)
4. `engagement_score` — Standardized LMS portal activity and telemetry index (0.0 to 10.0)
5. `prior_performance_pct` — Cumulative prerequisite coursework percentage (0.0 to 100.0%)

### Output
- `risk_label` — Academic intervention category:
  - `low` (On track / Routine monitoring)
  - `medium` (Emerging deficit / Mentoring and study plan support)
  - `high` (Severe struggle / Urgent faculty follow-up)

### Architecture
- **Structure:** `5 inputs -> 16 hidden neurons -> 8 hidden neurons -> 3 output neurons (Softmax)`
- **Preprocessing:** `StandardScaler` to prevent larger-magnitude features from dominating gradient updates.
- **Activation:** Rectified Linear Unit (`relu`) for hidden representations.
- **Optimizer:** `adam` with initial learning rate $\eta = 0.001$.
- **Regularization:** Early stopping enabled with 15% validation fraction, $n=25$ iterations patience, and fixed random seed 42.

## 3. Data Strategy and Performance Results
### Data Splits
Model development strictly adheres to the clean Step 2 splits:
- `data/processed/train.csv` (8,400 rows, 70%)
- `data/processed/validation.csv` (1,800 rows, 15%)
- `data/processed/test.csv` (1,800 rows, 15%)

Testing scenarios (`data/generated/`) are strictly isolated for synthetic stress testing and are never used in training or evaluation splits.

### Training Progress
- **Iterations completed:** 79 iterations
- **Final training cross-entropy loss:** 0.36699
- Loss curve demonstrates smooth, monotonically decreasing error convergence without divergent oscillation.

### Quantitative Metrics (Test Split, $N = 1,800$ Held-Out Synthetic Rows)

| Split | Accuracy | Macro Precision | Macro Recall | Macro F1 |
|---|---|---|---|---|
| **Validation** | **84.94%** | **0.8351** | **0.8354** | **0.8352** |
| **Test (Sealed)** | **84.11%** | **0.8287** | **0.8294** | **0.8290** |

Per-class test results (`N = 1,800`):
- **High risk (`support = 529`):** Precision = `0.90` (`0.9027`), Recall = `0.89` (`0.8941`), F1 = `0.90` (`0.8984`)
- **Low risk (`support = 801`):** Precision = `0.89` (`0.8914`), Recall = `0.88` (`0.8814`), F1 = `0.89` (`0.8864`)
- **Medium risk (`support = 470`):** Precision = `0.69` (`0.6921`), Recall = `0.71` (`0.7128`), F1 = `0.70` (`0.7023`)

### Weaker Class Analysis (`medium` Risk)
- **Observation:** `medium` is clearly the weakest class (`0.7023` F1 vs. `0.8984` High and `0.8864` Low). Of the `470` actual `medium` rows in `test.csv`, `335` (`71.28%`) are classified correctly, **`84` (`17.87%`) are misclassified as `low`**, and **`51` (`10.85%`) are misclassified as `high`**. Meanwhile `95` actual `low` rows and `54` actual `high` rows are predicted as `medium` (`484` predicted `medium` total $\rightarrow$ `69.21%` precision).
- **Root Cause in Synthetic Generator Structure:** Unlike `high` (`< 52.0`) and `low` (`>= 68.0`), which sit in semi-unbounded outer regions, `medium` occupies an interior band ($52.0 \le \text{Effective Score} < 68.0$) flanked by decision boundaries on **both** sides. Additive Gaussian disturbance ($\eta \sim \mathcal{N}(0, 6.0)$) pushes boundary-adjacent synthetic profiles symmetrically across either cutoff, and `medium` has the smallest class support (`26.1%` vs. `44.5%` Low and `29.4%` High).

### Comparison Against Simple Baseline (Identical 1,800 Test Rows)
Evaluated on the **exact same 1,800 test rows** (`data/processed/test.csv`) using Step 1/2's transparent linear baseline (`0.30*attendance + 0.30*assessment + 0.20*assignment + 0.10*(engagement*10) + 0.10*prior`; `< 50` High, `50 to <70` Medium, `>= 70` Low) and the majority-class baseline (`low`):

| Model (Same 1,800 Test Rows) | Accuracy | Macro F1 | High Recall | Medium Recall | Low Recall | High F1 | Medium F1 |
|---|---|---|---|---|---|---|---|
| **Majority Class (`low`)** | 44.50% | 0.2053 | 0.00% | 0.00% | 100.00% | 0.0000 | 0.0000 |
| **Simple Weighted Baseline** | 78.28% | 0.7704 | 63.71% (337/529) | 81.28% (382/470) | 86.14% (690/801) | 0.7712 | 0.6626 |
| **Step 3 ANN (`MLPClassifier`)** | **84.11%** | **0.8290** | **89.41% (473/529)** | 71.28% (335/470) | **88.14% (706/801)** | **0.8984** | **0.7023** |

- **Overall Improvement:** The ANN improves test accuracy by **+5.83 percentage points** (`84.11%` vs. `78.28%`) and Macro F1 by **+0.0586** (`0.8290` vs. `0.7704`).
- **Safety-Critical High-Risk Gain:** Linear score averaging masks severe isolated indicator deficits (e.g., failing exams paired with high LMS clicks), leaving **192** high-risk rows undetected (`63.71%` recall). The ANN learns non-linear hidden boundaries that cut missed high-risk rows down to **56** (`89.41%` recall, **+25.71 pp**).
- **Medium-Risk Recall Trade-off Explained:** Although the linear baseline posts higher raw `medium` recall (`81.28%` vs. `71.28%`), it does so by over-predicting `medium` **683 times** (catching `190` actual `high` rows and `111` `low` rows in the middle band, yielding only **55.93% Medium precision** and **0.6626 Medium F1** vs. ANN's **0.7023 Medium F1**).

## 4. Evidence Artifacts
All required Step 3 evidence files are saved and committed:
1. `notebooks/02_ann_model.ipynb` — Executed interactive notebook with visible outputs, metric tables, and loss curve.
2. `src/train_ann.py` — Repeatable standalone Python script for non-notebook execution.
3. `results/step3_ann_loss_curve.png` — Training loss curve figure.
4. `results/step3_validation_confusion_matrix.png` — Labelled confusion matrix for validation split.
5. `results/step3_test_confusion_matrix.png` — Labelled confusion matrix for unseen test split.
6. `data/reports/step3_ann_metrics.csv` — Tabular metrics recorded across splits.
7. `data/reports/step3_baseline_comparison.csv` — Side-by-side comparison of ANN, Weighted Baseline, and Majority Baseline on the exact 1,800 test rows.
8. `data/reports/step3_validation_predictions.csv` — Validation predictions with class probabilities.
9. `data/reports/step3_test_predictions.csv` — Test predictions with class probabilities.
10. `models/ann_student_performance.pkl` — Serialized model pipeline artifact.
11. `models/ann_model_metadata.json` — Comprehensive model architecture, baseline comparison, weaker-class analysis, and synthetic provenance metadata.

## 5. Limitations & Ethical Notice
- **100% Synthetic Data & Labels:** Model training, validation, and test metrics reflect simulated records generated by parametric rules (`build_dataset.py`), **not real students or empirical institutional outcomes**. Performance on synthetic boundaries validates non-linear capacity rather than real-world deployment efficacy.
- **Weaker Middle Band:** `medium` risk remains harder to separate (`0.7023` F1, `71.28%` recall) because it is bounded on both sides and shifted by label noise; borderline cases still benefit from mentor review.
- **Decision-Support Only:** This educational machine learning model is intended strictly as an early-warning guidance tool to help mentors identify profiles that may benefit from supportive review.
- **Human Oversight:** Predictions do **not** replace mentor evaluations, faculty counseling, or official academic committee decisions. A human mentor must always review context before initiating intervention actions.
