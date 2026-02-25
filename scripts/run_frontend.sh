#!/usr/bin/env bash
# Run Streamlit frontend (Git Bash / MINGW64)
cd "$(dirname "$0")/.."
if [ -f venv/Scripts/activate ]; then
  source venv/Scripts/activate
else
  echo "venv not found. Run: python -m venv venv"
  exit 1
fi
echo "Starting Streamlit frontend at http://localhost:8501"
streamlit run frontend/streamlit_app.py
