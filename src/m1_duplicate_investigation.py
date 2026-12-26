import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

duplicate_ids = df[df.duplicated("order_id", keep=False)]

print("\n========== DUPLICATE ID INVESTIGATION ==========")
print("Rows belonging to repeated IDs:", len(duplicate_ids))
print("Number of repeated order IDs:", duplicate_ids["order_id"].nunique())

print("\n========== DUPLICATE GROUP SIZES ==========")
print(duplicate_ids.groupby("order_id").size().value_counts().sort_index())

print("\n========== STATUS CONFLICTS ==========")
status_counts = duplicate_ids.groupby("order_id")["status"].nunique()
print("IDs with multiple statuses:", (status_counts > 1).sum())

print("\n========== GMV CONFLICTS ==========")
gmv_counts = duplicate_ids.groupby("order_id")["gmv"].nunique()
print("IDs with multiple GMV values:", (gmv_counts > 1).sum())

print("\n========== SAMPLE DUPLICATE RECORDS ==========")
print(duplicate_ids.sort_values("order_id").head(15).to_string(index=False))

