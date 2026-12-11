
import pandas as pd
import numpy as np


def analyze_dataset(df):
    """Generate a basic data-quality and statistical summary."""
    if df is None or df.empty:
        return {"error": "Dataset is empty or unavailable."}

    return {
        "total_records": int(len(df)),
        "total_columns": int(len(df.columns)),
        "columns": list(df.columns),
        "missing_values": {
            str(k): int(v)
            for k, v in df.isnull().sum().items()
            if v > 0
        },
        "duplicate_records": int(df.duplicated().sum()),
        "numeric_summary": df.describe(include=[np.number]).to_dict()
        if not df.select_dtypes(include=np.number).empty else {}
    }


def validate_gps_data(df, latitude_col, longitude_col):
    """Check whether GPS coordinates are valid."""
    if latitude_col not in df.columns or longitude_col not in df.columns:
        return {"error": "Latitude or longitude column not found."}

    lat = pd.to_numeric(df[latitude_col], errors="coerce")
    lon = pd.to_numeric(df[longitude_col], errors="coerce")

    valid = (
        lat.between(-90, 90) &
        lon.between(-180, 180) &
        lat.notna() &
        lon.notna()
    )

    return {
        "total_records": int(len(df)),
        "valid_gps_records": int(valid.sum()),
        "invalid_gps_records": int((~valid).sum())
    }


def find_top_categories(df, column, limit=10):
    """Find the most frequent categories."""
    if column not in df.columns:
        return {"error": f"Column '{column}' not found."}

    return df[column].value_counts(dropna=False).head(limit).to_dict()


def compare_years(datasets):
    """Compare record counts across supplied datasets."""
    result = {}

    for name, df in datasets.items():
        if df is not None:
            result[str(name)] = int(len(df))

    return result


def answer_question(question, datasets):
    """Answer questions using available accident datasets."""

    if not datasets:
        return {
            "answer": "No accident dataset is loaded. Please upload the accident data first.",
            "evidence": [],
            "limitation": "No data is available for analysis."
        }

    question = question.lower()
    evidence = []

    frames = {
        name: df for name, df in datasets.items()
        if isinstance(df, pd.DataFrame) and not df.empty
    }

    if not frames:
        return {
            "answer": "No valid dataset is available.",
            "evidence": [],
            "limitation": "Uploaded files are empty or invalid."
        }

    combined = pd.concat(frames.values(), ignore_index=True)
    total = len(combined)

    if any(word in question for word in ["total", "how many", "records", "accidents", "count"]):
        answer = f"The available datasets contain {total} accident records."
        evidence.append(f"Total records: {total}")

    elif any(word in question for word in ["missing", "duplicate", "quality", "clean"]):
        missing = int(combined.isnull().sum().sum())
        duplicates = int(combined.duplicated().sum())
        answer = (
            f"Data quality assessment: {missing} missing cells "
            f"and {duplicates} duplicate rows were detected."
        )
        evidence.extend([
            f"Missing cells: {missing}",
            f"Duplicate rows: {duplicates}"
        ])

    else:
        answer = (
            "I can analyze accident totals, missing values, duplicate records, "
            "available categories and GPS coordinates. Please ask a more specific question."
        )

    return {
        "answer": answer,
        "evidence": evidence,
        "limitation": (
            "Results depend on the datasets currently loaded. "
            "Record counts alone do not establish accident risk rates."
        )
    }
    
