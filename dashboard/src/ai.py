import base64
import json

import requests
import streamlit as st

from .config import OPENAI_MODEL


def plotly_to_image(fig):
    """Convert a Plotly figure to PNG bytes."""
    try:
        return fig.to_image(format="png", width=1200, height=600)
    except Exception as e:
        st.warning(f"Could not convert chart to image: {str(e)}")
        return None


def encode_image_to_base64(image_bytes: bytes) -> str:
    """Encode image bytes to a base64 string."""
    return base64.b64encode(image_bytes).decode("utf-8")


def _post_openai_request(payload: dict, api_key: str) -> dict | str:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        json=payload,
        headers=headers,
        timeout=30,
    )
    if response.status_code != 200:
        return {"error": f"API Error: {response.status_code}", "details": response.text}
    return response.json()["choices"][0]["message"]["content"]


def analyze_chart_with_openai(image_base64: str, api_key: str, chart_title: str = "Chart") -> dict:
    """Send chart image to OpenAI API and return structured analysis."""
    try:
        payload = {
            "model": OPENAI_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f'''Analyze this student performance chart titled "{chart_title}" and provide insights in JSON format with the following structure:
{{
    "title": "Chart Title",
    "key_findings": ["Finding 1", "Finding 2", "Finding 3"],
    "trends": "Description of any trends observed",
    "anomalies": "Any unusual patterns or outliers",
    "recommendations": ["Recommendation 1", "Recommendation 2"],
    "data_quality": "Assessment of data quality and completeness"
}}''',
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{image_base64}"},
                        },
                    ],
                }
            ],
            "max_tokens": 1024,
        }

        content = _post_openai_request(payload, api_key)
        if isinstance(content, dict) and "error" in content:
            return content

        try:
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            if json_start != -1 and json_end > json_start:
                return json.loads(content[json_start:json_end])
            return {"error": "Could not parse JSON from response", "raw_text": content}
        except json.JSONDecodeError:
            return {"error": "Invalid JSON in response", "raw_text": content}
    except Exception as e:
        return {"error": f"Error analyzing chart: {str(e)}"}


def chat_with_openai(user_message: str, image_base64: str, api_key: str, chart_title: str = "Chart") -> str:
    """Have a conversation with OpenAI about the chart."""
    try:
        payload = {
            "model": OPENAI_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f'''You are an expert data analyst discussing a student performance chart titled "{chart_title}".
The user asks: {user_message}
Please provide a detailed, professional response about the chart data.''',
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{image_base64}"},
                        },
                    ],
                }
            ],
            "max_tokens": 1024,
        }

        content = _post_openai_request(payload, api_key)
        if isinstance(content, dict) and "error" in content:
            return f"Error: {content['error']}"
        return content
    except Exception as e:
        return f"Error: {str(e)}"
