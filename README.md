# AI Phishing Detection & Awareness Lab

An end-to-end web application that detects phishing emails with a machine learning model and includes an awareness quiz for phishing training.

## What It Does

- Analyze an email and return a phishing risk score, label, explanation, and risk factors
- Provide a quiz experience with sample phishing and benign emails
- Log detections and quiz answers to SQLite
- Expose backend stats through a FastAPI API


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
Create env file and copy below
LLM_API_KEY= YOUR-KEY-HERE

## API Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/detect` | Analyze an email |
| `GET` | `/api/quiz-sample` | Get a quiz sample |
| `POST` | `/api/quiz-answer` | Submit a quiz answer |
| `GET` | `/api/stats` | Get aggregate stats |

## Replace The Mock LLM

Update `backend/app/llm_mock.py` if you want to replace the mock logic with a real LLM provider. Set `LLM_API_KEY` in your environment and keep the same response shape used by the app.

## License

MIT
