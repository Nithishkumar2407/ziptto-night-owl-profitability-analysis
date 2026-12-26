import pandas as pd
import json

orders = pd.read_csv("data/cleaned/delivered_orders.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

orders["hour"] = orders["created_at_ist"].dt.hour

orders["net_revenue"] = (
    0.22 * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["rider_cost"] = orders["hour"].map(
    lambda h: 58 if h <= 3 else 42 if h <= 5 or h >= 22 else 34
)

orders["variable_contribution"] = (
    orders["net_revenue"]
    - orders["rider_cost"]
    - costs["packaging_cost_per_order"]
)

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

night_orders = orders[
    (orders["created_at_ist"] >= launch)
    & (orders["hour"].isin([0, 1, 2, 3]))
]

# Fixed cost allocation: 4 night-enabled stores per city
# for each calendar night from launch through the dataset's
# last observed date.
last_date = orders["created_at_ist"].max().date()
nights = (last_date - launch.date()).days + 1

fixed_cost_per_city = (
    4 * nights * costs["night_store_cost_per_store_per_night_inr"]
)

night_orders_per_city = night_orders.groupby("city").size()

orders["fixed_cost_allocated"] = 0.0

for city, count in night_orders_per_city.items():
    mask = (
        (orders["city"] == city)
        & (orders["created_at_ist"] >= launch)
        & (orders["hour"].isin([0, 1, 2, 3]))
    )

    orders.loc[mask, "fixed_cost_allocated"] = (
        fixed_cost_per_city / count
    )

orders["contribution_margin"] = (
    orders["variable_contribution"]
    - orders["fixed_cost_allocated"]
)

orders["hour_band"] = orders["hour"].map(
    lambda h: f"{h:02d}:00-{h+1:02d}:00"
)

result = orders[
    orders["created_at_ist"] >= launch
].groupby(["city", "hour_band"]).agg(
    orders=("order_id", "count"),
    variable_contribution=("variable_contribution", "sum"),
    fixed_cost=("fixed_cost_allocated", "sum"),
    total_contribution=("contribution_margin", "sum")
).reset_index()

result["contribution_per_order"] = (
    result["total_contribution"] / result["orders"]
)

print("Night store-nights:", nights * 16)
print("Fixed night cost per city:", fixed_cost_per_city)

print("\n===== CONTRIBUTION MARGIN BY CITY AND HOUR =====")
print(result.round(2).to_string(index=False))

result.to_csv(
    "reports/contribution_by_city_hour.csv",
    index=False
)

print("\nSaved: reports/contribution_by_city_hour.csv")
