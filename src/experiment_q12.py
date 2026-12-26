import pandas as pd

orders = pd.read_csv("data/cleaned/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

night_orders = orders[
    (orders["created_at_ist"] >= launch) &
    (orders["created_at_ist"].dt.hour.isin([0, 1, 2, 3]))
].copy()

print("===== EXPERIMENT DATA VALIDATION =====")
print("Assigned users:", len(assignments))
print("Unique assigned users:", assignments["customer_id"].nunique())
print("Experiment groups:")
print(assignments["experiment_group"].value_counts().to_string())
print("Duplicate assignment rows:", assignments["customer_id"].duplicated().sum())

print("\nNight orders since launch:", len(night_orders))
print("Unique customers with night orders:", night_orders["customer_id"].nunique())

# Count night orders for every assigned customer.
# Customers with zero orders remain included.
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .rename("night_orders")
)

experiment = assignments.merge(
    customer_orders,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

experiment["night_orders"] = experiment["night_orders"].fillna(0)

print("\n===== Q12: INTENT-TO-TREAT RESULTS =====")

for group in sorted(experiment["experiment_group"].unique()):
    part = experiment[experiment["experiment_group"] == group]

    print("\nGroup:", group)
    print("Assigned users:", len(part))
    print("Users with night orders:", (part["night_orders"] > 0).sum())
    print("Zero-order users:", (part["night_orders"] == 0).sum())
    print("Total night orders:", int(part["night_orders"].sum()))
    print("Night orders per assigned user:",
          round(part["night_orders"].mean(), 4))

