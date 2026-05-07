import streamlit as st

from src.charts import plot_boxplot_with_grouping, plot_distribution, plot_trend_by_year
from src.components import initialize_session_state
from src.config import APP_TITLE
from src.data_loader import load_data, preprocess_data
from src.filters import apply_filters
from src.metrics import compute_metrics
from src.sidebar import render_sidebar


st.set_page_config(page_title=APP_TITLE, layout="wide")
initialize_session_state()


def render_kpis(filtered_data) -> None:
    total_students, avg_attendance, avg_gpa, chronic_ratio = compute_metrics(filtered_data)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Students", f"{total_students:,}")
    with col2:
        st.metric("Average Attendance Rate", f"{avg_attendance:.1%}")
    with col3:
        st.metric("Average GPA", f"{avg_gpa:.2f}")
    with col4:
        st.metric("Chronic Absent Ratio", f"{chronic_ratio:.1f}%")


def render_distribution_section(filtered_data, api_key: str | None) -> None:
    st.subheader("Distribution Analysis")

    numeric_columns = ["CurrWeightedTotGPA", "AttRate", "DaysAbs", "DaysEnr", "Susp"]
    available_columns = [col for col in numeric_columns if col in filtered_data.columns]

    col_dist_metric, col_dist_filter = st.columns(2)
    with col_dist_metric:
        selected_column = st.selectbox(
            "Select metric to visualize",
            options=available_columns,
            index=0,
            key="dist_metric",
        )

    with col_dist_filter:
        filter_type = st.selectbox(
            "Filter by",
            options=["None", "Grade", "Eth", "SED", "year"],
            index=0,
            key="dist_filter_type",
        )

    dist_data = filtered_data.copy()
    if filter_type == "Grade":
        grade_options = sorted(filtered_data["Grade"].dropna().unique())
        selected = st.multiselect(
            "Select Grade(s) for distribution",
            options=grade_options,
            default=grade_options[:3],
            key="dist_grade_filter",
        )
        dist_data = dist_data[dist_data["Grade"].isin(selected)]
    elif filter_type == "Eth":
        eth_options = sorted(filtered_data["Eth"].dropna().unique())
        selected = st.multiselect(
            "Select Ethnicity for distribution",
            options=eth_options,
            default=eth_options[:2],
            key="dist_eth_filter",
        )
        dist_data = dist_data[dist_data["Eth"].isin(selected)]
    elif filter_type == "SED":
        sed_options = sorted(filtered_data["SED"].dropna().unique())
        selected = st.multiselect(
            "Select SED for distribution",
            options=sed_options,
            default=sed_options,
            key="dist_sed_filter",
        )
        dist_data = dist_data[dist_data["SED"].isin(selected)]
    elif filter_type == "year":
        year_options = sorted(filtered_data["year"].dropna().unique())
        selected = st.multiselect(
            "Select Year(s) for distribution",
            options=year_options,
            default=year_options,
            key="dist_year_filter",
        )
        dist_data = dist_data[dist_data["year"].isin(selected)]

    plot_distribution(dist_data, selected_column, api_key)


def render_boxplot_section(filtered_data, api_key: str | None) -> None:
    st.subheader("Boxplot Analysis - Grouped Comparison")

    col_box_metric, col_box_group = st.columns(2)
    with col_box_metric:
        numeric_columns_box = ["CurrWeightedTotGPA", "AttRate", "DaysAbs", "DaysEnr", "Susp"]
        available_numeric = [col for col in numeric_columns_box if col in filtered_data.columns]
        selected_numeric = st.selectbox(
            "Select metric for boxplot",
            options=available_numeric,
            index=0,
            key="boxplot_metric",
        )

    with col_box_group:
        groupby_columns = ["Grade", "Eth", "SED", "year"]
        available_groupby = [col for col in groupby_columns if col in filtered_data.columns]
        selected_groupby = st.selectbox(
            "Group by",
            options=available_groupby,
            index=0,
            key="boxplot_groupby",
        )

    plot_boxplot_with_grouping(filtered_data, selected_numeric, selected_groupby, api_key)


def render_trend_section(filtered_data, api_key: str | None) -> None:
    st.subheader("Trend Analysis by School Year")

    numeric_columns_trend = [
        "chronic_absent",
        "AttRate",
        "CurrWeightedTotGPA",
        "DaysAbs",
        "DaysEnr",
        "Susp",
    ]
    available_trend = [col for col in numeric_columns_trend if col in filtered_data.columns]

    selected_trend = st.selectbox(
        "Select metric for trend analysis",
        options=available_trend,
        index=0,
        key="trend_metric",
    )

    plot_trend_by_year(filtered_data, selected_trend, api_key)


def main() -> None:
    raw_data = load_data()
    if raw_data is None:
        st.error("Failed to load data. Please check your data file and try again.")
        return

    data = preprocess_data(raw_data)
    st.title(APP_TITLE)

    api_key, year_filter, grade_filter, eth_filter, sed_filter = render_sidebar(data)
    filtered_data = apply_filters(data, year_filter, grade_filter, eth_filter, sed_filter)

    if len(filtered_data) == 0:
        st.warning("No data available for current filters.")
        return

    render_kpis(filtered_data)
    st.divider()

    render_distribution_section(filtered_data, api_key)
    st.divider()

    render_boxplot_section(filtered_data, api_key)
    st.divider()

    render_trend_section(filtered_data, api_key)


if __name__ == "__main__":
    main()
