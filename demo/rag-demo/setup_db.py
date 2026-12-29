"""Build the local SQLite demo database from the compressed CSV files in data/."""

import csv
import gzip
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "pharmexa_demo.db"

SCHEMA_SQL = """
CREATE TABLE DrugInteractions (
    DDInterID_A TEXT NOT NULL,
    Drug_A TEXT NOT NULL COLLATE NOCASE,
    DDInterID_B TEXT NOT NULL,
    Drug_B TEXT NOT NULL COLLATE NOCASE,
    Level TEXT NOT NULL COLLATE NOCASE
);

CREATE TABLE DrugNameMapping (
    OriginalName TEXT NOT NULL PRIMARY KEY COLLATE NOCASE,
    DDInterName TEXT NOT NULL COLLATE NOCASE
);

CREATE TABLE JordanianDrugs (
    JordanianDrugID INTEGER NOT NULL,
    Trade_name TEXT NOT NULL COLLATE NOCASE,
    FILLING TEXT NOT NULL,
    DOSAGE TEXT,
    CONCENTRATE TEXT,
    STORES TEXT NOT NULL,
    Scientific_name TEXT,
    Manufacturer_Company TEXT NOT NULL,
    COUNTRY TEXT NOT NULL,
    Marketing_Company TEXT NOT NULL,
    COUNTRY2 TEXT NOT NULL
);
"""

INDEX_SQL = """
CREATE INDEX idx_di_ab ON DrugInteractions (Drug_A, Drug_B);
CREATE INDEX idx_di_ba ON DrugInteractions (Drug_B, Drug_A);
CREATE INDEX idx_jd_trade ON JordanianDrugs (Trade_name);
"""


def _read_csv_gz(path: Path) -> list[tuple[str, ...]]:
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        return [tuple(row) for row in reader]


def build_sqlite_db(db_path: Path = DB_PATH, overwrite: bool = False) -> Path:
    """Create pharmexa_demo.db from data/*.csv.gz if missing (or when overwrite=True)."""
    if db_path.exists() and not overwrite:
        return db_path

    tmp_path = db_path.with_suffix(".db.tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    conn = sqlite3.connect(tmp_path)
    try:
        cur = conn.cursor()
        cur.executescript(SCHEMA_SQL)

        interactions = _read_csv_gz(DATA_DIR / "drug_interactions.csv.gz")
        cur.executemany(
            "INSERT INTO DrugInteractions (DDInterID_A, Drug_A, DDInterID_B, Drug_B, Level) "
            "VALUES (?, ?, ?, ?, ?)",
            interactions,
        )

        mappings = _read_csv_gz(DATA_DIR / "drug_name_mapping.csv.gz")
        cur.executemany(
            "INSERT INTO DrugNameMapping (OriginalName, DDInterName) VALUES (?, ?)",
            mappings,
        )

        drugs = _read_csv_gz(DATA_DIR / "jordanian_drugs.csv.gz")
        cur.executemany(
            "INSERT INTO JordanianDrugs "
            "(JordanianDrugID, Trade_name, FILLING, DOSAGE, CONCENTRATE, STORES, "
            "Scientific_name, Manufacturer_Company, COUNTRY, Marketing_Company, COUNTRY2) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            drugs,
        )

        cur.executescript(INDEX_SQL)
        conn.commit()
    finally:
        conn.close()

    os.replace(tmp_path, db_path)
    return db_path


if __name__ == "__main__":
    print(f"Building SQLite demo database at {DB_PATH} ...")
    path = build_sqlite_db(overwrite=True)
    size_mb = path.stat().st_size / (1024 * 1024)
    print(f"Done! Created {path.name} ({size_mb:.2f} MB).")
