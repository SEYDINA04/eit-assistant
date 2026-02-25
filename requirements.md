# EIT Assistant – Technical Requirements

## Local Development Setup

### 1. Create virtual environment

python -m venv venv

### 2. Activate virtual environment

Windows:
venv\Scripts\activate

Mac/Linux:
source venv/bin/activate

### 3. Install dependencies

pip install -r requirements.txt

## 1. Project Overview

Build a production-ready AI Assistant named "EIT Assistant".

The assistant must:
- Summarize articles from a URL
- Summarize uploaded PDF documents
- Have a defined personality (professional, visionary, concise)
- Be deployable on Fly.io
- Be Dockerized
- Include structured logging
- Include Trace ID middleware
- Handle exceptions gracefully
- Include unit tests

---

## 2. Architecture Requirements

Use Clean Architecture principles:

app/
- api/ (FastAPI routes)
- core/ (Pydantic models)
- services/ (business logic)
- middleware/ (trace id injection)
- utils/ (logger + personality)

Separation of concerns must be respected.

---

## 3. Functional Requirements

### 3.1 URL Summarization
- Accept HttpUrl
- Extract article text using newspaper3k
- Summarize using Gemini API
- Return summary + trace_id

### 3.2 PDF Summarization
- Accept UploadFile
- Extract text using PyPDF2
- Summarize
- Return summary + trace_id

### 3.3 Logging
- JSON logs
- logs/chatbot_logs.json
- Must auto-create logs folder

### 3.4 Middleware
- Generate UUID per request
- Add X-Trace-ID header

---

## 4. Non-Functional Requirements

- Must not crash on startup
- Must validate inputs strictly
- Must return HTTP 500 on internal errors
- Must support Docker deployment
- Must pass pytest tests

---

## 5. Deployment Requirements

- Dockerfile required
- fly.toml required
- App must run on port 8080
- Environment variable GEMINI_API_KEY required