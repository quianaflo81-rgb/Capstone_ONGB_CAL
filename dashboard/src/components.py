import streamlit as st

from .ai import analyze_chart_with_openai, chat_with_openai, encode_image_to_base64, plotly_to_image


def initialize_session_state() -> None:
    """Initialize Streamlit session state values used by the app."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = {}


def display_chart_analysis(analysis: dict) -> None:
    """Display chart analysis results in a clean layout."""
    if "error" in analysis:
        st.error(f"Error: {analysis['error']}")
        if "raw_text" in analysis:
            st.info(f"Raw response: {analysis['raw_text']}")
        return

    col1, col2 = st.columns([1, 1])
    with col1:
        if analysis.get("key_findings"):
            st.markdown("**Key Findings**")
            for finding in analysis["key_findings"]:
                st.markdown(f"• {finding}")

    with col2:
        if analysis.get("recommendations"):
            st.markdown("**Recommendations**")
            for rec in analysis["recommendations"]:
                st.markdown(f"• {rec}")

    if "trends" in analysis:
        st.markdown("**Trends**")
        st.write(analysis["trends"])

    if "anomalies" in analysis:
        st.markdown("**Anomalies**")
        st.write(analysis["anomalies"])


def render_ai_panel(fig, chart_key: str, chart_title: str, api_key: str | None) -> None:
    """Reusable component for chart analysis and chart-specific chat."""
    if not api_key:
        return

    if st.button("🤖 Analyze this chart", key=f"analyze_{chart_key}"):
        img_bytes = plotly_to_image(fig)
        if img_bytes:
            image_base64 = encode_image_to_base64(img_bytes)
            st.session_state[chart_key] = image_base64
            st.session_state[f"{chart_key}_title"] = chart_title

            with st.spinner("Analyzing chart..."):
                analysis = analyze_chart_with_openai(image_base64, api_key, chart_title)
                display_chart_analysis(analysis)

            st.divider()

    if chart_key in st.session_state:
        st.markdown("**Ask me about this chart:**")

        messages_key = f"{chart_key}_messages"
        if messages_key in st.session_state:
            for msg in st.session_state[messages_key]:
                if msg["role"] == "user":
                    st.write(f"**You:** {msg['content']}")
                else:
                    st.write(f"**AI:** {msg['content']}")

        col_input, col_send = st.columns([4, 1])
        with col_input:
            user_question = st.text_input(
                "Your question:",
                key=f"input_{chart_key}",
                label_visibility="collapsed",
            )

        with col_send:
            send_button = st.button("Send", key=f"send_{chart_key}")

        if send_button and user_question:
            if messages_key not in st.session_state:
                st.session_state[messages_key] = []

            st.session_state[messages_key].append({"role": "user", "content": user_question})

            with st.spinner("Thinking..."):
                image_base64 = st.session_state[chart_key]
                stored_title = st.session_state[f"{chart_key}_title"]
                response = chat_with_openai(user_question, image_base64, api_key, stored_title)
                st.session_state[messages_key].append({"role": "assistant", "content": response})

            st.rerun()
