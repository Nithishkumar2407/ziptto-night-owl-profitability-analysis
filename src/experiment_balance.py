import pandas as pd

assignments = pd.read_csv("data/raw/experiment_assignment.csv")
customers = pd.read_csv("data/raw/customers.csv")

data = assignments.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

print("===== ASSIGNMENT GROUP SIZE =====")
print(data["experiment_group"].value_counts())

print("\n===== CITY DISTRIBUTION BY GROUP =====")
print(pd.crosstab(
    data["city"],
    data["experiment_group"],
    normalize="columns"
).mul(100).round(2))

print("\n===== CITY COUNTS BY GROUP =====")
print(pd.crosstab(
    data["city"],
    data["experiment_group"]
))

print("\nMissing customer city:", data["city"].isna().sum())
