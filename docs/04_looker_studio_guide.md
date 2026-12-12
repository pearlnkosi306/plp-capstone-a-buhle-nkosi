# Building the Looker Studio Dashboard (Lab 4.7 checklist)

# Looker Studio Guide: build your dashboard step by step
 
## What is Looker Studio?
**Looker Studio** (made by Google, free, formerly called *Data Studio*) is a web tool for building **dashboards**: one page of charts and numbers that updates when you click a filter. You do not write code. You:
1. connect it to data (a CSV file, Google Sheets, a database ...),
2. drag in charts (number tiles, line charts, bar charts),
3. add filters (drop-downs, date pickers),
4. share a **link** that anyone can open in a browser.
 
Why it is used for this capstone: employers use it (and Power BI and Tableau) to give non-technical managers an answer without sending Excel files. The skill you show is the same in all three tools: *choose the right chart, keep it simple, and make the title state the finding.*
 
> Menu names in Looker Studio change a little from time to time. If a button is not exactly where this guide says, look for the same word nearby. The ideas stay the same.
 
## What you need (all already in your repo)
| File | What it holds | Use it for |
|---|---|---|
| `data/dashboard/looker_studio_sales_summary.csv` | 1 row per month x branch x category x channel: revenue, profit, units, order lines | **All main charts** |
| `data/dashboard/looker_studio_rfm_segments.csv` | 7 customer segments with share of revenue | Customer chart |
| `data/dashboard/looker_studio_orders.csv` | exact order counts by month x branch x channel | Optional "Orders" tile |
| `docs/looker_paste_sheet.md` | every title, formula and text to copy and paste | While building |
 
Add the files to your computer first: download the repo (green **Code** button, then **Download ZIP**) and unzip it.
 
Time: about 40-60 minutes.
 
---
 
## Part A: Connect the data
 
1. Open **https://lookerstudio.google.com** and sign in with your Google account (your Gmail works).
2. Click **+ Create**, then **Report**.
3. A panel "Add data to report" opens. In the search box type **File Upload** and click that connector.
4. Click **Select file**, choose `looker_studio_sales_summary.csv`, wait for the upload to finish, then click **Add** at the bottom right, then **Add to report** when asked.
5. Rename the report: click "Untitled Report" at the top left and type **Duka Electronics Retail Performance Dashboard**.
6. Add the second file: **Add data** (toolbar) -> **File Upload** -> `looker_studio_rfm_segments.csv` -> **Add**. (Do the same for `looker_studio_orders.csv` only if you want the optional Orders tile in Part G.)
 
## Part B: Set the fields up correctly (important: do this before charts)
 
1. Menu **Resource** -> **Manage added data sources**. Next to the sales summary source click **Edit**.
2. For each field set the **Type** (click the type under the field name):
   | Field | Type | Default aggregation |
   |---|---|---|
   | `month_yyyymmdd` | leave as **Number** (Data Studio cannot convert it directly; you will make a proper date field in step 3) | none |
   | `month_start`, `year_month` | Text (you will not use them) | none |
   | `branch`, `region`, `category`, `channel` | Text | none |
   | `net_revenue`, `gross_profit` | **Number** (or Currency if "KES" is in the list) | Sum |
   | `units`, `order_lines` | Number | Sum |
3. **Create two calculated fields** (top right **+ Add a field**), using the exact names and formulas from the paste sheet:
   - Name: `Month` Formula: `PARSE_DATE("%Y%m%d", CAST(month_yyyymmdd AS TEXT))` -> type **Date** (Year Month Day). This is the date field every chart will use.
   - Name: `Gross margin %` Formula: `SUM(gross_profit) / SUM(net_revenue)` -> set its type to **Percent**.
4. Click **Done**, then **Close**.
5. Repeat for the RFM source: make `pct_revenue`, `pct_customers`, `customers`, `revenue` **Number**; `segment` **Text**.
 
## Part C: Page and layout
 
1. Menu **Theme and layout** (or **Layout**) -> set **Canvas size** to about 1200 wide x 1150 tall, and **Theme** -> Customise: background white, text dark grey.
2. Plan the page like this (rows from top to bottom):
 
```
+--------------------------------------------------------------------+
| TITLE + one-line subtitle (text box)                               |
+--------------------------------------------------------------------+
| [Branch v] [Category v] [Channel v] [Date range]       <- filters  |
+--------------------------------------------------------------------+
| Net revenue | Gross profit | Gross margin % | Order lines   <- KPIs |
+--------------------------------------------------------------------+
| Monthly net revenue (time series, full width)                      |
+--------------------------------+-----------------------------------+
| Revenue by branch (bars)       | Revenue by category (bars)        |
+--------------------------------+-----------------------------------+
| Gross margin % by category     | Share of revenue by RFM segment   |
+--------------------------------+-----------------------------------+
| Text box: 3 key findings + data note (synthetic)                   |
+--------------------------------------------------------------------+
```
 
## Part D: Build the charts (Week 4 design rules built in)
 
Click **Add a chart** (toolbar), pick the type, then drag it onto the page. In the right-hand **Setup** panel choose the fields; in **Style** set colours. Use the exact titles from the paste sheet (a title should state the finding).
 
| # | Chart type | Data source | Dimension | Metric | Notes |
|---|---|---|---|---|---|
| 1 | **Scorecard** | sales summary | none | `net_revenue` (Sum) | Label "Net revenue (KES)". Should read **278,691,531** with no filters. |
| 2 | **Scorecard** | sales summary | none | `gross_profit` (Sum) | Should read **54,365,029** |
| 3 | **Scorecard** | sales summary | none | `Gross margin %` | Should read **19.5%** |
| 4 | **Scorecard** | sales summary | none | `order_lines` (Sum) | Should read **26,151**. This counts order **lines**, not orders (see Part G for exact orders). |
| 5 | **Time series chart** | sales summary | `Month` (the calculated date field; granularity: Year Month) | `net_revenue` | One blue line. Turn **off** "Show data labels"; keep light gridlines. |
| 6 | **Bar chart** (horizontal) | sales summary | `branch` | `net_revenue` | Sort: `net_revenue` descending. One blue colour. |
| 7 | **Bar chart** (horizontal) | sales summary | `category` | `net_revenue` | Sort descending. |
| 8 | **Bar chart** (horizontal) | sales summary | `category` | `Gross margin %` | A separate chart, **never a dual axis**. Colour the Accessories bar orange (Style -> Bar colours -> by dimension value). |
| 9 | **Bar chart** (horizontal) | **RFM source** | `segment` | `pct_revenue` | Sort descending. Colour "At Risk (high value)" orange, the rest blue. |
 
**Design rules to follow (Week 4):** white background; one main colour (blue `#257DE0`), one highlight colour (orange `#F47230`) only for the thing you want people to notice; no 3-D, no pie charts, no rainbow colours; same number format everywhere; titles that say the finding; leave white space; align everything on a grid (select several objects, then **Arrange -> Align**).
 
## Part E: Add the filters
 
1. Toolbar **Add a control**.
2. **Drop-down list**: Control field `branch` (data source: sales summary). Repeat for `category` and `channel`.
3. **Date range control**: Date range dimension `Month`.
4. Place them in a row under the title.
5. **Test:** pick Branch = Mombasa. The scorecards and charts 1-8 should change (net revenue should become about **39.2 million**). Reset the filter afterwards.
 
(Controls only filter charts built on the *same* data source, which is why the RFM chart does not change. The chart title says "whole period".)
 
## Part F: Text boxes (from the paste sheet)
Add a **Text** box for: the title, the subtitle, and the "Key findings" box at the bottom. Copy them from `docs/looker_paste_sheet.md`.
 
## Part G (optional): exact Orders tile
Order **lines** are not the same as **orders** (one order can contain several products). `looker_studio_orders.csv` has exact order counts by month, branch and channel. To show them: add that file as a data source, add a **Scorecard** with metric `orders` (Sum) and title "Orders (all categories)". It should read **15,806**. Add a second small scorecard `Revenue per order` (create the calculated field `SUM(net_revenue) / SUM(orders)` in that source). Note: it responds only to filters built on its own source, so mention that in a small note or leave this tile out.
 
## Part H: Share and paste the link
 
1. Click **Share** (top right) -> **Manage access**.
2. Under "Get link" change to **Anyone with the link** -> role **Viewer** -> **Done**.
3. Click **Copy link**.
4. **Test it:** open a private/incognito browser window, paste the link. You must see the dashboard without logging in. If you see an error such as "Data set configuration error", go to **Resource -> Manage added data sources -> Data credentials** and choose **Owner's credentials**, then test again.
5. Paste the link into:
   - `README.md` (table row "Looker Studio dashboard", delete the "PASTE YOUR ... HERE" words)
   - `career_pack/career_pack.md` (the two "ADD Looker Studio link" places)
   - the PLP LMS submission form.
6. Take a screenshot of the finished dashboard (a clean full page) and save it as `reports/dashboard_looker.png` in your repo. This is a backup if the link ever fails.
 
## Final check (2 minutes)
- [ ] Net revenue with no filters = **278,691,531**; gross profit = **54,365,029**; margin = **19.5%**; order lines = **26,151**
- [ ] Branch = Mombasa gives a different, smaller number, and Reset returns to the totals
- [ ] At least: 4 KPI tiles, 1 trend, 2+ breakdowns, 1+ filter control (you have 4 tiles, 1 trend, 4 breakdowns, 4 filters)
- [ ] Link opens in an incognito window
- [ ] Link pasted in README and LMS
 
## Power BI or Tableau instead?
Use the same three CSV files. Create the same measure (profit / revenue), the same nine visuals and slicers for branch, category, channel and date. The assignment accepts any of the three tools.
 
## Troubleshooting
| Problem | Fix |
|---|---|
| "Can't convert to date" error | Expected for `month_yyyymmdd`. Leave it as Number and use the calculated field `Month` (Part B step 3). If the formula errors, use the fallback `TODATE(month_start, "%Y-%m-%d", "%Y%m%d")`. |
| Time series shows a flat line or weird dates | The chart is not using the `Month` field, or `Month` is not type Date. |
| Gross margin % shows 0.195 | Set the calculated field type to **Percent**. |
| Margin shows a huge number | The formula must be `SUM(gross_profit) / SUM(net_revenue)` (sum first, then divide). |
| Scorecard shows an average | Click the metric chip and set aggregation to **Sum**. |
| Bars are in the wrong order | Setup panel -> **Sort** -> choose the metric, **Descending**. |
| Controls do not change the RFM chart | Expected: it uses a different data source. |
 
