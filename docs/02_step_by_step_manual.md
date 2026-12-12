# Step-by-Step Manual: from empty folder to Demo Day

This manual follows the week's schedule and shows **which programme skill (Weeks 1-5) is used at each step**, the exact command or file, and the check that proves the step is done. Time estimates add up to about 22 hours.

## Quick start (reviewer or you, on a new computer)
```bash
git clone https://github.com/<your-username>/plp-capstone-a-buhle-nkosi.git
cd plp-capstone-a-buhle-nkosi
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
bash run_all.sh        # or run steps one by one below
```

## Day 1 (Monday): Scope (about 2 h)
| Step | Do this | Skill used | Done when |
|---|---|---|---|
| 1.1 | Choose Track A (retail). Create the GitHub repo **exactly** named `plp-capstone-a-buhle-nkosi`, set to **Public**. | Week 1 Git/GitHub | The URL opens when you are logged out |
| 1.2 | Write the brief: stakeholder, decision, question, 3-5 analytical questions, success criteria. | Lifecycle: Ask (Week 1) | `docs/01_project_brief.md` exists; send to instructor for sign-off |
| 1.3 | Create the folder tree (below) and `README.md` skeleton. | Markdown (Week 1) | Folders exist |

## Day 2 (Tuesday): Prepare and Process (about 4 h)
| Step | Do this | Skill used | Done when |
|---|---|---|---|
| 2.1 | Generate or download data: `python src/generate_data.py` | Python functions, NumPy random (Weeks 1-2) | 4 CSVs in `data/raw/` |
| 2.2 | Document source, licence, date, grain, fields and the **Ethics and Privacy Statement** in `data/README.md`. | Data ethics (Section 3.23) | File complete |
| 2.3 | Open `notebooks/01_cleaning.ipynb`. Inspect with `.info()`, `.head()`, `.describe()`. | pandas (Week 2) | You can state the grain of each table |
| 2.4 | Run the **six-dimension audit** (`cl.six_dimension_audit`): completeness, validity, accuracy, consistency, uniqueness, timeliness. | Data quality (Week 2) | Audit table + chart saved |
| 2.5 | Clean with `cl.clean_sales(...)`: dedupe, standardise text, parse dates, convert price text, handle missing, flag returns. **Write down why** for each decision. | String methods, `to_datetime`, `to_numeric`, functions (Weeks 1-2) | `cleaning_log.json` written; assertions pass |
| 2.6 | Load the four tables into SQLite (`duka.db`) and add indexes. | SQL basics (Week 3) | `SELECT COUNT(*) FROM sales` returns 26,151 |

## Day 3 (Wednesday): Analyse (about 5 h)
| Step | Do this | Skill used | Done when |
|---|---|---|---|
| 3.1 | Read `sql/queries.sql`. Run `python src/run_sql.py` (each query saves a CSV). Make sure you can explain the JOIN (q02), HAVING (q15, q16) and window functions (q05 LAG, q17 RANK). | SQL: JOIN, GROUP BY, HAVING, CTE, window functions (Week 3) | 17 result files in `outputs/tables/` |
| 3.2 | `notebooks/02_eda.ipynb`: **univariate** (distribution, skew), **bivariate** (revenue vs margin, weekday, correlation, branch x month heatmap), **segmentation** (RFM). | EDA and visualisation (Weeks 2 and 4), RFM (Section 5.8) | Charts in `reports/figures/`, each with a finding as its title |
| 3.3 | `notebooks/03_analysis.ipynb`: run queries with `pd.read_sql`, cross-check SQL total = pandas total, build the **KPI scorecard** with definitions. | pandas + SQL together (Weeks 2-3) | Assertion `SQL total = pandas total` passes |
| 3.4 | Run the **statistical tests**: pick the test that matches the data (skewed -> Mann-Whitney), state H0/H1, report p-value **and** effect size **and** a confidence interval, then interpret in plain words. | Statistics (Week 5) | Each test has a "so what" paragraph |

**How to choose the test (cheat-sheet)**
| Situation | Test |
|---|---|
| Compare two groups, roughly normal | Welch t-test |
| Compare two groups, skewed or outliers | Mann-Whitney U (and a t-test on logs as a check) |
| Compare 3+ groups | ANOVA / Kruskal-Wallis |
| Two categorical variables | Chi-square |
| Always add | Effect size (Cohen's d) and a CI (bootstrap), because p-values alone say nothing about size |

## Day 4 (Thursday): Share (about 5 h)
| Step | Do this | Skill used | Done when |
|---|---|---|---|
| 4.1 | Run `python src/build_reports.py`. It builds `dashboard.png`, `dashboard.html`, `visual_report.pdf`, `executive_summary.md/.pdf`, `slides.pdf` and the Looker Studio data files. | Visual design principles (Week 4) | Files in `reports/` |
| 4.2 | Build the **Looker Studio dashboard** from `data/dashboard/*.csv` using `docs/04_looker_studio_guide.md` (KPI scorecards, trend, 2+ breakdowns, filter). Paste the public link into README. | Dashboard Lab 4.7 | Link opens in a private window |
| 4.3 | Check the Excel file: `reports/stakeholder_summary.xlsx` (filters, frozen header, README sheet). | Excel (Week 1 pre-work) | Filtering works |
| 4.4 | Re-read `reports/executive_summary.pdf`: Big Idea, findings, recommendations, impact, limitations. Every number must trace to a table. | Storytelling (Week 4) | Fits 2 pages |
| 4.5 | Finish `README.md`. Commit and push. | Git (Week 1) | Repo shows all files |

## Day 5 (Friday): Rehearse (about 3 h)
1. Swap repos with a partner. Reviewer runs `pip install -r requirements.txt` then the notebooks **in order**. Note every error.
2. Fix issues. Re-run `bash run_all.sh` and confirm it ends with "Done".
3. Rehearse with `docs/03_presentation_script.md`, a timer and the live walk-through of `src/cleaning.py` and one SQL query.

## Day 6 (Saturday): Demo Day
Log in 10 minutes early. 7 minutes story, 3 minutes code, 5 minutes questions. Have these tabs open: slides, `src/cleaning.py`, `sql/queries.sql`, notebook 03.

## Day 7 (Sunday): Submit by 23:59 EAT
Submit on the PLP LMS: **repo URL**, **dashboard link** (Looker Studio, or the report PDF), **slides**. Then use `career_pack/`.

### Submission checklist
- [ ] Repo name is exactly `plp-capstone-a-buhle-nkosi` and is **Public**
- [ ] `README.md`, `data/README.md`, `requirements.txt`, `src/cleaning.py`, `sql/queries.sql`
- [ ] `notebooks/01_cleaning.ipynb`, `02_eda.ipynb`, `03_analysis.ipynb` all run top to bottom
- [ ] `reports/`: `executive_summary.pdf`, `visual_report.pdf` (or `dashboard.png` + link), `slides.pdf` (max 10), `stakeholder_summary.xlsx`
- [ ] Fresh-clone test passed
- [ ] Dashboard link and slides submitted on the LMS

## Final directory
```
plp-capstone-a-buhle-nkosi/
|-- README.md                  business problem, findings, tools, structure, how to run, links
|-- requirements.txt           every library used
|-- run_all.sh                 one command to reproduce everything
|-- .gitignore
|-- data/
|   |-- README.md              source, licence, grain, ETHICS AND PRIVACY STATEMENT
|   |-- raw/                   generator output (4 CSVs)
|   |-- processed/             clean CSVs + duka.db (SQLite)
|   `-- dashboard/             flat aggregated CSVs for Looker Studio
|-- src/
|   |-- generate_data.py       reproducible synthetic data (seed 42)
|   |-- cleaning.py            audit + reusable clean_sales / clean_customers (returns clean data + log)
|   |-- analytics.py           KPIs, RFM, statistical tests, chart style
|   |-- run_sql.py             runs sql/queries.sql -> outputs/tables
|   |-- pipeline.py            command-line version of notebook 01
|   |-- build_reports.py       builds everything in reports/
|   `-- dashboard_template.html
|-- sql/queries.sql            17 commented queries
|-- notebooks/                 01_cleaning, 02_eda, 03_analysis (executed, outputs saved)
|-- outputs/tables/            audit, cleaning log, SQL results, KPI, RFM, test results
|-- reports/                   executive_summary.pdf/.md, visual_report.pdf, dashboard.png/.html,
|                              slides.pdf, stakeholder_summary.xlsx, figures/
|-- tests/test_cleaning.py     11 unit tests
|-- scripts/build_notebooks.py developer tool that generates the notebooks
|-- docs/                      brief, this manual, presentation script, Looker guide, interview prep
`-- career_pack/               CV bullets, LinkedIn text, portfolio blurb
```
