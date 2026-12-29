"""Database helper supporting both local SQL Server (PharmexadDB) and SQLite fallback.

Set PHARMEXA_DB_BACKEND=sqlserver or PHARMEXA_DB_BACKEND=sqlite to force a backend.
By default ("auto"), uses SQL Server if pyodbc connects to localhost/PharmexadDB,
otherwise builds (once) and uses demo/rag-demo/pharmexa_demo.db from data/*.csv.gz.
"""

from __future__ import annotations

import os
import re
import sqlite3
from typing import Optional

from setup_db import DB_PATH, build_sqlite_db

SQLSERVER_CONNECTION_STRING = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=PharmexadDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

SQLSERVER_PAIR_QUERY = """
WITH DrugInputs AS
(
    SELECT 1 AS DrugNumber, CAST(? AS NVARCHAR(255)) AS InputName
    UNION ALL
    SELECT 2, CAST(? AS NVARCHAR(255))
),
TradeIngredients AS
(
    SELECT DISTINCT
        i.DrugNumber,
        i.InputName,
        j.Trade_name,
        LTRIM(RTRIM(
            LEFT(
                s.value,
                PATINDEX('%[0-9]%', s.value + '0123456789') - 1
            )
        )) AS OriginalName
    FROM DrugInputs i
    INNER JOIN JordanianDrugs j
        ON j.Trade_name = i.InputName
        OR j.Trade_name LIKE i.InputName + ' (%'
    CROSS APPLY STRING_SPLIT(j.Scientific_name, ',') s
),
DirectIngredients AS
(
    SELECT
        i.DrugNumber,
        i.InputName,
        CAST(NULL AS NVARCHAR(255)) AS Trade_name,
        i.InputName AS OriginalName
    FROM DrugInputs i
    WHERE NOT EXISTS
    (
        SELECT 1
        FROM JordanianDrugs j
        WHERE j.Trade_name = i.InputName
           OR j.Trade_name LIKE i.InputName + ' (%'
    )
    AND EXISTS
    (
        SELECT 1
        FROM DrugInteractions d
        WHERE d.Drug_A = i.InputName
           OR d.Drug_B = i.InputName
    )
),
AllIngredients AS
(
    SELECT * FROM TradeIngredients
    UNION ALL
    SELECT * FROM DirectIngredients
),
NormalizedIngredients AS
(
    SELECT DISTINCT
        a.DrugNumber,
        a.InputName,
        a.Trade_name,
        a.OriginalName,
        COALESCE(m.DDInterName, a.OriginalName) AS Ingredient
    FROM AllIngredients a
    LEFT JOIN DrugNameMapping m
        ON a.OriginalName = m.OriginalName
),
IngredientPairs AS
(
    SELECT
        a.InputName AS Drug1Input,
        a.Trade_name AS TradeName1,
        a.OriginalName AS OriginalName1,
        a.Ingredient AS Ingredient1,

        b.InputName AS Drug2Input,
        b.Trade_name AS TradeName2,
        b.OriginalName AS OriginalName2,
        b.Ingredient AS Ingredient2

    FROM NormalizedIngredients a
    CROSS JOIN NormalizedIngredients b
    WHERE a.DrugNumber = 1
      AND b.DrugNumber = 2
)
SELECT DISTINCT
    p.*,
    d.Drug_A,
    d.Drug_B,
    d.Level
FROM IngredientPairs p
LEFT JOIN DrugInteractions d
    ON (
        d.Drug_A = p.Ingredient1
        AND d.Drug_B = p.Ingredient2
    )
    OR (
        d.Drug_B = p.Ingredient1
        AND d.Drug_A = p.Ingredient2
    );
"""

DIRECT_INTERACTION_QUERY = """
    SELECT DISTINCT
        DDInterID_A,
        Drug_A,
        DDInterID_B,
        Drug_B,
        Level
    FROM DrugInteractions
    WHERE
        (Drug_A = ? AND Drug_B = ?)
        OR
        (Drug_A = ? AND Drug_B = ?)
"""

_FIRST_DIGIT_RE = re.compile(r"[0-9]")


def _try_sqlserver_connection():
    try:
        import pyodbc
    except ImportError:
        return None
    try:
        return pyodbc.connect(SQLSERVER_CONNECTION_STRING, timeout=3)
    except Exception:
        return None


def get_backend() -> str:
    """Return the active database backend: 'sqlserver' or 'sqlite'."""
    mode = os.environ.get("PHARMEXA_DB_BACKEND", "auto").strip().lower()
    if mode == "sqlite":
        return "sqlite"
    if mode == "sqlserver":
        return "sqlserver"
    conn = _try_sqlserver_connection()
    if conn is not None:
        conn.close()
        return "sqlserver"
    return "sqlite"


def _sqlite_connect() -> sqlite3.Connection:
    path = build_sqlite_db(DB_PATH, overwrite=False)
    return sqlite3.connect(path)


def _strip_from_first_digit(value: str) -> str:
    match = _FIRST_DIGIT_RE.search(value)
    return (value[: match.start()] if match else value).strip()


def _resolve_ingredients_sqlite(cur: sqlite3.Cursor, input_name: str) -> list[tuple[Optional[str], str, str]]:
    """Return distinct (Trade_name, OriginalName, Ingredient) tuples matching SQL Server CTE."""
    trade_rows = cur.execute(
        """
        SELECT Trade_name, Scientific_name
        FROM JordanianDrugs
        WHERE Trade_name = ? OR Trade_name LIKE ?
        """,
        (input_name, f"{input_name} (%"),
    ).fetchall()

    resolved_raw: set[tuple[Optional[str], str]] = set()
    if trade_rows:
        for trade_name, scientific_name in trade_rows:
            if scientific_name is None:
                continue
            for part in scientific_name.split(","):
                orig = _strip_from_first_digit(part)
                resolved_raw.add((trade_name, orig))
    else:
        exists = cur.execute(
            "SELECT 1 FROM DrugInteractions WHERE Drug_A = ? OR Drug_B = ? LIMIT 1",
            (input_name, input_name),
        ).fetchone()
        if exists:
            resolved_raw.add((None, input_name))

    if not resolved_raw:
        return []

    mappings = {
        orig.lower(): ddinter
        for orig, ddinter in cur.execute(
            "SELECT OriginalName, DDInterName FROM DrugNameMapping"
        ).fetchall()
    }

    normalized: dict[tuple[str, str, str], tuple[Optional[str], str, str]] = {}
    for trade_name, orig in resolved_raw:
        ingredient = mappings.get(orig.lower(), orig)
        key = ((trade_name or "").lower(), orig.lower(), ingredient.lower())
        if key not in normalized:
            normalized[key] = (trade_name, orig, ingredient)
    return sorted(normalized.values(), key=lambda x: (x[0] or "", x[1], x[2]))


def fetch_interaction_pairs(drug_1: str, drug_2: str, backend: Optional[str] = None) -> list[tuple]:
    """Return 11-column interaction pair rows matching the SQL Server CTE query."""
    active = backend or get_backend()
    if active == "sqlserver":
        import pyodbc

        conn = pyodbc.connect(SQLSERVER_CONNECTION_STRING, timeout=10)
        try:
            cur = conn.cursor()
            cur.execute(SQLSERVER_PAIR_QUERY, (drug_1, drug_2))
            return [tuple(row) for row in cur.fetchall()]
        finally:
            conn.close()

    conn = _sqlite_connect()
    try:
        cur = conn.cursor()
        ing_1 = _resolve_ingredients_sqlite(cur, drug_1)
        ing_2 = _resolve_ingredients_sqlite(cur, drug_2)
        if not ing_1 or not ing_2:
            return []

        results: set[tuple] = set()
        for trade1, orig1, norm1 in ing_1:
            for trade2, orig2, norm2 in ing_2:
                rows = cur.execute(
                    """
                    SELECT DISTINCT Drug_A, Drug_B, Level
                    FROM DrugInteractions
                    WHERE (Drug_A = ? AND Drug_B = ?)
                       OR (Drug_B = ? AND Drug_A = ?)
                    """,
                    (norm1, norm2, norm1, norm2),
                ).fetchall()
                if rows:
                    for d_a, d_b, level in rows:
                        results.add((
                            drug_1, trade1, orig1, norm1,
                            drug_2, trade2, orig2, norm2,
                            d_a, d_b, level,
                        ))
                else:
                    results.add((
                        drug_1, trade1, orig1, norm1,
                        drug_2, trade2, orig2, norm2,
                        None, None, None,
                    ))
        return list(results)
    finally:
        conn.close()


def fetch_direct_interactions(drug_1: str, drug_2: str, backend: Optional[str] = None) -> list[tuple]:
    """Return distinct (DDInterID_A, Drug_A, DDInterID_B, Drug_B, Level) rows."""
    active = backend or get_backend()
    if active == "sqlserver":
        import pyodbc

        conn = pyodbc.connect(SQLSERVER_CONNECTION_STRING, timeout=10)
        try:
            cur = conn.cursor()
            cur.execute(DIRECT_INTERACTION_QUERY, (drug_1, drug_2, drug_2, drug_1))
            return [tuple(row) for row in cur.fetchall()]
        finally:
            conn.close()

    conn = _sqlite_connect()
    try:
        cur = conn.cursor()
        return cur.execute(
            DIRECT_INTERACTION_QUERY,
            (drug_1, drug_2, drug_2, drug_1),
        ).fetchall()
    finally:
        conn.close()
