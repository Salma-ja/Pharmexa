# Pharmexa RAG Demo

Prototype scripts for the Pharmexa drug interaction checker (SQL Server lookup, local LLM summarization with Ollama, evaluation script, and semantic similarity test).

> Note: These scripts are the local RAG prototype for Pharmexa (GP1) and run separately from the FastAPI starter service in [`app/main.py`](../../app/main.py). They use local SQL Server and Ollama rather than the root Docker/CI setup.

## Files

- `app.py` — Streamlit UI that resolves Jordanian trade/scientific drug names from SQL Server (`PharmexadDB`), checks pairwise DDInter interactions, and summarizes retrieved records using local Ollama (`qwen2.5:3b`).
- `rag_demo.py` — CLI version of the two-drug SQL Server + Ollama RAG flow.
- `main.py` — CLI multi-drug interaction checker using SQL Server.
- `evaluate.py` — Evaluates retrieval rate, severity accuracy, and exact match accuracy against `evaluation_dataset.csv`.
- `evaluation_dataset.csv` — 20 test drug pairs with expected severity levels.
- `semantic_demo.py` — Minimal semantic similarity test using `sentence-transformers/all-MiniLM-L6-v2`.
- `requirements.txt` — Python dependencies for running the demo scripts.

## Prerequisites

- **Python 3.12+** (virtual environment recommended)
- **SQL Server** (`localhost`, database `PharmexadDB`) with **ODBC Driver 18 for SQL Server** and tables: `JordanianDrugs`, `DrugNameMapping`, `DrugInteractions` *(required for `app.py`, `rag_demo.py`, `main.py`, `evaluate.py`)*
- **Ollama** running locally on `http://localhost:11434` with the `qwen2.5:3b` model pulled *(required for the AI explanation step in `app.py` and `rag_demo.py`)*

## Setup & Run

```bash
cd demo/rag-demo
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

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
