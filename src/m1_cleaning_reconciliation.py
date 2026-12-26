import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("\n========== CLEANING COUNT RECONCILIATION ==========")

print("Raw rows:", len(df))

df = df.drop_duplicates(subset="order_id", keep="first")

print("After duplicate removal:", len(df))
print("Duplicate rows removed:", 340249 - len(df))

print("\n========== TEST ORDER EXCLUSION ==========")

print("Test rows before deduplication:",
      pd.read_csv("data/raw/orders.csv")["is_test"].sum())

print("Test rows after deduplication:", df["is_test"].sum())

df = df[df["is_test"] == False].copy()

print("After test exclusion:", len(df))

print("\n========== REMAINING STATUS COUNTS ==========")
print(df["status"].value_counts().to_string())

print("\n========== FINAL DELIVERED COUNT ==========")
print("Delivered business orders:",
      (df["status"] == "DELIVERED").sum())

print("\n========== REFUND COUNT ==========")
print("Refund records:", (df["status"] == "REFUNDED").sum())

print("\n========== CANCELLED COUNT ==========")
print("Cancelled records:", (df["status"] == "CANCELLED").sum())

