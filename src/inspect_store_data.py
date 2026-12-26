import pandas as pd

stores = pd.read_csv("data/raw/stores.csv")
orders = pd.read_csv("data/cleaned/orders_cleaned_all.csv")

print("===== STORE DATA COLUMNS =====")
print(stores.columns.tolist())

print("\n===== STORE DATA SAMPLE =====")
print(stores.head(10).to_string(index=False))

print("\n===== NIGHT-ENABLED STORE COUNTS =====")
for col in stores.columns:
    if "night" in col.lower():
        print(stores[col].value_counts(dropna=False))

print("\n===== ORDER STORE ID COLUMN =====")
print(orders[["store_id", "created_at_ist"]].head().to_string(index=False))

print("\n===== CLEANED DATA DATE RANGE =====")
dates = pd.to_datetime(orders["created_at_ist"], utc=True)
print("First:", dates.min())
print("Last:", dates.max())
