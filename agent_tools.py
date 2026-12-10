
import pandas as pd
import numpy as np


def analyze_dataset(df):
    """Generate statistical information from accident data."""

    results = {
        "total_records": len(df),
        "total_columns": len(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_records": int(df.duplicated().sum()),
        "columns": list(df.columns)
    }

    numeric = df.select_dtypes(include=np.number)

    if not numeric.empty:
        results["numerical_statistics"] = (
            numeric.describe().round(2).to_dict()
        )

    return results


def validate_gps_data(df, latitude_col, longitude_col):
    """Validate GPS coordinates."""

    data = df.copy()

    data[latitude_col] = pd.to_numeric(
        data[latitude_col], errors="coerce"
    )

    data[longitude_col] = pd.to_numeric(
        data[longitude_col], errors="coerce"
    )

    valid = data.dropna(
        subset=[latitude_col, longitude_col]
    ).copy()

    valid = valid[
        valid[latitude_col].between(-90, 90)
        & valid[longitude_col].between(-180, 180)
    ]

    return valid


def compare_years(datasets):
    """Compare accident record totals across datasets."""

    comparison = []

    for year, df in datasets.items():
        comparison.append({
            "Year": year,
            "Accident Records": len(df)
        })

    return pd.DataFrame(comparison)


def find_top_categories(df, column, limit=10):
    """Find most frequently recorded categories."""

    if column not in df.columns:
        return pd.DataFrame()

    return (
        df[column]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .head(limit)
        .rename_axis("Category")
        .reset_index(name="Records")
    )
