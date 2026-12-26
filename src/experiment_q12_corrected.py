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

# Keep only orders placed after customer assignment
data = data[data["created_at_ist"] >= data["assigned_at"]]

# Count orders for every assigned customer, including zero-order users
user_orders = (
    data.groupby("customer_id")
    .size()
    .rename("night_orders")
)

result = assignments.set_index("customer_id").join(user_orders)
result["night_orders"] = result["night_orders"].fillna(0)

print("===== CORRECTED Q12: ITT ANALYSIS =====")

summary = result.groupby("experiment_group").agg(
    assigned_users=("night_orders", "size"),
    users_with_night_orders=("night_orders", lambda x: (x > 0).sum()),
    total_night_orders=("night_orders", "sum"),
    avg_orders_per_assigned_user=("night_orders", "mean"),
    conversion_rate=("night_orders", lambda x: (x > 0).mean())
)

print(summary)

control = summary.loc["control", "avg_orders_per_assigned_user"]
treatment = summary.loc["free_delivery", "avg_orders_per_assigned_user"]

lift = ((treatment / control) - 1) * 100

print("\nRelative lift:", round(lift, 2), "%")
print("Total assigned users:", len(result))
print("Total post-assignment night orders:", int(result["night_orders"].sum()))
print("Zero-order assigned users:", int((result["night_orders"] == 0).sum()))
