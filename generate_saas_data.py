"""
SaaS Product Analytics — Synthetic Data Generator
===================================================
Generates a realistic star-schema dataset for a fictional SaaS company
("Cloudly") for use in a Power BI portfolio project.

Produces 5 CSV files:
  - dim_date.csv
  - dim_users.csv
  - dim_plans.csv
  - fact_subscriptions.csv
  - fact_events.csv

Run: python3 generate_saas_data.py
"""

import numpy as np
import pandas as pd
import random
from datetime import date, timedelta

random.seed(42)
np.random.seed(42)

from pathlib import Path
OUTPUT_DIR = Path(__file__).resolve().parent / "generated"
import os
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -----------------------------------------------------------------------
# 1. DIM_DATE — calendar table, required by every Power BI time-intel measure
# -----------------------------------------------------------------------
start_date = date(2023, 1, 1)
end_date = date(2025, 12, 31)
dates = pd.date_range(start_date, end_date, freq="D")

dim_date = pd.DataFrame({"Date": dates})
dim_date["DateKey"] = dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
dim_date["Year"] = dim_date["Date"].dt.year
dim_date["Month"] = dim_date["Date"].dt.month
dim_date["MonthName"] = dim_date["Date"].dt.strftime("%b")
dim_date["MonthYear"] = dim_date["Date"].dt.strftime("%b %Y")
dim_date["Quarter"] = "Q" + dim_date["Date"].dt.quarter.astype(str)
dim_date["YearQuarter"] = dim_date["Year"].astype(str) + "-" + dim_date["Quarter"]
dim_date["DayOfWeek"] = dim_date["Date"].dt.day_name()
dim_date["IsWeekend"] = dim_date["Date"].dt.dayofweek >= 5
dim_date = dim_date[["DateKey", "Date", "Year", "Month", "MonthName",
                      "MonthYear", "Quarter", "YearQuarter", "DayOfWeek", "IsWeekend"]]

# -----------------------------------------------------------------------
# 2. DIM_PLANS — subscription tiers
# -----------------------------------------------------------------------
dim_plans = pd.DataFrame({
    "PlanID": [1, 2, 3, 4],
    "PlanName": ["Free", "Starter", "Pro", "Enterprise"],
    "MonthlyPrice": [0, 15, 49, 199],
    "Tier": ["Free", "Paid", "Paid", "Paid"]
})

# -----------------------------------------------------------------------
# 3. DIM_USERS — customers
# -----------------------------------------------------------------------
N_USERS = 3000

first_names = ["Alex","Sam","Jordan","Taylor","Morgan","Casey","Riley","Jamie","Cameron",
               "Avery","Quinn","Reese","Dana","Skyler","Rowan","Emerson","Hayden","Peyton",
               "Sasha","Charlie","Blair","Devon","Elliot","Frankie","Harper","Kendall","Logan",
               "Micah","Noel","Parker"]
last_names = ["Khan","Smith","Garcia","Chen","Patel","Kim","Rossi","Novak","Silva","Muller",
              "Andersen","Dubois","Ivanov","Nguyen","Costa","Fischer","Haddad","Kowalski",
              "Larsen","Moreau","Osei","Petrov","Reyes","Sato","Tanaka","Ueda","Varga","Weiss",
              "Yilmaz","Zhang"]

countries = ["United States","United Kingdom","Germany","India","Brazil","Canada",
             "Australia","France","Pakistan","Netherlands","Spain","Japan"]
country_weights = [0.30,0.10,0.09,0.10,0.06,0.06,0.05,0.05,0.05,0.05,0.05,0.04]

channels = ["Organic Search","Paid Ads","Referral","Social Media","Content Marketing","Direct"]
channel_weights = [0.28,0.22,0.15,0.15,0.12,0.08]

def random_signup_date():
    # weighted so the company shows growth over time (more signups later)
    days_range = (end_date - start_date).days
    skewed = int(np.random.beta(2, 1.3) * days_range)  # skews toward later dates
    return start_date + timedelta(days=skewed)

users = []
for uid in range(1, N_USERS + 1):
    fn, ln = random.choice(first_names), random.choice(last_names)
    signup = random_signup_date()
    users.append({
        "UserID": uid,
        "UserName": f"{fn} {ln}",
        "Country": np.random.choice(countries, p=country_weights),
        "AcquisitionChannel": np.random.choice(channels, p=channel_weights),
        "SignupDate": signup
    })

dim_users = pd.DataFrame(users)

# -----------------------------------------------------------------------
# 4. FACT_SUBSCRIPTIONS — one row per subscription period change
#    (captures plan, MRR, start/end -> enables churn & MRR waterfall)
# -----------------------------------------------------------------------
sub_rows = []
sub_id = 1

for _, u in dim_users.iterrows():
    uid = u["UserID"]
    signup = u["SignupDate"]

    # Everyone starts on Free or a paid plan
    plan_id = np.random.choice([1, 2, 3, 4], p=[0.35, 0.35, 0.22, 0.08])
    current_start = signup
    months_active = 0
    max_months = (end_date.year - signup.year) * 12 + (end_date.month - signup.month)

    still_active = True
    while still_active and months_active <= max_months:
        plan_row = dim_plans[dim_plans.PlanID == plan_id].iloc[0]

        # duration on this plan before upgrade/downgrade/churn (in months)
        duration = np.random.choice([1,2,3,4,6,9,12], p=[0.18,0.15,0.13,0.12,0.14,0.13,0.15])
        duration = min(duration, max_months - months_active + 1)
        if duration <= 0:
            break

        period_end_month = months_active + duration
        current_end = signup + pd.DateOffset(months=period_end_month)
        current_end = current_end.date() if hasattr(current_end, "date") else current_end
        if current_end > end_date:
            current_end = end_date
            still_active_after = True
        else:
            still_active_after = False

        sub_rows.append({
            "SubscriptionID": sub_id,
            "UserID": uid,
            "PlanID": int(plan_id),
            "StartDate": current_start,
            "EndDate": current_end,
            "MRR": float(plan_row["MonthlyPrice"])
        })
        sub_id += 1
        months_active = period_end_month
        current_start = current_end

        if still_active_after:
            still_active = False
            continue

        # Decide what happens next: churn, downgrade, upgrade, stay(handled by loop continuing on same plan implicitly not needed since new row created)
        event = np.random.choice(
            ["churn", "downgrade", "upgrade", "renew"],
            p=[0.12, 0.10, 0.18, 0.60]
        )
        if event == "churn":
            still_active = False
        elif event == "downgrade" and plan_id > 1:
            plan_id = plan_id - 1
        elif event == "upgrade" and plan_id < 4:
            plan_id = plan_id + 1
        # else renew: keep same plan_id, loop continues

fact_subscriptions = pd.DataFrame(sub_rows)

# -----------------------------------------------------------------------
# 5. FACT_EVENTS — product usage events (logins, feature use, support tickets)
# -----------------------------------------------------------------------
event_types = ["Login", "Feature_Used", "Support_Ticket", "Export_Report", "Invite_TeamMember"]
event_weights = [0.55, 0.25, 0.05, 0.10, 0.05]

event_rows = []
event_id = 1
for _, row in fact_subscriptions.iterrows():
    uid = row["UserID"]
    s, e = row["StartDate"], row["EndDate"]
    active_days = (e - s).days
    if active_days <= 0:
        continue
    # engagement intensity varies by plan (paid users engage more)
    n_events = int(np.random.poisson(lam=max(active_days * 0.15, 1)))
    n_events = min(n_events, 400)  # cap for dataset size sanity
    for _ in range(n_events):
        offset = random.randint(0, active_days)
        ev_date = s + timedelta(days=offset)
        event_rows.append({
            "EventID": event_id,
            "UserID": uid,
            "EventDate": ev_date,
            "EventType": np.random.choice(event_types, p=event_weights)
        })
        event_id += 1

fact_events = pd.DataFrame(event_rows)

# -----------------------------------------------------------------------
# Save all files
# -----------------------------------------------------------------------
dim_date.to_csv(f"{OUTPUT_DIR}/dim_date.csv", index=False)
dim_users.to_csv(f"{OUTPUT_DIR}/dim_users.csv", index=False)
dim_plans.to_csv(f"{OUTPUT_DIR}/dim_plans.csv", index=False)
fact_subscriptions.to_csv(f"{OUTPUT_DIR}/fact_subscriptions.csv", index=False)
fact_events.to_csv(f"{OUTPUT_DIR}/fact_events.csv", index=False)

print("Generated files:")
print(f"  dim_date.csv            -> {len(dim_date):,} rows")
print(f"  dim_users.csv            -> {len(dim_users):,} rows")
print(f"  dim_plans.csv            -> {len(dim_plans):,} rows")
print(f"  fact_subscriptions.csv   -> {len(fact_subscriptions):,} rows")
print(f"  fact_events.csv          -> {len(fact_events):,} rows")

