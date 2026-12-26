import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/cleaned/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

assignment_time = assignments["assigned_at"].min()

print("Assignment start:", assignment_time)
print("Assignment timestamps unique:",
      assignments["assigned_at"].nunique())

# Retain night orders after assignment
night = orders[
    (orders["created_at_ist"] >= assignment_time) &
    (orders["created_at_ist"].dt.hour.isin([0, 1, 2, 3]))
].copy()

data = night.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

data["week"] = (
    (data["created_at_ist"] - assignment_time).dt.days // 7 + 1
)

# Create a complete customer-week panel, including zero-order users
customers = assignments[["customer_id", "experiment_group"]].copy()

weeks = pd.DataFrame({"week": range(1, 9)})

panel = customers.merge(weeks, how="cross")

weekly_counts = (
    data.groupby(["customer_id", "week"])
    .size()
    .rename("orders")
    .reset_index()
)

panel = panel.merge(
    weekly_counts,
    on=["customer_id", "week"],
    how="left"
)

panel["orders"] = panel["orders"].fillna(0)

print("\n===== WEEKLY EXPERIMENT RESULTS =====")

for week in range(1, 9):
    current = panel[panel["week"] == week]

    control = current.loc[
        current["experiment_group"] == "control", "orders"
    ].to_numpy()

    treatment = current.loc[
        current["experiment_group"] == "free_delivery", "orders"
    ].to_numpy()

    control_mean = control.mean()
    treatment_mean = treatment.mean()

    lift = (treatment_mean / control_mean - 1) * 100

    test = stats.ttest_ind(
        treatment, control, equal_var=False
    )

    print(
        f"Week {week}: "
        f"Control={control_mean:.4f}, "
        f"Treatment={treatment_mean:.4f}, "
        f"Lift={lift:.2f}%, "
        f"p-value={test.pvalue:.6g}"
    )

print("\n===== OBSERVATION PERIOD VALIDATION =====")

for week in range(1, 9):
    start = assignment_time + pd.Timedelta(days=7 * (week - 1))
    end = start + pd.Timedelta(days=7)

    observed = data[
        (data["created_at_ist"] >= start) &
        (data["created_at_ist"] < end)
    ]

    print(
        f"Week {week}: {start} to {end} | "
        f"Orders observed: {len(observed)}"
    )

print("\nLatest delivered order:", orders["created_at_ist"].max())
