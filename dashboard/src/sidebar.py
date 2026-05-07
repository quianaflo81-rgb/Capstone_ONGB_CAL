import streamlit as st

from .config import get_app_password, get_openai_api_key


def render_sidebar(data):
    """Render access control and filter widgets, returning selected filters and API key."""
    st.sidebar.header("🔐 Access Control")
    st.sidebar.markdown("Enter your password to enable AI-powered chart analysis")

    password_input = st.sidebar.text_input(
        "Password",
        type="password",
        help="Enter password to unlock AI features",
    )

    api_key = None
    if password_input:
        if password_input == get_app_password():
            api_key = get_openai_api_key()
            if not api_key:
                st.sidebar.error("⚠️ API key not configured.")
            else:
                st.sidebar.success("✅ Password correct! AI Analysis enabled.")
        else:
            st.sidebar.error("❌ Incorrect password.")

    st.sidebar.divider()
    st.sidebar.header("📊 Data Filters")

    year_options = sorted(data["year"].dropna().unique())
    grade_options = sorted(data["Grade"].dropna().unique())
    eth_options = sorted(data["Eth"].dropna().unique())
    sed_options = sorted(data["SED"].dropna().unique())

    year_filter = st.sidebar.multiselect("Select Year", options=year_options, default=year_options)
    grade_filter = st.sidebar.multiselect("Select Grade", options=grade_options, default=grade_options)
    eth_filter = st.sidebar.multiselect("Select Ethnicity", options=eth_options, default=eth_options)
    sed_filter = st.sidebar.multiselect("Select SED", options=sed_options, default=sed_options)

    st.sidebar.divider()
    return api_key, year_filter, grade_filter, eth_filter, sed_filter
