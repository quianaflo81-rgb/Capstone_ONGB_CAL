import pandas as pd


def apply_filters(
    df: pd.DataFrame,
    year_filter: list,
    grade_filter: list,
    eth_filter: list,
    sed_filter: list,
) -> pd.DataFrame:
    """Apply sidebar filters to the dashboard dataframe."""
    filtered_df = df.copy()

    if year_filter:
        filtered_df = filtered_df[filtered_df["year"].isin(year_filter)]
    if grade_filter:
        filtered_df = filtered_df[filtered_df["Grade"].isin(grade_filter)]
    if eth_filter:
        filtered_df = filtered_df[filtered_df["Eth"].isin(eth_filter)]
    if sed_filter:
        filtered_df = filtered_df[filtered_df["SED"].isin(sed_filter)]

    return filtered_df
