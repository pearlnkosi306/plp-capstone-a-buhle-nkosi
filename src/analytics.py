"""Reusable analysis helpers: KPIs, RFM segmentation, statistical tests, chart style.

Imported by notebooks 02_eda and 03_analysis so every number is computed in one place.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"

# Palette: first three slots of a validated categorical set (safe for all-pairs use),
# plus neutral ink colours. Blue = main series, orange = the thing to look at.
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#9c9c9c"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def set_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "figure.facecolor": "white",
        "axes.facecolor": "white", "axes.edgecolor": GRID, "axes.labelcolor": INK2,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.axisbelow": True, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.titlesize": 12, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "font.size": 10, "legend.frameon": False,
    })


def save_fig(fig, name: str) -> Path:
    FIG.mkdir(parents=True, exist_ok=True)
    p = FIG / f"{name}.png"
    fig.savefig(p, bbox_inches="tight")
    return p


def kes_m(x, _=None) -> str:
    """Format a KES amount in millions for axis labels."""
    return f"{x / 1e6:,.0f}M"


# ----------------------------------------------------------------------------- KPIs
def kpi_scorecard(sales: pd.DataFrame) -> pd.DataFrame:
    """Return the KPI scorecard with a precise definition for each metric."""
    orders = sales[sales["is_return"] == 0].groupby("order_id")["revenue"].sum()
    ident = sales[sales["customer_id"] != "GUEST"]
    per_cust = ident.groupby("customer_id")["order_id"].nunique()
    gross_sales = sales.loc[sales["is_return"] == 0, "revenue"].sum()
    returns = -sales.loc[sales["is_return"] == 1, "revenue"].sum()
    rows = [
        ("Net revenue (KES)", sales["revenue"].sum(), "Sum of quantity x unit price, returns netted off"),
        ("Gross profit (KES)", sales["gross_profit"].sum(), "Net revenue minus quantity x unit cost"),
        ("Gross margin %", 100 * sales["gross_profit"].sum() / sales["revenue"].sum(),
         "Gross profit / net revenue"),
        ("Orders", sales["order_id"].nunique(), "Distinct order_id"),
        ("Average order value (KES)", orders.mean(),
         "Mean order total, sale orders only (returns excluded)"),
        ("Identified customers", per_cust.shape[0],
         "Distinct customer_id excluding GUEST (missing ID)"),
        ("Repeat rate %", 100 * (per_cust > 1).mean(),
         "Identified customers with 2+ distinct orders / identified customers"),
        ("Return rate % (value)", 100 * returns / gross_sales,
         "Value of returned lines / value of sold lines"),
        ("Promo share of revenue %", 100 * sales.loc[sales["on_promo"] == 1, "revenue"].sum()
         / sales["revenue"].sum(), "Revenue on discounted lines / net revenue"),
    ]
    return pd.DataFrame(rows, columns=["kpi", "value", "definition"])


def yoy_jan_nov(sales: pd.DataFrame) -> pd.DataFrame:
    """Compare Jan-Nov 2026 with Jan-Nov 2025 (like-for-like months)."""
    d = sales[sales["order_date"].dt.month <= 11]
    t = d.groupby(d["order_date"].dt.year)["revenue"].sum()
    return pd.DataFrame({"revenue_2025": [t[2025]], "revenue_2026": [t[2026]],
                         "growth_pct": [100 * (t[2026] / t[2025] - 1)]})


# ----------------------------------------------------------------------------- RFM
def rfm_table(sales: pd.DataFrame, snapshot: str = "2026-12-01") -> pd.DataFrame:
    """Recency / Frequency / Monetary per identified customer, scored 1-5 by quintile."""
    snap = pd.Timestamp(snapshot)
    d = sales[(sales["customer_id"] != "GUEST") & (sales["is_return"] == 0)]
    g = d.groupby("customer_id")
    rfm = pd.DataFrame({
        "recency_days": (snap - g["order_date"].max()).dt.days,
        "frequency": g["order_id"].nunique(),
        "monetary": g["revenue"].sum().round(0),
        "first_purchase": g["order_date"].min(),
    })
    rfm["R"] = pd.qcut(rfm["recency_days"].rank(method="first", ascending=False), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["M"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    new_cut = snap - pd.Timedelta(days=60)
    conds = [
        (rfm.R >= 4) & (rfm.F >= 4) & (rfm.M >= 4),
        (rfm.R <= 2) & (rfm.F >= 4),
        (rfm.F >= 4) & (rfm.R >= 3),
        (rfm.first_purchase >= new_cut) & (rfm.frequency <= 2),
        (rfm.R >= 4) & (rfm.F.between(2, 3)),
        (rfm.R <= 2) & (rfm.F <= 3),
    ]
    labels = ["Champions", "At Risk (high value)", "Loyal", "New", "Potential Loyalists", "Hibernating / Lost"]
    rfm["segment"] = np.select(conds, labels, default="Needs Attention")
    return rfm.reset_index()


SEGMENT_ORDER = ["Champions", "Loyal", "Potential Loyalists", "New", "Needs Attention",
                 "At Risk (high value)", "Hibernating / Lost"]

SEGMENT_ACTION = {
    "Champions": "Reward and retain: early access, loyalty perks; do not discount.",
    "Loyal": "Cross-sell higher-margin categories (accessories, appliances).",
    "Potential Loyalists": "Nudge second/third purchase with a bundle offer.",
    "New": "Welcome journey: onboarding SMS and first-repeat incentive.",
    "Needs Attention": "Light-touch reminders; test one promotion.",
    "At Risk (high value)": "Personal win-back call or SMS by branch manager - highest ROI target.",
    "Hibernating / Lost": "Low-cost reactivation only (SMS); do not spend heavily.",
}


# ----------------------------------------------------------------------------- stats
def cohens_d(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return (a.mean() - b.mean()) / sp


def bootstrap_ci_diff(a, b, stat=np.median, n=2000, seed=42, alpha=0.05):
    """Bootstrap CI for stat(a) - stat(b)."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    diffs = [stat(rng.choice(a, len(a))) - stat(rng.choice(b, len(b))) for _ in range(n)]
    return tuple(np.percentile(diffs, [100 * alpha / 2, 100 * (1 - alpha / 2)]))


def compare_groups(a, b, label_a: str, label_b: str, log_scale: bool = False) -> dict:
    """Welch t-test + Mann-Whitney U + Cohen's d + bootstrap CI for two independent groups."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ta, tb = (np.log(a), np.log(b)) if log_scale else (a, b)
    t, p_t = stats.ttest_ind(ta, tb, equal_var=False)
    u, p_u = stats.mannwhitneyu(a, b, alternative="two-sided")
    lo, hi = bootstrap_ci_diff(a, b, np.median)
    return {"group_a": label_a, "group_b": label_b, "n_a": len(a), "n_b": len(b),
            "mean_a": a.mean(), "mean_b": b.mean(), "median_a": np.median(a), "median_b": np.median(b),
            "welch_t": t, "welch_p": p_t, "mannwhitney_p": p_u,
            "cohens_d": cohens_d(ta, tb), "median_diff": np.median(a) - np.median(b),
            "median_diff_ci_low": lo, "median_diff_ci_high": hi}
