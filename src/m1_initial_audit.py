import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("\n========== DATASET OVERVIEW ==========")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n========== EXACT DUPLICATES ==========")
print("Exact duplicate rows:", df.duplicated().sum())

print("\n========== DUPLICATE ORDER IDs ==========")
print("Repeated order ID rows:", df.duplicated(subset=["order_id"]).sum())
print("Unique order IDs:", df["order_id"].nunique())

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum().to_string())

print("\n========== ORDER STATUS ==========")
print(df["status"].value_counts(dropna=False).to_string())

print("\n========== CITY VALUES ==========")
print(df["city"].value_counts(dropna=False).to_string())

print("\n========== SOURCE SYSTEM ==========")
print(df["source_system"].value_counts(dropna=False).to_string())

print("\n========== TEST ORDERS ==========")
print(df["is_test"].value_counts(dropna=False).to_string())

print("\n========== NEGATIVE GMV RECORDS ==========")
print("Negative GMV rows:", (df["gmv"] < 0).sum())

print("\n========== TIMESTAMP SAMPLES ==========")
print(df.groupby("source_system")["created_at"].agg(["count", "first", "last"]).to_string())

