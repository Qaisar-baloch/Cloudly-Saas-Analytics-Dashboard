# Cloudly — SaaS Product Analytics Dashboard

## Explore Cloudly revenue and export filtered snapshots

Open `index.html` locally for a Power BI–independent demo. Filter monthly recurring revenue, active accounts and revenue per account by plan and period, then export CSV. The included snapshot uses the synthetic generator, not the original Power BI measures. Start dates are inclusive, end dates exclusive except at the dataset cutoff. Same-day transitions keep the latest subscription per user. Free accounts count toward the overall denominator. To refresh with pandas and NumPy installed, run `python generate_saas_data.py` then `python build_snapshot.py`. Raw generated files go in `generated/` so existing report data stays untouched.

Regenerated 8,543 subscription records and 36 month-end summaries. `node test-dashboard.cjs` passed plan totals, periods and weighted averages. Browser rendering and CSV downloads still need manual verification.


A complete SaaS analytics dashboard built in Power BI for a fictional company, **Cloudly**. It tracks the four pillars every SaaS business lives or dies by: revenue, retention, engagement, and cohort behavior — modeled on a realistic, self-generated dataset rather than a pre-cleaned Kaggle sample.

## What it tracks

| Pillar | Question it answers |
|---|---|
| 💰 **Revenue (MRR)** | Is Monthly Recurring Revenue growing, and where is it coming from? |
| 🔁 **Retention (Churn)** | Which customers and plans are at risk of leaving? |
| 📈 **Engagement (DAU/MAU)** | Are users actually sticking around and using the product? |
| 👥 **Cohort Behavior** | How does retention decay over time for each signup cohort? |

The dataset was **generated in Python** (`generate_saas_data.py`), modeled in Power BI using a proper star schema, and analyzed with DAX to simulate realistic SaaS dynamics — including upgrades, downgrades, churn, and usage events.

## 1. Dataset — Tables & Purpose

| File | Grain (1 row = …) | Purpose |
|---|---|---|
| `dim_date.csv` | 1 calendar day | Powers all time intelligence (MTD, YoY, trends) |
| `dim_users.csv` | 1 customer | Country, acquisition channel, signup date |
| `dim_plans.csv` | 1 pricing tier | Free / Starter / Pro / Enterprise + price |
| `fact_subscriptions.csv` | 1 subscription period | Tracks starts, upgrades, downgrades, churns — enables MRR & churn |
| `fact_events.csv` | 1 product usage event | Logins, feature usage, exports, support tickets — powers DAU/MAU |

This is a **star schema**: two fact tables (subscriptions, events) surrounded by dimension tables (date, users, plans).

## 2. Data Model (Relationships)

| From | To | Type |
|---|---|---|
| `fact_subscriptions[UserID]` | `dim_users[UserID]` | Many-to-one |
| `fact_subscriptions[PlanID]` | `dim_plans[PlanID]` | Many-to-one |
| `fact_subscriptions[StartDate]` | `dim_date[Date]` | Many-to-one |
| `fact_events[UserID]` | `dim_users[UserID]` | Many-to-one |
| `fact_events[EventDate]` | `dim_date[Date]` | Many-to-one |

This structure keeps calculations accurate when slicing by time, plan, or user attributes.

## 3. Key DAX Measures

- **`Current MRR`** — point-in-time sum of active subscriptions for the selected date
- **`Active Subscriptions`** — counts subscriptions where the date falls between `StartDate` and `EndDate`
- **`Churn Rate`** — % of customers who canceled in the selected period
- **`DAU` / `MAU` / `Stickiness Ratio`** — engagement health metrics
- **`MRR Growth %`** — compares current vs. prior month revenue
- **`Cohort Retention %`** — advanced DAX using filter-context stripping/rebuilding to track retention by signup cohort

## 4. Report Pages

**Page 1 — Executive Overview**
![Executive Overview](screenshots/executive_overview.jpg)
KPIs (Total MRR, Active Subs, Churn Rate, MRR Growth %) · MRR trend line chart · New Customers by Acquisition Channel

**Page 2 — Revenue Breakdown**
![Revenue Breakdown](screenshots/revenue_breakdown.jpg)
Stacked column: MRR by Plan Name over time · Table: Churn Rate by Plan Name

**Page 3 — Engagement**
![Engagement](screenshots/engagement.jpg)
DAU vs. MAU line chart · Stickiness Ratio card · Event Type distribution

**Page 4 — Cohort Retention**
![Cohort Retention](screenshots/cohort_retention.jpg)
Matrix: signup month × months active, showing % retained

## 5. Insights

- MRR grew steadily to **$106K** over 3 years
- **Enterprise plan had the highest churn (~19%)** — a surprising risk worth flagging, since Enterprise customers are usually assumed to be the "stickiest"
- **Stickiness Ratio = 13.39%**, below the healthy SaaS benchmark (~20%) — signals an engagement gap worth investigating
- Cohort heatmap reveals gradual retention decay — typical for subscription models, but the rate of decay highlights where onboarding or engagement efforts would have the most impact

## 6. Repository Structure

```
saas-analytics-dashboard/
├── data/
│   ├── dim_date.csv
│   ├── dim_users.csv
│   ├── dim_plans.csv
│   ├── fact_subscriptions.csv
│   └── fact_events.csv
├── generate_saas_data.py       # Python script that generates the synthetic dataset
├── SaaS_Dashboard.pbix         # The Power BI report
├── screenshots/
│   ├── executive_overview.jpg
│   ├── revenue_breakdown.jpg
│   ├── engagement.jpg
│   └── cohort_retention.jpg
└── README.md
```

## 7. How to Use

1. Clone the repo
2. Open `SaaS_Dashboard.pbix` in **Power BI Desktop**
3. Explore each page and filter by date or plan tier
4. (Optional) Run `generate_saas_data.py` to regenerate the dataset with different parameters (customer count, churn rate, time range, etc.)

## Author

**Qaisar Khan**

Data Analyst | Python, SQL, Power BI | Data Science Student | Electronics & Embedded Systems Background | Turning Data into Decisions
