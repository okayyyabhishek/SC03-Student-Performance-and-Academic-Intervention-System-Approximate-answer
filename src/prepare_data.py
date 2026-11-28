"""
SC03 Student Performance and Academic Intervention System
Step 2 Reusable Data Preparation Pipeline
Meets Student Master Guide Step 2 Requirements (Actions 23, 43-47)
"""

from pathlib import Path
import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "student_performance_raw.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PREPARED_DIR = PROCESSED_DIR / "prepared"

FEATURE_COLUMNS = [
    "attendance_pct",
    "assessment_pct",
    "assignment_pct",
    "engagement_score",
    "prior_performance_pct",
]

REQUIRED_COLUMNS = [
    "record_id",
    "attendance_pct",
    "assessment_pct",
    "assignment_pct",
    "engagement_score",
    "prior_performance_pct",
    "risk_label",
]

NUMERIC_COLUMNS = [
    "attendance_pct",
    "assessment_pct",
    "assignment_pct",
    "engagement_score",
    "prior_performance_pct",
]

SEED = 42
VALIDATION_RATIO = 0.15
TEST_RATIO = 0.15


def deduplicate_data(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows without fitting any feature statistics."""
    return dataframe.drop_duplicates().reset_index(drop=True)


def validate_pre_imputation(dataframe: pd.DataFrame) -> None:
    """Validate required schema, targets, and non-null ranges before splitting."""
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in dataframe.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if dataframe["record_id"].isna().any() or dataframe["risk_label"].isna().any():
        raise ValueError("record_id and risk_label must not contain missing values.")

    valid_labels = {"low", "medium", "high"}
    if not dataframe["risk_label"].isin(valid_labels).all():
        raise ValueError("risk_label must contain only 'low', 'medium', or 'high'.")

    range_bounds = {
        "attendance_pct": (0.0, 100.0),
        "assessment_pct": (0.0, 100.0),
        "assignment_pct": (0.0, 100.0),
        "engagement_score": (0.0, 10.0),
        "prior_performance_pct": (0.0, 100.0),
    }
    for col, (low, high) in range_bounds.items():
        non_null = dataframe[col].dropna()
        if not non_null.between(low, high).all():
            raise ValueError(f"{col} values outside valid range {low} to {high}.")


def fit_feature_imputation(train_dataframe: pd.DataFrame) -> pd.Series:
    """Fit per-feature median values strictly on the training split."""
    medians = train_dataframe[FEATURE_COLUMNS].median()
    if medians.isna().any():
        raise ValueError("Training split has columns with all missing values.")
    return medians


def apply_feature_imputation(
    dataframe: pd.DataFrame, fill_values: pd.Series
) -> pd.DataFrame:
    """Apply pre-fitted training medians to a dataset split without refitting."""
    imputed = dataframe.copy()
    imputed[FEATURE_COLUMNS] = imputed[FEATURE_COLUMNS].fillna(fill_values)
    return imputed


def validate_data(dataframe: pd.DataFrame) -> None:
    """Validate cleaned academic data against the full schema contract."""
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in dataframe.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    missing_count = int(dataframe[REQUIRED_COLUMNS].isna().sum().sum())
    if missing_count > 0:
        raise ValueError(f"Missing values still present after cleaning: {missing_count}")

    if not dataframe["attendance_pct"].between(0.0, 100.0).all():
        raise ValueError("attendance_pct values outside valid range 0 to 100.")
    if not dataframe["assessment_pct"].between(0.0, 100.0).all():
        raise ValueError("assessment_pct values outside valid range 0 to 100.")
    if not dataframe["assignment_pct"].between(0.0, 100.0).all():
        raise ValueError("assignment_pct values outside valid range 0 to 100.")
    if not dataframe["engagement_score"].between(0.0, 10.0).all():
        raise ValueError("engagement_score values outside valid range 0 to 10.")
    if not dataframe["prior_performance_pct"].between(0.0, 100.0).all():
        raise ValueError("prior_performance_pct values outside valid range 0 to 100.")

    valid_labels = {"low", "medium", "high"}
    if not dataframe["risk_label"].isin(valid_labels).all():
        raise ValueError("risk_label must contain only 'low', 'medium', or 'high'.")

    duplicate_count = int(dataframe.duplicated().sum())
    if duplicate_count > 0:
        raise ValueError(f"Duplicate rows remain after cleaning: {duplicate_count}")


from sklearn.model_selection import train_test_split


def create_stratified_splits(
    dataframe: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Create reproducible balanced train, validation, and test datasets."""
    val_test_ratio = VALIDATION_RATIO + TEST_RATIO  # 0.30
    train_data, val_test_data = train_test_split(
        dataframe,
        test_size=val_test_ratio,
        random_state=SEED,
        stratify=dataframe["risk_label"],
    )

    validation_data, test_data = train_test_split(
        val_test_data,
        test_size=0.50,
        random_state=SEED,
        stratify=val_test_data["risk_label"],
    )

    return train_data, validation_data, test_data


def run_pipeline(
    raw_file: Path = RAW_FILE,
    output_dir: Path = PREPARED_DIR,
) -> dict[str, object]:
    """Run Step 2 fixture cleaning with strict post-split, train-only imputation."""
    raw_data = pd.read_csv(raw_file)

    duplicate_rows_before = int(raw_data.duplicated().sum())
    missing_values_before = int(raw_data[FEATURE_COLUMNS].isna().sum().sum())

    deduped_data = deduplicate_data(raw_data)
    validate_pre_imputation(deduped_data)

    # Split BEFORE any feature imputation to prevent validation/test data leakage
    train_raw, validation_raw, test_raw = create_stratified_splits(deduped_data)

    # Fit medians strictly on training rows, then apply identical fill values to val/test
    train_medians = fit_feature_imputation(train_raw)
    train_data = apply_feature_imputation(train_raw, train_medians).reset_index(drop=True)
    validation_data = apply_feature_imputation(validation_raw, train_medians).reset_index(drop=True)
    test_data = apply_feature_imputation(test_raw, train_medians).reset_index(drop=True)

    for split_df in (train_data, validation_data, test_data):
        validate_data(split_df)

    if len(train_data) + len(validation_data) + len(test_data) != len(deduped_data):
        raise ValueError("Split sizes do not match the deduplicated dataset size.")

    cleaned_data = pd.concat(
        [train_data, validation_data, test_data], ignore_index=True
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    cleaned_data.to_csv(output_dir / "student_performance_clean.csv", index=False)
    train_data.to_csv(output_dir / "train.csv", index=False)
    validation_data.to_csv(output_dir / "validation.csv", index=False)
    validation_data.to_csv(output_dir / "val.csv", index=False)
    test_data.to_csv(output_dir / "test.csv", index=False)

    print("SC03 STEP 2 DATA PIPELINE COMPLETED (TRAIN-ONLY IMPUTATION)")
    print("-" * 60)
    print(f"Raw rows: {len(raw_data)}")
    print(f"Missing values before cleaning: {missing_values_before}")
    print(f"Duplicate rows removed: {duplicate_rows_before}")
    print(f"Train-fitted medians: {train_medians.round(2).to_dict()}")
    print(f"Cleaned rows: {len(cleaned_data)}")
    print(f"Training rows: {len(train_data)}")
    print(f"Validation rows: {len(validation_data)}")
    print(f"Test rows: {len(test_data)}")
    print(f"Random seed: {SEED}")
    print("Output location:")
    print(output_dir)

    return {
        "train": train_data,
        "validation": validation_data,
        "test": test_data,
        "clean": cleaned_data,
        "train_medians": train_medians,
    }


if __name__ == "__main__":
    run_pipeline()
