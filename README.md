# Pharmexa

[![Docker CI](https://github.com/Salma-ja/Pharmexa/actions/workflows/ci.yml/badge.svg)](https://github.com/Salma-ja/Pharmexa/actions/workflows/ci.yml)

Graduation Project 1 (2026/2027) — A drug interaction checker for pharmacists.

## Run with Docker

```bash
git clone https://github.com/Salma-ja/Pharmexa.git
cd Pharmexa
docker build -t pharmexa .
docker run --rm -p 8000:8000 pharmexa
```

- App: <http://localhost:8000>
- Health check: <http://localhost:8000/health>
- API docs: <http://localhost:8000/docs>

## Run Locally (Python)

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs on every push and pull request to `main`. It builds the Docker image, starts the container, and verifies `/health`.

## Demo

The local RAG prototype (Streamlit UI, SQL Server lookup scripts, Ollama summarization, evaluation dataset, and semantic similarity test) is available in [`demo/rag-demo/`](demo/rag-demo/README.md).

## Files

- `app/main.py` — minimal FastAPI starter app
- `demo/rag-demo/` — standalone local RAG demo scripts (not deployed)
- `requirements.txt` — Python dependencies
- `Dockerfile` — Docker image build instructions
- `.dockerignore` — files excluded from Docker build
- `.github/workflows/ci.yml` — GitHub Actions Docker CI workflow
- `.gitignore` — prevents committing local files and secrets
