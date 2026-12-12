"""Builds notebooks/01_cleaning, 02_eda and 03_analysis from cell lists, then executes them.

Run from the repo root:  python scripts/build_notebooks.py
(Reviewers do NOT need this - they just open and run the notebooks. It exists so the
notebooks are generated reproducibly and kept consistent with src/.)
"""
from pathlib import Path

import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"

SETUP = '''import sys, json, sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# make the notebook runnable from the repo root OR from notebooks/
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(ROOT))
from src import cleaning as cl
from src import analytics as an
an.set_style()
RAW, PROC, TABLES = ROOT / "data" / "raw", ROOT / "data" / "processed", ROOT / "outputs" / "tables"
DB = PROC / "duka.db"
for d in (PROC, TABLES, ROOT / "reports" / "figures"):      # a fresh clone has none of the output folders yet
    d.mkdir(parents=True, exist_ok=True)
pd.options.display.float_format = "{:,.2f}".format
print("Project root:", ROOT)'''


def md(t): return nbf.v4.new_markdown_cell(t.strip())
def code(t): return nbf.v4.new_code_cell(t.strip())


# =============================================================== 01_cleaning
nb1 = [
    md("""# 01 - Data Preparation and Cleaning
**Duka Electronics - Retail & E-commerce Performance (Track A)**
Lifecycle phases covered: **Prepare** and **Process**.

In this notebook we (1) load the raw files, (2) audit them against the **six data-quality
dimensions**, (3) clean them with the reusable function in `src/cleaning.py`, (4) review the
**cleaning log**, and (5) load the clean tables into **SQLite**.

> Run order: `src/generate_data.py` (creates `data/raw/`) -> this notebook -> `02_eda` -> `03_analysis`."""),
    code(SETUP),
    code('''# Make sure the raw data exists (generate it if this is a fresh clone)
if not (RAW / "sales_raw.csv").exists():
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "src" / "generate_data.py")], check=True)

branches = pd.read_csv(RAW / "branches.csv")
products = pd.read_csv(RAW / "products.csv")
customers_raw = pd.read_csv(RAW / "customers_raw.csv")
sales_raw = pd.read_csv(RAW / "sales_raw.csv")
print({"sales_raw": sales_raw.shape, "customers_raw": customers_raw.shape,
       "products": products.shape, "branches": branches.shape})
sales_raw.head(8)'''),
    md("""## 1. Table grain and fields
| Table | Grain (one row = ...) | Key |
|---|---|---|
| `sales` | one **order line** (one product on one order) | `order_id` + `product_id` |
| `customers` | one customer | `customer_id` |
| `products` | one product | `product_id` |
| `branches` | one branch | `branch_id` |

`sales` links to the other three tables through `customer_id`, `product_id` and `branch`."""),
    code('''sales_raw.info()
print()
print(an.pd.DataFrame(cl.audit(sales_raw, "sales_raw")))'''),
    md("""## 2. Six-dimension data-quality audit
We test the RAW sales table on **Completeness, Validity, Accuracy, Consistency, Uniqueness and
Timeliness**. Each check counts the failing rows."""),
    code('''audit6 = cl.six_dimension_audit(sales_raw, products, branches)
audit6.to_csv(TABLES / "audit_six_dimensions.csv", index=False)
audit6'''),
    code('''fig, ax = plt.subplots(figsize=(8, 4.2))
a = audit6.sort_values("failure_pct")
ax.barh(a["check"], a["failure_pct"], color=an.BLUE, height=0.6)
for y, v in enumerate(a["failure_pct"]):
    ax.text(v + 0.1, y, f"{v:.1f}%", va="center", color=an.INK2, fontsize=9)
ax.set_title("Where the raw data fails: share of rows failing each check")
ax.set_xlabel("% of raw rows"); ax.grid(axis="y", visible=False)
an.save_fig(fig, "01_quality_audit"); plt.show()'''),
    md("""**Reading the audit.** The biggest problems are *Validity* (dates in three formats, prices
stored as text, payment labels in mixed case) and *Consistency* (branch names with stray spaces/case).
Duplicates (2.0%) would double-count revenue if left in; missing customer IDs (3.5%) would hide
buyers from the customer analysis."""),
    md("""## 3. Cleaning decisions (and why)
| Issue | Decision | Justification |
|---|---|---|
| Exact duplicate rows | Drop | Same order line recorded twice would inflate revenue |
| Branch / payment text variants | Standardise with lookup dictionaries | Groupings must match one branch = one label |
| Dates in 3 formats | Parse each format explicitly -> `datetime` | Required for time series; ambiguous `dd/mm` vs `mm/dd` handled by explicit formats |
| Price stored as text (`KES 1,299.00`) | Strip text, convert to float | Needed for arithmetic |
| Missing quantity | Drop (0.5%) | Cannot compute revenue; too few rows to impute |
| Quantity > 20 | Drop as data-entry error | 6 rows (e.g. 999 units) distort totals |
| Negative quantity | **Keep**, flag `is_return = 1` | Returns are real business events; net revenue should subtract them |
| Missing payment method | Label `Unknown` | Keeps the sale; avoids biasing payment mix |
| Missing customer_id | Label `GUEST` | Keeps revenue in totals; excluded from customer/RFM analysis |"""),
    code('''sales, log = cl.clean_sales(sales_raw, products, branches)
customers, clog = cl.clean_customers(customers_raw)
log.update(clog)
log["exact_duplicates_found_in_audit"] = int(sales_raw.duplicated().sum())
print(json.dumps(log, indent=2))
(TABLES / "cleaning_log.json").write_text(json.dumps(log, indent=2))'''),
    code('''# Before vs after
cmp = pd.DataFrame({
    "before": {"rows": len(sales_raw), "branch labels": sales_raw["branch"].nunique(),
               "payment labels": sales_raw["payment_method"].nunique(),
               "missing customer_id": int(sales_raw["customer_id"].isna().sum()),
               "unit_price dtype": str(sales_raw["unit_price"].dtype)},
    "after": {"rows": len(sales), "branch labels": sales["branch"].nunique(),
              "payment labels": sales["payment_method"].nunique(),
              "missing customer_id": int((sales["customer_id"] == "GUEST").sum()),
              "unit_price dtype": str(sales["unit_price"].dtype)}})
cmp'''),
    code('''# Sanity checks: assertions turn silent errors into loud ones
assert sales["order_date"].between("2025-01-01", "2026-11-30").all()
assert not sales.duplicated().any()
assert sales["branch"].nunique() == 8 and sales["payment_method"].nunique() == 5
assert (sales["revenue"].round(2) == (sales["quantity"] * sales["unit_price"]).round(2)).all()
print("All integrity checks passed. Date range:", sales["order_date"].min().date(), "to", sales["order_date"].max().date())'''),
    md("""## 4. Save and load into SQLite
Four related tables: `sales` (fact) and `customers`, `products`, `branches` (dimensions)."""),
    code('''PROC.mkdir(parents=True, exist_ok=True)
sales.to_csv(PROC / "sales_clean.csv", index=False)
customers.to_csv(PROC / "customers_clean.csv", index=False)

if DB.exists(): DB.unlink()
with sqlite3.connect(DB) as con:
    branches.to_sql("branches", con, index=False)
    products.to_sql("products", con, index=False)
    customers.assign(signup_date=customers["signup_date"].dt.strftime("%Y-%m-%d")).to_sql("customers", con, index=False)
    s = sales.copy(); s["order_date"] = s["order_date"].dt.strftime("%Y-%m-%d")
    s.to_sql("sales", con, index=False)
    for ix in ("order_date", "branch_id", "customer_id"):
        con.execute(f"CREATE INDEX idx_sales_{ix} ON sales({ix})")
    print(pd.read_sql("SELECT name, (SELECT COUNT(*) FROM sqlite_master) AS objects FROM sqlite_master WHERE type='table'", con))
    print(pd.read_sql("SELECT COUNT(*) AS sales_rows FROM sales", con))'''),
    md("""**Result.** `data/processed/duka.db` now holds clean, related tables ready for SQL and Python
analysis. Every cleaning step is recorded in `outputs/tables/cleaning_log.json`."""),
]

# =============================================================== 02_eda
nb2 = [
    md("""# 02 - Exploratory Data Analysis
**Duka Electronics - Retail & E-commerce Performance (Track A)**
Phase: **Analyse**. Structure: *univariate -> bivariate -> segmentation*. Every chart title states the
finding, not just the topic."""),
    code(SETUP),
    code('''sales = pd.read_csv(PROC / "sales_clean.csv", parse_dates=["order_date"])
products = pd.read_csv(RAW / "products.csv")
print(sales.shape); sales.describe(include="all").T.head(14)'''),
    md("## 1. Univariate analysis - one variable at a time"),
    code('''orders = sales[sales["is_return"] == 0].groupby("order_id").agg(
    value=("revenue", "sum"), channel=("channel", "first"), branch=("branch", "first"),
    date=("order_date", "first"), items=("quantity", "sum"))
print(orders["value"].describe().round(0))
print("skew:", round(orders["value"].skew(), 2))

fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
ax[0].hist(orders["value"], bins=60, color=an.BLUE)
ax[0].set_title("Order values are heavily right-skewed"); ax[0].set_xlabel("Order value (KES)")
ax[1].hist(np.log10(orders["value"]), bins=40, color=an.BLUE)
ax[1].set_title("On a log scale the shape is workable"); ax[1].set_xlabel("log10(order value)")
an.save_fig(fig, "02_order_value_distribution"); plt.show()'''),
    md("""**Insight.** Mean order value (about KES 18k) is far above the median because a few laptop/TV
orders are very large, so for comparisons we use **medians and log-scale tests**, not plain averages."""),
    code('''fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
cat = sales.groupby("category")["revenue"].sum().sort_values()
ax[0].barh(cat.index, cat.values, color=an.BLUE); ax[0].xaxis.set_major_formatter(an.kes_m)
ax[0].set_title("Laptops, TV and Phones = 77% of revenue"); ax[0].set_xlabel("Revenue (KES)")
ch = sales.groupby("channel")["order_id"].nunique()
ax[1].bar(ch.index, ch.values, color=[an.BLUE, an.ORANGE], width=0.5)
ax[1].set_title("72% of orders are in-store"); ax[1].set_ylabel("Orders")
pm = sales.groupby("payment_method")["order_id"].nunique().sort_values()
ax[2].barh(pm.index, pm.values, color=an.BLUE); ax[2].set_title("M-Pesa is the leading payment method")
ax[2].set_xlabel("Orders")
for a_ in ax: a_.grid(axis="y" if a_ is not ax[1] else "x", visible=False)
an.save_fig(fig, "02_univariate_mix"); plt.show()'''),
    md("## 2. Bivariate analysis - relationships between two variables"),
    code('''# (a) Revenue vs margin by category: where does profit really come from?
c = sales.groupby("category").agg(revenue=("revenue", "sum"), profit=("gross_profit", "sum"))
c["margin_pct"] = 100 * c["profit"] / c["revenue"]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.scatter(c["revenue"], c["margin_pct"], s=90, color=an.BLUE, zorder=3)
for name, r in c.iterrows():
    ax.annotate(name, (r["revenue"], r["margin_pct"]), xytext=(7, 4), textcoords="offset points", fontsize=9, color=an.INK)
ax.xaxis.set_major_formatter(an.kes_m)
ax.set_xlabel("Net revenue (KES)"); ax.set_ylabel("Gross margin %")
ax.set_title("Accessories earn 49% margin but only 7% of revenue")
an.save_fig(fig, "02_revenue_vs_margin"); plt.show()
c.round(1)'''),
    code('''# (b) Day-of-week pattern
d = sales.groupby(["order_date"])["revenue"].sum().reset_index()
d["weekday"] = d["order_date"].dt.day_name()
order_ = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
w = d.groupby("weekday")["revenue"].mean().reindex(order_)
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.bar(w.index.str[:3], w.values, color=[an.BLUE] * 5 + [an.ORANGE] * 2, width=0.6)
ax.yaxis.set_major_formatter(an.kes_m); ax.set_ylabel("Average daily revenue (KES)")
ax.set_title("Weekends sell ~28% more per day than weekdays"); ax.grid(axis="x", visible=False)
an.save_fig(fig, "02_weekday_pattern"); plt.show()'''),
    code('''# (c) Correlation of numeric order features
num = orders.assign(is_online=(orders["channel"] == "Online").astype(int))[["value", "items", "is_online"]]
print(num.corr(method="spearman").round(2))
fig, ax = plt.subplots(figsize=(4.6, 3.6))
sns.heatmap(num.corr(method="spearman"), annot=True, fmt=".2f", cmap="Blues", cbar=False, ax=ax, vmin=0, vmax=1)
ax.set_title("Spearman correlation"); plt.show()'''),
    code('''# (d) Branch x month heatmap: spot the stock-outs
bm = sales.pivot_table(index="branch", columns="year_month", values="revenue", aggfunc="sum")
share_bm = bm.div(bm.sum(axis=0), axis=1)       # branch share of company revenue each month (removes seasonality)
idx = share_bm.div(share_bm.mean(axis=1), axis=0) # indexed to the branch's own normal share
fig, ax = plt.subplots(figsize=(12, 3.8))
sns.heatmap(idx, cmap="RdBu", center=1, ax=ax, cbar_kws={"label": "1.0 = normal"},
            linewidths=0.3, linecolor="white")
ax.set_title("Branch share of company revenue vs its own normal (red = below)")
ax.set_xlabel(""); ax.set_ylabel("")
an.save_fig(fig, "02_branch_month_heatmap"); plt.show()'''),
    md("""**Reading the heatmap.** Single-month dips appear in several small branches (e.g. Nakuru Feb 2026, Eldoret Mar 2025): with only a few orders a day, a handful of large orders swing a month. So we treat only *multi-month* dips as leads - Mombasa (Mar-Apr 2026) and, more weakly, Kisumu (Jun-Jul 2026) - and test them formally in notebook 03.

**Insights so far**
- Margin and revenue tell different stories: Accessories (49% margin) and Home Appliances (25%) lift profit; Laptops earn only 12.6%.
- A clear weekly rhythm: weekends are the busiest days.
- Two branches show *time-limited* dips in their share of company revenue (red cells) - a diagnostic lead tested in notebook 03."""),
    md("## 3. Segmentation - RFM customer value\n"
       "**R**ecency (days since last purchase), **F**requency (distinct orders), **M**onetary (net spend), scored 1-5 by quintile. "
       "Guests (no customer ID) and returns are excluded. Snapshot date = **2026-12-01**."),
    code('''rfm = an.rfm_table(sales, "2026-12-01")
seg = rfm.groupby("segment").agg(customers=("customer_id", "count"), revenue=("monetary", "sum"),
                                 median_recency_days=("recency_days", "median"),
                                 avg_orders=("frequency", "mean")).reindex(an.SEGMENT_ORDER)
seg["pct_customers"] = 100 * seg["customers"] / seg["customers"].sum()
seg["pct_revenue"] = 100 * seg["revenue"] / seg["revenue"].sum()
seg["recommended_action"] = [an.SEGMENT_ACTION[s] for s in seg.index]
seg.to_csv(TABLES / "rfm_segments.csv"); rfm.to_csv(TABLES / "rfm_customers.csv", index=False)
seg.round(1)'''),
    code('''fig, ax = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
y = np.arange(len(seg))[::-1]
ax[0].barh(y, seg["pct_customers"], color=an.GREY, height=0.6); ax[0].set_title("Share of customers (%)")
ax[1].barh(y, seg["pct_revenue"], color=[an.ORANGE if s.startswith("At Risk") else an.BLUE for s in seg.index], height=0.6)
ax[1].set_title("Share of revenue (%)")
ax[0].set_yticks(y); ax[0].set_yticklabels(seg.index)
for a_, col in zip(ax, ["pct_customers", "pct_revenue"]):
    for yy, v in zip(y, seg[col]): a_.text(v + 0.8, yy, f"{v:.0f}%", va="center", fontsize=9, color=an.INK2)
    a_.grid(axis="y", visible=False)
fig.suptitle("Champions are 17% of customers but 61% of revenue; 'At Risk' customers hold 12.5%",
             x=0.01, y=1.06, ha="left", fontweight="bold", fontsize=12)
an.save_fig(fig, "02_rfm_segments"); plt.show()'''),
    code('''# Customer value concentration (Lorenz-style)
spend = rfm["monetary"].sort_values(ascending=False).reset_index(drop=True)
cum = spend.cumsum() / spend.sum(); x = (np.arange(1, len(spend) + 1) / len(spend)) * 100
fig, ax = plt.subplots(figsize=(6.4, 4))
ax.plot(x, cum * 100, color=an.BLUE, lw=2); ax.plot([0, 100], [0, 100], color=an.GREY, ls="--", lw=1)
top10 = cum.iloc[int(len(spend) * 0.10) - 1] * 100
ax.scatter([10], [top10], color=an.ORANGE, zorder=3); ax.annotate(f"Top 10% of customers = {top10:.0f}% of revenue", (10, top10), xytext=(18, top10 - 12), color=an.INK)
ax.set_xlabel("Customers ranked by spend (%)"); ax.set_ylabel("Cumulative revenue (%)")
ax.set_title("Customer revenue is highly concentrated")
an.save_fig(fig, "02_customer_concentration"); plt.show()'''),
    code('''# Segmentation by branch: where do the at-risk customers buy?
last_branch = sales[sales["customer_id"] != "GUEST"].sort_values("order_date").groupby("customer_id")["branch"].last()
x = rfm.set_index("customer_id").join(last_branch)
pd.crosstab(x["branch"], x["segment"])[an.SEGMENT_ORDER]'''),
    md("""**Segmentation takeaways.** A small set of Champions carry the business; a second group of
**high-value customers who have gone quiet (At Risk)** is the most valuable win-back target. These feed the
recommendations in the executive summary."""),
]

# =============================================================== 03_analysis
nb3 = [
    md("""# 03 - SQL Analysis, KPI Scorecard and Statistical Testing
**Duka Electronics - Retail & E-commerce Performance (Track A)**
Phase: **Analyse** (SQL + statistics) and preparation for **Share**.

**Business question.** *Where should Duka Electronics target its Q1 2027 promotion and customer-retention
spend to grow profitable revenue?*

**Analytical questions**
1. Which branches, categories and products drive revenue *and* profit?
2. How fast is the business growing, and when does it peak?
3. Why did Mombasa and Kisumu dip in 2026?
4. Which customers are most valuable and most at risk?
5. Do online orders differ from in-store, and are weekends really stronger?"""),
    code(SETUP),
    code('''from scipy import stats
sys.path.insert(0, str(ROOT / "src"))
from run_sql import load_queries
con = sqlite3.connect(DB)
Q = load_queries(ROOT / "sql" / "queries.sql")
print(len(Q), "queries loaded:", ", ".join(Q))
sales = pd.read_csv(PROC / "sales_clean.csv", parse_dates=["order_date"])'''),
    md("## 1. SQL analysis (run with `pd.read_sql`)"),
    md("### Q2 - Branch performance (JOIN + GROUP BY)"),
    code('''branch_perf = pd.read_sql(Q["q02_branch_performance"], con); branch_perf'''),
    md("### Q15 - High-value branch x category combinations (GROUP BY ... **HAVING**)"),
    code('''pd.read_sql(Q["q15_high_value_branch_categories"], con)'''),
    md("### Q5 - Monthly revenue and month-on-month growth (**window function** `LAG`)"),
    code('''monthly = pd.read_sql(Q["q05_monthly_revenue"], con); monthly'''),
    md("### Q17 - Branch ranking within each month (**window function** `RANK() OVER (PARTITION BY ...)`)"),
    code('''rank = pd.read_sql(Q["q17_branch_rank_by_month"], con)
rank.pivot(index="year_month", columns="branch_id", values="rank_in_month").tail(12)'''),
    md("### Q9, Q10, Q16 - Customer value, repeat rate and valuable customers gone quiet (JOIN + HAVING)"),
    code('''display(pd.read_sql(Q["q09_customer_value_concentration"], con))
display(pd.read_sql(Q["q10_repeat_customers"], con))
pd.read_sql(Q["q16_customers_lapsed_90_days"], con).head(10)'''),
    md("### Q7, Q12, Q13 - Year-over-year, promotion effect and returns"),
    code('''display(pd.read_sql(Q["q07_year_over_year"], con))
display(pd.read_sql(Q["q12_promo_effect"], con))
pd.read_sql(Q["q13_returns_by_category"], con)'''),
    code('''# Cross-check: SQL and pandas must agree (good analysts verify)
sql_total = pd.read_sql(Q["q01_headline_kpis"], con)["net_revenue_kes"].iloc[0]
assert abs(sql_total - sales["revenue"].sum()) < 1, (sql_total, sales["revenue"].sum())
print(f"SQL total = pandas total = KES {sql_total:,.0f}  OK")'''),
    md("""## 2. KPI scorecard
Each KPI has a precise definition so that two analysts always get the same number."""),
    code('''kpis = an.kpi_scorecard(sales)
kpis["value"] = kpis["value"].map(lambda v: f"{v:,.1f}")
kpis.to_csv(TABLES / "kpi_scorecard.csv", index=False)
kpis'''),
    code('''yoy = an.yoy_jan_nov(sales); yoy.to_csv(TABLES / "yoy_jan_nov.csv", index=False)
print(f"Like-for-like growth (Jan-Nov 2026 vs Jan-Nov 2025): {yoy['growth_pct'].iloc[0]:.1f}%")
yoy'''),
    md("## 3. Time-series view (growth and seasonality)"),
    code('''m = sales.groupby("year_month")["revenue"].sum()
m.index = pd.PeriodIndex(m.index, freq="M").to_timestamp()
ma = m.rolling(3).mean()
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(m.index, m.values, color=an.BLUE, lw=1.8, marker="o", ms=4, label="Monthly revenue")
ax.plot(ma.index, ma.values, color=an.ORANGE, lw=2.2, label="3-month moving average")
ax.yaxis.set_major_formatter(an.kes_m); ax.set_ylabel("Net revenue (KES)")
peak = m.idxmax(); ax.annotate(f"Peak: {peak:%b %Y}\\nKES {m.max()/1e6:.1f}M", (peak, m.max()), xytext=(-105, -10), textcoords="offset points", fontsize=9)
ax.legend(loc="upper left"); ax.set_title("Revenue is growing ~13% a year, with a Nov-Dec festive peak")
an.save_fig(fig, "03_monthly_trend"); plt.show()
print("Dec 2025 vs average of Jan-Nov 2025 months: x", round(m["2025-12-01"] / m["2025-01-01":"2025-11-01"].mean(), 2))'''),
    code('''# Growth by category and branch (Jan-Nov like-for-like)
d = sales[sales["order_date"].dt.month <= 11]
g = d.pivot_table(index="category", columns=d["order_date"].dt.year, values="revenue", aggfunc="sum")
g["growth_pct"] = 100 * (g[2026] / g[2025] - 1)
gb = d.pivot_table(index="branch", columns=d["order_date"].dt.year, values="revenue", aggfunc="sum")
gb["growth_pct"] = 100 * (gb[2026] / gb[2025] - 1)
display(g.sort_values("growth_pct", ascending=False).round(1)); gb.sort_values("growth_pct", ascending=False).round(1)'''),
    code('''fig, ax = plt.subplots(1, 2, figsize=(12, 3.8))
for a_, df_, t in [(ax[0], g, "Category"), (ax[1], gb, "Branch")]:
    s_ = df_["growth_pct"].sort_values()
    a_.barh(s_.index, s_.values, color=[an.ORANGE if v == s_.max() else an.BLUE for v in s_.values], height=0.6)
    for yy, v in enumerate(s_.values): a_.text(v + 0.3, yy, f"{v:.0f}%", va="center", fontsize=9, color=an.INK2)
    a_.set_title(f"{t} growth, Jan-Nov 2026 vs 2025 (%)"); a_.grid(axis="y", visible=False)
an.save_fig(fig, "03_growth_breakdown"); plt.show()'''),
    md("""## 4. Diagnostic: why did Mombasa and Kisumu dip?
The heatmap in notebook 02 showed two time-limited dips. We compare each branch's **daily share of
company revenue** inside the dip window with all other days. Share removes company-wide seasonality."""),
    code('''daily = sales.pivot_table(index="order_date", columns="branch", values="revenue", aggfunc="sum").fillna(0)
share = daily.div(daily.sum(axis=1), axis=0) * 100
win = {"Mombasa": ("2026-03-01", "2026-04-30"), "Kisumu": ("2026-06-01", "2026-07-31")}
rows = []
for br, (s0, s1) in win.items():
    inside = share.loc[s0:s1, br]; outside = share.drop(share.loc[s0:s1].index)[br]
    r = an.compare_groups(inside, outside, f"{br} in window", f"{br} other days")
    r["revenue_lost_est_kes"] = (outside.mean() - inside.mean()) / 100 * daily.loc[s0:s1].sum(axis=1).sum()
    rows.append(r)
stockout = pd.DataFrame(rows).set_index("group_a")
stockout.to_csv(TABLES / "stockout_tests.csv")
stockout[["mean_a", "mean_b", "welch_p", "cohens_d", "revenue_lost_est_kes"]].round(3)'''),
    code('''fig, ax = plt.subplots(figsize=(11, 3.8))
for br, col in [("Mombasa", an.ORANGE), ("Kisumu", an.AQUA), ("Nairobi CBD", an.BLUE)]:
    ax.plot(share[br].rolling(14).mean(), color=col, lw=2, label=br)
for br, (s0, s1) in win.items(): ax.axvspan(pd.Timestamp(s0), pd.Timestamp(s1), color=an.GRID, alpha=0.6, zorder=0)
ax.set_ylabel("Share of company daily revenue (%), 14-day avg"); ax.legend(loc="upper right", ncol=3)
ax.set_title("Mombasa and Kisumu lose share inside their dip windows (shaded)")
an.save_fig(fig, "03_stockout_share"); plt.show()'''),
    md("""**Interpretation.** *Mombasa* (Mar-Apr 2026): share of company revenue fell from about 14.8% to 8.1%
(Welch p < 0.001, Cohen's d = -0.51, a medium effect) - roughly **KES 1.7M** of revenue below normal. *Kisumu*
(Jun-Jul 2026): share fell from about 10.1% to 7.4%, but the evidence is **mixed** - the Welch t-test is not
significant at 5% (p = 0.08) while the rank-based Mann-Whitney test is (p = 0.002), because daily shares are skewed
and a 10%-share branch has few orders per day, so the test has low power. Treat Kisumu as *suggestive*, Mombasa as *clear*
(estimated shortfall about KES 0.6M for Kisumu). The data cannot say *why* the dips happened (we have no stock
records), so the recommendation is to **confirm with branch managers whether these were stock-outs** and to track
stock levels - a hypothesis supported by the pattern, not a proven cause."""),
    md("""## 5. Statistical tests
We run three tests and explain each. Significance level alpha = 0.05.

### Test 1 - Do online orders have a higher value than in-store orders?
* **H0:** the distribution of order value is the same online and in-store. **H1:** it differs.
* Order values are right-skewed, so we use the **Mann-Whitney U** test (no normality needed), and also a
  **Welch t-test on log values** as a robustness check, with **Cohen's d** and a bootstrap CI on the median difference."""),
    code('''orders = sales[sales["is_return"] == 0].groupby("order_id").agg(value=("revenue", "sum"), channel=("channel", "first"))
t1 = an.compare_groups(orders.query("channel == 'Online'")["value"], orders.query("channel == 'In-store'")["value"],
                       "Online", "In-store", log_scale=True)
pd.Series(t1)'''),
    code('''fig, ax = plt.subplots(figsize=(7, 3.8))
data = [np.log10(orders.query("channel == 'In-store'")["value"]), np.log10(orders.query("channel == 'Online'")["value"])]
bp = ax.boxplot(data, orientation="horizontal", tick_labels=["In-store", "Online"], patch_artist=True, widths=0.5, showfliers=False)
for patch, c in zip(bp["boxes"], [an.BLUE, an.ORANGE]): patch.set_facecolor(c); patch.set_alpha(0.85)
for med in bp["medians"]: med.set_color("white")
ax.set_xlabel("Order value, log10(KES)  (3 = KES 1,000; 4 = 10,000; 5 = 100,000)")
ax.set_title("Online orders are larger than in-store orders"); ax.grid(axis="y", visible=False)
an.save_fig(fig, "03_channel_test"); plt.show()'''),
    code('''p = t1["mannwhitney_p"]
print(f"Median order value: Online KES {t1['median_a']:,.0f} vs In-store KES {t1['median_b']:,.0f}")
print(f"Median difference = KES {t1['median_diff']:,.0f} (95% bootstrap CI {t1['median_diff_ci_low']:,.0f} to {t1['median_diff_ci_high']:,.0f})")
print(f"Mann-Whitney p = {p:.2e} | Welch (log) p = {t1['welch_p']:.2e} | Cohen's d (log) = {t1['cohens_d']:.2f}")
print("Decision:", "reject H0 - online orders differ" if p < 0.05 else "fail to reject H0")'''),
    md("""**Interpretation (Test 1).** Online orders are significantly larger than in-store orders: the median
online order is higher and the confidence interval for the difference excludes zero. The effect size is
small (Cohen's d = 0.20 on log values), so the result is *statistically* very clear but the gap is modest: the median
online order is about KES 2.6k (+47%) larger, and online is still only ~28% of orders. **Limitation:** this is association, not causation - online shoppers may simply
buy different products.

### Test 2 - Are weekends really stronger than weekdays? (daily revenue)
* **H0:** mean daily revenue is equal on weekends and weekdays."""),
    code('''dly = sales.groupby("order_date").agg(rev=("revenue", "sum"), wk=("is_weekend", "first"))
dly["month_idx"] = dly["rev"] / dly["rev"].rolling(28, center=True, min_periods=7).mean()   # remove trend/season
t2 = an.compare_groups(dly.query("wk == 1")["rev"], dly.query("wk == 0")["rev"], "Weekend", "Weekday")
t2b = an.compare_groups(dly.query("wk == 1")["month_idx"].dropna(), dly.query("wk == 0")["month_idx"].dropna(), "Weekend (de-seasonalised)", "Weekday (de-seasonalised)")
pd.DataFrame([t2, t2b]).set_index("group_a")[["n_a", "n_b", "mean_a", "mean_b", "welch_p", "mannwhitney_p", "cohens_d"]].round(4)'''),
    code('''print(f"Weekend average KES {t2['mean_a']:,.0f}/day vs weekday KES {t2['mean_b']:,.0f}/day -> "
      f"{100*(t2['mean_a']/t2['mean_b']-1):.0f}% higher; Welch p = {t2['welch_p']:.2e}")'''),
    md("""**Interpretation (Test 2).** Weekend days earn significantly more than weekdays (p < 0.001); the
result also holds after dividing each day by its 28-day moving average, so it is not just a seasonal artefact.
Practical use: schedule promotions, extra staff and stock replenishment ahead of Fri-Sun.

### Test 3 - Is the promotion margin cost real? (Black Friday week)
We compare gross margin % per order line on promo vs full-price lines."""),
    code('''promo = sales[sales["is_return"] == 0].copy(); promo["margin_pct"] = 100 * promo["gross_profit"] / promo["revenue"]
t3 = an.compare_groups(promo.query("on_promo == 1")["margin_pct"], promo.query("on_promo == 0")["margin_pct"], "Promo lines", "Full-price lines")
print(f"Mean line margin: promo {t3['mean_a']:.1f}% vs full price {t3['mean_b']:.1f}% (diff {t3['mean_a']-t3['mean_b']:.1f} pts), p = {t3['welch_p']:.2e}")
bf = sales[(sales["order_date"].dt.month == 11) & (sales["order_date"].dt.day >= 24)]
base = sales[(sales["order_date"].dt.month == 11) & (sales["order_date"].dt.day < 24)]
print("Black Friday week daily revenue / rest-of-November daily revenue:",
      round((bf.groupby("order_date")["revenue"].sum().mean()) / base.groupby("order_date")["revenue"].sum().mean(), 2))'''),
    md("""**Interpretation (Test 3).** Promotional lines earn about 6 percentage points less margin per line
(33.8% vs 39.5% on average; 13.3% vs 20.7% when weighted by revenue; p < 0.001). Black Friday week daily revenue is
1.56x the rest of November, but that week is also seasonally strong, so the lift cannot be credited to the discount alone.
Discounts should be targeted (e.g. at lapsed customers) and tested, rather than applied blanket.

## 6. Export the stakeholder workbook
A clean, filterable Excel file for non-technical readers (autofilter + frozen header)."""),
    code('''from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

rfm = pd.read_csv(TABLES / "rfm_customers.csv")
seg = pd.read_csv(TABLES / "rfm_segments.csv")
# Pseudonymised: customer IDs are random codes (C00001); no names, phones or emails exist in the data.
sheet_month = (sales.groupby(["year_month", "branch", "region", "category"])
               .agg(net_revenue_kes=("revenue", "sum"), gross_profit_kes=("gross_profit", "sum"),
                    orders=("order_id", "nunique"), units=("quantity", "sum")).round(0).reset_index())
sheet_month["gross_margin_pct"] = (100 * sheet_month["gross_profit_kes"] / sheet_month["net_revenue_kes"]).round(1)
top_at_risk = rfm.query("segment == 'At Risk (high value)'").sort_values("monetary", ascending=False)[
    ["customer_id", "recency_days", "frequency", "monetary", "R", "F", "M", "segment"]].rename(columns={"monetary": "lifetime_spend_kes"})
readme = pd.DataFrame({"Sheet": ["KPI_Scorecard", "Branch_Month_Category", "RFM_Segments", "At_Risk_Customers"],
                       "What it shows": ["Headline KPIs with definitions", "Filter by month, branch, region or category",
                                         "Customer segments with recommended action", "High-value customers who have gone quiet - call list"]})
out = ROOT / "reports" / "stakeholder_summary.xlsx"
with pd.ExcelWriter(out, engine="openpyxl") as xw:
    readme.to_excel(xw, sheet_name="README", index=False)
    pd.read_csv(TABLES / "kpi_scorecard.csv").to_excel(xw, sheet_name="KPI_Scorecard", index=False)
    sheet_month.to_excel(xw, sheet_name="Branch_Month_Category", index=False)
    seg.round(1).to_excel(xw, sheet_name="RFM_Segments", index=False)
    top_at_risk.to_excel(xw, sheet_name="At_Risk_Customers", index=False)
    for ws in xw.book.worksheets:
        ws.freeze_panes = "A2"
        if ws.title != "README": ws.auto_filter.ref = ws.dimensions
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="257DE0"); c.alignment = Alignment(wrap_text=True, vertical="center")
        for i, col in enumerate(ws.columns, 1):
            w = max(len(str(c.value)) if c.value is not None else 0 for c in list(col)[:200])
            ws.column_dimensions[get_column_letter(i)].width = min(max(w + 2, 12), 60)
print("Saved", out.relative_to(ROOT), "| sheets:", [w.title for w in pd.ExcelFile(out).book.worksheets] if False else pd.ExcelFile(out).sheet_names)'''),
    md("""## 7. Findings to carry into the report
1. Revenue concentrates in **Nairobi CBD + Westlands (43%)**; Laptops, TV & Audio and Phones are 77% of revenue.
2. **Margin vs revenue mismatch:** Accessories (49% margin) and Home Appliances (25%) earn far more per shilling than Laptops (12.6%).
3. Like-for-like growth is **~13%**; TV & Audio is growing fastest; **Nov-Dec** is the festive peak (Dec 2025 was 1.57x the Jan-Nov 2025 monthly average; Nov 2026 is the highest month so far, helped by Black Friday week).
4. **Mombasa** clearly lost share in Mar-Apr 2026 (about KES 1.7M); **Kisumu** shows a weaker, suggestive dip in Jun-Jul 2026 - confirm with branch managers whether these were stock-outs. Branch growth rates are noisy (large orders are lumpy), so avoid over-reading them.
5. **Champions = 61% of customer revenue**; **230 high-value customers have gone quiet** - the best win-back list.
6. Online orders are larger (median +KES 2.6k, small effect); weekends are ~28% stronger; promo lines earn ~6 fewer margin points.

Next: `src/build_reports.py` assembles the executive summary, visual report, dashboard and slides from these tables."""),
    code("con.close()"),
]


def build(cells, name):
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    path = NB / name
    ep = ExecutePreprocessor(timeout=600, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": str(NB)}})
    nbf.write(nb, path)
    print("built + executed", path.relative_to(ROOT))


if __name__ == "__main__":
    NB.mkdir(exist_ok=True)
    build(nb1, "01_cleaning.ipynb")
    build(nb2, "02_eda.ipynb")
    build(nb3, "03_analysis.ipynb")
