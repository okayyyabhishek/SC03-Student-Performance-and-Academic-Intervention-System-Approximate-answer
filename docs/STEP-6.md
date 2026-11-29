# Step 6 - Testing and Validation

## Project, Environment & Simulated Data Notice
- **Project:** SC03 Student Performance and Academic Intervention System (instructor reference adapted).
- **Branch:** `step-6-testing`.
- **Python and dependencies:** Python 3.11.9, pandas 2.2.2, scikit-learn 1.5.1, streamlit 1.67.0.
- **Launch from the repository root:** `python -m streamlit run app.py` (port `8501`).
- **Simulated Data Notice:** **All dataset partitions (`train.csv`, `validation.csv`, `test.csv` — 12,000 rows), `sample_input.csv` (`STU-001`..`STU-020`), `STU-07286`, and test targets (`risk_label`) are 100% simulated synthetic records** generated parametrically via `src/pipeline/build_dataset.py` (`seed=42`). They are **not real student observations** or institutional grading records.

---

## Planned Tests and Observed Results

| ID | Input or action | Expected behaviour | Actual observed result | Status |
|---|---|---|---|---|
| **T01** | Normal validation sample (`STU-07286`: `100.0, 87.2, 67.0, 7.9, 92.1`) via `app.py` | Display Low risk class, intervention, simulated-data notice, and CSV download | Showed Baseline `Low` (`86.7`) and ANN `Low` (`Routine monitoring & check-in`), with CSV download; matches [`docs/evidence/step6/t01_stu07286_low_risk.png`](evidence/step6/t01_stu07286_low_risk.png) | **PASS** |
| **T02** | Lower boundary (`attendance=0`, other features fixed) | Accept lower limit `0.0` and classify High risk | Accepted `0.0` cleanly without error; predicted `high` risk | **PASS** |
| **T03** | Upper boundary (`attendance=100, engagement=10`) & Multi-case check (`STU-004`, `STU-005`, `STU-003`, `STU-001`) | Accept upper bounds (`0..100`, `0..10`) and classify Low/Medium/High identically between UI and `predict_one()` | Live app matched `predict_one()` on all 5 profiles (`STU-07286` low, `STU-004` medium, `STU-005` medium, `STU-003` high, `STU-001` low); see [`docs/evidence/step6/t02_stu004_model_divergence.png`](evidence/step6/t02_stu004_model_divergence.png) & [`t03_stu005_medium_risk.png`](evidence/step6/t03_stu005_medium_risk.png) | **PASS** |
| **T04** | Out-of-bounds `engagement_score=15` (Step 5 live UI + `validate_inputs`) | Reject with range error and withhold prediction | Displayed `engagement_score: use a value from 0 to 10.` (`docs/evidence/step5/ui_validation_error.png`) and raised `ValueError` in `test_product_predict.py` | **PASS** |
| **T05** | Non-numeric `'abc'` as `prior_performance_pct` | Reject with numeric parse error | `validate_inputs()` raised `ValueError` (`enter a number`) verified in `test_invalid_inputs` | **PASS** |
| **T06** | Missing/blank `assignment_pct` | Reject blank/missing field | `validate_inputs()` raised `ValueError` verified in `test_missing_feature` | **PASS** |
| **T07** | **Missing-model test:** Temporarily move `models/ann_student_performance.pkl` aside and reload live `app.py` + call `load_model()` | Clear Streamlit cache cleanly, explain missing artifact, and stop before rendering predictions (no silent fallback) | Live app rendered `The saved model could not be loaded: Saved model or metadata is missing. Restore your Step 3 files.` + restore instructions (`st.stop()`); screenshot in [`docs/evidence/step6/t07_missing_model_error.png`](evidence/step6/t07_missing_model_error.png) and timestamped log in [`missing_model_recovery_log.txt`](evidence/step6/missing_model_recovery_log.txt) | **PASS** |
| **T08** | **Recovery test:** Restore `models/ann_student_performance.pkl`, reload `app.py`, and re-test `STU-07286` | `load_model()` succeeds and live UI resumes exact predictions | Live app reloaded cleanly and predicted `STU-07286` $\rightarrow$ `Low` risk; screenshot in [`docs/evidence/step6/t08_missing_model_recovered.png`](evidence/step6/t08_missing_model_recovered.png) and automated in `test_missing_model_recovery` | **PASS** |
| **T09** | Run `python src/compare_step6_predictions.py --multi` (and single-row mode) | Compare 5 diverse simulated inputs between offline `product_predict.py` CSV and live `app.py` captures | Reported `PASS: All 5 comparison cases match across inputs, predicted_class, and label.` plus single-row `PASS` on `step5_ui_reference_prediction.csv` vs `step6_ui_prediction.csv` | **PASS** |
| **T10** | Run `python -m unittest -v test_product_predict` | All boundary, invalid input, missing-model recovery, and multi-case parity unit tests pass | All **7 tests** passed (`Ran 7 tests`, `OK`), plus `18/18` passing in `pytest tests` | **PASS** |

---

## Reproducible Evidence Artifacts (No Mockups)
All screenshots are direct browser captures from the running Streamlit application (`app.py`):
- **Step 6 Live Running-App Captures (`docs/evidence/step6/`):**
  - [`t01_stu07286_low_risk.png`](evidence/step6/t01_stu07286_low_risk.png) — `STU-07286` (`Low` risk consensus + CSV download button + simulated notice)
  - [`t02_stu004_model_divergence.png`](evidence/step6/t02_stu004_model_divergence.png) — `STU-004` (`Medium` risk profile + indicator bars)
  - [`t03_stu005_medium_risk.png`](evidence/step6/t03_stu005_medium_risk.png) — `STU-005` (`Medium` boundary profile)
  - [`t07_missing_model_error.png`](evidence/step6/t07_missing_model_error.png) — Live missing-model alert halting prediction cleanly when `ann_student_performance.pkl` is removed
  - [`t08_missing_model_recovered.png`](evidence/step6/t08_missing_model_recovered.png) — Live app recovered cleanly immediately after restoring `ann_student_performance.pkl`
  - [`missing_model_recovery_log.txt`](evidence/step6/missing_model_recovery_log.txt) — Timestamped terminal & DOM verification log of remove $\rightarrow$ fail $\rightarrow$ restore $\rightarrow$ recover
- **Step 5 Live Captures (`docs/evidence/step5/`):** Replaced earlier mockups cleanly with live running-app captures (`ui_input_form.png`, `ui_successful_result.png`, `ui_validation_error.png`).
- **Multi-Case Comparison CSVs:** [`data/reports/step6_multi_case_reference.csv`](../data/reports/step6_multi_case_reference.csv) and [`data/reports/step6_multi_case_app.csv`](../data/reports/step6_multi_case_app.csv), verified programmatically by [`src/compare_step6_predictions.py`](../src/compare_step6_predictions.py).

---

## Failures Caught, Fixes Applied & Retests
1. **Caught Silent Missing-Model Fallback in `app.py`:** Initially `app.py` cached `get_model()` and fell back to hardcoded `"Medium"` values when `ann_student_performance.pkl` was missing instead of stopping cleanly. Fixed by checking `MODEL_ARTIFACT.is_file()` & `META_ARTIFACT.is_file()`, clearing `get_model.clear()`, displaying `st.error(...)` + restore guidance, and calling `st.stop()`. Retested live (`t07` $\rightarrow$ `t08`) and in `test_missing_model_recovery`.
2. **Caught HTML Code-Block Indentation Bug in Feature Chart:** Indented `chart_rows` HTML inside `st.markdown` caused `</tbody></table>` to render in a preformatted box. Removed excess indentation and re-verified cleanly in live screenshots.
3. **Expanded Single-Row Check to Multi-Case Parity:** Extended `src/compare_step6_predictions.py` (`--multi`) to verify **5 simulated profiles** spanning Low, Medium, High, and boundary inputs between `product_predict.py` and the live `app.py` DOM (`7/7` unit tests passing).
4. **Removed All Mockup Generators/Images:** Removed `scripts/generate_evidence_screenshots.py` and replaced all earlier mockup screenshots with live headless Chrome captures of `app.py`.

---

## Known Limits
- **100% Simulated Synthetic Data:** All dataset splits (`train.csv`, `validation.csv`, `test.csv`), `sample_input.csv`, and comparison cases are generated synthetically (`seed=42`). Passing tests and UI/script parity verify software correctness and model integration, **not** empirical accuracy on real university students.
- **Advisory Decision-Support Only:** SC03 outputs are recommendations for faculty mentors; automated punitive or disciplinary actions are strictly excluded.
- **Environment Tested:** Verified on Windows 11 with Python 3.11.9 and Chromium (`localhost:8501` / `localhost:8000`).

---

## Contributions
- **Abhishek (`@okayyyabhishek`) — Repository & Backend Lead:** Implemented `src/compare_step6_predictions.py` (`--multi` parity), fixed missing-model handling in `app.py`, and synchronized Step 6 fixes on GitHub.
- **Saumya Rawat (`@saumyaarawatt`) — Data & ML Lead:** Verified boundary and multi-case simulated inputs against Step 2/3 model artifacts.
- **Aman Sharma (`@amansharma-link`) — Baseline & ML Support:** Verified `step6_multi_case_reference.csv` vs `step6_multi_case_app.csv` and reproducible missing-model recovery (`T07-T08`).
- **Riya Gupta (`@riyargupta09-star`) — Testing & UI Lead:** Updated `test_product_predict.py` (`7/7` OK), captured live Streamlit running-app screenshots (`t01`–`t08`), and updated `docs/STEP-6.md`.
