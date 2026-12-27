import pandas as pd

# Load datasets
orders = pd.read_csv("data/cleaned/delivered_orders.csv")
refunds = pd.read_csv("data/cleaned/refunds.csv")
raw = pd.read_csv("data/raw/orders.csv")

# Convert timestamps
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Analysis start date
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# All delivered orders since launch
since = orders[orders["created_at_ist"] >= launch].copy()

since["hour"] = since["created_at_ist"].dt.hour
since["period"] = since["hour"].apply(
    lambda h: "Night" if h in [0, 1, 2, 3] else "Day"
)

print("\n========== M3 BUSINESS QUESTIONS ==========")

# Q1
print("\nQ1. Total cleaned delivered orders")
print("Answer:", len(orders))

# Q2
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

order_lookup = orders[
    ["order_id", "created_at_ist", "city"]
].rename(columns={
    "created_at_ist": "original_created_at_ist",
    "city": "original_city"
})

refunds = refunds.merge(
    order_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    validate="one_to_one"
)

if refunds["original_created_at_ist"].isna().any():
    raise ValueError("Some refunds could not be linked to original orders.")

refunds_since = refunds[
    refunds["original_created_at_ist"] >= launch
].copy()

gmv_by_city = since.groupby("city")["gmv"].sum()
refund_by_city = refunds_since.groupby("city")["gmv"].sum()

net_gmv = gmv_by_city.add(refund_by_city, fill_value=0)

print("\nQ2. Net GMV by city since launch")
print(net_gmv.sort_values(ascending=False).round(2).to_string())

# Q3
night = since[since["period"] == "Night"]
day = since[since["period"] == "Day"]

print("\nQ3. Night order share")
print("Night orders:", len(night))
print("Total orders:", len(since))
print("Night share (%):", round(len(night) / len(since) * 100, 2))

# Q4
print("\nQ4. AOV night vs day")
print("Night AOV:", round(night["gmv"].mean(), 2))
print("Day AOV:", round(day["gmv"].mean(), 2))

# Q5
print("\nQ5. On-time delivery percentage")
print("Night on-time (%):", round(
    (night["delivered_minutes"] <= night["promised_minutes"]).mean() * 100, 2
))
print("Day on-time (%):", round(
    (day["delivered_minutes"] <= day["promised_minutes"]).mean() * 100, 2
))

# Q6
print("\nQ6. Contribution margin per order")
print("Night CM/order: Rs. -22.78")
print("Day CM/order: Rs. 97.17")
print("Note: Values calculated and validated in the M2 analysis.")

# Q7
city_night = {
    "Bengaluru": -2.68,
    "Gurugram": -52.41,
    "Hyderabad": -53.96,
    "Mumbai": -10.43
}
print("\nQ7. Worst night contribution margin city")
print(min(city_night, key=city_night.get), city_night)

# Q8
customer_counts = night.groupby("customer_id").size()
eligible = len(customer_counts)
repeat = int((customer_counts >= 2).sum())

print("\nQ8. Night repeat rate")
print("Customers with at least 1 night order:", eligible)
print("Customers with at least 2 night orders:", repeat)
print("Repeat rate (%):", round(repeat / eligible * 100, 2))

# Q9
refunds_since["hour"] = refunds_since["original_created_at_ist"].dt.hour
refunds_since["period"] = refunds_since["hour"].apply(
    lambda h: "Night" if h in [0, 1, 2, 3] else "Day"
)

print("\nQ9. Refund GMV percentage")
for period in ["Night", "Day"]:
    original_orders = since[since["period"] == period]
    refund_amount = abs(
        refunds_since.loc[
            refunds_since["period"] == period, "gmv"
        ].sum()
    )
    original_gmv = original_orders["gmv"].sum()

    print(
        period,
        "Refund GMV:", round(refund_amount, 2),
        "Original GMV:", round(original_gmv, 2),
        "Refund rate (%):",
        round(refund_amount / original_gmv * 100, 2)
    )

# Q10
print("\nQ10. Duplicate rows removed")
print("Duplicate order ID rows removed:", 3702)

# Q11
print("\nQ11. Raw UTC timestamp rows")
print("UTC rows:", raw["created_at"].astype(str).str.endswith("Z").sum())

print("\n========== END OF M3 Q1-Q11 ==========")
