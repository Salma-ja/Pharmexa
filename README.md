# Pharmexa

[![Pharmexa CI/CD](https://github.com/Salma-ja/Pharmexa/actions/workflows/ci.yml/badge.svg)](https://github.com/Salma-ja/Pharmexa/actions/workflows/ci.yml)

**Pharmexa** is a graduation project (GP1, 2026/2027) web application built for **pharmacists** to screen entered medications for potential **drug–drug interactions** and review severity levels, mechanisms, and high-level recommendations.

> **Educational Prototype Disclaimer:** The GP1 prototype uses a small, curated sample dataset (`data/sample_interactions.json`) for architecture validation, testing, and demonstration. It is **not** validated for real clinical or prescribing decisions.

---

## Table of Contents

1. [Architecture](#architecture)
2. [Technology Stack & Justification](#technology-stack--justification)
3. [Repository Structure](#repository-structure)
4. [Reproducible Run Instructions](#reproducible-run-instructions)
5. [API Endpoints](#api-endpoints)
6. [CI/CD Pipeline (GitHub Actions + Docker)](#cicd-pipeline-github-actions--docker)
7. [MLflow Policy Note](#mlflow-policy-note)
8. [GP1 Deliverables Checklist](#gp1-deliverables-checklist)
9. [Team Contributions & AI Usage](#team-contributions--ai-usage)

---

## Architecture

```mermaid
flowchart LR
    P["Pharmacist (Browser)"] -->|HTTP :8000| UI["Web UI (HTML/CSS/JS)"]
    UI -->|REST JSON| API["FastAPI Backend (app/main.py)"]
    API --> SVC["InteractionService (app/service.py)"]
    SVC --> DATA["Sample Dataset (data/sample_interactions.json)"]
    CI["GitHub Actions CI/CD"] -->|Lint, pytest, Docker build & smoke test| GHCR["GitHub Container Registry (GHCR)"]
```

---

## Technology Stack & Justification

| Layer | Technology | Why We Chose It |
| --- | --- | --- |
| Backend API | **Python 3.12 + FastAPI** | Fast, modern, strongly typed, auto-generated Swagger docs (`/docs`), and easy future expansion for clinical data APIs or ML/NLP if needed. |
| Frontend (GP1) | **HTML / CSS / Vanilla JS** | Lightweight single-container prototype that is quick to iterate on and simple to deploy and demonstrate in GP1. |
| Data (GP1) | **Curated JSON Dataset** | Reproducible offline sample data with zero external API keys required for GP1 testing and grading. |
| Testing & Lint | **pytest + Ruff** | Fast automated verification of API behavior and consistent Python code quality on every commit. |
| Containerization | **Docker + Docker Compose** | Guarantees consistent execution across every team member's OS and reviewer environments. |
| CI/CD | **GitHub Actions + GHCR** | Automatically lints, tests, builds, smoke-tests, and publishes the Docker image on every push to `main`. |

---

## Repository Structure

```text
Pharmexa/
├── .github/workflows/ci.yml    # GitHub Actions CI/CD pipeline
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI entrypoint & routes
│   ├── service.py              # Drug lookup & pairwise interaction logic
│   └── static/                 # Prototype web UI (index.html, style.css, app.js)
├── data/
│   └── sample_interactions.json # Educational GP1 sample dataset
├── docs/
│   ├── diagrams/               # Architecture & tech stack diagrams
│   └── report/                 # Editable report source (LaTeX / Word)
├── tests/
│   └── test_api.py             # Automated pytest API test suite
├── .dockerignore
├── .env.example                # Safe environment config template (no secrets)
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml              # pytest & ruff configuration
├── requirements.txt            # Runtime dependencies
├── requirements-dev.txt        # Development & CI dependencies
└── README.md
```

---

## Reproducible Run Instructions

### Option 1: Docker Compose (Recommended)

```bash
git clone https://github.com/Salma-ja/Pharmexa.git
cd Pharmexa
docker compose up --build
```

Open:
- Web UI: <http://localhost:8000>
- Interactive API Docs (Swagger): <http://localhost:8000/docs>
- Health Check: <http://localhost:8000/health>

To stop:

```bash
docker compose down
```

### Option 2: Docker CLI

```bash
docker build -t pharmexa:local .
docker run --rm -p 8000:8000 --name pharmexa-app pharmexa:local
```

### Option 3: Pull Published Image from GHCR

```bash
docker pull ghcr.io/salma-ja/pharmexa:latest
docker run --rm -p 8000:8000 ghcr.io/salma-ja/pharmexa:latest
```

### Option 4: Local Python (Without Docker)

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux / macOS:      source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

Run checks locally:

```bash
ruff check .
pytest
```

---

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Serves the Pharmexa prototype web interface |
| `GET` | `/health` | Service status, version, and number of drugs loaded |
| `GET` | `/api/drugs?q=<term>` | Lists or searches medications in the sample catalog |
| `POST` | `/api/interactions/check` | Checks all unique pairs for interactions (`{"drugs": ["Warfarin", "Aspirin"]}`) |

---

## CI/CD Pipeline (GitHub Actions + Docker)

Every `push` to `main` (or `v*` tag) and every `pull_request` runs `.github/workflows/ci.yml`:

1. **Lint & Unit Tests:** Sets up Python 3.12, runs `ruff check .`, and executes the `pytest` suite.
2. **Docker Build & Smoke Test:** Builds the production `Dockerfile`, starts the container, waits for `GET /health` to report `"status":"ok"`, verifies the UI root page, and runs a live `POST /api/interactions/check` test.
3. **Publish (push only):** Tags and pushes the verified Docker image to GitHub Container Registry (`ghcr.io/salma-ja/pharmexa`).

---

## MLflow Policy Note

The current GP1 prototype uses **rule/database lookup** over curated interaction pairs and does **not** train a machine learning model. Therefore, **MLflow is not required at this stage**. If a machine learning model is introduced in a later milestone, MLflow experiment tracking will be added.

---

## GP1 Deliverables Checklist

- [x] Public GitHub repository with version-control history
- [x] Working initial prototype (FastAPI backend + web UI + sample dataset)
- [x] Automated tests (`pytest`) & linter (`ruff`)
- [x] Docker containerization (`Dockerfile`, `.dockerignore`, `docker-compose.yml`)
- [x] GitHub Actions CI/CD workflow with smoke testing & GHCR publishing
- [x] Reproducible run instructions (`README.md`)
- [ ] Editable report source (LaTeX or Word) in `docs/report/`
- [ ] Architecture & technology stack diagrams in `docs/diagrams/`
- [ ] Final PDF report, 5–10 min MP4 video, and poster
- [ ] Final release tag (e.g. `v1.0-gp1`) before submission on **10 Jan 2027, 11:59 PM**

---

## Team Contributions & AI Usage

> Update this section before final submission (and keep it aligned with the final report).

- **Team Members:** _Add full names, GitHub usernames, and contributions._
- **AI Tools Used:** _Document any AI tools used during development and how outputs were reviewed/tested._
