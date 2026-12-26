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

data = data[data["created_at_ist"] >= data["assigned_at"]]

print("===== AOV AND REVENUE BY EXPERIMENT GROUP =====")

summary = data.groupby("experiment_group").agg(
    orders=("order_id", "count"),
    customers=("customer_id", "nunique"),
    total_gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean"),
    average_discount=("discount", "mean"),
    average_delivery_fee=("delivery_fee", "mean")
)

print(summary)

print("\nRevenue per assigned user:")
revenue = data.groupby("experiment_group")["gmv"].sum()
users = assignments.groupby("experiment_group")["customer_id"].nunique()

print((revenue / users).round(2))
