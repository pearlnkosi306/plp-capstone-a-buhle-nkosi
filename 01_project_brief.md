# Project Brief (Phase 1: Ask)

**Project:** Where should Duka Electronics target its Q1 2027 promotion and retention spend?
**Analyst:** Buhle Pearl Nkosi | **Track:** A, Retail and E-commerce Performance | **Data:** synthetic Duka Electronics, Jan 2025 - Nov 2026

## 1. The problem in plain words
Duka Electronics is a retailer with 8 branches across Kenya selling phones, laptops, TV and audio, home appliances, accessories and gaming. Sales records pile up every day (about 26,000 order lines in 23 months) but nobody has had time to turn them into decisions. Management is about to commit its **Q1 2027 promotion and customer-retention budget** and has three nagging worries:

1. *Revenue is growing, but is the right revenue growing?* A KES 100 sale of a laptop and a KES 100 sale of a phone case do not earn the same profit.
2. *Two branches had weak patches in 2026.* Was it a one-off or a systemic problem?
3. *Discounts feel like the default tool.* Who actually needs a discount, and who would buy anyway?

## 2. Stakeholder and decision
| | |
|---|---|
| **Stakeholder** | Head of Retail Operations (senior, non-technical, wants a one-page answer and a list to act on) |
| **Decision** | How to split the Q1 2027 budget between (a) a promotion, (b) customer win-back, and (c) branch stock and staffing, and which branches, categories and customers to target |
| **When** | Before the Q1 2027 planning meeting |

## 3. Business question
> Where should Duka Electronics target its next promotion and retention spend to grow **profitable** revenue?

## 4. Analytical questions (each is answered by a named query or test)
| # | Question | Level | Method | Where |
|---|---|---|---|---|
| Q1 | Which branches, categories and products drive revenue **and** profit? | Descriptive | SQL JOIN + GROUP BY, margin by category | SQL q02-q04, q15; notebook 02 |
| Q2 | How fast is the business growing and when does it peak? | Descriptive | Monthly series, YoY, SQL window function (LAG) | SQL q05, q07; notebook 03 |
| Q3 | Why did Mombasa and Kisumu dip in 2026? | Diagnostic | Branch-share heatmap, Welch + Mann-Whitney tests | notebook 02 and 03 |
| Q4 | Which customers are most valuable and most at risk? | Descriptive / prescriptive | RFM segmentation, SQL HAVING, concentration | SQL q09, q10, q16; notebook 02 |
| Q5 | Do online orders, weekends and promotions behave differently? | Diagnostic | Mann-Whitney U, Welch t-test, Cohen's d, bootstrap CI | notebook 03 |

## 5. Success criteria (how we know the project worked)
- Data audited on all **six quality dimensions** and cleaned with a reusable, logged function.
- At least **5 commented SQL queries**, including a JOIN, a GROUP BY with HAVING and a window function (delivered: 17).
- A KPI scorecard with a written definition for every metric, and at least one statistical test with a correct plain-language interpretation (delivered: 4 comparisons).
- Every recommendation is **specific, quantified and traceable** to a table or test.
- Limitations are stated honestly (synthetic data, one December, observational only).
- Anyone can clone the repo, `pip install -r requirements.txt`, run the notebooks in order and get the same numbers.

## 6. Scope
**In scope:** descriptive and diagnostic analytics, customer segmentation, dashboard, summary, recommendations.
**Out of scope:** demand forecasting and price optimisation (prescriptive/predictive next steps), inventory data (not available), competitor data.

## 7. Risks and assumptions
- Data is synthetic: patterns illustrate method. Stated in README, executive summary and slides.
- Costs are one fixed unit cost per product, so margins are approximations.
- "Stock-out" is a hypothesis for the branch dips; there are no inventory records to prove it.
