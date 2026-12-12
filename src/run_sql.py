"""Run every query in sql/queries.sql and save results to outputs/tables/sql_<name>.csv

Run:  python src/run_sql.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "duka.db"
OUT = ROOT / "outputs" / "tables"


def load_queries(path: Path) -> dict:
    text = path.read_text()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.M)
    # parts = [preamble, name1, body1, name2, body2, ...]
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main() -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    queries = load_queries(ROOT / "sql" / "queries.sql")
    results = {}
    with sqlite3.connect(DB) as con:
        for name, sql in queries.items():
            df = pd.read_sql_query(sql, con)
            df.to_csv(OUT / f"sql_{name}.csv", index=False)
            results[name] = df
            print(f"[{name}] -> {len(df)} rows")
    return results


if __name__ == "__main__":
    res = main()
    print("\n", res["q01_headline_kpis"].T)
