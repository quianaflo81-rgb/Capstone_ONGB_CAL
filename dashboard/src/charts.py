import plotly.express as px
import streamlit as st

from .components import render_ai_panel


def plot_distribution(df, column_name: str, api_key: str | None = None) -> None:
    """Plot a histogram and optional AI analysis panel."""
    data = df[column_name].dropna()
    if column_name == "CurrWeightedTotGPA":
        data = data[data > 0]

    if len(data) == 0:
        st.warning(f"No data available for {column_name}.")
        return

    fig = px.histogram(
        x=data,
        nbins=30,
        labels={"x": column_name, "count": "Number of Students"},
        title=f"Distribution of {column_name}",
    )
    fig.update_layout(showlegend=False, xaxis_title=column_name, yaxis_title="Number of Students")
    st.plotly_chart(fig, use_container_width=True)

    render_ai_panel(fig, f"chart_{column_name}", f"Distribution of {column_name}", api_key)


def plot_boxplot_with_grouping(df, numeric_column: str, groupby_column: str, api_key: str | None = None) -> None:
    """Plot a grouped boxplot and optional AI analysis panel."""
    plot_df = df[[numeric_column, groupby_column]].dropna()
    if len(plot_df) == 0:
        st.warning(f"No data available for {numeric_column} grouped by {groupby_column}.")
        return

    if numeric_column == "CurrWeightedTotGPA":
        plot_df = plot_df[plot_df[numeric_column] > 0]

    if len(plot_df) == 0:
        st.warning("No valid data available after filtering.")
        return

    if groupby_column in ["Grade", "year"]:
        plot_df = plot_df.sort_values(groupby_column)

    category_orders = None
    if hasattr(plot_df[groupby_column], "cat"):
        category_orders = {groupby_column: plot_df[groupby_column].cat.categories.tolist()}

    fig = px.box(
        plot_df,
        x=groupby_column,
        y=numeric_column,
        title=f"{numeric_column} Distribution by {groupby_column}",
        labels={numeric_column: numeric_column, groupby_column: groupby_column},
        points="outliers",
        category_orders=category_orders,
    )
    fig.update_layout(showlegend=False, height=500)
    st.plotly_chart(fig, use_container_width=True)

    chart_key = f"chart_boxplot_{numeric_column}_{groupby_column}"
    render_ai_panel(fig, chart_key, f"{numeric_column} by {groupby_column}", api_key)


def plot_trend_by_year(df, numeric_column: str, api_key: str | None = None) -> None:
    """Plot a year trend chart and optional AI analysis panel."""
    plot_df = df[["year", numeric_column]].dropna()
    if len(plot_df) == 0:
        st.warning(f"No data available for {numeric_column} by year.")
        return

    if numeric_column == "CurrWeightedTotGPA":
        plot_df = plot_df[plot_df[numeric_column] > 0]

    if len(plot_df) == 0:
        st.warning("No valid data available after filtering.")
        return

    agg_df = plot_df.groupby("year", observed=True)[numeric_column].mean().reset_index()
    agg_df.columns = ["Year", numeric_column]
    agg_df["Year"] = agg_df["Year"].astype(str)
    agg_df = agg_df.sort_values("Year")

    if numeric_column == "chronic_absent":
        agg_df[numeric_column] = agg_df[numeric_column] * 100
        y_label = f"{numeric_column} (%)"
        tickformat = ".1f"
    elif numeric_column == "AttRate":
        y_label = f"{numeric_column} (Rate)"
        tickformat = ".2f"
    else:
        y_label = numeric_column
        tickformat = ".2f"

    fig = px.line(
        agg_df,
        x="Year",
        y=numeric_column,
        markers=True,
        title=f"{numeric_column} Trend by School Year",
        labels={"Year": "School Year", numeric_column: y_label},
    )
    fig.update_layout(yaxis=dict(tickformat=tickformat), height=500, xaxis=dict(type="category"))
    st.plotly_chart(fig, use_container_width=True)

    chart_key = f"chart_trend_{numeric_column}"
    render_ai_panel(fig, chart_key, f"{numeric_column} Trend", api_key)
