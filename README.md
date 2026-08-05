Cloudly — SaaS Product Analytics Dashboard
Overview
This project demonstrates a complete SaaS analytics dashboard built in Power BI for a fictional company called Cloudly.
It tracks the four pillars every SaaS business cares about:

💰 Revenue (MRR) — Monthly Recurring Revenue trends and growth

🔁 Retention (Churn) — Customer turnover and plan-level risk

📈 Engagement (DAU/MAU) — Product usage and stickiness

👥 Cohort Behavior — Long-term retention by signup month

The dataset was generated in Python, modeled in Power BI, and analyzed using DAX to simulate real SaaS dynamics.
1. Dataset — Tables and Purpose
2. | File | Grain (1 row = …) | Purpose |
| --- | --- | --- |
| ``dim_date.csv`` | 1 calendar day | Powers all time intelligence (MTD, YoY, trends) |
| ``dim_users.csv`` | 1 customer | Country, acquisition channel, signup date |
| ``dim_plans.csv`` | 1 pricing tier | Free / Starter / Pro / Enterprise + price |
| ``fact_subscriptions.csv`` | 1 subscription period | Tracks starts, upgrades, downgrades, churns — enables MRR & churn |
| ``fact_events.csv`` | 1 product usage event | Logins, feature usage, exports, support tickets — powers DAU/MAU |
This is a star schema: two fact tables (subscriptions, events) surrounded by dimension tables (date, users, plans).
2. Data Model (Relationships)
3. | From | To | Type |
| --- | --- | --- |
| ``fact_subscriptions[UserID]`` → ``dim_users[UserID]`` | Many-to-one |
| ``fact_subscriptions[PlanID]`` → ``dim_plans[PlanID]`` | Many-to-one |
| ``fact_subscriptions[StartDate]`` → ``dim_date[Date]`` | Many-to-one |
| ``fact_events[UserID]`` → ``dim_users[UserID]`` | Many-to-one |
| ``fact_events[EventDate]`` → ``dim_date[Date]`` | Many-to-one |
This structure ensures accurate calculations when slicing by time, plan, or user attributes.
3. Key DAX Measures
Current MRR (Point in Time) → sums active subscriptions for the selected date

Active Subscriptions → counts subscriptions where date falls between StartDate and EndDate

Churn Rate → % of customers who canceled in the selected period

DAU / MAU / Stickiness Ratio → engagement health metrics

MRR Growth % → compares current vs. prior month revenue

Cohort Retention % → advanced DAX stripping/rebuilding filter context
4. Report Pages
Page 1 — Executive Overview

KPIs: Total MRR, Active Subs, Churn Rate, MRR Growth %

Line chart: MRR trend over time

Bar chart: New Customers by Acquisition Channel

Page 2 — Revenue Breakdown

Stacked column: MRR by PlanName over time

Table: Churn Rate by PlanName

Page 3 — Engagement

Line chart: DAU vs. MAU

Card: Stickiness Ratio

Bar chart: EventType distribution

Page 4 — Cohort Retention

Matrix: signup month vs. months active, showing % retained
5. Insights
MRR grew steadily to $106K over 3 years

Enterprise plan had the highest churn (~19%) — a surprising risk

Stickiness Ratio = 13.39%, below the healthy SaaS benchmark (~20%)

Cohort heatmap reveals gradual retention decay — typical for subscription models
6. Repository Structure
saas-analytics-dashboard/
├── data/
│   ├── dim_date.csv
│   ├── dim_users.csv
│   ├── dim_plans.csv
│   ├── fact_subscriptions.csv
│   ├── fact_events.csv
├── generate_saas_data.py
├── SaaS_Dashboard.pbix
├── screenshots/
│   ├── executive_overview.png
│   ├── revenue_breakdown.png
│   ├── engagement.png
│   ├── cohort_retention.png
│   └── data_model.png
└── README.md
7. How to Use
Clone the repo

Open SaaS_Dashboard.pbix in Power BI Desktop

Explore each page and filter by date or plan tier

Author
Qaisar Khan  
Data Analyst | Power BI | Python | SaaS Analytics
📍 Karachi, Pakistan
