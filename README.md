# EIT Assistant

AI-powered summarization for articles (URL) and PDFs. FastAPI backend + Streamlit frontend.

## Quick start with Docker

1. **Create `.env`** in the project root:
   ```
   GEMINI_API_KEY=your_key_here
   GEMINI_MODEL_ID=gemini-2.5-flash
   ```

2. **Run API + frontend:**
   ```bash
   docker compose up --build
   ```

3. **Open in browser:**
   - **Frontend (summarize URL / upload PDF):** http://localhost:8501  
   - **API docs:** http://localhost:9000/docs  
   - **Health:** http://localhost:9000/api/health  

Stop with `Ctrl+C` or `docker compose down`.

---

## Requirements (local run)

- Python 3.10+
- Windows 11 (instructions below are for Windows)

## Setup (Windows 11 + venv)

1. **Open a terminal** in the project folder:
   ```cmd
   cd c:\Users\ABUBAKR\OneDrive\Desktop\MEST_EIT\eit-assistant
   ```

2. **Create and activate the virtual environment:**
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```
   You should see `(venv)` in the prompt.

3. **Install dependencies:**
   ```cmd
   pip install -r requirements.txt
   ```

4. **Configure environment:**  
   Create a `.env` file in the project root with your Gemini API key:
   ```
   GEMINI_API_KEY=your_key_here
   GEMINI_MODEL_ID=gemini-2.5-flash
   ```

## Run locally (without Docker)

You need **two terminals** (both with the venv activated).

### Terminal 1 – Backend (FastAPI)

```cmd
cd c:\Users\ABUBAKR\OneDrive\Desktop\MEST_EIT\eit-assistant
venv\Scripts\activate
uvicorn app.main:app --reload
```

API will be at **http://localhost:8000** (docs at http://localhost:8000/docs).

### Terminal 2 – Frontend (Streamlit)

Use **`streamlit run`** (do not use `python` — Streamlit needs its own server):

**CMD / PowerShell:**
```cmd
cd c:\Users\ABUBAKR\OneDrive\Desktop\MEST_EIT\eit-assistant
venv\Scripts\activate
set EIT_API_BASE=http://localhost:8000
streamlit run frontend\streamlit_app.py
```

**Git Bash / WSL:**
```bash
cd /mnt/c/Users/ABUBAKR/OneDrive/Desktop/MEST_EIT/eit-assistant
source venv/Scripts/activate   # or venv/bin/activate on WSL
export EIT_API_BASE=http://localhost:8000
streamlit run frontend/streamlit_app.py
```

Browser will open at **http://localhost:8501**. Use “Summarize from URL” or “Summarize from PDF”. The sidebar lets you change the API base URL if needed (use `http://localhost:8000` when API runs locally, `http://localhost:9000` when API runs in Docker).

### Using the batch scripts

From the project root you can also run:

- **CMD/PowerShell:** `scripts\run_api.bat` and `scripts\run_frontend.bat` – start backend and frontend.
- **Git Bash:** `bash scripts/run_frontend.sh` – start the Streamlit frontend (run API with `uvicorn app.main:app --reload` in another terminal).

Double-clicking the `.bat` files from File Explorer also works if you run them from the project folder.

---

## Deploy to Fly.io

You deploy **two apps**: the API first, then the frontend (which calls the API by URL).

### Prerequisites

- [Fly CLI](https://fly.io/docs/hands-on/install-flyctl/) installed and logged in: `fly auth login`

### 1. Deploy the API

From the project root:

```bash
# Create the API app (only once; pick a region when asked)
fly launch --no-deploy --name eit-assistant-api

# Set your Gemini API key (required)
fly secrets set GEMINI_API_KEY=your_actual_key_here

# Optional: set model
fly secrets set GEMINI_MODEL_ID=gemini-2.5-flash

# Deploy
fly deploy
```

Your API will be at **https://eit-assistant-api.fly.dev** (or the app name you chose). Check: https://eit-assistant-api.fly.dev/api/health

### 2. Deploy the frontend

Use the **same project** but the frontend config and app name:

```bash
# Create the frontend app (only once)
fly launch --no-deploy --config fly.frontend.toml --name eit-assistant-frontend

# Point the frontend to your deployed API (use your real API URL)
fly secrets set EIT_API_BASE=https://eit-assistant-api.fly.dev

# Deploy the frontend
fly deploy --config fly.frontend.toml
```

Your frontend will be at **https://eit-assistant-frontend.fly.dev**. Open it and use “Summarize from URL” or “Summarize from PDF”; it will call the API on Fly.

### Useful commands

| Command | Description |
|--------|-------------|
| `fly status` | App status (use `-a eit-assistant-api` or `-a eit-assistant-frontend`) |
| `fly logs -a eit-assistant-api` | API logs |
| `fly secrets list -a eit-assistant-api` | List secrets (not values) |

---

## Deploy to Render (no card required)

You can run both the API and the frontend on [Render](https://render.com) for free **without adding a payment method**. Free services spin down after ~15 min of inactivity and take ~30–60 seconds to wake on the next request.

### 1. Push your code to GitHub

If the project isn’t in a Git repo yet:

```bash
cd /mnt/c/Users/ABUBAKR/OneDrive/Desktop/MEST_EIT/eit-assistant
git init
git add .
git commit -m "Initial commit"
```

Create a new repository on [GitHub](https://github.com/new), then:

```bash
git remote add origin https://github.com/YOUR_USERNAME/eit-assistant.git
git branch -M main
git push -u origin main
```

Make sure **`render.yaml`** and **`.env`** are in the repo. **Do not commit `.env`** (it’s in `.gitignore`). You’ll enter secrets in Render’s dashboard.

### 2. Connect the repo to Render

1. Go to [dashboard.render.com](https://dashboard.render.com) and sign up or log in (GitHub is fine).
2. Click **New** → **Blueprint**.
3. Connect your **GitHub** account if needed, then select the **eit-assistant** repository.
4. Render will read **`render.yaml`** and show two services: **eit-assistant-api** and **eit-assistant-frontend**.

### 3. Enter secrets

When Render prompts for environment variables:

- **eit-assistant-api:** set **GEMINI_API_KEY** to your Gemini API key (and optionally **GEMINI_MODEL_ID**).
- **eit-assistant-frontend:** set **EIT_API_BASE** to your API’s public URL, e.g.  
  `https://eit-assistant-api.onrender.com`  
  (Replace with the exact URL Render shows for the API service after the first deploy.)

If you skip **EIT_API_BASE** during setup, after the first deploy open the **eit-assistant-frontend** service → **Environment** → add **EIT_API_BASE** = `https://eit-assistant-api.onrender.com` (or your API URL), then redeploy.

### 4. Deploy

Click **Apply** (or let Render auto-deploy). Wait for both services to build and start.

- **API:** `https://eit-assistant-api.onrender.com` (docs: `.../docs`, health: `.../api/health`)
- **Frontend:** `https://eit-assistant-frontend.onrender.com`

Open the frontend URL and use “Summarize from URL” or “Summarize from PDF”. The first request after idle may take a minute while the free instance wakes up.

---

## API endpoints

| Action              | Method | URL (API on port 9000)              |
|---------------------|--------|-------------------------------------|
| Summarize from URL  | POST   | http://localhost:9000/api/summarize/url  |
| Summarize from PDF  | POST   | http://localhost:9000/api/summarize/pdf  |
| Health              | GET    | http://localhost:9000/api/health         |

Use **http://localhost:9000/docs** for interactive (Swagger) testing.

---

## Next steps

- **Deploy (no card):** Use [Deploy to Render](#deploy-to-render-no-card-required) to run API + frontend for free without a payment method.
- **Deploy (with card):** Use [Deploy to Fly.io](#deploy-to-flyio) for Fly’s free allowance (card required).
- **Tests:** run `pytest` from the project root (add tests under `tests/` as needed).
