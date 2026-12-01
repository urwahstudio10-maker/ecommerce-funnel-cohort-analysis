# 🛍️ E-commerce Funnel, Cohort Retention & A/B Test Analysis

**An online store is getting traffic but not enough sales. Where are shoppers dropping off, does the new one-page checkout actually work, and are customers coming back?**

This project combines three core product and marketing analytics techniques on one dataset:

1. **Funnel analysis**: 40,000 sessions from visit to purchase, by channel and device
2. **A/B test**: statistical significance testing of a checkout redesign
3. **Cohort retention**: 12 monthly customer cohorts tracked over time

> The data is **synthetic** and was generated with realistic behaviour. See `src/generate_data.py`.

## Key results

| Metric | Value |
|---|---|
| Visit → purchase conversion | **5.78%** |
| Biggest drop-off | Product view → add to cart (**only 29.6%** continue) |
| Best channel | Email: **14.2%** conversion, 7× Paid Social (1.99%) |
| Mobile vs desktop conversion | 4.1% vs 9.9% |
| One-page checkout lift | **+17.2% relative** (+9.2 pts), p < 0.001 |
| Orders from repeat customers | 44.5% |

## 📊 Power BI dashboard

![Power BI dashboard](powerbi/ecommerce_dashboard.png)

An interactive Power BI report with KPI cards, a funnel visual, conversion by channel and device, the A/B test result, and channel and device slicers. The `.pbix` file, DAX measures and notes are in [`powerbi/`](powerbi/).

## 1. Funnel analysis

![Funnel](images/funnel.png)

| Step | Sessions | Step conversion |
|---|---|---|
| Visit | 40,000 | — |
| Product view | 23,883 | 59.7% |
| Add to cart | 7,062 | **29.6%** ⚠️ |
| Checkout | 3,979 | 56.3% |
| Purchase | 2,314 | 58.2% |

**Findings**
- **Product pages are the biggest leak.** 16,800 sessions viewed a product and left without adding to cart.
- **Mobile is 68% of traffic but converts at less than half the desktop rate** (4.1% vs 9.9%), with 73% cart abandonment.
- **Paid Social brings 30% of traffic but only about 10% of purchases**, and 82% of its carts are abandoned. **Email** converts best at 14.2%.

## 2. A/B test: one-page checkout

![A/B test](images/ab_test.png)

| Variant | Checkouts | Purchases | Conversion |
|---|---|---|---|
| A: current checkout | 1,965 | 1,051 | 53.5% |
| B: one-page checkout | 2,014 | 1,263 | **62.7%** |

- **Two-proportion z-test:** z = 5.90, p < 0.001
- **95% confidence interval for the lift:** +6.2 to +12.3 percentage points
- **Decision: ship variant B.** The lift is statistically significant, and even the bottom of the confidence interval is a meaningful gain.

## 3. Cohort retention

![Cohort retention](images/cohort_retention.png)

- About **20%** of new customers buy again in their second month. Retention then decays slowly to about 10% by month 9–11.
- Cohorts acquired after the July loyalty launch show slightly higher month-1 retention (**20.9% vs 19.3%**). The effect is encouraging, but more months of data are needed to confirm it.
- Repeat purchases already make up **44.5% of all orders**, which shows the value of retention spend.

## Recommendations

1. **Fix product pages first.** Test better images, reviews and delivery-time info, because that's where most shoppers are lost.
2. **Roll out the one-page checkout to 100% of traffic.**
3. **Audit the mobile experience.** Page speed and mobile checkout UX are the next-biggest opportunity.
4. **Shift budget from Paid Social towards Email and retargeting.** Also review Paid Social targeting.
5. **Run a win-back email at month 2–3**, when retention starts to decline.

## Project structure

```
├── data/
│   ├── sessions.csv   # 40,000 sessions: channel, device, A/B variant, furthest step
│   └── orders.csv     # 22,000 orders for cohort analysis
├── results/           # funnel, conversion-by-segment, A/B test and cohort tables (CSV)
├── images/            # charts
├── powerbi/           # Power BI dashboard (.pbix), datasets, DAX, screenshot
└── src/
    ├── generate_data.py
    └── analysis.py    # funnel, z-test with CI, cohort retention heatmap
```

## How to run

```bash
pip install pandas numpy matplotlib scipy
python src/generate_data.py
python src/analysis.py
```

## Tools

Python · pandas · NumPy · SciPy (hypothesis testing) · Matplotlib · Power BI (DAX)

---
👤 **Urwah Altaf**, Data Analyst · [LinkedIn](https://www.linkedin.com/in/urwah-altaf)
