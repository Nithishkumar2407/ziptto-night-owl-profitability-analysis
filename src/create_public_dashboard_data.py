from pathlib import Path
import pandas as pd
import shutil

# =====================================================
# PATHS
# =====================================================

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "dashboard" / "public_data"

PUBLIC.mkdir(parents=True, exist_ok=True)

# =====================================================
# LOAD SOURCE DATA
# =====================================================

print("Loading source data...")

delivered = pd.read_csv(
    ROOT / "data/cleaned/delivered_orders.csv"
)

all_orders = pd.read_csv(
    ROOT / "data/cleaned/orders_cleaned_all.csv"
)

refunds = pd.read_csv(
    ROOT / "data/cleaned/refunds.csv"
)

experiment = pd.read_csv(
    ROOT / "data/raw/experiment_assignment.csv"
)

# =====================================================
# DATETIME CONVERSION
# =====================================================

for df in [delivered, all_orders, refunds]:
    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"],
        errors="coerce"
    )

# Keep assignment timestamps timezone-aware.
# Date-only UTC assignments convert to 05:30 IST.
experiment["assigned_at"] = (
    pd.to_datetime(
        experiment["assigned_at"],
        errors="coerce",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
)

# =====================================================
# BASIC TIME DIMENSIONS
# =====================================================

delivered["hour"] = delivered["created_at_ist"].dt.hour

delivered["week"] = (
    (
        delivered["created_at_ist"]
        - pd.Timestamp("2026-08-03", tz="Asia/Kolkata")
    ).dt.days // 7
) + 1

delivered["period"] = delivered["hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)

# =====================================================
# 1. CITY SUMMARY
# =====================================================

print("Creating city summary...")

delivered["is_on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

city_summary = delivered.groupby(
    ["city", "period"],
    as_index=False
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean"),
    average_delivery_minutes=("delivered_minutes", "mean"),
    on_time_orders=("is_on_time", "sum"),
    delivery_time_records=("is_on_time", "count")
)

city_summary["on_time_rate"] = (
    city_summary["on_time_orders"]
    / city_summary["delivery_time_records"]
)

city_summary.to_csv(
    PUBLIC / "city_summary.csv",
    index=False
)

# =====================================================
# 2. HOURLY SUMMARY
# =====================================================

print("Creating hourly summary...")

hourly_summary = delivered.groupby(
    ["hour", "city"],
    as_index=False
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean")
)

hourly_summary.to_csv(
    PUBLIC / "hourly_summary.csv",
    index=False
)

# =====================================================
# 3. WEEKLY SUMMARY
# =====================================================

print("Creating weekly summary...")

weekly_summary = delivered.groupby(
    ["week", "period"],
    as_index=False
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean")
)

weekly_summary.to_csv(
    PUBLIC / "weekly_summary.csv",
    index=False
)

# =====================================================
# 4. EXPERIMENT ANALYSIS
# =====================================================

print("Creating experiment summary...")

assignment = experiment[
    ["customer_id", "experiment_group", "assigned_at"]
].drop_duplicates("customer_id")

# Select all night orders.
night_orders = delivered[
    delivered["hour"].between(0, 3)
].copy()

# Join experiment assignment.
joined = night_orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

# ITT timing:
# Include only orders placed after customer assignment.
joined = joined[
    joined["created_at_ist"] >= joined["assigned_at"]
].copy()

# Variable contribution per order.
joined["variable_contribution"] = (
    0.22 * (joined["gmv"] - joined["discount"])
    + joined["delivery_fee"]
    - 58
    - 7
)

# Customer-level order totals.
user_orders = joined.groupby(
    ["customer_id", "experiment_group"],
    as_index=False
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    contribution=("variable_contribution", "sum")
)

# Include customers with zero orders.
user_panel = assignment[
    ["customer_id", "experiment_group"]
].merge(
    user_orders,
    on=["customer_id", "experiment_group"],
    how="left"
)

user_panel[
    ["orders", "gmv", "contribution"]
] = user_panel[
    ["orders", "gmv", "contribution"]
].fillna(0)

# Group-level summary.
experiment_summary = user_panel.groupby(
    "experiment_group",
    as_index=False
).agg(
    assigned_users=("customer_id", "count"),
    ordering_users=("orders", lambda x: (x > 0).sum()),
    total_orders=("orders", "sum"),
    total_gmv=("gmv", "sum"),
    total_contribution=("contribution", "sum")
)

experiment_summary["conversion_rate"] = (
    experiment_summary["ordering_users"]
    / experiment_summary["assigned_users"]
)

experiment_summary["orders_per_user"] = (
    experiment_summary["total_orders"]
    / experiment_summary["assigned_users"]
)

experiment_summary["contribution_per_user"] = (
    experiment_summary["total_contribution"]
    / experiment_summary["assigned_users"]
)

experiment_summary.to_csv(
    PUBLIC / "experiment_summary.csv",
    index=False
)

# =====================================================
# 5. EXPERIMENT WEEKLY TREND
# =====================================================

print("Creating experiment weekly summary...")

joined["week"] = (
    (
        joined["created_at_ist"]
        - pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
    ).dt.days // 7
) + 1

experiment_weekly = joined.groupby(
    ["week", "experiment_group"],
    as_index=False
).agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum")
)

experiment_weekly.to_csv(
    PUBLIC / "experiment_weekly.csv",
    index=False
)

# =====================================================
# 6. COPY AGGREGATED PROFITABILITY REPORTS
# =====================================================

print("Copying profitability summaries...")

files_to_copy = [
    "contribution_by_city_corrected.csv",
    "contribution_by_city_hour_corrected.csv"
]

for filename in files_to_copy:

    source = ROOT / "reports" / filename

    if source.exists():
        shutil.copy2(
            source,
            PUBLIC / filename
        )
    else:
        print(f"WARNING: Missing {filename}")

# =====================================================
# 7. FINAL OUTPUT
# =====================================================

print("\n====================================")
print("PUBLIC DASHBOARD DATA GENERATED")
print("====================================")

for file in sorted(PUBLIC.glob("*.csv")):
    print(
        f"{file.name}: "
        f"{file.stat().st_size:,} bytes"
    )

print("\nNo customer IDs or order IDs are exported.")
print("Source files remain unchanged.")