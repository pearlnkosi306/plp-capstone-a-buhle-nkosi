"""Day 2 pipeline: raw CSVs -> audit -> clean -> processed CSV + SQLite database.

Run:  python src/pipeline.py
"""
import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.cleaning import audit, clean_customers, clean_sales  # noqa: E402

RAW, PROC = ROOT / "data" / "raw", ROOT / "data" / "processed"
DB = PROC / "duka.db"
TABLES = ROOT / "outputs" / "tables"


def main() -> dict:
    PROC.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)

    branches = pd.read_csv(RAW / "branches.csv")
    products = pd.read_csv(RAW / "products.csv")
    sales_raw = pd.read_csv(RAW / "sales_raw.csv")
    cust_raw = pd.read_csv(RAW / "customers_raw.csv")

    # ---- audit BEFORE cleaning
    a = audit(sales_raw, "sales_raw")
    a.to_csv(TABLES / "audit_sales_raw.csv")
    print(f"Audit: {a.attrs['rows']:,} rows, {a.attrs['exact_duplicates']} exact duplicates")
    print(a, "\n")

    # ---- clean
    sales, log = clean_sales(sales_raw, products, branches)
    customers, clog = clean_customers(cust_raw)
    log.update(clog)
    log["exact_duplicates_found_in_audit"] = a.attrs["exact_duplicates"]

    sales.to_csv(PROC / "sales_clean.csv", index=False)
    customers.to_csv(PROC / "customers_clean.csv", index=False)
    (TABLES / "cleaning_log.json").write_text(json.dumps(log, indent=2))

    # ---- load into SQLite (4 related tables)
    if DB.exists():
        DB.unlink()
    with sqlite3.connect(DB) as con:
        branches.to_sql("branches", con, index=False)
        products.to_sql("products", con, index=False)
        customers.assign(signup_date=customers["signup_date"].dt.strftime("%Y-%m-%d")) \
            .to_sql("customers", con, index=False)
        s = sales.copy()
        s["order_date"] = s["order_date"].dt.strftime("%Y-%m-%d")
        s.to_sql("sales", con, index=False)
        con.execute("CREATE INDEX idx_sales_date ON sales(order_date)")
        con.execute("CREATE INDEX idx_sales_branch ON sales(branch_id)")
        con.execute("CREATE INDEX idx_sales_cust ON sales(customer_id)")

    print("Cleaning log:", json.dumps(log, indent=2))
    print(f"Loaded SQLite database -> {DB.relative_to(ROOT)}")
    return log


if __name__ == "__main__":
    main()
