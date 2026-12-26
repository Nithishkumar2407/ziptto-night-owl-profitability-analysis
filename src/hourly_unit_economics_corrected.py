import pandas as pd
import json

orders = pd.read_csv("data/cleaned/delivered_orders.csv")
stores = pd.read_csv("data/raw/stores.csv")

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
all_orders = pd.read_csv("data/cleaned/orders_cleaned_all.csv")

all_orders["created_at_ist"] = pd.to_datetime(
    all_orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

last_date = all_orders["created_at_ist"].max().date()

dates = pd.date_range(
    start=launch.date(),
    end=last_date,
    freq="D"
)

night_stores = stores[
    stores["night_enabled"].astype(str).str.lower() == "true"
].copy()

night_stores["night_enabled"] = True

print("Dataset last IST date:", last_date)
print("Calendar nights:", len(dates))
print("Night-enabled stores:", len(night_stores))

# Build complete store-night calendar, including zero-order nights
calendar = pd.MultiIndex.from_product(
    [night_stores["store_id"], dates],
    names=["store_id", "night_date"]
).to_frame(index=False)

night_orders = orders[
    (orders["created_at_ist"] >= launch)
    & (orders["created_at_ist"].dt.hour.isin([0, 1, 2, 3]))
].copy()

night_orders["night_date"] = (
    night_orders["created_at_ist"].dt.date
)

calendar["night_date"] = pd.to_datetime(
    calendar["night_date"]
).dt.date

counts = night_orders.groupby(
    ["store_id", "night_date"]
).size().rename("order_count").reset_index()

calendar = calendar.merge(
    counts,
    on=["store_id", "night_date"],
    how="left"
)

calendar["order_count"] = (
    calendar["order_count"].fillna(0).astype(int)
)

store_cost = costs[
    "night_store_cost_per_store_per_night_inr"
]

calendar["fixed_cost"] = store_cost

calendar["zero_order_cost"] = calendar.apply(
    lambda row: store_cost if row["order_count"] == 0 else 0,
    axis=1
)

# Allocate active store-night cost equally among its orders
allocation = calendar[
    calendar["order_count"] > 0
][["store_id", "night_date", "order_count", "fixed_cost"]].copy()

night_orders = night_orders.merge(
    allocation[["store_id", "night_date", "order_count", "fixed_cost"]],
    on=["store_id", "night_date"],
    how="left"
)

night_orders["fixed_cost_allocated"] = (
    night_orders["fixed_cost"] / night_orders["order_count"]
)

# Revenue and variable contribution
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

orders["night_date"] = orders["created_at_ist"].dt.date

orders = orders.merge(
    night_orders[
        ["order_id", "fixed_cost_allocated"]
    ],
    on="order_id",
    how="left"
)

orders["fixed_cost_allocated"] = (
    orders["fixed_cost_allocated"].fillna(0)
)

orders["contribution_margin"] = (
    orders["variable_contribution"]
    - orders["fixed_cost_allocated"]
)

orders["hour_band"] = orders["hour"].map(
    lambda h: f"{h:02d}:00-{h+1:02d}:00"
)

since_launch = orders[
    orders["created_at_ist"] >= launch
].copy()

hourly = since_launch.groupby(
    ["city", "hour_band"]
).agg(
    orders=("order_id", "count"),
    variable_contribution=("variable_contribution", "sum"),
    allocated_fixed_cost=("fixed_cost_allocated", "sum"),
    contribution=("contribution_margin", "sum")
).reset_index()

hourly["contribution_per_order"] = (
    hourly["contribution"] / hourly["orders"]
)

# City-level reconciliation includes zero-order store-night costs
zero_cost = calendar.groupby("store_id")[
    "zero_order_cost"
].sum().reset_index()

zero_cost = zero_cost.merge(
    night_stores[["store_id", "city"]],
    on="store_id",
    how="left"
)

zero_order_cost_city = zero_cost.groupby("city")[
    "zero_order_cost"
].sum()

# Night-only city contribution summary
night_since_launch = since_launch[
    since_launch["hour"].isin([0, 1, 2, 3])
].copy()

city_summary = night_since_launch.groupby("city").agg(
    orders=("order_id", "count"),
    variable_contribution=("variable_contribution", "sum"),
    allocated_fixed_cost=("fixed_cost_allocated", "sum")
)

city_summary["zero_order_store_night_cost"] = (
    zero_order_cost_city.reindex(city_summary.index).fillna(0)
)

city_summary["total_fixed_cost"] = (
    city_summary["allocated_fixed_cost"]
    + city_summary["zero_order_store_night_cost"]
)

city_summary["total_contribution"] = (
    city_summary["variable_contribution"]
    - city_summary["total_fixed_cost"]
)

city_summary["contribution_per_order"] = (
    city_summary["total_contribution"]
    / city_summary["orders"]
)

print("\n===== STORE-NIGHT VALIDATION =====")
print("Total store-nights:", len(calendar))
print("Zero-order store-nights:", (calendar["order_count"] == 0).sum())
print("Total fixed cost:", calendar["fixed_cost"].sum())
print("Allocated to orders:", allocation["fixed_cost"].sum())
print("Zero-order fixed cost:", calendar["zero_order_cost"].sum())

print("\n===== CITY CONTRIBUTION SUMMARY =====")
print(city_summary.round(2).to_string())

print("\n===== CITY AND HOUR CONTRIBUTION =====")
print(hourly.round(2).to_string(index=False))

hourly.to_csv("reports/contribution_by_city_hour_corrected.csv", index=False)
city_summary.to_csv("reports/contribution_by_city_corrected.csv")

print("\nCorrected reports saved successfully.")
