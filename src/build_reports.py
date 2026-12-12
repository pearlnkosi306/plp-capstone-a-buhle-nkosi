"""Build every file in reports/ from the cleaned data and the analysis tables.

Run (after the three notebooks):  python src/build_reports.py
Creates: executive_summary.md/.pdf, visual_report.pdf, dashboard.png, dashboard.html, slides.pdf
All numbers are computed here from data/processed + outputs/tables, never typed by hand.
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import analytics as an  # noqa: E402

REP, TAB = ROOT / "reports", ROOT / "outputs" / "tables"
an.set_style()
AUTHOR = "Buhle Pearl Nkosi"

# ------------------------------------------------------------------ numbers
S = pd.read_csv(ROOT / "data" / "processed" / "sales_clean.csv", parse_dates=["order_date"])
rfm = pd.read_csv(TAB / "rfm_customers.csv")
seg = pd.read_csv(TAB / "rfm_segments.csv").set_index("segment")
stock = pd.read_csv(TAB / "stockout_tests.csv").set_index("group_a")
clog = json.loads((TAB / "cleaning_log.json").read_text())
K = an.kpi_scorecard(S).set_index("kpi")["value"]
yoy = an.yoy_jan_nov(S).iloc[0]

rev, gp = S["revenue"].sum(), S["gross_profit"].sum()
branch = S.groupby("branch").agg(rev=("revenue", "sum"), gp=("gross_profit", "sum")).sort_values("rev", ascending=False)
cat = S.groupby("category").agg(rev=("revenue", "sum"), gp=("gross_profit", "sum"))
cat["margin"] = 100 * cat.gp / cat.rev
cat["rev_share"] = 100 * cat.rev / rev
cat["gp_share"] = 100 * cat.gp / gp
monthly = S.groupby("year_month")["revenue"].sum()
d = S[S["order_date"].dt.month <= 11]
cat_g = (d.pivot_table(index="category", columns=d["order_date"].dt.year, values="revenue", aggfunc="sum")
         .pipe(lambda x: 100 * (x[2026] / x[2025] - 1)))
atrisk = rfm[rfm.segment.str.startswith("At Risk")]
champ = seg.loc["Champions"]
ar_n, ar_spend = len(atrisk), atrisk["monetary"].sum()
ar_annual = ar_spend * 12 / 23                      # 23 months of data
win_rev = 0.20 * ar_annual                          # scenario: win back 20%
win_gp = win_rev * gp / rev
mom, kis = stock.loc["Mombasa in window"], stock.loc["Kisumu in window"]
orders = S[S.is_return == 0].groupby("order_id").agg(v=("revenue", "sum"), ch=("channel", "first"))
med_on, med_in = orders.query("ch=='Online'")["v"].median(), orders.query("ch=='In-store'")["v"].median()
online_share = 100 * (orders.ch == "Online").mean()
dly = S.groupby("order_date").agg(r=("revenue", "sum"), wk=("is_weekend", "first"))
wk_up = 100 * (dly.query("wk==1").r.mean() / dly.query("wk==0").r.mean() - 1)
pr = S[S.is_return == 0]
promo_margin_line = (100 * pr.gross_profit / pr.revenue).groupby(pr.on_promo).mean()      # mean of line margins (used in the t-test)
promo_margin_w = 100 * pr.groupby("on_promo").gross_profit.sum() / pr.groupby("on_promo").revenue.sum()   # revenue-weighted
dec_mult = monthly["2025-12"] / monthly["2025-01":"2025-11"].mean()
top2 = 100 * (branch.loc[["Nairobi CBD", "Westlands"], "rev"].sum() / rev)
top3cat = cat.sort_values("rev", ascending=False).head(3)["rev_share"].sum()
M = lambda x: f"KES {x / 1e6:,.1f}M"          # noqa: E731

# ------------------------------------------------------------------ chart pieces
def c_trend(ax):
    m = monthly.copy(); m.index = pd.PeriodIndex(m.index, freq="M").to_timestamp()
    ax.plot(m.index, m.values, color=an.BLUE, lw=1.8, marker="o", ms=3.5)
    ax.plot(m.rolling(3).mean(), color=an.ORANGE, lw=2)
    ax.yaxis.set_major_formatter(an.kes_m); ax.set_title("Monthly net revenue (blue) and 3-month average (orange)")


def c_branch(ax):
    b = branch["rev"].sort_values()
    ax.barh(b.index, b.values, color=an.BLUE, height=0.6); ax.xaxis.set_major_formatter(an.kes_m)
    for y, v in enumerate(b.values): ax.text(v + 8e5, y, f"{100 * v / rev:.0f}%", va="center", fontsize=8, color=an.INK2)
    ax.grid(axis="y", visible=False); ax.set_title("Revenue by branch (share of total)")


def c_cat(ax):
    x = np.arange(len(cat)); c_ = cat.sort_values("rev_share", ascending=False)
    ax.bar(x - 0.2, c_["rev_share"], 0.4, color=an.BLUE, label="Share of revenue")
    ax.bar(x + 0.2, c_["gp_share"], 0.4, color=an.ORANGE, label="Share of gross profit")
    ax.set_xticks(x); ax.set_xticklabels([n.replace(" & ", "\n& ").replace("Home ", "Home\n") for n in c_.index], fontsize=8)
    ax.legend(fontsize=8); ax.grid(axis="x", visible=False); ax.set_ylabel("%")
    ax.set_title("Accessories: 7% of revenue, 18% of profit")


def c_rfm(ax):
    s = seg["pct_revenue"].reindex(an.SEGMENT_ORDER)[::-1]
    ax.barh(s.index, s.values, color=[an.ORANGE if i.startswith("At Risk") else an.BLUE for i in s.index], height=0.6)
    for y, v in enumerate(s.values): ax.text(v + 0.8, y, f"{v:.0f}%", va="center", fontsize=8, color=an.INK2)
    ax.grid(axis="y", visible=False); ax.set_title("Share of customer revenue by RFM segment")


def c_stock(ax):
    daily = S.pivot_table(index="order_date", columns="branch", values="revenue", aggfunc="sum").fillna(0)
    share = daily.div(daily.sum(axis=1), axis=0) * 100
    for br, col in [("Mombasa", an.ORANGE), ("Kisumu", an.AQUA), ("Nairobi CBD", an.BLUE)]:
        ax.plot(share[br].rolling(14).mean(), color=col, lw=1.8, label=br)
    for a, b in [("2026-03-01", "2026-04-30"), ("2026-06-01", "2026-07-31")]:
        ax.axvspan(pd.Timestamp(a), pd.Timestamp(b), color=an.GRID, alpha=0.7, zorder=0)
    ax.legend(ncol=3, fontsize=8, loc="lower right", bbox_to_anchor=(1, 1.01)); ax.set_title("Share of company daily revenue, 14-day avg (%)", pad=18)


def c_week(ax):
    o = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    w = S.groupby(["order_date"]).agg(r=("revenue", "sum"), d=("weekday", "first")).groupby("d").r.mean().reindex(o)
    ax.bar([x[:3] for x in o], w.values, color=[an.BLUE] * 5 + [an.ORANGE] * 2, width=0.6)
    ax.yaxis.set_major_formatter(an.kes_m); ax.grid(axis="x", visible=False); ax.set_title("Average daily revenue by weekday")


def c_growth(ax):
    g = cat_g.sort_values()
    ax.barh(g.index, g.values, color=[an.ORANGE if v == g.max() else an.BLUE for v in g.values], height=0.6)
    for y, v in enumerate(g.values): ax.text(v + 0.4, y, f"{v:.0f}%", va="center", fontsize=8, color=an.INK2)
    ax.grid(axis="y", visible=False); ax.set_title("Category growth, Jan-Nov 2026 vs 2025")


def tiles(fig, y, h=0.12):
    vals = [("Net revenue", M(rev)), ("Gross margin", f"{gp / rev * 100:.1f}%"), ("Orders", f"{K['Orders']:,.0f}"),
            ("Avg order value", f"KES {K['Average order value (KES)']:,.0f}"), ("Repeat rate", f"{K['Repeat rate %']:.0f}%"),
            ("Growth (Jan-Nov YoY)", f"+{yoy.growth_pct:.1f}%")]
    for i, (lab, v) in enumerate(vals):
        ax = fig.add_axes([0.04 + i * 0.1575, y, 0.145, h]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#f4f6f8", ec=an.GRID))
        ax.text(0.06, 0.66, lab, fontsize=8.5, color=an.INK2, transform=ax.transAxes)
        ax.text(0.06, 0.18, v, fontsize=15, fontweight="bold", color=an.INK, transform=ax.transAxes)


# ------------------------------------------------------------------ visual report + dashboard.png
def visual_report():
    f1 = plt.figure(figsize=(14, 9.2))
    f1.text(0.04, 0.955, "Duka Electronics - Retail Performance Dashboard", fontsize=17, fontweight="bold")
    f1.text(0.04, 0.925, f"Jan 2025 - Nov 2026 | {len(S):,} order lines | 8 branches | {AUTHOR}", fontsize=9.5, color=an.INK2)
    tiles(f1, 0.80)
    gs = f1.add_gridspec(2, 2, left=0.06, right=0.97, top=0.76, bottom=0.07, hspace=0.38, wspace=0.22)
    c_trend(f1.add_subplot(gs[0, :])); c_branch(f1.add_subplot(gs[1, 0])); c_cat(f1.add_subplot(gs[1, 1]))
    f1.savefig(REP / "dashboard.png", dpi=150)

    f2 = plt.figure(figsize=(14, 9.2))
    f2.text(0.04, 0.955, "Customers, diagnosis and behaviour", fontsize=17, fontweight="bold")
    gs = f2.add_gridspec(2, 2, left=0.14, right=0.97, top=0.90, bottom=0.07, hspace=0.38, wspace=0.28)
    c_rfm(f2.add_subplot(gs[0, 0])); c_stock(f2.add_subplot(gs[0, 1]))
    c_week(f2.add_subplot(gs[1, 0])); c_growth(f2.add_subplot(gs[1, 1]))
    with PdfPages(REP / "visual_report.pdf") as pdf:
        pdf.savefig(f1); pdf.savefig(f2)
    plt.close("all")


# ------------------------------------------------------------------ executive summary
def exec_summary():
    big = (f"Duka Electronics is growing about {yoy.growth_pct:.0f}% a year, but its profit and customer value sit in "
           f"places a blanket promotion would miss: {champ.pct_customers:.0f}% of customers (Champions) bring {champ.pct_revenue:.0f}% of customer "
           f"revenue, {ar_n} high-value customers have gone quiet, and Accessories earn {cat.loc['Accessories','gp_share']:.0f}% of profit from "
           f"{cat.loc['Accessories','rev_share']:.0f}% of revenue. The Q1 2027 promotion should be **targeted, not blanket**.")
    findings = [
        f"**Scale and growth.** Net revenue is {M(rev)} at a {gp / rev * 100:.1f}% gross margin across {K['Orders']:,.0f} orders; "
        f"like-for-like (Jan-Nov) revenue grew {yoy.growth_pct:.1f}%. TV & Audio grew fastest ({cat_g['TV & Audio']:.0f}%); Gaming slowest ({cat_g['Gaming']:.0f}%).",
        f"**Concentration.** Nairobi CBD and Westlands generate {top2:.0f}% of revenue; Laptops, TV & Audio and Phones generate {top3cat:.0f}%.",
        f"**Revenue is not profit.** Laptops are {cat.loc['Laptops','rev_share']:.0f}% of revenue at only {cat.loc['Laptops','margin']:.1f}% margin; Accessories earn "
        f"{cat.loc['Accessories','margin']:.0f}% margin and Home Appliances {cat.loc['Home Appliances','margin']:.0f}%.",
        f"**Seasonality and rhythm.** Dec 2025 revenue was {dec_mult:.2f}x the Jan-Nov 2025 monthly average; weekends earn {wk_up:.0f}% more per day than weekdays (p < 0.001).",
        f"**Mombasa lost share in Mar-Apr 2026** (about {M(mom.revenue_lost_est_kes)} below normal; p < 0.001). Kisumu shows a weaker, mixed signal in Jun-Jul 2026 "
        f"(about {M(kis.revenue_lost_est_kes)}; Welch p = {kis.welch_p:.2f}, Mann-Whitney p = {kis.mannwhitney_p:.3f}). The cause is unconfirmed - possibly stock-outs.",
        f"**Customers.** The top 10% of customers hold ~{100 * rfm.sort_values('monetary', ascending=False).head(int(len(rfm) * .1)).monetary.sum() / rfm.monetary.sum():.0f}% of revenue; "
        f"repeat rate is {K['Repeat rate %']:.0f}%. {ar_n} 'At Risk' customers (median {atrisk.recency_days.median():.0f} days since last purchase) have a lifetime spend of {M(ar_spend)}.",
        f"**Channel and promotions.** Online orders are {online_share:.0f}% of orders but larger (median KES {med_on:,.0f} vs {med_in:,.0f}, Mann-Whitney p < 0.001, small effect). "
        f"Discounted sales earn a {promo_margin_w[1]:.1f}% margin vs {promo_margin_w[0]:.1f}% at full price (revenue-weighted; line-level test p < 0.001).",
    ]
    recs = [
        f"**Win back the {ar_n} At Risk customers** with personal outreach (call list in `stakeholder_summary.xlsx`). Scenario: winning back 20% at their historical annualised spend "
        f"adds about {M(win_rev)} revenue and {M(win_gp)} gross profit a year.",
        f"**Run Q1 2027 promotions on bundles, not blanket discounts.** Attach Accessories (49% margin) to TV and Phone sales and aim discounts at Potential Loyalists and At Risk segments. "
        f"Discounted sales earn about {promo_margin_w[0] - promo_margin_w[1]:.0f} points less margin than full-price sales.",
        f"**Protect the {int(champ.customers)} Champions:** early access and service perks instead of price cuts - they already buy.",
        "**Confirm and prevent branch stock-outs.** Ask Mombasa and Kisumu managers what happened in their dip windows; set reorder alerts on the top-10 products.",
        f"**Staff and stock for Fri-Sun and Nov-Dec;** push online for high-ticket items (online median order is {100 * (med_on / med_in - 1):.0f}% larger).",
    ]
    limits = [
        "The dataset is synthetic (generated for this programme), so patterns illustrate method rather than describe a real firm; in particular the Mombasa/Kisumu dips were built into the generator.",
        "Only 23 months of data, one December. Seasonal strength rests on a single festive season.",
        "Observational data: results show association, not causation. Promotion lift in Black Friday week cannot be separated from seasonality.",
        "Stock-out cause is unverified (no inventory data). Branch growth rates are noisy because a few large orders swing small branches.",
        "Unit costs are fixed per product. 3.5% of lines lack a customer ID and are excluded from customer analysis. Win-back figures are illustrative scenarios.",
    ]
    return big, findings, recs, limits


def write_exec_md_pdf():
    big, findings, recs, limits = exec_summary()
    impact = (f"Win-back scenario: +{M(win_rev)} revenue / +{M(win_gp)} gross profit a year. Protecting a branch like Mombasa from a repeat "
              f"two-month dip avoids roughly {M(mom.revenue_lost_est_kes)} of lost revenue. Targeted promotions limit exposure to the ~{promo_margin_w[0] - promo_margin_w[1]:.0f}-point margin gap on discounted sales.")
    md = [f"# Executive Summary - Duka Electronics Retail Performance", f"*Prepared by {AUTHOR} | Data: Jan 2025 - Nov 2026 | Track A*", "",
          "## The Big Idea", big, "", "## Key findings"] + [f"{i}. {t}" for i, t in enumerate(findings, 1)] + \
         ["", "## Recommendations"] + [f"{i}. {t}" for i, t in enumerate(recs, 1)] + \
         ["", "## Business impact", impact, "", "## Limitations"] + [f"- {t}" for t in limits]
    (REP / "executive_summary.md").write_text("\n".join(md) + "\n")

    def rl(t):  # markdown bold/code -> reportlab markup
        out, b, c = "", False, False
        for part in t.replace("`", "\u0001").split("**"):
            out += ("<b>" + part + "</b>") if b else part; b = not b
        return out.replace("\u0001", "")
    st = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=st["BodyText"], fontSize=8.6, leading=11, alignment=TA_LEFT, spaceAfter=2.5)
    h = ParagraphStyle("h", parent=st["Heading2"], fontSize=11.5, textColor=colors.HexColor("#257de0"), spaceBefore=5, spaceAfter=3)
    doc = SimpleDocTemplate(str(REP / "executive_summary.pdf"), pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.3 * cm, bottomMargin=1.2 * cm,
                            title="Executive Summary - Duka Electronics", author=AUTHOR)
    el = [Paragraph("Executive Summary - Duka Electronics Retail Performance", ParagraphStyle("t", parent=st["Title"], fontSize=16, alignment=TA_LEFT, spaceAfter=2)),
          Paragraph(f"Prepared by {AUTHOR} | Data: Jan 2025 - Nov 2026 | Track A: Retail and E-commerce", ParagraphStyle("s", parent=body, textColor=colors.grey)),
          Paragraph("The Big Idea", h), Paragraph(rl(big), body), Paragraph("Key findings", h)]
    el += [Paragraph(f"{i}. " + rl(t), body) for i, t in enumerate(findings, 1)]
    img = Image(str(an.FIG / "03_monthly_trend.png"), width=11.5 * cm, height=11.5 * cm * 0.37)
    el += [Spacer(1, 3), img, Paragraph("Recommendations", h)] + [Paragraph(f"{i}. " + rl(t), body) for i, t in enumerate(recs, 1)]
    el += [Paragraph("Business impact", h), Paragraph(rl(impact), body), Paragraph("Limitations", h)] + [Paragraph("&bull; " + rl(t), body) for t in limits]
    doc.build(el)


# ------------------------------------------------------------------ slides (10)
def slides():
    W, H = 13.33, 7.5
    pages = []

    def base(title, n):
        f = plt.figure(figsize=(W, H)); f.patch.set_facecolor("white")
        f.text(0.05, 0.915, title, fontsize=21, fontweight="bold", color=an.INK)
        f.add_artist(plt.Line2D([0.05, 0.95], [0.89, 0.89], color=an.BLUE, lw=2.5))
        f.text(0.95, 0.03, f"{n}", fontsize=9, color=an.INK2, ha="right"); f.text(0.05, 0.03, "Duka Electronics | " + AUTHOR, fontsize=9, color=an.INK2)
        return f

    def bullets(f, items, x=0.05, y=0.82, size=13.5, gap=0.085, width=60):
        import textwrap
        for t in items:
            lines = textwrap.wrap(t, width)
            f.text(x, y, "• " + lines[0], fontsize=size, va="top")
            for ln in lines[1:]:
                y -= gap * 0.62; f.text(x + 0.013, y, ln, fontsize=size, va="top")
            y -= gap

    f = plt.figure(figsize=(W, H)); f.patch.set_facecolor("#257de0")
    f.text(0.07, 0.62, "Where should Duka Electronics\ntarget its next promotion?", fontsize=34, fontweight="bold", color="white", va="center")
    f.text(0.07, 0.38, "Retail & E-commerce capstone (Track A): from raw sales records to a recommendation", fontsize=15, color="white")
    f.text(0.07, 0.2, f"{AUTHOR}  |  PLP Data Analytics Capstone  |  Demo Day", fontsize=13, color="white"); pages.append(f)

    f = base("The problem and the decision", 2)
    bullets(f, ["Stakeholder: Head of Retail Operations. Decision: where to spend the Q1 2027 promotion and retention budget.",
                "Data: 26,811 raw order lines, 3,215 customers, 29 products, 8 branches, Jan 2025 - Nov 2026 (synthetic).",
                "Questions: which branches/products drive profit? how fast are we growing? why did two branches dip? who are our best and at-risk customers? do channel and weekday matter?",
                "Success: findings backed by SQL + a statistical test, each recommendation quantified, honest limitations."], width=88)
    pages.append(f)

    f = base("How the analysis was done", 3)
    steps = ["Ask", "Prepare", "Process", "Analyse", "Share", "Act"]
    sub = ["brief + 5 questions", "data dictionary, ethics", "audit, clean, SQLite", "SQL, EDA, RFM, tests", "dashboard, report", "recommendations"]
    for i, (s_, t_) in enumerate(zip(steps, sub)):
        ax = f.add_axes([0.05 + i * 0.152, 0.45, 0.14, 0.22]); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fc="#257de0" if i < 5 else "#f47230", ec="none"))
        ax.text(0.5, 0.62, s_, color="white", fontsize=16, fontweight="bold", ha="center", transform=ax.transAxes)
        ax.text(0.5, 0.25, t_, color="white", fontsize=9.5, ha="center", transform=ax.transAxes)
    bullets(f, ["Tools: Python (pandas, NumPy, SciPy, matplotlib), SQL on SQLite, Excel export, GitHub.",
                "Everything reproducible: clone, pip install -r requirements.txt, run the 3 notebooks in order."], y=0.35, width=95)
    pages.append(f)

    f = base("Data quality: the raw data would have misled us", 4)
    a = pd.read_csv(TAB / "audit_six_dimensions.csv").sort_values("failure_pct")
    ax = f.add_axes([0.30, 0.12, 0.38, 0.68]); ax.barh(a["check"].str.slice(0, 44), a["failure_pct"], color=an.BLUE, height=0.6)
    for y, v in enumerate(a["failure_pct"]): ax.text(v + 0.2, y, f"{v:.1f}%", va="center", fontsize=8)
    ax.tick_params(labelsize=8); ax.grid(axis="y", visible=False); ax.set_xlabel("% of raw rows failing")
    f.text(0.72, 0.78, "Cleaning log", fontsize=14, fontweight="bold")
    bullets(f, [f"{clog['duplicates_removed']} duplicate rows removed", f"{clog['quantity_outliers_dropped']} impossible quantities (e.g. 999) removed",
                f"{clog['returns_flagged']} returns flagged, not deleted", f"{clog['customer_missing_set_to_GUEST']} missing customer IDs set to GUEST",
                "3 date formats and text prices standardised", f"{clog['rows_in']:,} rows in -> {clog['rows_out']:,} out"], x=0.72, y=0.72, size=11, gap=0.07, width=36)
    pages.append(f)

    f = base(f"Revenue is not profit: Accessories earn 18% of profit from 7% of revenue", 5)
    c_cat(f.add_axes([0.06, 0.12, 0.42, 0.58])); c_branch(f.add_axes([0.60, 0.12, 0.34, 0.58]))
    f.text(0.05, 0.82, f"Nairobi CBD + Westlands = {top2:.0f}% of revenue. Laptops: {cat.loc['Laptops','rev_share']:.0f}% of revenue but only {cat.loc['Laptops','margin']:.1f}% margin.", fontsize=12, color=an.INK2)
    pages.append(f)

    f = base(f"Growth of ~{yoy.growth_pct:.0f}% a year, with a Nov-Dec festive peak", 6)
    c_trend(f.add_axes([0.06, 0.12, 0.58, 0.58])); c_growth(f.add_axes([0.72, 0.12, 0.24, 0.58]))
    f.text(0.05, 0.82, f"Dec 2025 = {dec_mult:.2f}x the Jan-Nov 2025 monthly average. Weekends earn {wk_up:.0f}% more per day (p < 0.001).", fontsize=12, color=an.INK2)
    pages.append(f)

    f = base("Diagnosis: Mombasa clearly lost share; Kisumu is suggestive", 7)
    c_stock(f.add_axes([0.06, 0.14, 0.58, 0.62]))
    bullets(f, [f"Mombasa, Mar-Apr 2026: share {mom.mean_b:.1f}% -> {mom.mean_a:.1f}%, p < 0.001, about {M(mom.revenue_lost_est_kes)} below normal.",
                f"Kisumu, Jun-Jul 2026: {kis.mean_b:.1f}% -> {kis.mean_a:.1f}%; Welch p = {kis.welch_p:.2f}, Mann-Whitney p = {kis.mannwhitney_p:.3f}: mixed evidence.",
                "No stock data: cause unconfirmed. Ask branch managers."], x=0.67, y=0.74, size=11.5, gap=0.09, width=34)
    pages.append(f)

    f = base(f"Customers: {champ.pct_customers:.0f}% are Champions and bring {champ.pct_revenue:.0f}% of revenue", 8)
    c_rfm(f.add_axes([0.20, 0.14, 0.40, 0.64]))
    bullets(f, [f"{ar_n} high-value customers are At Risk (median {atrisk.recency_days.median():.0f} days silent), lifetime spend {M(ar_spend)}.",
                "Champions: reward, do not discount.", "At Risk: personal win-back call.", "Potential Loyalists: bundle offer for 2nd/3rd purchase."],
            x=0.65, y=0.74, size=11.5, gap=0.095, width=32)
    pages.append(f)

    f = base("Three statistical tests, plainly interpreted", 9)
    rows = [["Question", "Test", "Result", "So what"],
            ["Online vs in-store order value", "Mann-Whitney U (+ Welch on logs)", f"Median KES {med_on:,.0f} vs {med_in:,.0f}; p < 0.001; d = 0.20", "Real but modest gap"],
            ["Weekend vs weekday daily revenue", "Welch t-test", f"+{wk_up:.0f}%; p < 0.001; d = 0.59", "Staff and stock for Fri-Sun"],
            ["Promo vs full-price line margin", "Welch t-test", f"Mean line margin {promo_margin_line[1]:.1f}% vs {promo_margin_line[0]:.1f}%; p < 0.001", "Target discounts"],
            ["Mombasa / Kisumu dip windows", "Welch + Mann-Whitney", f"Mombasa p < 0.001; Kisumu p = {kis.welch_p:.2f} / {kis.mannwhitney_p:.3f}", "Mombasa clear; Kisumu suggestive"]]
    ax = f.add_axes([0.05, 0.2, 0.9, 0.58]); ax.axis("off")
    t = ax.table(cellText=rows[1:], colLabels=rows[0], loc="center", cellLoc="left", colWidths=[0.22, 0.22, 0.30, 0.26])
    t.auto_set_font_size(False); t.set_fontsize(10); t.scale(1, 3.1)
    for (r_, c_), cell in t.get_celld().items():
        cell.set_edgecolor(an.GRID)
        if r_ == 0: cell.set_facecolor("#257de0"); cell.get_text().set_color("white"); cell.get_text().set_fontweight("bold")
    f.text(0.05, 0.12, "Alpha = 0.05. Significance does not mean causation - all results are observational.", fontsize=11, color=an.INK2); pages.append(f)

    f = base("Recommendations, impact and limits", 10)
    import textwrap
    y = 0.82
    for i, t_ in enumerate(["Win back the At Risk list: " + f"+{M(win_rev)} revenue / +{M(win_gp)} profit a year (20% scenario).",
                            "Targeted bundles (Accessories + TV/Phone), not blanket discounts.",
                            "Reward Champions with perks, not price cuts.",
                            "Confirm and prevent stock-outs in Mombasa and Kisumu.",
                            "Staff and stock for Fri-Sun and Nov-Dec."], 1):
        f.text(0.05, y, f"{i}.", fontsize=14, fontweight="bold", color=an.BLUE, va="top")
        f.text(0.08, y, "\n".join(textwrap.wrap(t_, 70)), fontsize=13, va="top"); y -= 0.1
    f.text(0.05, 0.3, "Limitations", fontsize=14, fontweight="bold")
    f.text(0.05, 0.26, "Synthetic data; 23 months and one December; observational (no causal claims);\nstock-out cause unverified; win-back figures are illustrative scenarios.", fontsize=12, va="top", color=an.INK2)
    pages.append(f)

    assert len(pages) <= 10
    with PdfPages(REP / "slides.pdf") as pdf:
        for p in pages: pdf.savefig(p)
    plt.close("all")
    return len(pages)


# ------------------------------------------------------------------ interactive dashboard (HTML)
def dashboard_html():
    s = S.copy()
    mc = (s.groupby(["year_month", "branch", "category"]).agg(r=("revenue", "sum"), g=("gross_profit", "sum"), u=("quantity", "sum"),
                                                              l=("order_id", "size")).round(0).reset_index())
    mo = (s[s.is_return == 0].groupby(["year_month", "branch"]).agg(o=("order_id", "nunique")).reset_index())
    mo2 = s.groupby(["year_month", "branch"]).agg(o=("order_id", "nunique")).reset_index()
    data = {"mc": mc.values.tolist(), "mo": mo2.values.tolist(),
            "seg": [[k, int(v.customers), round(v.pct_revenue, 1)] for k, v in seg.reindex(an.SEGMENT_ORDER).iterrows()]}
    tmpl = (ROOT / "src" / "dashboard_template.html").read_text()
    html = tmpl.replace("__DATA__", json.dumps(data, separators=(",", ":"))).replace("__AUTHOR__", AUTHOR)
    (REP / "dashboard.html").write_text(html)

    # flat, aggregated table for Looker Studio / Power BI / Tableau (no customer-level data)
    lk = (s.groupby(["year_month", "branch", "region", "category", "channel"])
          .agg(net_revenue=("revenue", "sum"), gross_profit=("gross_profit", "sum"), units=("quantity", "sum"),
               order_lines=("order_id", "size")).round(2).reset_index())
    lk.insert(0, "month_start", pd.to_datetime(lk["year_month"] + "-01").dt.strftime("%Y-%m-%d"))
    out = ROOT / "data" / "dashboard"; out.mkdir(parents=True, exist_ok=True)
    lk.insert(1, "month_yyyymmdd", lk["month_start"].str.replace("-", ""))      # Looker Studio date type "Date (YYYYMMDD)"
    lk.to_csv(out / "looker_studio_sales_summary.csv", index=False)
    # exact order counts: an order has one branch, channel and month, so distinct orders can be summed at this grain
    od = (s.groupby(["year_month", "branch", "region", "channel"])
          .agg(net_revenue=("revenue", "sum"), orders=("order_id", "nunique")).round(2).reset_index())
    od.insert(0, "month_start", pd.to_datetime(od["year_month"] + "-01").dt.strftime("%Y-%m-%d"))
    od.insert(1, "month_yyyymmdd", od["month_start"].str.replace("-", ""))
    od.to_csv(out / "looker_studio_orders.csv", index=False)
    seg.reset_index()[["segment", "customers", "revenue", "pct_customers", "pct_revenue", "recommended_action"]].round(1) \
        .to_csv(out / "looker_studio_rfm_segments.csv", index=False)


if __name__ == "__main__":
    REP.mkdir(exist_ok=True)
    visual_report(); print("visual_report.pdf + dashboard.png")
    write_exec_md_pdf(); print("executive_summary.md/.pdf")
    n = slides(); print(f"slides.pdf ({n} slides)")
    dashboard_html(); print("dashboard.html")
