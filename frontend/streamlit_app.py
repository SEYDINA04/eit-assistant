"""
EIT Assistant – Streamlit prototype frontend.
Summarize from URL/PDF, ask questions about the document, and ask who the assistant is.
"""

import os
import streamlit as st
import httpx

# Default API base URL (matches docker-compose port 9000 when using Docker)
DEFAULT_API_BASE = os.environ.get("EIT_API_BASE", "http://localhost:9000")

# Page config
st.set_page_config(
    page_title="EIT Assistant",
    page_icon="📄",
    layout="centered",
)

st.title("📄 EIT Assistant")
st.caption("Summarize articles from a URL or PDF, then ask questions about the document.")

# Sidebar: API URL + Who is the assistant?
with st.sidebar:
    st.header("Settings")
    api_base = st.text_input(
        "API base URL",
        value=DEFAULT_API_BASE,
        help="Backend FastAPI base URL (e.g. http://localhost:9000 when API runs in Docker)",
    )
    base = api_base.rstrip("/")
    summarize_url_endpoint = f"{base}/api/summarize/url"
    summarize_pdf_endpoint = f"{base}/api/summarize/pdf"
    ask_endpoint = f"{base}/api/ask"
    health_endpoint = f"{base}/api/health"

    if st.button("Check API health"):
        try:
            r = httpx.get(health_endpoint, timeout=5)
            if r.is_success:
                st.success("API is reachable")
            else:
                st.error(f"API returned {r.status_code}")
        except Exception as e:
            st.error(f"Cannot reach API: {e}")

    st.divider()
    st.subheader("Who is the assistant?")
    if st.button("Present yourself"):
        with st.spinner("…"):
            try:
                r = httpx.post(
                    ask_endpoint,
                    json={"question": "Who are you? Please present yourself briefly.", "context": None},
                    timeout=30,
                )
                r.raise_for_status()
                data = r.json()
                st.info(data.get("answer", ""))
            except Exception as e:
                st.error(f"Request failed: {e}")

# Keep last summary for document Q&A
if "last_summary" not in st.session_state:
    st.session_state["last_summary"] = None

# Main: input mode
mode = st.radio(
    "Choose input",
    ["Summarize from URL", "Summarize from PDF"],
    horizontal=True,
)

if mode == "Summarize from URL":
    url = st.text_input("Article URL", placeholder="https://example.com/article")
    if st.button("Summarize URL"):
        if not url or not url.strip():
            st.warning("Please enter a URL.")
        else:
            with st.spinner("Fetching and summarizing…"):
                try:
                    r = httpx.post(
                        summarize_url_endpoint,
                        json={"url": url.strip()},
                        timeout=60,
                    )
                    r.raise_for_status()
                    data = r.json()
                    st.session_state["last_summary"] = data["summary"]
                    st.subheader("Summary")
                    st.write(data["summary"])
                    st.caption(f"Trace ID: `{data.get('trace_id', '')}`")
                except httpx.HTTPStatusError as e:
                    st.error(f"Error {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    st.error(f"Request failed: {e}")

else:
    pdf_file = st.file_uploader("Upload PDF", type=["pdf"], help="Max 20 MB")
    if st.button("Summarize PDF"):
        if pdf_file is None:
            st.warning("Please upload a PDF file.")
        else:
            with st.spinner("Extracting text and summarizing…"):
                try:
                    r = httpx.post(
                        summarize_pdf_endpoint,
                        files={"file": (pdf_file.name, pdf_file.getvalue(), "application/pdf")},
                        timeout=90,
                    )
                    r.raise_for_status()
                    data = r.json()
                    st.session_state["last_summary"] = data["summary"]
                    st.subheader("Summary")
                    st.write(data["summary"])
                    st.caption(f"Trace ID: `{data.get('trace_id', '')}`")
                except httpx.HTTPStatusError as e:
                    st.error(f"Error {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    st.error(f"Request failed: {e}")

# Ask a question about the document (or general question if no document)
st.divider()
st.subheader("Ask a question")
doc_context = st.session_state.get("last_summary")
if doc_context:
    st.caption("Ask about the summarized document above, or ask who the assistant is.")
else:
    st.caption("Summarize a URL or PDF first to ask about it, or ask who the assistant is (sidebar).")

ask_input = st.text_input("Your question", placeholder="e.g. What are the main conclusions? Who are you?")
if st.button("Get answer"):
    if not ask_input or not ask_input.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Thinking…"):
            try:
                r = httpx.post(
                    ask_endpoint,
                    json={"question": ask_input.strip(), "context": doc_context},
                    timeout=60,
                )
                r.raise_for_status()
                data = r.json()
                st.write("**Answer:**")
                st.write(data["answer"])
                st.caption(f"Trace ID: `{data.get('trace_id', '')}`")
            except httpx.HTTPStatusError as e:
                st.error(f"Error {e.response.status_code}: {e.response.text}")
            except Exception as e:
                st.error(f"Request failed: {e}")
