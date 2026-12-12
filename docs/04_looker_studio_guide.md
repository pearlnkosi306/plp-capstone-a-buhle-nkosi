# Building the Looker Studio Dashboard (Lab 4.7 checklist)

The repo already contains a working **interactive HTML dashboard** (`reports/dashboard.html`, filters for branch, category and period) and a static `reports/dashboard.png`. The assignment asks for a Looker Studio (or Power BI / Tableau) dashboard, which must be created in **your own Google account**. All the data it needs is ready: `data/dashboard/looker_studio_sales_summary.csv` (revenue, profit, units and order **lines** by month, branch, category and channel), `looker_studio_orders.csv` (exact distinct **orders** by month, branch and channel) and `looker_studio_rfm_segments.csv`. All are aggregated, with no customer-level data. Orders live in their own file because one order can contain several categories, so adding up orders from the category-level file would double count.

## Steps (about 40 minutes)
1. Go to **lookerstudio.google.com** -> *Create* -> *Report* -> *File Upload* -> upload `looker_studio_sales_summary.csv`. Then *Add data* -> upload the orders file and the RFM file as extra sources.
2. In the field list set types: `month_yyyymmdd` = **Date & Time -> Date (YYYYMMDD)** (it is the same month as `month_start`, written without hyphens so Looker reads it reliably); `net_revenue`, `gross_profit`, `units`, `order_lines`, `orders` = Number (Currency for revenue/profit); everything else = Text. Use `month_yyyymmdd` as the date dimension in every chart.
3. **Create calculated fields:** `Gross margin %` = `SUM(gross_profit) / SUM(net_revenue)` (format as percent); (on the orders source) `Revenue per order` = `SUM(net_revenue) / SUM(orders)`.
4. **KPI scorecards (top row):** four *Scorecard* charts: Net revenue (SUM), Gross profit (SUM), Gross margin %, Orders (SUM, **from the orders source**). Turn on *compare to previous period* if you like.
5. **Trend:** *Time series* chart, dimension `month_yyyymmdd`, metric `net_revenue`. Title it with the finding: "Revenue grows ~13% a year with a Nov-Dec peak".
6. **Breakdown 1:** *Bar chart*, dimension `branch`, metric `net_revenue`, sorted descending.
7. **Breakdown 2:** *Bar chart*, dimension `category`, metrics `net_revenue` and `Gross margin %` (use two **separate** charts if the scales differ, never a dual axis).
8. **Breakdown 3 (customers):** bar chart from the RFM source, dimension `segment`, metric `pct_revenue`; colour "At Risk (high value)" orange, others blue.
9. **Filters:** add *Drop-down list* controls for `branch`, `category`, `channel` (a control filters only charts built on its own source; use Looker's *blended data* or *data-source control* if you want one control to drive both) and a *Date range control*.
10. **Design (Week 4 principles):** white background, one accent colour (blue) plus orange for the item to look at, titles that state the finding, no 3-D, no pie with more than 4 slices, gridlines light, consistent number formats, align tiles on a grid.
11. *Share* -> **Anyone with the link can view** -> copy the link into `README.md` ("Dashboard" section) and submit it on the LMS.

## Verify
Check that the scorecard with no filters shows **net revenue KES 278,691,531** and **15,806 orders** from the orders source (these match `outputs/tables/kpi_scorecard.csv` and the SQL query q01). If they differ, a filter is on.

## Power BI / Tableau
Same data files, same layout: import CSVs, create the margin measure, add the same visuals and slicers.
