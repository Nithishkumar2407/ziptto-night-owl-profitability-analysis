import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/cleaned/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")
costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")

night = orders[
    (orders["created_at_ist"] >= launch) &
    (orders["created_at_ist"].dt.hour.isin([0, 1, 2, 3]))
].copy()

data = night.merge(
    assignments[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

data = data[data["created_at_ist"] >= data["assigned_at"]].copy()

costs.columns = costs.columns.str.strip()
hour_col = next(c for c in costs.columns if "hour" in c.lower())
cost_col = next(c for c in costs.columns if "cost" in c.lower())

costs[hour_col] = pd.to_numeric(costs[hour_col])
costs[cost_col] = pd.to_numeric(costs[cost_col])

data["hour"] = data["created_at_ist"].dt.hour

data = data.merge(
    costs[[hour_col, cost_col]],
    left_on="hour",
    right_on=hour_col,
    how="left"
)

print("Missing rider costs:", data[cost_col].isna().sum())

data["net_revenue"] = (
    0.22 * (data["gmv"] - data["discount"])
    + data["delivery_fee"]
)

data["packaging_cost"] = 7.0
data["rider_cost"] = data[cost_col]

data["variable_contribution"] = (
    data["net_revenue"]
    - data["rider_cost"]
    - data["packaging_cost"]
)

print("\n===== COST BREAKDOWN BY GROUP =====")
print(
    data.groupby("experiment_group").agg(
        orders=("order_id", "count"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_contribution=("variable_contribution", "sum")
    ).round(2)
)

# Include all assigned customers, including zero-order customers
user_contribution = (
    data.groupby("customer_id")["variable_contribution"].sum()
)

result = assignments.set_index("customer_id").join(
    user_contribution.rename("contribution")
)

result["contribution"] = result["contribution"].fillna(0)

control = result.loc[
    result["experiment_group"] == "control", "contribution"
].to_numpy()

treatment = result.loc[
    result["experiment_group"] == "free_delivery", "contribution"
].to_numpy()

test = stats.ttest_ind(treatment, control, equal_var=False)

difference = treatment.mean() - control.mean()

se = np.sqrt(
    treatment.var(ddof=1) / len(treatment)
    + control.var(ddof=1) / len(control)
)

df = (
    (treatment.var(ddof=1) / len(treatment)
     + control.var(ddof=1) / len(control)) ** 2
    /
    (
        (treatment.var(ddof=1) / len(treatment)) ** 2 / (len(treatment) - 1)
        +
        (control.var(ddof=1) / len(control)) ** 2 / (len(control) - 1)
    )
)

critical = stats.t.ppf(0.975, df)

print("\n===== CONTRIBUTION PER ASSIGNED USER =====")
print("Control:", round(control.mean(), 2))
print("Free delivery:", round(treatment.mean(), 2))
print("Difference:", round(difference, 2))
print("95% CI:", round(difference - critical * se, 2),
      "to", round(difference + critical * se, 2))
print("Welch p-value:", test.pvalue)
