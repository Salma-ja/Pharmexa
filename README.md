# Pharmexa

[![Pharmexa CI/CD](https://github.com/Salma-ja/Pharmexa/actions/workflows/ci.yml/badge.svg)](https://github.com/Salma-ja/Pharmexa/actions/workflows/ci.yml)

Graduation Project 1 (2026/2027) — A drug-drug interaction checker for pharmacists.

> **GP1 scope note:** This repository contains (1) a minimal **FastAPI** service (`app/main.py`) with full **Pytest + Ruff + Bandit + Docker Hub CI/CD**, and (2) the standalone **Streamlit + SQL Server/SQLite + Ollama RAG prototype** under [`demo/rag-demo/`](demo/rag-demo/README.md). The full production application (planned with ASP.NET Core Web API, React, Microsoft SQL Server, and DailyMed RAG) is targeted for **GP2**.

## Pull & Run from Docker Hub

```bash
docker pull osamaghanemss/pharmexa:latest
docker run --rm -p 8000:8000 osamaghanemss/pharmexa:latest
```

- App: <http://localhost:8000>
- Health check: <http://localhost:8000/health>
- API docs: <http://localhost:8000/docs>

## Build & Run Locally with Docker

```bash
git clone https://github.com/Salma-ja/Pharmexa.git
cd Pharmexa
docker build -t pharmexa .
docker run --rm -p 8000:8000 pharmexa
```

## Run Locally (Python)

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

## Run Quality Checks

```bash
ruff check app tests
pytest -v --disable-warnings
bandit -r app -c pyproject.toml
```

## CI/CD Pipeline

GitHub Actions (`.github/workflows/ci.yml`) runs on every push and pull request to `main` with two jobs:

1. **`build-test-scan`** — installs `requirements-dev.txt`, lints with **Ruff**, runs **Pytest**, and runs a **Bandit** security scan on `app/`.
2. **`docker-deploy`** (`needs: build-test-scan`) — builds the Docker image, verifies `/health`, pushes `DOCKERHUB_USERNAME/pharmexa:latest` (and `:<short-sha>`) to **Docker Hub** when secrets are configured on `main`, and uploads `pharmexa-image.tar` as a workflow artifact.

### Docker Hub Secrets Setup (one-time)

1. Create a public repository named `pharmexa` on <https://hub.docker.com>.
2. Create an Access Token under **Docker Hub → Account Settings → Security → New Access Token**.
3. On GitHub, open **Settings → Secrets and variables → Actions → New repository secret** and add:
   - `DOCKERHUB_USERNAME`
   - `DOCKERHUB_TOKEN`
4. Push to `main` (or trigger **Actions → Pharmexa CI/CD → Run workflow**).

## Run the RAG Demo (`demo/rag-demo/`)

The standalone local RAG prototype (Streamlit UI, 222k DDInter interactions, 10.6k Jordanian drugs, optional Ollama `qwen2.5:3b` summarization, and 20-pair evaluation dataset) lives in [`demo/rag-demo/`](demo/rag-demo/README.md).

### Pull & Run from Docker Hub (no clone needed)

```bash
docker pull osamaghanemss/pharmexa:rag-demo
docker run --rm -p 8501:8501 osamaghanemss/pharmexa:rag-demo
```

- Demo UI: <http://localhost:8501>

#### Example Drug Pairs to Test

| Medication 1 | Medication 2 | Expected Severity |
|---|---|---|
| `Vincristine` | `Ketoconazole` | **Major** |
| `Sotalol` | `Ondansetron` | **Major** |
| `Prednisone` | `Somatrem` | **Moderate** |
| `Modafinil` | `Doxorubicin` | **Minor** |
| `Clopidogrel` | `Irbesartan` | **Unknown** |

### Or Build Locally with Docker

```bash
cd demo/rag-demo
docker build -t pharmexa-rag-demo .
docker run --rm -p 8501:8501 pharmexa-rag-demo
```

### Locally with Python (Windows PowerShell)

```powershell
cd demo/rag-demo
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Files

- `app/main.py` — minimal FastAPI starter app (`/` and `/health`)
- `tests/test_main.py` — Pytest unit tests for the FastAPI endpoints
- `demo/rag-demo/` — standalone local RAG demo scripts (unchanged)
- `requirements.txt` — runtime dependencies
- `requirements-dev.txt` — dev/CI dependencies (`pytest`, `httpx`, `bandit`, `ruff`)
- `pyproject.toml` — Pytest, Ruff, and Bandit configuration
- `Dockerfile` — non-root slim Docker image with `HEALTHCHECK`
- `.dockerignore` — files excluded from Docker build
- `.github/workflows/ci.yml` — 2-job GitHub Actions CI/CD workflow
- `.gitignore` — prevents committing local files, databases, tarballs, and secrets
