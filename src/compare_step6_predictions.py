"""Compare SC03 reference CSVs with app outputs across one or multiple cases."""
import argparse
import csv
from math import isclose
from pathlib import Path

# Support running both from project root and from src/
try:
    from src.product_predict import FEATURES, ROOT
except ImportError:
    from product_predict import FEATURES, ROOT

REPORT_DIR = ROOT / "data" / "reports"


def read_predictions(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        raise ValueError(f"{path.name}: expected at least one prediction row.")
    for idx, row in enumerate(rows, start=1):
        for field in [*FEATURES, "predicted_class", "label"]:
            if not row.get(field):
                raise ValueError(f"{path.name} row {idx}: missing value for {field}.")
    return rows


def compare_csv_pairs(reference_path: Path, app_path: Path) -> list[dict[str, str]]:
    ref_rows = read_predictions(reference_path)
    app_rows = read_predictions(app_path)
    if len(ref_rows) != len(app_rows):
        raise ValueError(
            f"Row count mismatch: {reference_path.name} has {len(ref_rows)} rows, "
            f"{app_path.name} has {len(app_rows)} rows."
        )

    for idx, (reference, app) in enumerate(zip(ref_rows, app_rows), start=1):
        differences = [
            name
            for name in FEATURES
            if not isclose(
                float(reference[name]),
                float(app[name]),
                rel_tol=1e-9,
                abs_tol=1e-9,
            )
        ]
        differences.extend(
            name
            for name in ("predicted_class", "label")
            if reference[name].strip() != app[name].strip()
        )
        if differences:
            case_label = reference.get("case_id") or f"row {idx}"
            raise ValueError(f"{case_label}: different values in {', '.join(differences)}.")
    return app_rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "reference",
        type=Path,
        nargs="?",
        default=None,
    )
    parser.add_argument(
        "app_download",
        type=Path,
        nargs="?",
        default=None,
    )
    parser.add_argument(
        "--multi",
        action="store_true",
        help="Compare the 5-case multi-input CSV files in data/reports/.",
    )
    args = parser.parse_args()

    if args.multi:
        ref_path = args.reference or (REPORT_DIR / "step6_multi_case_reference.csv")
        app_path = args.app_download or (REPORT_DIR / "step6_multi_case_app.csv")
    else:
        ref_path = args.reference or (REPORT_DIR / "step5_ui_reference_prediction.csv")
        app_path = args.app_download or (REPORT_DIR / "step6_ui_prediction.csv")

    try:
        matched_rows = compare_csv_pairs(ref_path, app_path)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"FAIL: {error}\n")

    if len(matched_rows) == 1:
        app = matched_rows[0]
        print("PASS: All five inputs, the predicted class and the label match.")
        print(f"Class {app['predicted_class']} - {app['label']}")
    else:
        print(f"PASS: All {len(matched_rows)} comparison cases match across inputs, predicted_class, and label.")
        for idx, row in enumerate(matched_rows, start=1):
            cid = row.get("case_id", f"case_{idx}")
            print(f"  - {cid}: {row['predicted_class']} ({row['label']})")


if __name__ == "__main__":
    main()

