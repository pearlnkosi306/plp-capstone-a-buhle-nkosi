# Career Pack: Buhle Pearl Nkosi
 
> Your contact details and links are filled in. Check the few remaining items marked **[ADD]**. Everything below about the project is accurate to what is in the repository; do not add claims you cannot defend in an interview (for example, do not describe the data as real company data, it is synthetic).
 
## 1. CV: project entry (paste under "Projects")
**Retail Performance Analytics: Duka Electronics (capstone)** | Python, pandas, SQL (SQLite), SciPy, Excel, Looker Studio | https://github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi
- Cleaned and audited 26,811 raw order lines across six data-quality dimensions; built a reusable cleaning function with a logged audit trail (525 duplicates, 6 impossible quantities and 3 date formats resolved; 315 returns flagged, not deleted).
- Wrote 17 SQL queries (JOINs, GROUP BY with HAVING, CTEs, window functions `LAG` and `RANK`) and cross-checked totals against pandas (KES 278.7M net revenue, 19.5% gross margin).
- Segmented 2,167 customers with RFM: 17% of customers (Champions) generate 61% of customer revenue; identified 230 high-value at-risk customers (KES 33.9M lifetime spend) for a win-back campaign worth about KES 3.5M revenue a year under a 20% scenario.
- Ran statistical tests (Mann-Whitney U, Welch t-test, Cohen's d, bootstrap CI) and reported effect sizes and limitations honestly, e.g. a Mombasa sales dip of about KES 1.7M (p < 0.001) versus a weaker Kisumu signal.
- Delivered an executive summary, 10-slide deck, interactive dashboard and a filterable Excel workbook. [Add after Demo Day: "Presented findings to a panel of instructors and industry guests."]
 
**Skills line:** Python (pandas, NumPy, SciPy, matplotlib, seaborn) | SQL | data cleaning | EDA | statistics | RFM segmentation | data visualisation and storytelling | Git/GitHub | Excel | Looker Studio
 
**CV tips:** one page for a junior role; put Projects above older, unrelated work; start bullets with verbs; keep numbers (they make claims checkable); use the same wording as the job advert's keywords (SQL, Python, dashboards, stakeholder reporting).
 
## 2. LinkedIn
 
**Headline options**
1. Aspiring Data Analyst | Python, SQL, Statistics | Retail and customer analytics
2. Junior Data Analyst | Turning raw sales data into decisions | Python - SQL - Looker Studio
 
**About (first-person, about 120 words)**
> I turn messy data into clear decisions. I recently completed an end-to-end retail analytics capstone: auditing and cleaning 26,000+ sales records, answering business questions with SQL, segmenting customers with RFM, testing ideas with statistics, and communicating recommendations through a report, slides and dashboard. One finding I enjoyed: 17% of customers brought 61% of revenue, while 230 valuable customers had quietly stopped buying, a win-back list a retailer could act on straight away. I care about reproducible work, honest limitations and explaining results in plain language. Tools: Python, pandas, SQL, SciPy, Excel, Looker Studio, Git. I am based in Johannesburg, South Africa, and I am looking for a junior data analyst role in retail, e-commerce or consumer business, where I can turn data into practical decisions. The project uses a Kenyan retail setting (KES), but the methods transfer directly to South African retail data. Open to roles in Johannesburg and remote work.
 
**Featured section:** repo link, dashboard link, `reports/slides.pdf`, `reports/executive_summary.pdf`.
 
**Skills to add (pin the top 3):** Data Analysis, SQL, Python. Then pandas, Data Cleaning, Data Visualization, Statistics, Looker Studio, Excel, Git.
 
**Post to announce it (edit freely)**
> Capstone done. I analysed a retailer's 23 months of sales (synthetic data) from raw files to recommendations. Biggest lessons: (1) revenue is not profit, Laptops were 28% of revenue but only 12.6% margin, accessories 7% of revenue but 18% of profit; (2) always report effect size next to the p-value; (3) say what your data can't prove. Repo: https://github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi | Dashboard: https://datastudio.google.com/reporting/d6009f5d-b056-4393-bfd9-9810502ae9bf. #DataAnalytics #Python #SQL
 
## 3. Portfolio / GitHub profile
**Repo "About" box (one line):** End-to-end retail analytics: Python, SQL, statistics, RFM, dashboard. Duka Electronics capstone.
**Topics to add on GitHub:** `data-analysis`, `python`, `pandas`, `sql`, `sqlite`, `rfm-analysis`, `eda`, `retail-analytics`, `portfolio-project`.
**Pin** this repository on your GitHub profile. Add a profile README with a 3-line intro and a link to the project.
 
**Portfolio card (for a website):** *Retail Performance Analytics.* Question: where should a retailer aim its next promotion? Answer: target 230 at-risk high-value customers and attach high-margin accessories instead of blanket discounts. Stack: Python, SQL, SciPy, Looker Studio. [Repo](https://github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi) [Dashboard](https://datastudio.google.com/reporting/d6009f5d-b056-4393-bfd9-9810502ae9bf) [Slides: reports/slides.pdf in the repo]
 
## 4. Interview story (STAR, 90 seconds)
- **Situation:** A retailer had 23 months of sales data and a promotion budget to spend, with no analysis.
- **Task:** Tell the Head of Retail Operations where to aim the money.
- **Action:** Audited and cleaned the data with a reusable pipeline, queried it in SQL, segmented customers by RFM, tested differences statistically, and built a dashboard and executive summary.
- **Result:** Found that profit and customer value are concentrated: Accessories earn 18% of profit from 7% of revenue, and 230 high-value customers have gone quiet. Recommended targeted bundles and a win-back call list (about KES 3.5M revenue a year in a 20% scenario) instead of blanket discounts, and was honest that the data is synthetic and the numbers are scenarios.
 
**Questions to be ready for:** see the Q&A table in `docs/03_presentation_script.md`. Also: "Tell me about a mistake." A true example from this project's build: the SQL headline query and the dashboard first used two different definitions of average order value (returns included vs excluded), and one dashboard export double-counted orders that contained several categories. Both were caught by cross-checking totals, fixed, and the definition documented. Use this only if you can explain the check you ran and the fix, since an interviewer will ask.
 
## 5. Job-search checklist
- [ ] CV updated (1 page) and saved as `Buhle-Nkosi-CV.pdf`
- [ ] LinkedIn headline, About, Featured and Skills updated; profile photo and custom URL
- [ ] GitHub repo public, pinned, with About text and topics
- [ ] Dashboard link opens in a private window
- [ ] 5 tailored applications this week (junior analyst, data assistant, BI trainee, reporting analyst)
- [ ] Practise the 90-second story and the three live-code explanations out loud
