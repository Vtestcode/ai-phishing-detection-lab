# AI Phishing Detection & Awareness Lab

An end-to-end web application that detects phishing emails with a machine learning model and includes an awareness quiz for phishing training.

## What It Does

- Analyze an email and return a phishing risk score, label, explanation, and risk factors
- Provide a quiz experience with sample phishing and benign emails
- Log detections and quiz answers to SQLite
- Expose backend stats through a FastAPI API

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, FastAPI, Uvicorn |
| Frontend | React, TypeScript, Vite |
| ML | scikit-learn |
| Storage | SQLite |

## Project Structure

```text
phishing-lab/
|-- backend/
|   |-- app/
|   |-- data/
|   |-- tests/
|   |-- requirements.txt
|   `-- train_model.py
|-- frontend/
|   |-- src/
|   |-- package.json
|   `-- vite.config.ts
|-- run_dev.ps1
|-- build_and_serve.ps1
`-- build_frontend.sh
```

## Requirements

- Python 3.10+
- Node.js 18+
- npm

## Setup

### Backend

macOS / Linux:

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python train_model.py
```

Windows PowerShell:

```powershell
cd .\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python train_model.py
```

### Frontend

```bash
cd frontend
npm install
```

Windows PowerShell:

```powershell
cd .\frontend
npm install
```

## Run The App

### Option 1: Local development

This is the recommended workflow for development.

Windows PowerShell, one command:

```powershell
.\run_dev.ps1
```

Faster repeat run:

```powershell
.\run_dev.ps1 -SkipFrontendInstall
```

Manual start:

Backend:

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

Windows PowerShell:

```powershell
cd .\backend
.\venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm run dev
```

Windows PowerShell:

```powershell
cd .\frontend
npm run dev
```

Open:

- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

### Option 2: Build and serve the full app on port 8000

Use this when you want FastAPI to serve the built frontend from `backend/static`.

macOS / Linux / Git Bash:

```bash
bash build_frontend.sh
cd backend
SERVE_FRONTEND=true python -m uvicorn app.main:app --reload --port 8000
```

Windows PowerShell:

```powershell
.\build_and_serve.ps1
```

Faster repeat run:

```powershell
.\build_and_serve.ps1 -SkipInstall
```

Open:

- Full app: `http://localhost:8000`

## Run Tests

macOS / Linux:

```bash
cd backend
python -m pytest tests/ -v
```

Windows PowerShell:

```powershell
cd .\backend
.\venv\Scripts\python -m pytest tests\ -v
```

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `DB_PATH` | `phishing_lab.db` | SQLite database path |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Allowed frontend origins |
| `LLM_API_KEY` | empty | API key if you replace the mock LLM |
| `SERVE_FRONTEND` | `false` | Serve the built frontend from FastAPI |
| `PORT` | set by host | Server port for deployment |

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/detect` | Analyze an email |
| `GET` | `/api/quiz-sample` | Get a quiz sample |
| `POST` | `/api/quiz-answer` | Submit a quiz answer |
| `GET` | `/api/stats` | Get aggregate stats |

## Replace The Mock LLM

Update `backend/app/llm_mock.py` if you want to replace the mock logic with a real LLM provider. Set `LLM_API_KEY` in your environment and keep the same response shape used by the app.

## Deployment Notes

- The production process uses the root `Procfile`
- The frontend is built during Heroku deploy and served by FastAPI from `backend/static`
- SQLite is fine for demos and local use, but a server database is a better choice for production

## Deploy To Heroku

This repo is configured so Heroku can deploy it from the repository root.

### One-time setup

1. Install the Heroku CLI and log in.
2. From the project root, initialize git if needed:

```bash
git init
git add .
git commit -m "Prepare Heroku deploy"
```

3. Create the app:

```bash
heroku create phishing-detection-lab
```

If the name is already taken, Heroku will ask for a different globally unique app name.

4. Add buildpacks in this order:

```bash
heroku buildpacks:clear -a phishing-detection-lab
heroku buildpacks:add --index 1 heroku/nodejs -a phishing-detection-lab
heroku buildpacks:add --index 2 heroku/python -a phishing-detection-lab
```

### Deploy

```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku HEAD:main
```

### Open the app

```bash
heroku open -a phishing-detection-lab
```

### Useful commands

```bash
heroku logs --tail -a phishing-detection-lab
heroku ps -a phishing-detection-lab
```

## License

MIT
