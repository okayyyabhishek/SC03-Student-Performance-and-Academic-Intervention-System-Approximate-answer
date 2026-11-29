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
These observations distinguish **`app.py` (Streamlit UI on `:8501`, executing the actual saved `ann_student_performance.pkl` pipeline)** from **`index.html` (static client-side JS heuristic/presentation dashboard on `:8000`)**:

| Case | What was shown | Observed result |
| --- | --- | --- |
| Normal validation sample (`STU-07286`) | Load first row of `data/processed/validation.csv` and predict | Returned class `low`, label `Predicted low risk class`, intervention `Routine monitoring & check-in`, and educational notice. |
| Upper boundary | Set `attendance_pct=100`, `engagement_score=10` | Accepted upper bounds; returned class `low`. |
| Lower boundary | Set `attendance_pct=0` | Accepted lower bound; returned class `high`. |
| Invalid input | Set `engagement_score=15` (`app.py`) / `STU-BAD` `attendance_pct=112` (`index.html`) | Rejected cleanly with field-specific range error (`engagement_score: use a value from 0 to 10.` / `Attendance rate must be between 0 and 100`); prediction withheld. |
| Fresh Step 8 CSV parity | Exported `data/reports/step8_ui_prediction.csv` and ran `compare_step6_predictions.py` | `PASS` — all 5 inputs, class `low`, and label match `step5_ui_reference_prediction.csv`. |
| Baseline vs ANN example (`STU-004` / `STU-003` / `STU-01217`) | Compared rule-based score vs saved Step 3 ANN (`app.py`) and client heuristic (`index.html`) | In `app.py` (saved `.pkl`), `STU-004` returns `Medium`, `STU-003` returns `High`, and `STU-01217` returns `High` ($P=0.9421$ vs Baseline `55.82` `Medium`); `index.html` shows client-side JS heuristic preview only. |
| Missing model resilience | Live Step 6 T07–T08 capture (`docs/evidence/step6/t07_*.png` & `t08_*.png`) | Moving `ann_student_performance.pkl` triggers `st.error` + `st.stop()` in `app.py`; restoring `.pkl` immediately recovers prediction cleanly. |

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

## Final Handover & Project Showcase Links

- **Public GitHub Repository:** `https://github.com/okayyyabhishek/SC03-Student-Performance-and-Academic-Intervention-System-Approximate-answer`
- **Final Branch:** `step-8-final-demo`
- **Final Report:** [`report/final_report.md`](../report/final_report.md) & [`report/final_report.pdf`](../report/final_report.pdf)
- **Presentation (8 Slides):** [`presentation/project_presentation.pptx`](../presentation/project_presentation.pptx) & [`presentation/project_presentation.pdf`](../presentation/project_presentation.pdf)
- **Step 6 / 7 / 8 Records:** [`docs/STEP-6.md`](STEP-6.md), [`docs/STEP-7.md`](STEP-7.md), [`docs/STEP-8.md`](STEP-8.md)
- **LinkedIn Project Post URL:** `[Paste specific published LinkedIn post URL here before Step 8 portal submission — must include public GitHub link, project description, faculty guide @Bipul Shahi mention, and @Galgotias University mention]`
