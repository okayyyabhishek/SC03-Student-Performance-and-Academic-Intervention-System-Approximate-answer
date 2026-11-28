# Step 8 - Final Demonstration and Handover

## Project and checked version
- **Project:** SC03 Student Performance and Academic Intervention System
- **Branch:** `step-8-final-demo`, created from `step-7-final-documentation`
- **Tested published code/documentation commit:** `0ddc9d9` *(Note: documentation commits adding `STEP-8.md` and `step8_final_checks.txt` carry a subsequent commit ID while keeping code, model, and reports identical to `0ddc9d9`)*
- **Date:** 28 November 2026
- **Status / Context:** Prepared for final submission and demonstration review. No faculty approval is claimed until formally reviewed and recorded on the portal.

---

## Final checks and repeatability
Recorded verbatim in [`data/reports/step8_final_checks.txt`](../data/reports/step8_final_checks.txt):

1. **Input validation unit tests (`python -m unittest -v test_product_predict`):** Ran 5 validation tests (`test_normal`, `test_boundaries`, `test_invalid_inputs`, `test_negative_measurement`, `test_missing_feature`) $\rightarrow$ **5/5 OK** (`Exit code: 0`).
2. **Repeated CSV comparison (`python src/compare_step6_predictions.py data/reports/step5_ui_reference_prediction.csv data/reports/step8_ui_prediction.csv`):** Verified fresh Step 8 output (`data/reports/step8_ui_prediction.csv`) against Step 5 reference CSV on `STU-07286` $\rightarrow$ **`PASS: All five inputs, the predicted class and the label match. Class low - Predicted low risk class`**.
3. **Core dataset & baseline tests (`python -m pytest tests`):** **18 passed in 8.64s** (`tests/test_baseline.py` and `tests/test_dataset.py`).
4. **Separate-environment verification:** Clean `.venv` check using `requirements-step7-runtime.txt` documented in [`data/reports/step7_fresh_check.txt`](../data/reports/step7_fresh_check.txt) (`No broken requirements found.`).

---

## Demonstration observations and follow-up
These observations were recorded during final technical verification against commit `0ddc9d9` across the Streamlit app (`app.py`) and web interface (`index.html`):

| Case | What was shown | Observed result |
| --- | --- | --- |
| Normal validation sample (`STU-07286`) | Load first row of `data/processed/validation.csv` and predict | Returned class `low`, label `Predicted low risk class`, intervention `Routine monitoring & check-in`, and educational notice. |
| Upper boundary | Set `attendance_pct=100`, `engagement_score=10` | Accepted upper bounds; returned class `low`. |
| Lower boundary | Set `attendance_pct=0` | Accepted lower bound; returned class `high`. |
| Invalid input | Set `engagement_score=15` (`app.py`) / `STU-BAD` `attendance_pct=112` (`index.html`) | Rejected cleanly with field-specific range error (`engagement_score: use a value from 0 to 10.` / `Attendance rate must be between 0 and 100`); prediction withheld. |
| Fresh Step 8 CSV parity | Exported `data/reports/step8_ui_prediction.csv` and ran `compare_step6_predictions.py` | `PASS` — all 5 inputs, class `low`, and label match `step5_ui_reference_prediction.csv`. |
| Baseline vs ANN example (`STU-004` / `STU-01217`) | Compared rule-based score vs Step 3 ANN on borderline/exam-collapse inputs | `STU-004`: Baseline `61.7` (`medium`) vs ANN (`high` warning example on dashboard); `STU-01217`: Baseline `55.82` (`medium`) vs ANN (`high`, $P=0.9421$). |
| Missing model resilience | Preserved from Step 6 evidence (`docs/STEP-6.md`, test T07–T08) | App explains missing file and stops safely before rendering prediction form. |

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
