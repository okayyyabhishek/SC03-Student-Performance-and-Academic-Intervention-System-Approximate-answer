# Step 8 - Final Demonstration and Handover

## Project and checked version
- **Project:** SC03 Student Performance and Academic Intervention System
- **Branch:** `step-8-final-demo`, created from `step-7-final-documentation`
- **Tested published code/documentation commit:** `b799620` (with Step 2 train-only imputation fix, Step 6 live missing-model recovery & 5-case parity, and Galgotias logo in deck/report merged)
- **Date:** 29 November 2026
- **Status / Context:** Prepared for final submission and demonstration review. No faculty approval is claimed until formally reviewed and recorded on the portal.

---

## Final checks and repeatability
Recorded verbatim in [`data/reports/step8_final_checks.txt`](../data/reports/step8_final_checks.txt):

1. **Input validation, missing-model recovery & parity unit tests (`python -m unittest -v test_product_predict`):** Ran 7 tests (`test_normal`, `test_boundaries`, `test_invalid_inputs`, `test_negative_measurement`, `test_missing_feature`, `test_missing_model_recovery`, `test_multi_case_app_script_parity`) $\rightarrow$ **7/7 OK** (`Exit code: 0`).
2. **Repeated CSV comparison (`python src/compare_step6_predictions.py` & `--multi`):** Verified single-row parity (`data/reports/step8_ui_prediction.csv` vs `step5_ui_reference_prediction.csv`) AND **5-case live app/script parity** (`STU-07286`, `STU-004`, `STU-005`, `STU-003`, `STU-001`) $\rightarrow$ **PASS**.
3. **Core dataset & baseline tests (`python -m pytest tests`):** **19 passed** (`tests/test_baseline.py` and `tests/test_dataset.py`, including `test_prepare_data_fits_imputation_only_on_train`).
4. **Separate-environment verification:** Clean `.venv` check using `requirements-step7-runtime.txt` documented in [`data/reports/step7_fresh_check.txt`](../data/reports/step7_fresh_check.txt) (`No broken requirements found.`).

---

## Demonstration observations and follow-up
These live model-backed observations were freshly recorded against the running **Streamlit application (`app.py`, `http://localhost:8501`)**, which loads the serialized Step 3 ANN pipeline (`models/ann_student_performance.pkl` via `src/product_predict.py`). Note that `index.html` is a static client-side JS heuristic/presentation preview only and is excluded from model evaluation. Full transcript: [`data/reports/step8_demo_transcript.txt`](../data/reports/step8_demo_transcript.txt).

| Case | What was tested in live `app.py` | Observed result & screenshot |
| --- | --- | --- |
| Normal validation sample (`STU-07286`) | `100.0, 87.2, 67.0, 7.9, 92.1` | Baseline `Low` (`86.7`), Saved ANN `Low` (`Routine monitoring & check-in`), CSV download visible ([`step8_app_stu07286_low.png`](evidence/step8/step8_app_stu07286_low.png)). |
| Saved-ANN divergence (`STU-01217`) | `93.3, 10.1, 72.8, 7.2, 30.4` | Baseline `Medium` (`55.8`), Saved ANN **`High`** (`Immediate faculty consultation & follow-up`), divergence alert active ([`step8_app_stu01217_ann_divergence.png`](evidence/step8/step8_app_stu01217_ann_divergence.png)). |
| Lower boundary (`attendance_pct=0.0`) | `0.0, 87.2, 67.0, 7.9, 92.1` | Accepted `0.0`; Baseline `Medium` (`56.7`), Saved ANN **`High`** ([`step8_app_boundary_att0_high.png`](evidence/step8/step8_app_boundary_att0_high.png)). |
| Upper boundary (`att=100, eng=10`) | `100.0, 87.2, 67.0, 10.0, 92.1` | Accepted upper bounds; Consensus `Low` ([`step8_app_boundary_att100_low.png`](evidence/step8/step8_app_boundary_att100_low.png)). |
| Invalid input | `engagement_score=15` (`app.py`) | Rejected cleanly with `engagement_score: use a value from 0 to 10.` (`docs/evidence/step5/ui_validation_error.png`); prediction withheld. |
| Multi-case CSV parity | `python src/compare_step6_predictions.py --multi` & single-row check | `PASS` across 5 profiles (`STU-07286`, `STU-004`, `STU-005`, `STU-003`, `STU-001`) + `step8_ui_prediction.csv`. |
| Missing model resilience | Live Step 6 T07–T08 capture (`docs/evidence/step6/t07_*.png` & `t08_*.png`) | Removing `ann_student_performance.pkl` triggers `st.error` + `st.stop()`; restoring `.pkl` immediately recovers prediction cleanly. |

---

## Contributions and individual understanding

Every team member understands the full end-to-end SC03 workflow and explains their finished work, one design choice, and one known limitation:

1. **Abhishek (`@okayyyabhishek`) — Repository & Backend Lead**
   - *Finished work & files:* Branch management (`step-1` through `step-8-final-demo`), parity script (`src/compare_step6_predictions.py`), main web dashboard (`index.html`, `404.html`), final report (`report/final_report.md`/`.pdf`), and 8-slide deck (`presentation/project_presentation.pptx`/`.pdf`).
   - *Demo responsibility:* Problem framing, pipeline overview, live UI walkthrough, and code-to-UI parity demonstration.
   - *Design choice & limit:* Combined manual number entry with synchronized sliders and dark/light theming for projector clarity without altering `product_predict.py`; acknowledges static `index.html` client-side logic mirrors threshold heuristics while `app.py` executes the exact `.pkl` neural pipeline.

2. **Saumya Rawat (`@saumyaarawatt`) — Data & ML Lead**
   - *Finished work & files:* Synthetic 12,000-row dataset builder (`src/pipeline/build_dataset.py`), stratified splits (`data/processed/train.csv`, `val.csv`, `test.csv`), Step 3 ANN (`src/train_ann.py`, `models/ann_student_performance.pkl`, `models/ann_model_metadata.json`).
   - *Demo responsibility:* Data schema, synthetic assumptions, non-circular ground truth rules, and `MLPClassifier` architecture (`5 -> 16 -> 8 -> 3`).
   - *Design choice & limit:* Isolated `StandardScaler` inside a Scikit-learn `Pipeline` to prevent feature scale mismatch; notes synthetic data and raw fixture imputation remain simulated approximations requiring IRB-approved student data before real deployment.

3. **Aman Sharma (`@amansharma-link`) — Baseline & ML Support**
   - *Finished work & files:* Deterministic linear baseline (`src/baseline.py`, `src/compare_baseline.py`), Step 4 comparison tables (`data/reports/step4_comparison_metrics.csv`, `step4_test_comparison_full.csv`), confusion matrix & bar plots (`results/step4_*.png`).
   - *Demo responsibility:* Explain Baseline vs ANN trade-offs (`+5.83 pp` overall accuracy, `+25.71 pp` high-risk recall gain, and `STU-01217` exam collapse case).
   - *Design choice & limit:* Kept weighted baseline transparent (`30/30/20/10/10`) with programmatic `record_id` alignment; notes medium-risk recall is lower on the ANN (`71.28%` vs `81.28%` baseline) due to boundary overlap.

4. **Riya Gupta (`@riyargupta09-star`) — Testing & UI Lead**
   - *Finished work & files:* CLI validator (`src/validate_data.py`), Streamlit interface (`app.py`), unit test suite (`test_product_predict.py`), Step 6/7/8 test & rehearsal logs (`docs/STEP-6.md`, `docs/STEP-7.md`, `data/reports/step7_fresh_check.txt`, `step8_final_checks.txt`).
   - *Demo responsibility:* Live normal/boundary/invalid input testing and repeatable CSV verification.
   - *Design choice & limit:* Enforced finite-number and range checks in `validate_inputs()` prior to inference so invalid strings or out-of-range scores fail safely; notes UI tests cover representative cases rather than exhaustive browser automation.

---

## Final Handover & Visible Project Showcase Record

- **Public GitHub Repository:** `https://github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer`
- **Evidence Branch:** `step-8-final-demo`
- **Final Report:** [`report/final_report.md`](../report/final_report.md) & [`report/final_report.pdf`](../report/final_report.pdf)
- **Presentation (8 Slides, with Galgotias University Logo):** [`presentation/project_presentation.pptx`](../presentation/project_presentation.pptx) & [`presentation/project_presentation.pdf`](../presentation/project_presentation.pdf)
- **Saved-Model Demo Transcript & Captures:** [`data/reports/step8_demo_transcript.txt`](../data/reports/step8_demo_transcript.txt) & `docs/evidence/step8/step8_app_*.png`
- **Step 6 / 7 / 8 Records:** [`docs/STEP-6.md`](STEP-6.md), [`docs/STEP-7.md`](STEP-7.md), [`docs/STEP-8.md`](STEP-8.md)

### Project Showcase Copy & Required Credits
Because automated link checkers cannot reliably read LinkedIn posts behind login walls, the complete project showcase summary, public repository link, verified metrics, limitations, and team/university credits submitted on LinkedIn are recorded visibly below:

> **Project Showcase — SC03: Student Performance and Academic Intervention System**  
> **Problem:** Early academic risk indicators (attendance, continuous assessments, assignments, LMS engagement, and prior marks) are often reviewed separately late in a semester. SC03 evaluates all five anonymous continuous indicators together to estimate risk (`low`, `medium`, `high`) and recommend supportive, non-punitive faculty interventions.  
> **Method & Working Demo:** Trained a Scikit-learn `Pipeline` (`StandardScaler` + `MLPClassifier` `5 -> 16 -> 8 -> 3`, ReLU + Adam, seed 42) on a non-circular 12,000-row synthetic benchmark (`70/15/15` split with train-only post-split fixture imputation in `src/prepare_data.py`), exposed through our verified Streamlit saved-model application (`app.py`).  
> **Key Results ($N = 1,800$ held-out synthetic test rows):** `84.11%` Overall Accuracy (`+5.83 pp` vs `78.28%` weighted baseline), `0.8290` Macro F1 (vs `0.7704`), and `89.41%` High-Risk Recall (`+25.71 pp` vs `63.71%`).  
> **Limitations & Advisory Scope:** All dataset records and labels are 100% synthetic simulations (not real students); medium-risk recall is `71.28%` vs `81.28%` baseline due to two-sided threshold noise; outputs are advisory decision support where a human mentor makes the final decision.  
> **Public Repository:** `https://github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer`  
> **Credits:** Abhishek (`@okayyyabhishek`), Saumya Rawat (`@saumyaarawatt`), Aman Sharma (`@amansharma-link`), Riya Gupta (`@riyargupta09-star`) | **Faculty Guide:** Bipul Shahi | **Institution:** Galgotias University
