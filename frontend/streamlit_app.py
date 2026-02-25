"""
EIT Assistant – Streamlit prototype frontend.
Calls the FastAPI backend to summarize articles from URL or PDF.
"""

import os
import streamlit as st
import httpx

# Default API base URL (matches docker-compose port 9000 when using Docker)
DEFAULT_API_BASE = os.environ.get("EIT_API_BASE", "http://localhost:9000")
API_SUMMARIZE_URL = f"{DEFAULT_API_BASE}/api/summarize/url"
API_SUMMARIZE_PDF = f"{DEFAULT_API_BASE}/api/summarize/pdf"
API_HEALTH = f"{DEFAULT_API_BASE}/api/health"

# Page config
st.set_page_config(
    page_title="EIT Assistant",
    page_icon="📄",
    layout="centered",
)

st.title("📄 EIT Assistant")
st.caption("Summarize articles from a URL or upload a PDF.")

# Sidebar: API base URL for prototype testing
with st.sidebar:
    st.header("Settings")
    api_base = st.text_input(
        "API base URL",
        value=DEFAULT_API_BASE,
        help="Backend FastAPI base URL (e.g. http://localhost:9000 when API runs in Docker)",
    )
    summarize_url_endpoint = f"{api_base.rstrip('/')}/api/summarize/url"
    summarize_pdf_endpoint = f"{api_base.rstrip('/')}/api/summarize/pdf"
    health_endpoint = f"{api_base.rstrip('/')}/api/health"

    if st.button("Check API health"):
        try:
            r = httpx.get(health_endpoint, timeout=5)
            if r.is_success:
                st.success("API is reachable")
            else:
                st.error(f"API returned {r.status_code}")
        except Exception as e:
            st.error(f"Cannot reach API: {e}")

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
                    st.subheader("Summary")
                    st.write(data["summary"])
                    st.caption(f"Trace ID: `{data.get('trace_id', '')}`")
                except httpx.HTTPStatusError as e:
                    st.error(f"Error {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    st.error(f"Request failed: {e}")
