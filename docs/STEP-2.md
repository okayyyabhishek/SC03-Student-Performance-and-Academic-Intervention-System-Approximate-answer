# Step 2: 10,000+ Record Dataset Pipeline & Manifest — SC03

**Product:** Student Performance and Academic Intervention System  
**Stage:** Step 2 Dataset Ingestion, Non-Circular Ground Truth, & Manifest  
**Status:** COMPLETE (All gates passed, 18 automated tests passing)  

---

## 1. Overview & Objectives

In accordance with Faculty Course Guide Step 2 and technical requirements TR-010 through TR-015:
- **100% Synthetic Benchmark Corpus:** Scaled from the 20-row starter sample to an official **12,000-record** benchmark dataset. **All 12,000 records and labels are synthetic**, algorithmically generated via `src/pipeline/build_dataset.py` (seed 42), and are **not real student observations** or downloaded institutional data.
- **Raw Test Fixture (`data/raw/student_performance_raw.csv`):** The 12,005-row file is a **synthetically generated raw test fixture** containing 5 duplicate rows and 60 missing feature cells deliberately injected to validate deduplication (`drop_duplicates()`) and post-split **training-only** median imputation logic in `src/prepare_data.py` (exported to `data/processed/prepared/`); it is **not an original source record file**.
- **Licence & Generator Consistency:** All synthetic data artifacts and pipeline code share a single **MIT License (Synthetic Capstone Benchmark - Educational Decision Support)** (`LICENSE` and `data/processed/manifest.json`), with protected demographic columns generated independently (`protected_attributes.csv`).
- **Design Inspiration (OULAD Attribution):** OULAD (Kuzilek et al., 2017) is cited solely as **conceptual and architectural design inspiration** for telemetry feature definitions (e.g., active interaction days, continuous assessments, and LMS engagement clicks). No records were downloaded from OULAD.
- **Independent Non-Circular Ground Truth:** Enforced via latent aptitude modeling ($A, W \sim \mathcal{N}(0, 1)$), four non-linear interaction penalties, and external life noise (TR-012).
- **Stratified Partitioning:** Partitioned into an exact **stratified 70 / 15 / 15 split** (`train.csv`, `val.csv`, `test.csv`) (TR-013).
- **Protected Attribute Decoupling:** Isolated demographic attributes into `data/processed/protected_attributes.csv`, strictly excluded from training features (TR-014).
- **Cryptographic Manifest:** Produced a verifiable manifest (`data/processed/manifest.json`) recording parameters, proxy flags, generator rules, class counts, and SHA-256 checksums (TR-011).

---

## 2. Mathematical Generation Model & Non-Circularity (TR-012)

### 2.1 The Non-Circularity Mandate (Non-Negotiable Rule 4)
If the ground truth `risk_label` were derived from the linear baseline formula ($30\%$ attendance $+ 30\%$ assessment $+ 20\%$ assignment $+ 10\%$ engagement $+ 10\%$ prior performance), the baseline classifier would achieve $100\%$ accuracy by definition. This would render any Soft Computing / neural network comparison scientifically invalid.

### 2.2 Latent Factor Structure
Each student record is driven by two unobserved latent traits:
- $A \sim \mathcal{N}(0, 1)$: Academic Aptitude & Prerequisite Knowledge
- $W \sim \mathcal{N}(0, 1)$: Academic Work Ethic, Diligence, & Routine Habit

### 2.3 Observable Indicator Equations
Observable indicators are generated with calibrated measurement noise:
- **`attendance_pct`**: $\text{clip}(72.0 + 15.0 \cdot W + 5.0 \cdot A + \epsilon_1, 0, 100)$, $\epsilon_1 \sim \mathcal{N}(0, 12)$
- **`assessment_pct`**: $\text{clip}(64.0 + 18.0 \cdot A + 8.0 \cdot W + \epsilon_2, 0, 100)$, $\epsilon_2 \sim \mathcal{N}(0, 14)$
- **`assignment_pct`**: $\text{clip}(66.0 + 12.0 \cdot A + 15.0 \cdot W + \epsilon_3, 0, 100)$, $\epsilon_3 \sim \mathcal{N}(0, 13)$
- **`engagement_score`**: $\text{clip}(6.2 + 1.8 \cdot W + 0.8 \cdot A + \epsilon_4, 0, 10)$, $\epsilon_4 \sim \mathcal{N}(0, 1.5)$
- **`prior_performance_pct`**: $\text{clip}(65.0 + 16.0 \cdot A + 5.0 \cdot W + \epsilon_5, 0, 100)$, $\epsilon_5 \sim \mathcal{N}(0, 13)$

### 2.4 Non-Linear Synthetic Interaction Penalties
Four parametric interaction penalty rules introduce non-linear boundary geometry into the synthetic target (without modeling empirical causal outcomes for real students):
1. **Interaction Rule 1 (High Engagement / Low Assessment):** Synthetic records with high simulated engagement ($\ge 7.5$) and low assessment ($\text{assessment} < 45\%$) receive $-14.0$ points.
2. **Interaction Rule 2 (Low Attendance):** Synthetic records with attendance below $50\%$ receive $-16.0$ points.
3. **Interaction Rule 3 (High Prior / Low Attendance):** Synthetic records with high prior performance ($\ge 80\%$) and low attendance ($< 55\%$) receive $-12.0$ points.
4. **Interaction Rule 4 (Dual Low Coursework):** Synthetic records with both assessment and assignment scores below $48\%$ receive $-15.0$ points.
5. **Additive Gaussian Latent Noise:** Zero-mean Gaussian noise $\eta \sim \mathcal{N}(0, 6.0)$ produces stochastic class boundary overlap.

### 2.5 Ground Truth Thresholding
$$\text{Effective Score} = (0.35 \cdot \text{Assess} + 0.25 \cdot \text{Assign} + 0.20 \cdot \text{Att} + 0.12 \cdot \text{Eng}_{\%} + 0.08 \cdot \text{Prior}) - \text{Penalties} + \eta$$

- **Effective Score $< 52.0$** $\implies$ `high` risk
- **$52.0 \le$ Effective Score $< 68.0$** $\implies$ `medium` risk
- **Effective Score $\ge 68.0$** $\implies$ `low` risk

---

## 3. Stratified Partitioning & Row Counts (TR-013)

The dataset was partitioned using `sklearn.model_selection.train_test_split` with `seed=42`, stratified by `risk_label`:

| Partition | Purpose | Rows | Proportion | Class Proportions (Low / Medium / High) |
|---|---|---|---|---|
| `dataset.csv` | Full benchmark corpus | 12,000 | 100.0% | 44.5% / 26.1% / 29.4% |
| `train.csv` | Model fitting & gradient updates | 8,400 | 70.0% | 44.5% / 26.1% / 29.4% |
| `val.csv` | Hyperparameter & early stopping | 1,800 | 15.0% | 44.5% / 26.1% / 29.4% |
| `test.csv` | Sealed evaluation (touched once) | 1,800 | 15.0% | 44.5% / 26.1% / 29.4% |

*Rule:* The `test.csv` set remains completely unseen during training and validation tuning.

---

## 4. Protected Attributes Isolation Policy (TR-014, NFR-001)

- Demographic attributes are stored strictly in `data/processed/protected_attributes.csv`.
- Columns: `record_id`, `gender`, `age_band`, `disability`, `socio_economic_decile`.
- **Architectural Isolation:** These fields are **never** present in `train.csv`, `val.csv`, or `test.csv`, and are never input to the neural classifiers.
- **Fairness Audit:** In Step 7, model predictions will be linked via `record_id` in an isolated admin audit script to calculate demographic parity and equal opportunity ratios without compromising student privacy.

---

## 5. Baseline Leakage & Non-Circularity Proof

The deterministic linear baseline was evaluated against the unseen 1,800-row `test.csv` split:
- **Baseline Accuracy:** **78.28%**
- **Baseline Macro F1:** **0.7704**
- **Circular Evaluation Check:** **PASS** (strictly between 65% and 85%)

### Confusion Matrix on Test Split ($N = 1,800$)

| Actual \ Predicted | Predicted Low | Predicted Medium | Predicted High | Total Actual | Class Recall |
|---|---|---|---|---|---|
| **Actual Low** | 690 | 111 | 0 | 801 | **86.1%** |
| **Actual Medium** | 80 | 382 | 8 | 470 | **81.3%** |
| **Actual High** | 2 | 190 | 337 | 529 | **63.7%** |

### Critical Viva Takeaway
> **Viva Question:** *"Why does the baseline achieve only 63.7% recall on high-risk synthetic records?"*  
> **Explanation:** The baseline misclassifies 190 `high`-labeled test records as `medium` risk. Under the synthetic generator rules, those records triggered non-linear penalties (such as low attendance or dual low coursework paired with higher prior scores) that linear weighted averaging smooths out. In Step 4, neural classifiers are tested on their ability to learn these non-linear synthetic boundaries.

---

## 6. Cryptographic Manifest Checksums (TR-011)

All files in `data/processed/` are cryptographically verified:
- `dataset.csv`: `424f7eaa2efe4640ae004669e36680ab49233df869b06a9ff56c5b8cbdbda86e`
- `train.csv`: `7de86756ffbcc8abe1a4d20f8071a9852ae8a1145ca9457fc411eeddd0741b2e`
- `val.csv`: `a2fc12efd09e793a4f26135d2bdc193a44d20b4520ac3477e0e5ee46ba631885`
- `test.csv`: `292f333ed4fc5fedbbf06e643d783703f327d22b1c5a22543bc4321116b55dfc`
- `protected_attributes.csv`: `9db174ae5b9138c2acf4bb7e1a276ac8927a71478eeec24ff606c59f8be2170a`

---

## 7. Verification Commands

To reproduce and verify Step 2 from a clean checkout:
```powershell
# 1. Regenerate dataset and manifest
python src/pipeline/build_dataset.py --seed 42 --num-records 12000

# 2. Run data validation on all partitions
python src/validate_data.py data/processed/train.csv
python src/validate_data.py data/processed/val.csv
python src/validate_data.py data/processed/test.csv

# 3. Generate profiling report
python src/pipeline/profile_dataset.py

# 4. Run automated test suite
python -m pytest -v tests/test_dataset.py
```

---

## 8. Methodological Scope & Real-World Evaluation Disclaimer

> [!WARNING]
> **CRITICAL METHODOLOGICAL DISCLAIMER ON SYNTHETIC EVALUATION:**  
> 1. **Pipeline & Mechanics Validation Only:** Evaluating baseline algorithms, ADALINE, Backpropagation MLPs, or any other machine learning models on ground-truth labels generated from the same simulated feature rules demonstrates algorithmic convergence, pipeline mechanics, and the capacity of non-linear models to separate complex interaction surfaces that linear heuristics fail on.
> 2. **Does NOT Establish Real-World Intervention Performance:** Performance metrics (accuracy, F1-score, recall) achieved on these synthetic labels **do not establish or validate real-world intervention efficacy, student outcome improvement, or operational reliability in a live institutional setting.**
> 3. **Real-World Complexities:** Real students exhibit psychological, socioeconomic, pedagogic, and institutional behaviors that cannot be fully captured by synthetic mathematical generators. Actual deployment requires prospective institutional trials, ethical review board oversight, mentor validation, and longitudinal observational follow-ups.

