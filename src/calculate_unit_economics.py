import pandas as pd
import json

# Load cleaned delivered orders
df = pd.read_csv("data/cleaned/delivered_orders.csv")

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Load cost information
with open("data/raw/cost_sheet.json", "r") as f:
    cost_sheet = json.load(f)

rider = pd.read_csv("data/raw/cost_rider_by_hour.csv")
stores = pd.read_csv("data/raw/stores.csv")

# Analysis period
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

df = df[df["created_at_ist"] >= launch].copy()

end_date = pd.to_datetime(
    pd.read_csv("data/cleaned/orders_cleaned_all.csv")["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata").max().date()

nights = (end_date - launch.date()).days + 1

# Classify night and day orders
df["hour"] = df["created_at_ist"].dt.hour
df["period"] = df["hour"].apply(
    lambda h: "Night" if h in [0, 1, 2, 3] else "Day"
)

# Calculate revenue and variable costs
df["net_revenue"] = (
    cost_sheet["gross_margin_on_goods"]
    * (df["gmv"] - df["discount"])
    + df["delivery_fee"]
)

df = df.merge(rider, on="hour", how="left")

if df["rider_cost_per_order"].isna().any():
    raise ValueError("Some orders have no matching rider cost.")

df["variable_contribution"] = (
    df["net_revenue"]
    - df["rider_cost_per_order"]
    - cost_sheet["packaging_cost_per_order"]
)

# Fixed night store costs
night_stores = stores[stores["night_enabled"] == True].copy()

fixed_cost_per_city = (
    night_stores.groupby("city")["store_id"].count()
    * nights
    * cost_sheet["night_store_cost_per_store_per_night_inr"]
)

# Overall day/night results
print("\n===== OVERALL UNIT ECONOMICS =====")

for period in ["Night", "Day"]:
    part = df[df["period"] == period]

    variable_total = part["variable_contribution"].sum()

    fixed_cost = (
        fixed_cost_per_city.sum() * 1
        if period == "Night" else 0
    )

    total_cm = variable_total - fixed_cost

    print("\n", period)
    print("Orders:", len(part))
    print("Net revenue: Rs.", round(part["net_revenue"].sum(), 2))
    print("Variable contribution: Rs.", round(variable_total, 2))
    print("Fixed night store cost: Rs.", round(fixed_cost, 2))
    print("Total contribution margin: Rs.", round(total_cm, 2))
    print("Contribution margin/order: Rs.",
          round(total_cm / len(part), 2) if len(part) else 0)

# City-wise results
print("\n===== CITY-WISE UNIT ECONOMICS =====")

for city in sorted(df["city"].unique()):
    for period in ["Night", "Day"]:
        part = df[(df["city"] == city) & (df["period"] == period)]

        if len(part) == 0:
            continue

        variable_total = part["variable_contribution"].sum()

        fixed_cost = (
            fixed_cost_per_city.get(city, 0)
            if period == "Night" else 0
        )

        total_cm = variable_total - fixed_cost

        print(
            city, "|", period,
            "| Orders:", len(part),
            "| Fixed cost:", round(fixed_cost, 2),
            "| Total CM:", round(total_cm, 2),
            "| CM/order:", round(total_cm / len(part), 2)
        )

print("\n===== VALIDATION =====")
print("Analysis nights:", nights)
print("Night-enabled stores:", len(night_stores))
print("Total fixed night store cost:",
      round(fixed_cost_per_city.sum(), 2))
print("Orders analyzed:", len(df))
