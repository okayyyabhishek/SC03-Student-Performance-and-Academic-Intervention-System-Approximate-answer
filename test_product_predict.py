"""SC03 Product V1 validation, recovery, and parity tests."""
import unittest
from pathlib import Path
from unittest.mock import patch

from src.compare_step6_predictions import compare_csv_pairs
from src.product_predict import FEATURES, ROOT, load_model, predict_one, validate_inputs


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.values = {name: "75.0" for name in FEATURES}
        self.values["engagement_score"] = "7.5"

    def test_normal(self):
        clean = validate_inputs(self.values)
        self.assertEqual(clean["attendance_pct"], 75.0)
        self.assertEqual(clean["engagement_score"], 7.5)

    def test_boundaries(self):
        for value in ("0", "100"):
            self.values["attendance_pct"] = value
            self.assertEqual(validate_inputs(self.values)["attendance_pct"], float(value))
        for value in ("0", "10"):
            self.values["engagement_score"] = value
            self.assertEqual(validate_inputs(self.values)["engagement_score"], float(value))

    def test_invalid_inputs(self):
        for value in ("-1", "105", "", "abc", "nan", "inf"):
            self.values["attendance_pct"] = value
            with self.assertRaises(ValueError):
                validate_inputs(self.values)
        for value in ("-1", "12", "invalid"):
            self.values["engagement_score"] = value
            with self.assertRaises(ValueError):
                validate_inputs(self.values)

    def test_negative_measurement(self):
        self.values["assessment_pct"] = "-5"
        with self.assertRaises(ValueError):
            validate_inputs(self.values)

    def test_missing_feature(self):
        self.values.pop("attendance_pct")
        with self.assertRaises(ValueError):
            validate_inputs(self.values)

    def test_missing_model_recovery(self):
        missing_dir = ROOT / "models" / "__missing_model_dir__"
        with patch("src.product_predict.MODEL_PATH", missing_dir / "ann_student_performance.pkl"):
            with self.assertRaises(FileNotFoundError):
                load_model()
        restored_model = load_model()
        out = predict_one(restored_model, self.values)
        self.assertIn(out["predicted_class"], {"low", "medium", "high"})

    def test_multi_case_app_script_parity(self):
        ref_csv = ROOT / "data" / "reports" / "step6_multi_case_reference.csv"
        app_csv = ROOT / "data" / "reports" / "step6_multi_case_app.csv"
        matched = compare_csv_pairs(ref_csv, app_csv)
        self.assertGreaterEqual(len(matched), 5)


if __name__ == "__main__":
    unittest.main()
