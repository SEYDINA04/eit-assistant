@echo off
cd /d "%~dp0\.."
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo venv not found. Run: python -m venv venv
    pause
    exit /b 1
)
echo Starting Streamlit frontend at http://localhost:8501
streamlit run frontend\streamlit_app.py
