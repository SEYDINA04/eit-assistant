# EIT Assistant – Deployment

## Prerequisites

- **GEMINI_API_KEY** from [Google AI Studio](https://aistudio.google.com/apikey)
- **GEMINI_MODEL_ID=gemini-2.5-flash** — set this in `.env` so summarization works (code defaults to it, but setting it explicitly is recommended for deployment)

---

## 1. Docker (recommended)

### Build and run with Docker Compose

```bash
# Ensure .env contains GEMINI_API_KEY=your_key
docker compose up --build
```

API: **http://localhost:8080**  
- Health: `GET http://localhost:8080/api/health`  
- Docs: `http://localhost:8080/docs`

### Run with plain Docker

```bash
docker build -t eit-assistant .
docker run -p 8080:8080 --env-file .env eit-assistant
```

---

## 2. Cloud platforms

### Google Cloud Run

```bash
# Build and push (replace PROJECT_ID and REGION)
gcloud run deploy eit-assistant \
  --source . \
  --region REGION \
  --set-env-vars "GEMINI_API_KEY=your_key" \
  --allow-unauthenticated
```

Or use a secret for `GEMINI_API_KEY` in the Run console.

### Railway / Render / Fly.io

- **Build**: use the repo **Dockerfile** (no extra config needed).
- **Start command**: leave default or set to `python -m app`.
- **Port**: set to **8080**.
- **Env**: add **GEMINI_API_KEY** (and optionally **GEMINI_MODEL_ID**) in the dashboard.

---

## 3. Local (no Docker)

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
# Set GEMINI_API_KEY in .env or in the shell
python -m app
```

API: **http://localhost:8080**

---

## Environment variables

| Variable            | Required | Description                                                                 |
|---------------------|----------|-----------------------------------------------------------------------------|
| GEMINI_API_KEY      | Yes      | API key from Google AI Studio                                               |
| GEMINI_MODEL_ID     | Yes*     | Set to `gemini-2.5-flash` for summarization to work (default in code; set in .env for deployment) |

---

## Frontend (Streamlit)

The Streamlit app expects the API at `http://localhost:8000` by default. For production, set **API base URL** in the UI or configure the frontend to point at your deployed API URL (e.g. `https://your-run-url.run.app`).
