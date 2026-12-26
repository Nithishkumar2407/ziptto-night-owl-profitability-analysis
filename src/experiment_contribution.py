import pandas as pd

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
    costs,
    left_on="hour",
    right_on=hour_col,
    how="left"
)

data["net_revenue"] = (
    0.22 * (data["gmv"] - data["discount"])
    + data["delivery_fee"]
)

data["variable_contribution"] = (
    data["net_revenue"]
    - data[cost_col]
    - 7.0
)

summary = data.groupby("experiment_group").agg(
    orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    total_net_revenue=("net_revenue", "sum"),
    rider_cost=("variable_contribution", lambda x: 0),
    total_variable_contribution=("variable_contribution", "sum")
)

users = assignments.groupby("experiment_group")["customer_id"].nunique()

summary["assigned_users"] = users
summary["variable_contribution_per_assigned_user"] = (
    summary["total_variable_contribution"] / users
)

print("===== EXPERIMENT CONTRIBUTION ANALYSIS =====")
print(summary)
