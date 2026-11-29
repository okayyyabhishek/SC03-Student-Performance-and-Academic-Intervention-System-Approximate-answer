# SC03 — Student Performance and Academic Intervention System

## Final Project Report

---

## 1. Project and Team

- **Project Title:** Student Performance and Academic Intervention System (`SC03`)
- **Course:** Soft Computing Capstone Project (Galgotias University)
- **Faculty Guide:** Bipul Shahi
- **Repository:** `https://github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer`
- **Documentation & Handover Artifacts:**
  - Report (Markdown & PDF): `report/final_report.md`, `report/final_report.pdf`
  - Presentation Deck (8 slides max): `presentation/project_presentation.pptx`, `presentation/project_presentation.pdf`
  - Milestone Logs: `docs/STEP-1.md` through `docs/STEP-8.md`

### Team Members

| Member | Real Name | GitHub Handle | Primary Role | Completed Work & Evidence |
|---|---|---|---|---|
| Member 1 | Abhishek | `@okayyyabhishek` | Repository & Backend Lead | Repository setup, environment management, `src/compare_step6_predictions.py`, `index.html`, Step 7/8 report & presentation packaging |
| Member 2 | Saumya Rawat | `@saumyaarawatt` | Data & ML Lead | 12,000-row benchmark pipeline (`src/pipeline/build_dataset.py`), Step 3 ANN (`src/train_ann.py`, `models/ann_student_performance.pkl`), boundary validation |
| Member 3 | Aman Sharma | `@amansharma-link` | Baseline & ML Support | Deterministic weighted baseline (`src/baseline.py`), Step 4 empirical comparison, parity verification (`data/reports/step4_comparison_metrics.csv`) |
| Member 4 | Riya Gupta | `@riyargupta09-star` | Testing & UI Lead | Standalone validator (`src/validate_data.py`), Streamlit interface (`app.py`), `test_product_predict.py`, Step 5/6/7 UI evidence & test logs |

---

## 2. Problem and Intended User

Mentors and academic advisors often identify struggling students late in a semester after major assessment scores have dropped. Attendance, continuous assessment marks, assignment completion, Learning Management System (LMS) engagement, and prior grades exist across separate records, making combined early risk patterns easy to miss.

- **One-Sentence Problem Statement:** *Given five anonymous student academic indicators, estimate an academic risk band (`low`, `medium`, or `high`) and suggest a supportive faculty intervention.*
- **Intended User:** **Faculty Mentors / Academic Advisors** reviewing anonymous student cohorts to prioritize early academic support (routine progress check-ins, structured study mentoring, or urgent 1-on-1 faculty consultations).
- **Ethical Decision-Support Boundary:** This software is strictly an advisory teaching and decision-support tool. It never automates student grading, disciplinary action, or punitive ranking. A human mentor always makes the final pedagogical decision.

---

## 3. Inputs and Outputs

### Inputs (5 Numerical Features, Exact Model Order)

| Feature | Meaning | Unit | Permitted Range | Missing / Invalid Policy |
|---|---|---|---|---|
| `attendance_pct` | Lecture & lab attendance rate | Percent (`%`) | `0.0` to `100.0` | Reject & display error |
| `assessment_pct` | Continuous internal assessment / test score | Percent (`%`) | `0.0` to `100.0` | Reject & display error |
| `assignment_pct` | Homework & laboratory assignment completion | Percent (`%`) | `0.0` to `100.0` | Reject & display error |
| `engagement_score` | LMS portal logins & forum participation index | Index (`0-10`) | `0.0` to `10.0` | Reject & display error |
| `prior_performance_pct` | Prerequisite / prior semester grade average | Percent (`%`) | `0.0` to `100.0` | Reject & display error |

### Outputs

- **Predicted Risk Class (`risk_label`):** `low`, `medium`, or `high`.
- **Plain-Language Label:** `Predicted low risk class`, `Predicted medium risk class`, or `Predicted high risk class`.
- **Suggested Supportive Intervention:**
  - `low` $\rightarrow$ *Routine monitoring & check-in*
  - `medium` $\rightarrow$ *Mentoring or study plan support*
  - `high` $\rightarrow$ *Immediate faculty consultation & follow-up*
- **Governance Notice:** *"Educational prediction only. This decision-support output does not replace human mentor evaluation or constitute official disciplinary action."*

---

## 4. Data and Assumptions

- **Dataset Size & Partitions (`data/processed/`):**
  - Total clean benchmark records: **12,000 rows** (`dataset.csv`), split stratified 70/15/15 by `risk_label` (`seed=42`):
    - Training split (`train.csv`): **8,400 rows** (70%)
    - Validation split (`val.csv` / `validation.csv`): **1,800 rows** (15%)
    - Sealed test split (`test.csv`): **1,800 rows** (15%)
  - Class balance across splits: `low` = 44.5% (801 test), `high` = 29.4% (529 test), `medium` = 26.1% (470 test).
- **Source & Licence:**
  - **100% Synthetic Parametric Benchmark:** Generated algorithmically via `src/pipeline/build_dataset.py` under the **MIT License**.
  - **OULAD Citation (Conceptual Inspiration Only):** The Open University Learning Analytics Dataset (OULAD; Kuzilek, Hlosta & Zdrahal, 2017) inspired feature naming (`attendance_pct`, `engagement_score`, continuous coursework). No empirical OULAD or live student records were downloaded or used.
  - **Raw Test Fixture (`data/raw/student_performance_raw.csv`):** 12,005 synthetic rows containing 5 injected duplicate rows and 60 missing values strictly to validate deduplication and leakage-free preprocessing (`src/prepare_data.py` splits 70/15/15 stratified **first**, then fits median imputation strictly on training rows — verified by `test_prepare_data_fits_imputation_only_on_train` in `tests/test_dataset.py`).
- **Key Assumptions & Limitations:**
  - Ground-truth labels follow a non-circular latent factor model ($A, W \sim \mathcal{N}(0, 1)$) with four non-linear domain penalties (*cramming illusion*, *attendance spiral*, *prior strength breakdown*, *dual coursework collapse*) plus $\mathcal{N}(0, 6.0)$ noise (`data/processed/manifest.json`).
  - Demographic attributes (`gender`, `age_band`, `disability`, `socio_economic_decile`) are isolated in `data/processed/protected_attributes.csv` and never fed to the neural classifier.
  - Testing scenario files in `data/generated/` are kept separate from validation/test metrics.

---

## 5. Method and Baseline

### Trained Soft Computing Method (Step 3 ANN)
- **Model Artifact:** `models/ann_student_performance.pkl` paired with `models/ann_model_metadata.json`.
- **Pipeline:** Scikit-learn `Pipeline` combining `StandardScaler` with a feed-forward `MLPClassifier`.
- **Architecture:** `5 inputs -> 16 hidden neurons (ReLU) -> 8 hidden neurons (ReLU) -> 3 output neurons (Softmax)`.
- **Optimization & Regularization:** `adam` ($\eta = 0.001$), `random_state=42`, early stopping enabled (15% validation fraction, patience 25). Converged in **79 iterations** with final cross-entropy loss **0.36699**.
- **Inference Separation & UI Distinction:** Neither `app.py` nor `index.html` trains any model at runtime. Specifically, **`app.py` (`python -m streamlit run app.py`) is the actual saved-model ANN interface**, loading and calling `predict()` on `models/ann_student_performance.pkl` (`src/product_predict.py`), whereas **`index.html` is a static client-side HTML/JS heuristic preview** running an in-browser weighted/penalty approximation for layout presentation without executing `.pkl`.

### Comparison Baseline (Step 4 Deterministic Weighted Rule)
- **Formula:**
  $$\text{Score} = 0.30 \cdot \text{attendance\_pct} + 0.30 \cdot \text{assessment\_pct} + 0.20 \cdot \text{assignment\_pct} + 0.10 \cdot (\text{engagement\_score} \times 10) + 0.10 \cdot \text{prior\_performance\_pct}$$
- **Decision Cutoffs:** $\text{Score} < 50.0 \implies \text{high}$, $50.0 \le \text{Score} < 70.0 \implies \text{medium}$, $\text{Score} \ge 70.0 \implies \text{low}$.
- **Majority-Class Reference:** Always predicts `low` (44.50% test accuracy, 0.2053 Macro F1, 0.00% High-Risk Recall).

---

## 6. Saved Comparison Results

Both models and the majority-class reference were evaluated on the identical **1,800 held-out synthetic test records** (`data/processed/test.csv`), persisted in `data/reports/step4_comparison_metrics.csv` and `data/reports/step3_ann_metrics.csv`:

| Split | Method | Rows | Accuracy | Macro Precision | Macro Recall | Macro F1 | High-Risk Recall |
|---|---|---:|---:|---:|---:|---:|---:|
| Validation | ANN (MLPClassifier) | 1,800 | 84.94% | 0.8351 | 0.8354 | 0.8352 | — |
| Test | Majority Baseline | 1,800 | 44.50% | 0.1483 | 0.3333 | 0.2053 | 0.00% |
| Test | Weighted Baseline | 1,800 | 78.28% | 0.8100 | 0.7704 | 0.7704 | 63.71% |
| Test | **Step 3 ANN** | **1,800** | **84.11%** | **0.8287** | **0.8294** | **0.8290** | **89.41%** |

**Key Visual Evidence:**
- Performance bar chart: `results/step4_model_comparison_bar.png`
- Side-by-side confusion matrices: `results/step4_baseline_confusion_matrix.png`
- Training loss curve: `results/step3_ann_loss_curve.png`

---

## 7. Interpretation

1. **Overall Accuracy & High-Risk Triage Gain:** On the 1,800 held-out test rows, accuracy rises from **78.28%** (Weighted Baseline) to **84.11%** (ANN) — an improvement of **+5.83 percentage points** (+105 correctly classified records). Critically, **High-Risk Recall** increases from **63.71%** (337/529) to **89.41%** (473/529), flagging **+136 additional modeled high-risk records** (+25.71 pp gain).
2. **Why the ANN Outperforms Linear Addition:** The baseline's linear sum assumes compensatory substitutability (high attendance or LMS clicks can mask severe exam collapse). For example, in `data/reports/step4_test_comparison_full.csv` record `STU-01217` (93.3% attendance, 10.1% assessment), the linear formula yields `55.82` (`medium`), whereas the ReLU ANN captures the bottleneck interaction and classifies `high` ($P(\text{high})=0.9421$).
3. **Observed Weakness (Medium-Risk Trade-Off):** ANN recall on `medium` risk is **71.28%** versus **81.28%** for the baseline, because the baseline over-predicts the `medium` band (683 predictions at only 55.93% precision), whereas the ANN achieves higher net Medium-Risk F1 (**0.7023** vs **0.6626**).
4. **Remaining Limitations:** All performance metrics are measured on synthetic data generated from parametric simulation rules. Strong metrics validate pipeline mechanics and non-linear capacity, not proven predictive effectiveness on real university cohorts.

---

## 8. Application, Validation & Conclusion

- **Saved-Model App vs. Heuristic Web Page:**
  - **Actual Saved-Model Application (`app.py`, `localhost:8501`):** Runs `load_model()` and `predict_one()` via `src/product_predict.py` against `models/ann_student_performance.pkl` (`StandardScaler` + `MLPClassifier`), enforces missing-model halt/recovery (`st.error` + `st.stop()` when `.pkl`/metadata are missing), provides slider + manual numeric inputs, Side-by-Side Baseline vs ANN comparison, 0–100 scale, indicator contribution chart, and prediction CSV export (`Download prediction CSV`).
  - **Static Heuristic Web Page (`index.html` & `presentation/index.html`, `localhost:8000`):** Self-contained client-side HTML/JS browser dashboard with dark/light toggle, custom `404.html`, direct typing + sliders, and instant validation guardrails; uses a client-side JavaScript heuristic approximation and does **not** load `models/ann_student_performance.pkl`.
- **Automated Verification Evidence:**
  - `python -m unittest -v test_product_predict`: **7/7 tests PASS (`OK`)** — covers normal input, 0/100 and 0/10 boundaries, negative values, out-of-range/non-numeric strings, missing fields, automated missing-model recovery, and 5-case app/script CSV parity.
  - `python src/compare_step6_predictions.py --multi`: **PASS (5/5 cases)** across `STU-07286` (`low`), `STU-004` (`medium`), `STU-005` (`medium`), `STU-003` (`high`), and `STU-001` (`low`), alongside single-row check (`step5_ui_reference_prediction.csv` vs `step6_ui_prediction.csv`).
  - `python -m pytest tests`: **19/19 tests PASS** across dataset pipeline (including `test_prepare_data_fits_imputation_only_on_train`) and baseline suites.
  - Missing-model recovery evidence (`T07-T08`) captured live in `docs/evidence/step6/t07_missing_model_error.png`, `t08_missing_model_recovered.png`, and `missing_model_recovery_log.txt`.
  - Fresh saved-model Step 8 Streamlit (`app.py`) live demo captures & transcript recorded in `docs/evidence/step8/step8_app_stu07286_low.png`, `step8_app_stu01217_ann_divergence.png` (showing Baseline `Medium` `55.8` vs Saved `.pkl` ANN `High`), `step8_app_boundary_att0_high.png`, and `data/reports/step8_demo_transcript.txt`.
  - Complete project showcase post text, public GitHub URL, synthetic limits, and required credits (`Abhishek`, `Saumya Rawat`, `Aman Sharma`, `Riya Gupta`, Faculty Guide `Bipul Shahi`, `Galgotias University`) are documented visibly in `docs/STEP-8.md` (`step-8-final-demo` branch) without placeholders.
  - Fresh-environment verification log saved in `data/reports/step7_fresh_check.txt` and `data/reports/step8_final_checks.txt`.
- **Conclusion & Remaining Future Work:** The SC03 pipeline delivers a reproducible, validated decision-support prototype ready for demonstration, with the Step 2 train-only post-split imputation fix (`src/prepare_data.py`), live missing-model recovery (`app.py`), and multi-case parity checks already completed and merged. Before institutional deployment, remaining future work is prospective validation on IRB-approved anonymized university records paired with a demographic fairness audit via `protected_attributes.csv`.

---

## References
1. Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). *Open University Learning Analytics Dataset (OULAD)*. Scientific Data, 4, 170171. (Cited as conceptual telemetry inspiration only).
2. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR 12, pp. 2825–2830.
3. Streamlit Inc. (2024). *Streamlit Open-Source App Framework*.
4. Course Guidance: *Soft Computing Capstone Reference Guides (Steps 1–8)*, Galgotias University, Faculty Guide: Bipul Shahi.
