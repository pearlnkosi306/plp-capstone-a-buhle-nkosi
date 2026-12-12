# Retail Performance Analytics: Duka Electronics
 
**Capstone, Track A (Retail and E-commerce) | PLP Data Analytics Programme**
Repository: `plp-capstone-a-buhle-nkosi` | Author: Buhle Pearl Nkosi
 
![Dashboard](reports/dashboard.png)
 
**Repository:** https://github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi
 
## 1. Business problem
Duka Electronics, a retailer with 8 branches in Kenya, must decide how to spend its **Q1 2027 promotion and retention budget**. Management has 23 months of sales records but no analysis. The question:
 
> **Where should Duka Electronics target its next promotion and retention spend to grow *profitable* revenue?**
 
Stakeholder: Head of Retail Operations. The five analytical questions (full brief in [`docs/01_project_brief.md`](docs/01_project_brief.md)):
1. Which branches, categories and products drive revenue **and** profit?
2. How fast is the business growing, and when does it peak?
3. Why did Mombasa and Kisumu dip in 2026?
4. Which customers are most valuable and most at risk?
5. Do online orders, weekends and promotions behave differently?
 
## 2. Key findings
| # | Finding | Evidence |
|---|---|---|
| 1 | Net revenue **KES 278.7M**, gross margin **19.5%**, 15,806 orders; like-for-like (Jan-Nov) growth **+12.8%**, TV and Audio fastest (+22%) | SQL q01, q07; notebook 03 |
| 2 | **Revenue is not profit:** Laptops are 28% of revenue at 12.6% margin; Accessories are 7% of revenue but 18% of gross profit (49% margin) | SQL q03; notebook 02 |
| 3 | Nairobi CBD + Westlands = 43% of revenue; Dec 2025 was 1.57x a normal month; weekends earn 28% more per day (p < 0.001) | SQL q02, q05; tests |
| 4 | **Mombasa** lost share in Mar-Apr 2026 (about KES 1.7M, p < 0.001). **Kisumu** (Jun-Jul 2026) is a weaker, mixed signal (Welch p = 0.08, Mann-Whitney p = 0.002). Cause unconfirmed: no stock data | notebook 03, section 4 |
| 5 | **17% of customers (Champions) bring 61% of customer revenue.** **230 high-value customers** (KES 33.9M lifetime spend) have gone quiet, a median of 244 days | RFM, SQL q09, q16 |
| 6 | Online orders are larger (median KES 8,145 vs 5,532, small effect d = 0.20); discounted sales earn 13.3% margin vs 20.7% at full price | notebook 03, tests 1 and 3 |
 
**Recommendations** (details and impact in [`reports/executive_summary.pdf`](reports/executive_summary.pdf)): win back the 230 at-risk customers (about KES 3.5M revenue and KES 0.7M profit a year in a 20% scenario); use bundles that attach Accessories instead of blanket discounts; reward Champions with perks, not price cuts; confirm and prevent stock-outs; staff and stock for Fri-Sun and Nov-Dec.
 
**Limitations:** the data is **synthetic** (patterns, including the branch dips, were planted by the generator), only one December, observational so no causal claims, and win-back figures are illustrative scenarios.
 
## 3. Tools
Python 3.10+ (pandas, NumPy, SciPy, matplotlib, seaborn), SQL on SQLite, Jupyter, openpyxl and reportlab for the Excel and PDF outputs, Looker Studio for the shareable dashboard, Git/GitHub.
 
Programme skills applied: Week 1 Python fundamentals, functions, Git and README writing; Week 2 NumPy, pandas, cleaning and data-quality audit; Week 3 SQL (JOIN, GROUP BY, HAVING, CTE, window functions); Week 4 EDA, visualisation design and storytelling; Week 5 statistics, hypothesis testing, effect sizes and RFM segmentation.
 
## 4. Repository structure
```
README.md              this file                      requirements.txt   libraries
run_all.sh             reproduce everything           tests/             11 unit tests
data/README.md         source, licence, grain, ETHICS AND PRIVACY STATEMENT
data/raw|processed|dashboard   generator output | clean CSVs + duka.db | Looker Studio files
src/                   generate_data.py, cleaning.py, analytics.py, run_sql.py,
                       pipeline.py, build_reports.py, dashboard_template.html
sql/queries.sql        17 commented queries (JOIN, HAVING, window functions, CTEs)
notebooks/             01_cleaning, 02_eda, 03_analysis (executed, outputs saved)
outputs/tables/        audit, cleaning log, SQL results, KPI scorecard, RFM, test results
reports/               executive_summary.pdf/.md, visual_report.pdf, dashboard.png/.html,
                       slides.pdf (10), stakeholder_summary.xlsx, figures/
docs/                  brief, step-by-step manual, presentation script, Looker guide
career_pack/           CV bullets, LinkedIn text, portfolio blurb, interview story
```
 
## 5. How to run
```bash
git clone https://github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi.git
cd plp-capstone-a-buhle-nkosi
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
bash run_all.sh                                       # everything, about 2 minutes
```
Or step by step: `python src/generate_data.py` -> run notebooks `01_cleaning`, `02_eda`, `03_analysis` **in that order** (`jupyter lab notebooks/`) -> `python src/build_reports.py` -> `python -m pytest -q tests`.
The raw data is already committed, so you can also start straight from notebook 01. All results are reproducible (random seed 42). Full walk-through: [`docs/02_step_by_step_manual.md`](docs/02_step_by_step_manual.md).
 
## 6. Dashboard and report links
| Item | Link |
|---|---|
| Interactive dashboard (filters: branch, category, period), open the file in any browser | [`reports/dashboard.html`](reports/dashboard.html) |
| Static dashboard and two-page visual report | [`reports/dashboard.png`](reports/dashboard.png), [`reports/visual_report.pdf`](reports/visual_report.pdf) |
| **Looker Studio dashboard (live link)** | [Open the live dashboard](https://datastudio.google.com/reporting/d6009f5d-b056-4393-bfd9-9810502ae9bf) (Google Data Studio, formerly Looker Studio) |
| Slides (10) | [`reports/slides.pdf`](reports/slides.pdf) |
| Filterable Excel workbook for stakeholders | [`reports/stakeholder_summary.xlsx`](reports/stakeholder_summary.xlsx) |
 
## 7. Data and ethics
Synthetic data from `src/generate_data.py` (seed 42, CC0). No names, contacts or payment details exist; `customer_id` is a pseudonymous code. Published charts are aggregates. See [`data/README.md`](data/README.md) for source, licence, date, grain and the full Ethics and Privacy Statement.
 
## 8. Author
**Buhle Pearl Nkosi**, PLP Data Analytics Programme | LinkedIn: [buhle-pearl-nkosi](https://www.linkedin.com/in/buhle-pearl-nkosi-8979b3249) | GitHub: [pearlnkosi306](https://github.com/pearlnkosi306) | Email: pearlnkosi306@gmail.com
 
