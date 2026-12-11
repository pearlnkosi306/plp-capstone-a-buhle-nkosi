# Demo Day Script: 10 minutes + 5 minutes of questions

Slides: `reports/slides.pdf` (10 slides). **7 minutes story, 3 minutes live code.** Practise with a timer; the times below add to 10:00.

## Part 1: The story (7:00)

| Time | Slide | Say (in your own words) |
|---|---|---|
| 0:00-0:40 | 1-2 Problem | "Duka Electronics is about to commit its Q1 2027 promotion budget. My job: tell the Head of Retail Operations **where to aim it**. I worked from 26,811 raw order lines across 8 branches and answered five questions: what drives profit, how fast we grow, why two branches dipped, who our best and at-risk customers are, and whether channel, weekday and discounts matter." |
| 0:40-1:20 | 3 Approach | "I followed the analytics lifecycle: Ask, Prepare, Process, Analyse, Share, Act. Python and pandas for cleaning and statistics, SQL on SQLite for the business questions, and everything re-runs from one command." |
| 1:20-2:20 | 4 Data quality | "The raw data would have misled us. 13.7% of dates were in non-standard formats, 8% of prices were text, 2% of rows were exact duplicates, and 3.5% had no customer ID. I audited six quality dimensions and cleaned with one reusable function that returns a **log**: 525 duplicates removed, 6 impossible quantities dropped, 315 returns **kept and flagged**, not deleted, because returns are real. 26,811 rows became 26,151." |
| 2:20-3:20 | 5 Profit | "Revenue is not profit. Laptops are 28% of revenue but earn only 12.6% margin. Accessories are 7% of revenue but 18% of gross profit at 49% margin. And Nairobi CBD plus Westlands are 43% of the business." |
| 3:20-4:00 | 6 Growth | "Like-for-like, Jan-Nov revenue grew 12.8%, led by TV and Audio at 22%. December 2025 was 1.57 times a normal month, and weekends earn 28% more per day." |
| 4:00-4:50 | 7 Diagnosis | "Mombasa's share of company revenue fell from 14.8% to 8.1% in Mar-Apr 2026, about KES 1.7 million below normal, statistically clear. Kisumu's dip is weaker: the t-test is not significant at 5% but the rank test is, so I call it **suggestive**. I have no stock data, so the cause is a hypothesis to confirm with managers." |
| 4:50-5:50 | 8 Customers | "RFM segmentation: 17% of customers, the Champions, bring 61% of customer revenue. And 230 high-value customers have gone quiet, a median of 244 days, with KES 33.9 million lifetime spend. That is the best win-back list." |
| 5:50-6:20 | 9 Tests | "Four comparisons, each with the right test. Online orders are larger, but the effect is small, d = 0.20. Discounted sales earn about 7 margin points less." |
| 6:20-7:00 | 10 Recommendations | "One: call the 230 at-risk customers. A 20% win-back is about KES 3.5 million revenue, KES 0.7 million profit a year. Two: bundles that attach accessories, not blanket discounts. Three: reward Champions with perks, not price cuts. Four: confirm Mombasa and Kisumu stock-outs. Five: staff and stock for Fri-Sun and Nov-Dec. Limits: synthetic data, one December, observational, and the win-back number is a scenario." |

## Part 2: Live code walk-through (3:00)
Have these open in tabs before you start.

1. **`src/cleaning.py`, `clean_sales` (1:00).** "One function, takes raw tables, returns the clean table **and a log dictionary**. Show: `drop_duplicates`, the lookup dictionaries for branch and payment, `_parse_dates` trying three formats, and `is_return` flag. Why a function? So the same cleaning runs on next month's data."
2. **`sql/queries.sql`, q16 (1:00).** "This finds valuable customers who went quiet. It JOINs customers to sales, GROUPs BY customer, and uses **HAVING** to keep only those silent for more than 90 days with over KES 500,000 spend. HAVING filters *after* grouping; WHERE filters before." Run it live in notebook 03 with `pd.read_sql`.
3. **Notebook 03, Test 1 (1:00).** "Order values are right-skewed, so I used Mann-Whitney, not a t-test, and confirmed with a t-test on logs. p is tiny, but the effect size is 0.20, so it is real but modest. Bootstrap CI for the median difference is KES 2,069 to 3,370."

## Part 3: Questions (5:00): prepared answers
| Likely question | Strong answer |
|---|---|
| Why Mann-Whitney not a t-test? | Order values are heavily skewed (skew 2.9). Mann-Whitney does not assume normality. I also ran a Welch t-test on log values as a robustness check; they agree. |
| Is the result causal? | No. Everything is observational. For example online customers might simply buy different products. An A/B test would be the next step. |
| Why keep returns instead of deleting them? | Returns are real events. Deleting them overstates revenue; netting them gives true net revenue. I flag `is_return` so both views are possible. |
| How did you choose RFM cut-offs? | Quintile scores (1-5) on each of R, F, M, then rules: for example Champions = R, F and M all 4 or 5. Rules are a judgement call, so they are documented in `src/analytics.py` and easy to change. |
| Is the Kisumu finding real? | Mixed. Welch p = 0.08, Mann-Whitney p = 0.002, and a branch with 10% share has few orders a day, so the test has low power. I report it as suggestive and recommend confirming with the branch. |
| What is the main weakness? | The data is synthetic and the dips were planted in the generator; also one December only. The method is the deliverable; with real data I would re-check every assumption. |
| How would you make this production-ready? | Schedule `run_all.sh`, add data-quality alerts to the audit, move SQLite to a warehouse, and automate the dashboard refresh. |
| What would you do next? | Forecast demand per branch, test promotions with a controlled experiment, and add inventory data to prove or disprove the stock-out theory. |
| How do you know your SQL is right? | Notebook 03 asserts that the SQL net revenue equals the pandas total (KES 278,691,531), and unit tests cover the cleaning function. |
