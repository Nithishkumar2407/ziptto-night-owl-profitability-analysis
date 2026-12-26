import pandas as pd
import json

print("===== STORE INFORMATION =====")
stores = pd.read_csv("data/raw/stores.csv")
print(stores.to_string(index=False))
print("\nNight-enabled store count:")
print(stores["night_enabled"].value_counts(dropna=False))

print("\n===== RIDER COST BY HOUR =====")
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")
print(rider_cost.to_string(index=False))

print("\n===== COST SHEET =====")
with open("data/raw/cost_sheet.json", "r", encoding="utf-8") as f:
    costs = json.load(f)
print(json.dumps(costs, indent=4))

print("\n===== DELIVERED ORDER DATE RANGE =====")
orders = pd.read_csv("data/cleaned/delivered_orders.csv")
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

print("Total delivered orders:", len(orders))
print("First order:", orders["created_at_ist"].min())
print("Last order:", orders["created_at_ist"].max())

launch = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
since_launch = orders[orders["created_at_ist"] >= launch]

print("Delivered orders since launch:", len(since_launch))
print("Night orders since launch:",
      since_launch[
          since_launch["created_at_ist"].dt.hour.isin([0, 1, 2, 3])
      ].shape[0])
