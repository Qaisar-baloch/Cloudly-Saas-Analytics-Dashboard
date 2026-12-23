"""Generate monthly plan aggregates for the offline viewer."""
import json
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
data = root / "generated"
plans = pd.read_csv(data / "dim_plans.csv").set_index("PlanID").PlanName
subs = pd.read_csv(data / "fact_subscriptions.csv", parse_dates=["StartDate", "EndDate"])
dates = pd.read_csv(data / "dim_date.csv", parse_dates=["Date"]).Date
snapshot = []
for day in pd.date_range(dates.min(), dates.max(), freq=pd.offsets.MonthEnd()):
    # A renewal starts on the prior row's EndDate. Final records are censored.
    active = subs[(subs.StartDate <= day) & ((subs.EndDate > day) |
                  ((day == dates.max()) & (subs.EndDate == day)))]
    active = active.sort_values("SubscriptionID").drop_duplicates("UserID", keep="last")
    for plan, name in plans.items():
        cohort = active[active.PlanID == plan]
        snapshot.append([day.strftime("%Y-%m"), name, len(cohort), float(cohort.MRR.sum())])
(root / "snapshot.js").write_text("const snapshot = " + json.dumps(snapshot, indent=None) + ";\n")
