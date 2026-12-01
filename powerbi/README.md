# Power BI Dashboard: E-commerce Funnel & A/B Test

![E-commerce funnel dashboard](ecommerce_dashboard.png)

**File:** `ecommerce_funnel_dashboard.pbix` (open in Power BI Desktop)
**Data sources:** `sessions_pbi.csv` (40,000 sessions) and `funnel_pbi.csv` (funnel step totals), both loaded straight from this repo's raw GitHub URLs. `cohort_retention_pbi.csv` (long format) is also included for a cohort matrix.

## What's on the page

| Visual | Purpose |
|---|---|
| KPI cards | Sessions, purchases, conversion rate, cart abandonment, checkout → purchase % |
| Funnel | Visit → product view → add to cart → checkout → purchase |
| Conversion rate by channel | Email converts best and Paid Social worst |
| A/B test: checkout → purchase % by variant | One-page checkout (B) converts at 62.7%, against 53.5% for the current checkout (A) |
| Conversion rate by device | Desktop converts at more than double the mobile rate |
| Slicers: channel, device | Filter every visual |

## DAX

```DAX
Sessions               = COUNTROWS(sessions_pbi)
Purchases              = SUM(sessions_pbi[reached_purchase])
Conversion Rate        = DIVIDE([Purchases], [Sessions])
Cart Abandonment       = 1 - DIVIDE([Purchases], SUM(sessions_pbi[reached_add_to_cart]))
Checkout to Purchase % = DIVIDE([Purchases], SUM(sessions_pbi[reached_checkout]))
```

The statistical significance of the A/B result (z = 5.90, p < 0.001) is calculated in Python. See the main README.
