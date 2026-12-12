"""Generate the Duka Electronics raw datasets (synthetic, reproducible).

Run:  python src/generate_data.py
Writes four CSVs to data/raw/:
    branches.csv, products.csv, customers_raw.csv, sales_raw.csv

The data is deliberately MESSY (whitespace, mixed case, duplicates, text prices,
mixed date formats, missing IDs, returns, outliers) so the cleaning step in
src/cleaning.py has real work to do. A few business "stories" are planted so
the analysis has genuine findings to discover:
  * Strong Nov-Dec festive peak and Black Friday promotion
  * Weekend uplift
  * Stock-outs: Mombasa (Mar-Apr 2026) and Kisumu (Jun-Jul 2026)
  * Online orders are larger than in-store orders (tested statistically)
  * Customer value is highly concentrated (Pareto-like)
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
START, END = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-11-30")

BRANCHES = [
    # branch_id, branch_name, county, region, weight
    ("B01", "Nairobi CBD", "Nairobi", "Nairobi", 0.26),
    ("B02", "Westlands", "Nairobi", "Nairobi", 0.17),
    ("B03", "Mombasa", "Mombasa", "Coast", 0.14),
    ("B04", "Kisumu", "Kisumu", "Western", 0.10),
    ("B05", "Nakuru", "Nakuru", "Rift Valley", 0.09),
    ("B06", "Eldoret", "Uasin Gishu", "Rift Valley", 0.07),
    ("B07", "Thika", "Kiambu", "Central", 0.10),
    ("B08", "Nyeri", "Nyeri", "Central", 0.07),
]

# category, name, price (KES), unit cost as share of price, popularity weight
PRODUCTS = [
    ("Phones", "Entry Smartphone 64GB", 11500, 0.78, 10),
    ("Phones", "Mid-range Smartphone 128GB", 24500, 0.80, 8),
    ("Phones", "Flagship Smartphone 256GB", 89000, 0.86, 2),
    ("Phones", "Feature Phone", 2800, 0.75, 9),
    ("Laptops", "Student Laptop 14in", 48000, 0.85, 4),
    ("Laptops", "Business Laptop 15in", 82000, 0.87, 2),
    ("Laptops", "Chromebook", 32000, 0.84, 3),
    ("Laptops", "Gaming Laptop", 135000, 0.88, 1),
    ("TV & Audio", "32in LED TV", 17500, 0.80, 6),
    ("TV & Audio", "43in Smart TV", 33500, 0.82, 5),
    ("TV & Audio", "55in Smart TV", 62000, 0.84, 3),
    ("TV & Audio", "Soundbar", 14500, 0.76, 4),
    ("TV & Audio", "Bluetooth Speaker", 4200, 0.68, 8),
    ("Accessories", "Phone Charger", 900, 0.45, 20),
    ("Accessories", "USB-C Cable", 450, 0.40, 22),
    ("Accessories", "Earphones", 1600, 0.50, 16),
    ("Accessories", "Power Bank 10000mAh", 2400, 0.58, 12),
    ("Accessories", "Phone Case", 650, 0.35, 18),
    ("Accessories", "Laptop Bag", 2800, 0.55, 6),
    ("Accessories", "Wireless Mouse", 1300, 0.52, 9),
    ("Home Appliances", "Microwave 20L", 12500, 0.78, 4),
    ("Home Appliances", "Electric Kettle", 2300, 0.62, 9),
    ("Home Appliances", "Blender", 4800, 0.66, 6),
    ("Home Appliances", "Rice Cooker", 5500, 0.68, 5),
    ("Home Appliances", "Standing Fan", 5200, 0.70, 7),
    ("Home Appliances", "Refrigerator 138L", 31500, 0.83, 2),
    ("Gaming", "Game Console", 58000, 0.89, 1.5),
    ("Gaming", "Game Controller", 6800, 0.65, 3),
    ("Gaming", "Gaming Headset", 5400, 0.60, 3),
]

COUNTIES = ["Nairobi", "Kiambu", "Mombasa", "Nakuru", "Kisumu", "Uasin Gishu",
            "Nyeri", "Machakos", "Kajiado", "Meru", "Kakamega", "Kilifi"]
COUNTY_W = np.array([30, 14, 12, 8, 8, 6, 5, 6, 4, 3, 2, 2], dtype=float)
PAYMENTS = ["M-Pesa", "Card", "Cash", "Bank Transfer"]


def build_branches() -> pd.DataFrame:
    return pd.DataFrame([b[:4] for b in BRANCHES],
                        columns=["branch_id", "branch_name", "county", "region"])


def build_products() -> pd.DataFrame:
    rows = []
    for i, (cat, name, price, cost_share, _) in enumerate(PRODUCTS, start=1):
        rows.append((f"P{i:03d}", name, cat, price, round(price * cost_share, 2)))
    return pd.DataFrame(rows, columns=["product_id", "product_name", "category",
                                       "list_price", "unit_cost"])


def build_customers(rng: np.random.Generator, n: int = 3200) -> pd.DataFrame:
    ids = [f"C{i:05d}" for i in range(1, n + 1)]
    signup = START + pd.to_timedelta(rng.integers(0, (END - START).days, n), unit="D")
    county = rng.choice(COUNTIES, n, p=COUNTY_W / COUNTY_W.sum())
    return pd.DataFrame({"customer_id": ids, "signup_date": signup, "county": county})


def build_sales(rng, customers, products) -> pd.DataFrame:
    days = pd.date_range(START, END, freq="D")
    n_days = len(days)
    branch_ids = [b[0] for b in BRANCHES]
    branch_w = np.array([b[4] for b in BRANCHES])

    # customer propensity: heavy tail (few customers buy a lot) + active window
    cust_ids = customers["customer_id"].to_numpy()
    base_w = rng.pareto(1.6, len(cust_ids)) + 0.2
    signup = customers["signup_date"].to_numpy()
    # ~18% of customers churn (stop buying) at a random point
    churn_at = np.where(rng.random(len(cust_ids)) < 0.18,
                        signup + (rng.integers(60, 500, len(cust_ids))).astype("timedelta64[D]"),
                        np.datetime64("2100-01-01"))

    prod_w = np.array([p[4] for p in PRODUCTS], dtype=float)
    prod_w /= prod_w.sum()

    records, order_no = [], 100000
    for i, day in enumerate(days):
        trend = 1 + 0.012 * (i / 30.4)                       # ~1.2% monthly growth
        season = {11: 1.35, 12: 1.55, 1: 0.85, 2: 0.9, 8: 1.05}.get(day.month, 1.0)
        weekend = 1.30 if day.dayofweek >= 5 else 1.0
        payday = 1.12 if day.day in (25, 26, 27, 28, 29, 30, 1) else 1.0
        bf = 1.6 if (day.month == 11 and 24 <= day.day <= 30) else 1.0   # Black Friday week
        lam = 17 * trend * season * weekend * payday * bf
        n_orders = rng.poisson(lam)
        if n_orders == 0:
            continue
        w_today = branch_w.copy()
        # stock-out stories: orders drop sharply for a branch in a window
        if pd.Timestamp("2026-03-01") <= day <= pd.Timestamp("2026-04-30"):
            w_today[2] *= 0.55            # Mombasa
        if pd.Timestamp("2026-06-01") <= day <= pd.Timestamp("2026-07-31"):
            w_today[3] *= 0.50            # Kisumu
        w_today /= w_today.sum()

        active = (signup <= np.datetime64(day)) & (churn_at > np.datetime64(day))
        if active.sum() == 0:
            continue
        cw = np.where(active, base_w, 0.0)
        cw = cw / cw.sum()

        branches = rng.choice(branch_ids, n_orders, p=w_today)
        custs = rng.choice(cust_ids, n_orders, p=cw)
        for b, c in zip(branches, custs):
            order_no += 1
            channel = rng.choice(["In-store", "Online"], p=[0.72, 0.28])
            pay = rng.choice(PAYMENTS, p=[0.52, 0.18, 0.22, 0.08]
                             if channel == "In-store" else [0.60, 0.34, 0.0, 0.06])
            n_lines = 1 + rng.poisson(0.55 if channel == "In-store" else 0.95)
            n_lines = min(n_lines, 5)
            picks = rng.choice(len(PRODUCTS), n_lines, replace=False, p=prod_w)
            for p_idx in picks:
                cat, name, price, cshare, _ = PRODUCTS[p_idx]
                qty = 1 + (rng.random() < 0.25) + (rng.random() < 0.08) \
                    if price < 3000 else 1 + (rng.random() < 0.05)
                disc = 0.15 if bf > 1 else (0.05 if rng.random() < 0.12 else 0.0)
                unit_price = round(price * (1 - disc) * rng.normal(1, 0.01), 2)
                records.append((f"ORD{order_no}", day, b, c, f"P{p_idx + 1:03d}",
                                int(qty), unit_price, pay, channel, int(disc > 0)))
    df = pd.DataFrame(records, columns=["order_id", "order_date", "branch_id", "customer_id",
                                        "product_id", "quantity", "unit_price",
                                        "payment_method", "channel", "on_promo"])
    return df


def make_dirty(df: pd.DataFrame, rng, branches) -> pd.DataFrame:
    """Inject realistic data-quality problems into the clean sales table."""
    d = df.copy()
    name_map = dict(zip(branches["branch_id"], branches["branch_name"]))
    d["branch"] = d["branch_id"].map(name_map)
    d = d.drop(columns=["branch_id"])

    n = len(d)
    # 1. messy branch text: spaces / upper / lower
    idx = rng.choice(n, int(0.06 * n), replace=False)
    d.loc[idx, "branch"] = d.loc[idx, "branch"].str.upper() + "  "
    idx = rng.choice(n, int(0.04 * n), replace=False)
    d.loc[idx, "branch"] = " " + d.loc[idx, "branch"].str.lower()

    # 2. dates as text, three formats
    dates = d["order_date"].dt.strftime("%Y-%m-%d").astype(object)
    idx = rng.choice(n, int(0.10 * n), replace=False)
    dates.iloc[idx] = d["order_date"].iloc[idx].dt.strftime("%d/%m/%Y")
    idx = rng.choice(n, int(0.04 * n), replace=False)
    dates.iloc[idx] = d["order_date"].iloc[idx].dt.strftime("%d %b %Y")
    d["order_date"] = dates

    # 3. unit price stored as text with "KES" and commas
    price_txt = d["unit_price"].astype(object)
    idx = rng.choice(n, int(0.08 * n), replace=False)
    price_txt.iloc[idx] = d["unit_price"].iloc[idx].map(lambda v: f"KES {v:,.2f}")
    d["unit_price"] = price_txt

    # 4. missing values
    d.loc[rng.choice(n, int(0.035 * n), replace=False), "customer_id"] = np.nan
    d.loc[rng.choice(n, int(0.02 * n), replace=False), "payment_method"] = np.nan
    d.loc[rng.choice(n, int(0.005 * n), replace=False), "quantity"] = np.nan

    # 5. returns (negative quantity) and impossible quantities
    idx = rng.choice(n, int(0.012 * n), replace=False)
    d.loc[idx, "quantity"] = -d.loc[idx, "quantity"].fillna(1)
    d.loc[rng.choice(n, 6, replace=False), "quantity"] = 999     # data-entry errors

    # 6. payment label variants
    idx = rng.choice(n, int(0.05 * n), replace=False)
    d.loc[idx, "payment_method"] = d.loc[idx, "payment_method"].replace(
        {"M-Pesa": "mpesa", "Card": "CARD", "Cash": "cash"})

    # 7. exact duplicate rows
    dups = d.sample(int(0.02 * n), random_state=SEED)
    d = pd.concat([d, dups], ignore_index=True).sample(frac=1, random_state=SEED).reset_index(drop=True)
    return d[["order_id", "order_date", "branch", "customer_id", "product_id", "quantity",
              "unit_price", "payment_method", "channel", "on_promo"]]


def main() -> None:
    rng = np.random.default_rng(SEED)
    RAW.mkdir(parents=True, exist_ok=True)
    branches, products = build_branches(), build_products()
    customers = build_customers(rng)
    sales = build_sales(rng, customers, products)
    dirty = make_dirty(sales, rng, branches)

    # dirty the customer table lightly too
    cust = customers.copy()
    cust["county"] = cust["county"].where(rng.random(len(cust)) > 0.05, cust["county"].str.upper() + " ")
    cust["signup_date"] = cust["signup_date"].dt.strftime("%Y-%m-%d")
    cust = pd.concat([cust, cust.sample(15, random_state=1)], ignore_index=True)   # duplicate customers

    branches.to_csv(RAW / "branches.csv", index=False)
    products.to_csv(RAW / "products.csv", index=False)
    cust.to_csv(RAW / "customers_raw.csv", index=False)
    dirty.to_csv(RAW / "sales_raw.csv", index=False)
    print(f"sales_raw rows: {len(dirty):,} | customers_raw: {len(cust):,} | "
          f"products: {len(products)} | branches: {len(branches)}")


if __name__ == "__main__":
    main()
