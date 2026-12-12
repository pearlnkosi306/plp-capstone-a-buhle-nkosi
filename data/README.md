# Data: Duka Electronics (Track A: Retail and E-commerce)

## 1. Source, licence and date accessed

| Item | Detail |
|---|---|
| Source | **Synthetic data** produced by `src/generate_data.py` (the "extended Duka Electronics generator" option for Track A). No real customer or company records are used. |
| Generator | `python src/generate_data.py` (NumPy random generator, **seed = 42**, so the output is identical on every run) |
| Date generated / accessed | 7 December 2026 |
| Licence | Data: CC0 1.0 (public domain dedication). Code: MIT. Both are original work for this capstone. |
| Period covered | 1 Jan 2025 - 30 Nov 2026 (23 months) |
| Size | `sales_raw.csv` is about 2 MB (26,811 rows), well under the 50 MB limit, so the raw files are committed. They can be re-created at any time with the generator. |

> **Using a real dataset instead?** Online Retail II (UCI Machine Learning Repository, CC BY 4.0) or Olist (Kaggle, CC BY-NC-SA 4.0) can be dropped into `data/raw/`. You would need to rewrite only the column mapping in `src/cleaning.py`; record the download date and licence in this table.

### Planted "business stories" (so the analysis has something to discover)
The generator deliberately builds in: ~1.2% monthly growth, a Nov-Dec festive peak, a Black Friday week with 15% discounts, a weekend uplift, an online-orders-are-larger effect, heavy-tailed customer value, a Mombasa sales dip (Mar-Apr 2026) and a Kisumu dip (Jun-Jul 2026). Because they are planted, **findings illustrate the analytical method, not a real company**. The report says this plainly under "Limitations".

### Planted data-quality problems (so the cleaning has real work to do)
Dates in 3 formats, prices stored as text ("KES 1,299.00"), branch/payment spelling variants, ~2% exact duplicate rows, missing customer IDs (3.5%), missing payment methods (2%) and quantities (0.5%), returns as negative quantities (1.2%), and a handful of impossible quantities (e.g. 999).

## 2. Tables, grain and fields

| File / SQLite table | Grain (one row = ...) | Key | Fields used |
|---|---|---|---|
| `sales_raw.csv` -> `sales` | one **order line** (one product on one order) | `order_id` + `product_id` | order_id, order_date, branch, customer_id, product_id, quantity, unit_price, payment_method, channel, on_promo |
| `customers_raw.csv` -> `customers` | one customer | `customer_id` | customer_id, signup_date, county |
| `products.csv` -> `products` | one product | `product_id` | product_id, product_name, category, list_price, unit_cost |
| `branches.csv` -> `branches` | one branch | `branch_id` | branch_id, branch_name, county, region |

**Derived in cleaning** (`src/cleaning.py`): `revenue = quantity x unit_price` (negative for returns), `gross_profit = revenue - quantity x unit_cost`, `is_return`, `year_month`, `weekday`, `is_weekend`, `region`, `product_name`, `category`.

**Relationships:** `sales.customer_id -> customers.customer_id`, `sales.product_id -> products.product_id`, `sales.branch_id -> branches.branch_id`.

Folders: `raw/` (generator output, never edited by hand), `processed/` (clean CSVs and `duka.db`, re-created by notebook 01), `dashboard/` (aggregated flat files for Looker Studio / Power BI / Tableau).

## 3. Ethics and Privacy Statement

**Personal or sensitive fields in this project**

| Field | Why it matters | Treatment |
|---|---|---|
| `customer_id` | A persistent identifier that could be linked back to a person in a real company | Already a **pseudonymous code** (`C00001`...). No name, phone number, email, address, national ID or payment-card number exists anywhere in the data. |
| `county` (customers) | Coarse location | Kept at county level only (12 values); no street or GPS data. |
| `signup_date` | Behavioural timestamp | Used only for cohort counts, never published per person. |
| `payment_method` | Financial behaviour | Used only as an aggregated mix (share of orders). Card numbers are not collected. |

**What was removed or pseudonymised.** Nothing personal had to be removed because the generator never creates names or contact details (data minimisation by design). Missing customer IDs are labelled `GUEST` and excluded from customer-level analysis rather than guessed.

**Why published outputs cannot identify individuals**
1. Charts, slides and the dashboard show **aggregates only** (branch, category, month, RFM segment). Every RFM segment contains at least 170 customers, and no chart shows a single customer.
2. `data/dashboard/*.csv` contain no customer identifiers at all.
3. `reports/stakeholder_summary.xlsx` contains the At-Risk win-back list keyed by pseudonymous `customer_id`. Because the data is synthetic these IDs do not correspond to real people. **In a real engagement** that sheet would be restricted to the retention team, held inside the company's CRM access controls, and not published in a public repository.
4. The customer-level file `outputs/tables/rfm_customers.csv` is likewise synthetic and is committed so the notebooks reproduce. With real data it would be added to `.gitignore` and kept out of the public repository.

**Fairness and responsible use.** RFM segments score *behaviour*, not demographics. "At Risk" and "Hibernating" labels should trigger service and win-back offers, never worse treatment such as refusing service. If real data included protected attributes (age, gender, ethnicity), they should not be used to target or exclude customers. Under Kenya's **Data Protection Act, 2019** (and equivalents such as South Africa's POPIA), a real deployment would also need a lawful basis, purpose limitation and a retention period for this data.

**Honest limits.** Synthetic data cannot test re-identification risk the way real data can. In `stakeholder_summary.xlsx`, the `Branch_Month_Category` sheet has 1,098 branch x month x category rows, and 160 of them cover fewer than 5 orders (the smallest covers 1). That is harmless here because the data is synthetic and these cells hold no personal fields, but with real data a small-cell rule (suppress or merge cells under a threshold such as 5-10) would be applied before sharing.
