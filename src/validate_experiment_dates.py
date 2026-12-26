import pandas as pd

assignments = pd.read_csv("data/raw/experiment_assignment.csv")

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"], errors="coerce", utc=True
).dt.tz_convert("Asia/Kolkata")

print("===== EXPERIMENT ASSIGNMENT DATE CHECK =====")
print("First assignment:", assignments["assigned_at"].min())
print("Last assignment:", assignments["assigned_at"].max())
print("Missing assignment dates:", assignments["assigned_at"].isna().sum())

print("\nAssignment dates by group:")
print(
    assignments.groupby("experiment_group")["assigned_at"]
    .agg(["min", "max", "count"])
)

print("\n===== ASSIGNMENT GROUP VALIDATION =====")
print(assignments.groupby("experiment_group")["customer_id"].nunique())
