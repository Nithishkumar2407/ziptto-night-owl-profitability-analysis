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

check = night.merge(
    assignments[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

check["before_assignment"] = (
    check["created_at_ist"] < check["assigned_at"]
)

print("Total night orders:", len(night))
print("Night orders from assigned customers:", len(check))
print("Orders before assignment:", check["before_assignment"].sum())
print("Orders after assignment:", (~check["before_assignment"]).sum())

print("\nOrders before assignment by group:")
print(
    check[check["before_assignment"]]
    ["experiment_group"].value_counts()
)

print("\nOrders after assignment by group:")
print(
    check[~check["before_assignment"]]
    ["experiment_group"].value_counts()
)
