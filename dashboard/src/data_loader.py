import pandas as pd
import streamlit as st

from .config import DATA_PATH


@st.cache_data
def load_data(data_path: str = DATA_PATH) -> pd.DataFrame | None:
    """Load student data from a local CSV file."""
    try:
        return pd.read_csv(data_path)
    except FileNotFoundError:
        st.error(f"Data file not found at: {data_path}")
        return None
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return None


@st.cache_data
def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Convert columns to useful types and apply ordered categories."""
    df = df.copy()

    numeric_cols = [
        "AttRate",
        "DaysEnr",
        "DaysAbs",
        "Susp",
        "CurrWeightedTotGPA",
        "School_Homeless_Rate",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "chronic_absent" in df.columns:
        df["chronic_absent"] = pd.to_numeric(df["chronic_absent"], errors="coerce")

    if "year" in df.columns:
        year_order = sorted(df["year"].dropna().unique())
        df["year"] = pd.Categorical(df["year"], categories=year_order, ordered=True)

    if "Grade" in df.columns:
        grade_order = ["K", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
        actual_grades = df["Grade"].dropna().unique()
        existing_grades = [g for g in grade_order if g in actual_grades]
        if not existing_grades:
            existing_grades = sorted(actual_grades)
        df["Grade"] = pd.Categorical(df["Grade"], categories=existing_grades, ordered=True)

    return df
