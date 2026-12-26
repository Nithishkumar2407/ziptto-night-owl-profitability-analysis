import pandas as pd

orders = pd.read_csv("data/cleaned/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")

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

data["week"] = (
    (data["created_at_ist"] - launch).dt.days // 7 + 1
)

weekly_orders = data.groupby(
    ["week", "experiment_group"]
).size().unstack(fill_value=0)

weekly_users = assignments.groupby(
    "experiment_group"
)["customer_id"].nunique()

weekly_rate = weekly_orders.div(weekly_users, axis=1)

weekly_rate["lift_percent"] = (
    (weekly_rate["free_delivery"] / weekly_rate["control"]) - 1
) * 100

print("===== WEEKLY EXPERIMENT TREND =====")
print(weekly_rate.round(4))

print("\nNumber of weeks:", len(weekly_rate))
