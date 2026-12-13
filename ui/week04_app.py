"""Interactive Streamlit client for the existing Week 4 FastAPI service."""
from __future__ import annotations
import os
import httpx
import streamlit as st

st.set_page_config(page_title="RAG Capstone | Week 4", page_icon="💬", layout="centered")
st.title("RAG Capstone")
st.caption("Week 4 | Structured answers, streaming and cost visibility")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Connection")
    base_url = st.text_input("FastAPI URL", value=os.getenv("CAPSTONE_API_URL", "http://127.0.0.1:8000")).rstrip("/")
    mode = st.radio("Answer mode", ["Structured answer", "Streaming"], index=0)
    if st.button("Check API health", use_container_width=True):
        try:
            with httpx.Client(timeout=10.0) as client:
                r = client.get(f"{base_url}/health")
                r.raise_for_status()
                data = r.json()
            st.success(f"Connected | provider: {data.get('provider', 'unknown')}")
        except (httpx.HTTPError, ValueError) as exc:
            st.error(f"API unavailable: {exc}")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.history = []
        st.rerun()
    st.info("Fake mode is for testing. Its zero cost and default confidence are not measured model results.")

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["text"])
        if item.get("metadata"):
            st.caption(item["metadata"])

question = st.chat_input("Ask a question about your documents or RAG...")
if question:
    st.session_state.history.append({"role": "user", "text": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            if mode == "Structured answer":
                with st.spinner("Generating answer..."):
                    with httpx.Client(timeout=90.0) as client:
                        response = client.post(f"{base_url}/ask_batched", json={"question": question})
                        response.raise_for_status()
                        data = response.json()
                answer = data["content"]
                st.markdown(answer)
                metadata = (
                    f"Schema: {data.get('schema_version', '?')} | "
                    f"Confidence: {data.get('confidence', '?')} | "
                    f"Cost (USD): {data.get('cost_usd', '?')} | "
                    f"Retries: {data.get('retries', '?')}"
                )
                st.caption(metadata)
                sources = data.get("sources") or []
                if sources:
                    with st.expander("Sources"):
                        for source in sources:
                            st.write(str(source))
                st.session_state.history.append({"role": "assistant", "text": answer, "metadata": metadata})
            else:
                def chunks():
                    with httpx.Client(timeout=90.0) as client:
                        with client.stream("POST", f"{base_url}/ask", json={"question": question}) as response:
                            response.raise_for_status()
                            for text in response.iter_text():
                                if text:
                                    yield text
                answer = st.write_stream(chunks())
                if not isinstance(answer, str):
                    answer = "".join(str(part) for part in answer)
                st.caption("Streaming text endpoint: no per-answer metadata in this response.")
                st.session_state.history.append({"role": "assistant", "text": answer})
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            st.error(f"Request failed: {exc}")
            st.info("Check that Uvicorn is running and the API URL is correct.")
