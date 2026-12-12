# Looker Studio Paste Sheet

Copy each block into the place named above it. Use with `docs/04_looker_studio_guide.md`.

---

## 1. Calculated fields (Resource -> Manage added data sources -> Edit -> + Add a field)

**Sales summary source: date field (create this FIRST)**
```
Field name:  Month
Formula:     PARSE_DATE("%Y%m%d", CAST(month_yyyymmdd AS TEXT))
Type:        Date (Year Month Day)

Fallback if that formula shows an error:
Formula:     TODATE(month_start, "%Y-%m-%d", "%Y%m%d")
```

**Sales summary source: margin**
```
Field name:  Gross margin %
Formula:     SUM(gross_profit) / SUM(net_revenue)
Type:        Percent
```

**Orders source (optional, Part G)**
```
Field name:  Revenue per order
Formula:     SUM(net_revenue) / SUM(orders)
Type:        Number
```

---

## 2. Report name
```
Duka Electronics Retail Performance Dashboard
```

## 3. Title text box (top of page, large bold)
```
Duka Electronics: Retail Performance Dashboard
```

## 4. Subtitle text box (small grey)
```
Jan 2025 - Nov 2026 | 8 branches | Net revenue in KES, returns netted off | Synthetic data | By Buhle Pearl Nkosi
```

---

## 5. Scorecard titles (type the title in each scorecard's text label)
```
Net revenue (KES)
Gross profit (KES)
Gross margin %
Order lines
```
Check values with no filters: 278,691,531 | 54,365,029 | 19.5% | 26,151

## 6. Chart titles (one text box above each chart)
```
Revenue grows about 13% a year, with a Nov-Dec festive peak
```
```
Nairobi CBD and Westlands bring 43% of revenue
```
```
Laptops, TV & Audio and Phones drive 77% of revenue
```
```
But profit tells a different story: Accessories earn a 49% margin, Laptops only 13%
```
```
Champions are 17% of customers but 61% of customer revenue (whole period)
```

## 7. Control labels
```
Branch   |   Category   |   Channel   |   Date range
```

---

## 8. "Key findings" text box (bottom of page)
```
KEY FINDINGS
1. Net revenue is KES 278.7M at a 19.5% gross margin; Jan-Nov revenue grew 12.8% year on year.
2. Revenue is not profit: Accessories are 7% of revenue but 18% of gross profit.
3. Mombasa lost share in Mar-Apr 2026 (about KES 1.7M below normal); Kisumu's dip in Jun-Jul 2026 is weaker and less certain.
4. 230 high-value customers have gone quiet (KES 33.9M lifetime spend): the best win-back list.
5. Recommendation: target win-back calls and accessory bundles instead of blanket discounts.
```

## 9. Footer note text box (small grey)
```
Data note: synthetic Duka Electronics data generated for this capstone (seed 42). Patterns illustrate the method and do not describe a real company. Source and ethics statement: github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi/blob/main/data/README.md
```

---

## 10. Colours (Style panel -> custom colour -> paste the hex code)
| Use | Hex |
|---|---|
| Main series (blue) | `#257DE0` |
| Highlight (orange): Accessories bar, At Risk bar | `#F47230` |
| Text | `#191919` |
| Secondary text | `#666666` |
| Gridlines | `#E6E6E6` |
| Background | `#FFFFFF` |

---

## 11. After sharing: lines to paste elsewhere

**README.md** (table row, replace the bold "PASTE YOUR LOOKER STUDIO LINK HERE" sentence):
```
| **Looker Studio dashboard (live link)** | https://lookerstudio.google.com/reporting/YOUR-LINK-HERE |
```

**LMS submission note** (if there is a comment box):
```
Repository: https://github.com/pearlnkosi306/plp-capstone-a-buhle-nkosi
Dashboard (Looker Studio): <paste link>
Slides: reports/slides.pdf in the repository
```
