"""Reusable data-quality audit + cleaning for the Duka Electronics capstone.

    from src.cleaning import audit, clean_sales, clean_customers

Every cleaning decision is logged in a dictionary so the README can report
exactly what was changed (auditability is a key reason we use Python, not Excel).
"""
import numpy as np
import pandas as pd

MAX_REASONABLE_QTY = 20          # anything above this is treated as a data-entry error

BRANCH_FIX = {"nairobi cbd": "Nairobi CBD", "westlands": "Westlands", "mombasa": "Mombasa",
              "kisumu": "Kisumu", "nakuru": "Nakuru", "eldoret": "Eldoret",
              "thika": "Thika", "nyeri": "Nyeri"}
PAYMENT_FIX = {"mpesa": "M-Pesa", "m-pesa": "M-Pesa", "card": "Card", "cash": "Cash",
               "bank transfer": "Bank Transfer"}


def audit(df: pd.DataFrame, name: str = "table") -> pd.DataFrame:
    """Return a one-row-per-column quality report (dtype, missing %, unique count)."""
    rep = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "missing": df.isna().sum(),
        "missing_pct": (df.isna().mean() * 100).round(2),
        "unique": df.nunique(),
    })
    rep.attrs["name"] = name
    rep.attrs["rows"] = len(df)
    rep.attrs["exact_duplicates"] = int(df.duplicated().sum())
    return rep


def _parse_dates(s: pd.Series) -> pd.Series:
    """Parse a column holding a mix of ISO, dd/mm/YYYY and 'dd Mon YYYY' dates."""
    out = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    for fmt in ("%d/%m/%Y", "%d %b %Y"):
        mask = out.isna() & s.notna()
        out[mask] = pd.to_datetime(s[mask], format=fmt, errors="coerce")
    return out


def clean_sales(raw: pd.DataFrame, products: pd.DataFrame, branches: pd.DataFrame):
    """Clean the raw sales table. Returns (clean_df, log_dict)."""
    log = {"rows_in": len(raw)}
    df = raw.copy()

    # 1. exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    log["duplicates_removed"] = before - len(df)

    # 2. text standardisation (branch, payment, channel)
    df["branch"] = df["branch"].str.strip().str.lower().map(BRANCH_FIX)
    df["payment_method"] = (df["payment_method"].str.strip().str.lower().map(PAYMENT_FIX))
    log["payment_missing_set_to_Unknown"] = int(df["payment_method"].isna().sum())
    df["payment_method"] = df["payment_method"].fillna("Unknown")
    df["channel"] = df["channel"].str.strip().str.title().replace({"In-Store": "In-store"})

    # 3. dates -> datetime
    df["order_date"] = _parse_dates(df["order_date"].astype(str).str.strip())
    log["unparseable_dates_dropped"] = int(df["order_date"].isna().sum())
    df = df.dropna(subset=["order_date"])

    # 4. price text -> float ("KES 1,234.50" -> 1234.5)
    df["unit_price"] = (df["unit_price"].astype(str)
                        .str.replace("KES", "", regex=False)
                        .str.replace(",", "", regex=False).str.strip())
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    log["bad_prices_dropped"] = int(df["unit_price"].isna().sum())
    df = df.dropna(subset=["unit_price"])

    # 5. quantity: missing -> drop, returns kept separately, silly values dropped
    log["missing_quantity_dropped"] = int(df["quantity"].isna().sum())
    df = df.dropna(subset=["quantity"])
    df["quantity"] = df["quantity"].astype(int)
    log["quantity_outliers_dropped"] = int((df["quantity"] > MAX_REASONABLE_QTY).sum())
    df = df[df["quantity"] <= MAX_REASONABLE_QTY]
    df["is_return"] = (df["quantity"] < 0).astype(int)
    log["returns_flagged"] = int(df["is_return"].sum())

    # 6. missing customer_id -> keep for revenue, label as guest (excluded from RFM later)
    log["customer_missing_set_to_GUEST"] = int(df["customer_id"].isna().sum())
    df["customer_id"] = df["customer_id"].astype("object").where(df["customer_id"].notna(), "GUEST")

    # 7. derived columns
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    df = df.merge(products[["product_id", "product_name", "category", "unit_cost"]],
                  on="product_id", how="left")
    df["gross_profit"] = (df["revenue"] - df["quantity"] * df["unit_cost"]).round(2)
    df = df.merge(branches[["branch_name", "branch_id", "region"]],
                  left_on="branch", right_on="branch_name", how="left").drop(columns="branch_name")
    df["year_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["weekday"] = df["order_date"].dt.day_name()
    df["is_weekend"] = (df["order_date"].dt.day_of_week >= 5).astype(int)

    assert df["branch_id"].notna().all(), "unmapped branch"
    assert df["category"].notna().all(), "unmapped product"
    log["rows_out"] = len(df)
    return df.reset_index(drop=True), log


def clean_customers(raw: pd.DataFrame):
    """Clean the raw customers table."""
    df = raw.copy()
    n0 = len(df)
    df["county"] = df["county"].str.strip().str.title().replace({"Uasin Gishu": "Uasin Gishu"})
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")
    df = df.drop_duplicates(subset="customer_id").reset_index(drop=True)
    return df, {"customer_rows_in": n0, "customer_duplicates_removed": n0 - len(df),
                "customer_rows_out": len(df)}


def six_dimension_audit(raw_sales: pd.DataFrame, products: pd.DataFrame,
                        branches: pd.DataFrame, as_of: str = "2026-12-01") -> pd.DataFrame:
    """Score the RAW sales table on the six data-quality dimensions.

    Returns one row per check with the number of failing rows and a failure %.
    Dimensions: Completeness, Validity, Accuracy, Consistency, Uniqueness, Timeliness.
    """
    n = len(raw_sales)
    dates = _parse_dates(raw_sales["order_date"].astype(str).str.strip())
    price = pd.to_numeric(raw_sales["unit_price"].astype(str).str.replace("KES", "", regex=False)
                          .str.replace(",", "", regex=False).str.strip(), errors="coerce")
    branch_std = raw_sales["branch"].str.strip().str.lower().map(BRANCH_FIX)
    pay_raw = raw_sales["payment_method"].dropna()
    valid_pay = {"M-Pesa", "Card", "Cash", "Bank Transfer"}
    list_price = raw_sales.merge(products[["product_id", "list_price"]], on="product_id",
                                 how="left")["list_price"].to_numpy()
    price_ratio = price.to_numpy() / list_price

    checks = [
        ("Completeness", "customer_id missing", raw_sales["customer_id"].isna().sum()),
        ("Completeness", "payment_method missing", raw_sales["payment_method"].isna().sum()),
        ("Completeness", "quantity missing", raw_sales["quantity"].isna().sum()),
        ("Validity", "order_date not in ISO format YYYY-MM-DD",
         (~raw_sales["order_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")).sum()),
        ("Validity", "unit_price stored as text (contains 'KES')",
         raw_sales["unit_price"].astype(str).str.contains("KES").sum()),
        ("Validity", "payment_method not in allowed list",
         (~pay_raw.isin(valid_pay)).sum()),
        ("Accuracy", "quantity > 20 (impossible bulk)", (raw_sales["quantity"] > MAX_REASONABLE_QTY).sum()),
        ("Accuracy", "unit_price outside 70%-130% of list price",
         ((price_ratio < 0.7) | (price_ratio > 1.3)).sum()),
        ("Consistency", "branch name not in standard form",
         (~raw_sales["branch"].isin(branches["branch_name"])).sum()),
        ("Consistency", "negative quantity (returns mixed with sales)", (raw_sales["quantity"] < 0).sum()),
        ("Uniqueness", "exact duplicate rows", raw_sales.duplicated().sum()),
        ("Timeliness", f"order_date after {as_of} (future-dated)",
         (dates > pd.Timestamp(as_of)).sum()),
    ]
    out = pd.DataFrame(checks, columns=["dimension", "check", "failing_rows"])
    out["failing_rows"] = out["failing_rows"].astype(int)
    out["failure_pct"] = (100 * out["failing_rows"] / n).round(2)
    return out
