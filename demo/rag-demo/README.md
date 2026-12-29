# Pharmexa RAG Demo

Prototype scripts for the Pharmexa drug interaction checker (drug lookup, optional local LLM summarization with Ollama, evaluation script, and semantic similarity test).

> Note: These scripts are the local RAG prototype for Pharmexa (GP1) and run separately from the FastAPI starter service in [`app/main.py`](../../app/main.py). They include the full dataset compressed under `data/` so anyone on the team can run them locally using SQLite or SQL Server, rather than through the root Docker/CI setup.

## Files

- `app.py` — Streamlit UI that resolves Jordanian trade/scientific drug names, checks pairwise DDInter interactions, and optionally summarizes retrieved records using local Ollama (`qwen2.5:3b`).
- `rag_demo.py` — CLI version of the two-drug lookup + optional Ollama RAG flow.
- `main.py` — CLI multi-drug interaction checker.
- `evaluate.py` — Evaluates retrieval rate, severity accuracy, and exact match accuracy against `evaluation_dataset.csv`.
- `evaluation_dataset.csv` — 20 test drug pairs with expected severity levels.
- `semantic_demo.py` — Minimal semantic similarity test using `sentence-transformers/all-MiniLM-L6-v2` (uses `requirements-semantic.txt`).
- `db_helper.py` — Database adapter that uses local SQL Server (`PharmexadDB`) when available, or automatically falls back to SQLite (`pharmexa_demo.db`).
- `setup_db.py` — Builds `pharmexa_demo.db` (SQLite) locally from `data/*.csv.gz`.
- `schema_sqlserver.sql` — Exact SQL Server table schema for `PharmexadDB`.
- `data/` — Compressed snapshot of the demo dataset (~1.94 MB total):
  - `drug_interactions.csv.gz` (222,383 rows)
  - `jordanian_drugs.csv.gz` (10,628 rows)
  - `drug_name_mapping.csv.gz` (1 row)
- `requirements.txt` — Core Python dependencies (`streamlit`, `requests`).
- `requirements-semantic.txt` — Optional dependency for `semantic_demo.py` (`sentence-transformers`).
- `Dockerfile` — Standalone Docker image for the Streamlit UI (`app.py`) with the SQLite database pre-built (excludes `sentence-transformers`/PyTorch to keep the image small).
- `.dockerignore` — Files excluded from the demo Docker build context.

## Prerequisites

- **Python 3.10+**
- **Database** — works **out of the box** via SQLite (built automatically from `data/*.csv.gz` on first run). Optionally, to use local **SQL Server** (`localhost`, database `PharmexadDB`), install `pyodbc` + **ODBC Driver 18 for SQL Server** and create the tables from `schema_sqlserver.sql`.
- **Ollama** *(optional)* — running locally on `http://localhost:11434` with the `qwen2.5:3b` model pulled enables the AI Explanation section in `app.py` and `rag_demo.py`. Without Ollama, drug lookup and interaction results still work completely.

## Quick Start (for anyone cloning the repo)

### Windows (PowerShell)

```powershell
git clone https://github.com/Salma-ja/Pharmexa.git
cd Pharmexa/demo/rag-demo
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

*(Calling `.venv\Scripts\python.exe -m ...` avoids `streamlit is not recognized` and PowerShell `Activate.ps1` execution policy issues.)*

### macOS / Linux

```bash
git clone https://github.com/Salma-ja/Pharmexa.git
cd Pharmexa/demo/rag-demo
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open <http://localhost:8501> in your browser.

To force a specific database backend, set `PHARMEXA_DB_BACKEND=sqlite` or `PHARMEXA_DB_BACKEND=sqlserver` (defaults to `auto`).

## Other Scripts

```bash
# Optional: pre-build the local SQLite database (auto-built on first run otherwise)
python setup_db.py

# CLI RAG demo
python rag_demo.py

# CLI interaction checker
python main.py

# Evaluation
python evaluate.py

# Semantic similarity prototype (requires PyTorch / sentence-transformers)
pip install -r requirements-semantic.txt
python semantic_demo.py
```

## Run with Docker

Builds only the Streamlit UI (`app.py`) with the SQLite database pre-built, without affecting the root FastAPI `Dockerfile` or CI workflow:

```bash
cd demo/rag-demo
docker build -t pharmexa-rag-demo .
docker run --rm -p 8501:8501 pharmexa-rag-demo
```

- Demo UI: <http://localhost:8501>
- **Ollama connection:** Inside Docker, `OLLAMA_URL` defaults to `http://host.docker.internal:11434/api/chat` (works out of the box on Docker Desktop for Windows/macOS). On Linux, add `--add-host=host.docker.internal:host-gateway` to `docker run`. You can override it with `-e OLLAMA_URL=...`.
