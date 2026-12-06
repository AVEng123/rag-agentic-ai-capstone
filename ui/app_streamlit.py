"""Streamlit user interface for the capstone API."""

import requests
import streamlit as st


DEFAULT_API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="RAG Capstone", page_icon="ðŸ“š")
st.title("RAG Capstone")
st.caption("Ask a technical question through the FastAPI pipeline.")

api_url = st.sidebar.text_input("API URL", value=DEFAULT_API_URL)
question = st.text_area(
    "Question",
    value="What is retrieval-augmented generation?",
    height=120,
)

if st.button("Ask"):
    if not question.strip():
        st.warning("Enter a question.")
    else:
        try:
            response = requests.post(
                f"{api_url}/ask_batched",
                json={"question": question},
                timeout=60,
            )
            response.raise_for_status()
            payload = response.json()
            st.markdown(payload["content"])
            st.caption(
                f"Retries: {payload['retries']} | "
                f"Estimated cost: ${payload['cost_usd']:.6f}"
            )
        except requests.RequestException as error:
            st.error(f"API request failed: {error}")
