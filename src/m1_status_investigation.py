import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("\n========== STATUS vs DELIVERY TIME ==========")
print(pd.crosstab(
    df["status"],
    df["delivered_minutes"].isna(),
    margins=True
).to_string())

print("\n========== STATUS vs TEST ORDERS ==========")
print(pd.crosstab(
    df["status"],
    df["is_test"],
    margins=True
).to_string())

print("\n========== STATUS vs NEGATIVE GMV ==========")
df["negative_gmv"] = df["gmv"] < 0

print(pd.crosstab(
    df["status"],
    df["negative_gmv"],
    margins=True
).to_string())

print("\n========== NEGATIVE GMV STATUS ==========")
print(df.loc[df["gmv"] < 0, "status"].value_counts().to_string())

