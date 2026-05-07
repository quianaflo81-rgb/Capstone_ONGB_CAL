import pandas as pd


def compute_metrics(df: pd.DataFrame) -> tuple[int, float, float, float]:
    """Compute KPI metrics from filtered data."""
    total_students = len(df)

    att_rate_data = df["AttRate"].dropna()
    avg_attendance = att_rate_data.mean() if len(att_rate_data) > 0 else 0

    gpa_data = df["CurrWeightedTotGPA"].dropna()
    gpa_data = gpa_data[gpa_data > 0]
    avg_gpa = gpa_data.mean() if len(gpa_data) > 0 else 0

    chronic_data = df["chronic_absent"].dropna()
    chronic_ratio = (chronic_data.sum() / len(chronic_data) * 100) if len(chronic_data) > 0 else 0

    return total_students, avg_attendance, avg_gpa, chronic_ratio
