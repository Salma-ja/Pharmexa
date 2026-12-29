# Pharmexa RAG Demo

Prototype scripts for the Pharmexa drug interaction checker (drug lookup, local LLM summarization with Ollama, evaluation script, and semantic similarity test).

> Note: These scripts are the local RAG prototype for Pharmexa (GP1) and run separately from the FastAPI starter service in [`app/main.py`](../../app/main.py). They include the full dataset compressed under `data/` so anyone on the team can run them locally using SQLite or SQL Server, rather than through the root Docker/CI setup.

## Files

- `app.py` — Streamlit UI that resolves Jordanian trade/scientific drug names, checks pairwise DDInter interactions, and summarizes retrieved records using local Ollama (`qwen2.5:3b`).
- `rag_demo.py` — CLI version of the two-drug lookup + Ollama RAG flow.
- `main.py` — CLI multi-drug interaction checker.
- `evaluate.py` — Evaluates retrieval rate, severity accuracy, and exact match accuracy against `evaluation_dataset.csv`.
- `evaluation_dataset.csv` — 20 test drug pairs with expected severity levels.
- `semantic_demo.py` — Minimal semantic similarity test using `sentence-transformers/all-MiniLM-L6-v2`.
- `db_helper.py` — Database adapter that uses local SQL Server (`PharmexadDB`) when available, or automatically falls back to SQLite (`pharmexa_demo.db`).
- `setup_db.py` — Builds `pharmexa_demo.db` (SQLite) locally from `data/*.csv.gz`.
- `schema_sqlserver.sql` — Exact SQL Server table schema for `PharmexadDB`.
- `data/` — Compressed snapshot of the demo dataset (~1.94 MB total):
  - `drug_interactions.csv.gz` (222,383 rows)
  - `jordanian_drugs.csv.gz` (10,628 rows)
  - `drug_name_mapping.csv.gz` (1 row)
- `requirements.txt` — Python dependencies for running the demo scripts.

## Prerequisites

- **Python 3.12+** (virtual environment recommended)
- **Database** — works **out of the box** via SQLite (built automatically from `data/*.csv.gz` on first run). Optionally, to use local **SQL Server** (`localhost`, database `PharmexadDB`), install `pyodbc` + **ODBC Driver 18 for SQL Server** and create the tables from `schema_sqlserver.sql`.
- **Ollama** running locally on `http://localhost:11434` with the `qwen2.5:3b` model pulled *(required only for the AI explanation step in `app.py` and `rag_demo.py`)*

## Setup & Run

```bash
cd demo/rag-demo
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Optional: pre-build the local SQLite database (auto-built on first run otherwise)
python setup_db.py
```

To force a specific database backend, set `PHARMEXA_DB_BACKEND=sqlite` or `PHARMEXA_DB_BACKEND=sqlserver` (defaults to `auto`).

Run any demo script:

```bash
# Streamlit UI
streamlit run app.py

# CLI RAG demo
python rag_demo.py

# CLI interaction checker
python main.py

# Evaluation
python evaluate.py

# Semantic similarity prototype
python semantic_demo.py
```
