-- Duka Electronics capstone: SQL query pack (SQLite dialect)
-- Each query starts with a "-- name: <id>" line; src/run_sql.py runs them all
-- and saves each result to outputs/tables/sql_<id>.csv
-- Tables: sales, customers, products, branches
-- Returns (is_return = 1) have negative quantity/revenue, so SUM(revenue) is NET revenue.

-- name: q01_headline_kpis
-- Q: What are the headline numbers for the whole period?
SELECT ROUND(SUM(revenue), 0)                          AS net_revenue_kes,
       ROUND(SUM(gross_profit), 0)                     AS gross_profit_kes,
       ROUND(100.0 * SUM(gross_profit) / SUM(revenue), 1) AS gross_margin_pct,
       COUNT(DISTINCT order_id)                        AS orders,
       COUNT(DISTINCT CASE WHEN customer_id <> 'GUEST' THEN customer_id END) AS identified_customers,
       -- AOV = mean order total over sale orders only (returns excluded), same as the Python KPI scorecard
       (SELECT ROUND(AVG(t), 0) FROM (SELECT SUM(revenue) AS t FROM sales WHERE is_return = 0 GROUP BY order_id)) AS avg_order_value_kes
FROM sales;

-- name: q02_branch_performance
-- Q: Which branches generate the most revenue and profit?
SELECT b.branch_name, b.region,
       ROUND(SUM(s.revenue), 0)                          AS revenue_kes,
       ROUND(100.0 * SUM(s.revenue) / (SELECT SUM(revenue) FROM sales), 1) AS share_pct,
       ROUND(100.0 * SUM(s.gross_profit) / SUM(s.revenue), 1)  AS margin_pct,
       COUNT(DISTINCT s.order_id)                        AS orders
FROM sales s JOIN branches b ON s.branch_id = b.branch_id
GROUP BY b.branch_name, b.region
ORDER BY revenue_kes DESC;

-- name: q03_category_mix
-- Q: Which product categories drive revenue vs. profit?
SELECT category,
       ROUND(SUM(revenue), 0)                              AS revenue_kes,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM sales), 1) AS revenue_share_pct,
       ROUND(100.0 * SUM(gross_profit) / SUM(revenue), 1)  AS margin_pct,
       SUM(quantity)                                       AS units
FROM sales
GROUP BY category
ORDER BY revenue_kes DESC;

-- name: q04_top_products
-- Q: What are the 10 biggest products by revenue?
SELECT product_name, category,
       SUM(quantity) AS units,
       ROUND(SUM(revenue), 0) AS revenue_kes,
       ROUND(100.0 * SUM(gross_profit) / SUM(revenue), 1) AS margin_pct
FROM sales
GROUP BY product_name, category
ORDER BY revenue_kes DESC
LIMIT 10;

-- name: q05_monthly_revenue
-- Q: How is revenue trending month by month, and what is month-on-month growth?
WITH m AS (
    SELECT year_month, SUM(revenue) AS revenue
    FROM sales GROUP BY year_month
)
SELECT year_month,
       ROUND(revenue, 0) AS revenue_kes,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year_month))
             / LAG(revenue) OVER (ORDER BY year_month), 1) AS mom_growth_pct
FROM m ORDER BY year_month;

-- name: q06_branch_month_matrix
-- Q: Revenue by branch and month (feeds the stock-out diagnosis)
SELECT year_month, branch_id, ROUND(SUM(revenue), 0) AS revenue_kes
FROM sales
GROUP BY year_month, branch_id
ORDER BY year_month, branch_id;

-- name: q07_year_over_year
-- Q: How does Jan-Nov 2026 compare with Jan-Nov 2025, by category?
SELECT category,
       ROUND(SUM(CASE WHEN substr(order_date,1,4)='2025' THEN revenue END), 0) AS rev_2025,
       ROUND(SUM(CASE WHEN substr(order_date,1,4)='2026' THEN revenue END), 0) AS rev_2026,
       ROUND(100.0 * (SUM(CASE WHEN substr(order_date,1,4)='2026' THEN revenue END)
                    / SUM(CASE WHEN substr(order_date,1,4)='2025' THEN revenue END) - 1), 1) AS yoy_pct
FROM sales
WHERE substr(order_date,6,2) <= '11'
GROUP BY category
ORDER BY rev_2026 DESC;

-- name: q08_channel_payment
-- Q: How do online and in-store orders differ in value?
WITH orders AS (
    SELECT order_id, channel, SUM(revenue) AS order_value
    FROM sales WHERE is_return = 0 GROUP BY order_id, channel
)
SELECT channel, COUNT(*) AS orders,
       ROUND(AVG(order_value), 0) AS avg_order_value_kes,
       ROUND(MAX(order_value), 0) AS max_order_value_kes
FROM orders GROUP BY channel;

-- name: q09_customer_value_concentration
-- Q: How concentrated is revenue among customers? (top 10% share via NTILE)
WITH cust AS (
    SELECT customer_id, SUM(revenue) AS spend
    FROM sales WHERE customer_id <> 'GUEST' GROUP BY customer_id
), ranked AS (
    SELECT customer_id, spend, NTILE(10) OVER (ORDER BY spend DESC) AS decile
    FROM cust
)
SELECT decile, COUNT(*) AS customers, ROUND(SUM(spend), 0) AS spend_kes,
       ROUND(100.0 * SUM(spend) / (SELECT SUM(spend) FROM cust), 1) AS share_pct
FROM ranked GROUP BY decile ORDER BY decile;

-- name: q10_repeat_customers
-- Q: What share of identified customers bought more than once?
WITH c AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS n_orders
    FROM sales WHERE customer_id <> 'GUEST' GROUP BY customer_id
)
SELECT SUM(n_orders > 1) AS repeat_customers, COUNT(*) AS customers,
       ROUND(100.0 * SUM(n_orders > 1) / COUNT(*), 1) AS repeat_rate_pct
FROM c;

-- name: q11_weekend_vs_weekday
-- Q: Is the average DAILY revenue higher on weekends?
WITH daily AS (
    SELECT order_date, is_weekend, SUM(revenue) AS day_rev
    FROM sales GROUP BY order_date, is_weekend
)
SELECT CASE is_weekend WHEN 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       COUNT(*) AS days, ROUND(AVG(day_rev), 0) AS avg_daily_revenue_kes
FROM daily GROUP BY is_weekend;

-- name: q12_promo_effect
-- Q: How do discounted sales compare with full-price sales?
SELECT on_promo, COUNT(*) AS lines, SUM(quantity) AS units,
       ROUND(SUM(revenue), 0) AS revenue_kes,
       ROUND(100.0 * SUM(gross_profit) / SUM(revenue), 1) AS margin_pct
FROM sales GROUP BY on_promo;

-- name: q13_returns_by_category
-- Q: Which categories have the highest return rate?
SELECT category,
       ROUND(100.0 * SUM(is_return) / COUNT(*), 2) AS return_rate_pct,
       SUM(is_return) AS return_lines
FROM sales GROUP BY category ORDER BY return_rate_pct DESC;

-- name: q14_new_vs_returning_by_quarter
-- Q: Are we acquiring customers? Customers by signup quarter and how many ever bought
SELECT strftime('%Y', c.signup_date) || '-Q' || ((CAST(strftime('%m', c.signup_date) AS INT) + 2) / 3) AS signup_quarter,
       COUNT(*) AS customers_signed_up,
       COUNT(DISTINCT s.customer_id) AS ever_purchased
FROM customers c LEFT JOIN sales s ON s.customer_id = c.customer_id
GROUP BY signup_quarter ORDER BY signup_quarter;

-- name: q15_high_value_branch_categories
-- Q: Which branch + category combinations are big enough to matter?
--    (GROUP BY with HAVING: keep only combinations with > KES 5M revenue and margin above 15%)
SELECT b.branch_name, s.category,
       ROUND(SUM(s.revenue), 0) AS revenue_kes,
       ROUND(100.0 * SUM(s.gross_profit) / SUM(s.revenue), 1) AS margin_pct
FROM sales s JOIN branches b ON s.branch_id = b.branch_id
GROUP BY b.branch_name, s.category
HAVING SUM(s.revenue) > 5000000 AND 100.0 * SUM(s.gross_profit) / SUM(s.revenue) > 15
ORDER BY revenue_kes DESC;

-- name: q16_customers_lapsed_90_days
-- Q: Which valuable customers have not bought in the last 90 days? (JOIN + HAVING + date maths)
--    Snapshot date = 2026-12-01 (day after the last full month of data).
SELECT c.customer_id, c.county,
       COUNT(DISTINCT s.order_id)            AS orders,
       ROUND(SUM(s.revenue), 0)              AS lifetime_spend_kes,
       MAX(s.order_date)                     AS last_purchase,
       CAST(julianday('2026-12-01') - julianday(MAX(s.order_date)) AS INT) AS days_since_last
FROM customers c JOIN sales s ON s.customer_id = c.customer_id
GROUP BY c.customer_id, c.county
HAVING days_since_last > 90 AND SUM(s.revenue) > 500000
ORDER BY lifetime_spend_kes DESC
LIMIT 25;

-- name: q17_branch_rank_by_month
-- Q: How does each branch rank within each month? (window function: RANK() PARTITION BY)
WITH bm AS (
    SELECT year_month, branch_id, SUM(revenue) AS revenue
    FROM sales GROUP BY year_month, branch_id
)
SELECT year_month, branch_id, ROUND(revenue, 0) AS revenue_kes,
       RANK() OVER (PARTITION BY year_month ORDER BY revenue DESC) AS rank_in_month
FROM bm ORDER BY year_month, rank_in_month;
