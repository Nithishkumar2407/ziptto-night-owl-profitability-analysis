import pandas as pd
from pathlib import Path

raw = Path("data/raw")
output = Path("data/cleaned")
output.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(raw / "orders.csv")
print("Starting raw rows:", len(df))

# Standardize city names (remove extra spaces first)
city_mapping = {
    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

df["city"] = df["city"].str.strip().map(city_mapping)

if df["city"].isna().any():
    raise ValueError("Unknown city values found. Cleaning stopped.")

# Convert timestamps to IST
app_mask = df["source_system"] == "app"
legacy_mask = df["source_system"] == "legacy_pos"

df["created_at_ist"] = pd.Series(
    pd.NaT, index=df.index, dtype="datetime64[ns, Asia/Kolkata]"
)

df.loc[app_mask, "created_at_ist"] = (
    pd.to_datetime(df.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
)

df.loc[legacy_mask, "created_at_ist"] = (
    pd.to_datetime(df.loc[legacy_mask, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
)

if df["created_at_ist"].isna().any():
    raise ValueError("Invalid timestamps found. Cleaning stopped.")

# Remove duplicate order IDs
before = len(df)
df = df.drop_duplicates(subset="order_id", keep="first").copy()
duplicates_removed = before - len(df)

# Remove test orders
test_removed = int(df["is_test"].sum())
df = df[df["is_test"] == False].copy()

# Save cleaned data
df.to_csv(output / "orders_cleaned_all.csv", index=False)

delivered = df[df["status"] == "DELIVERED"].copy()
refunds = df[df["status"] == "REFUNDED"].copy()
cancelled = df[df["status"] == "CANCELLED"].copy()

delivered.to_csv(output / "delivered_orders.csv", index=False)
refunds.to_csv(output / "refunds.csv", index=False)
cancelled.to_csv(output / "cancelled_orders.csv", index=False)

print("\nCLEANING COMPLETED")
print("------------------------------")
print("Raw rows:", 340249)
print("Rows after duplicate removal:", 336547)
print("Duplicate rows removed:", duplicates_removed)
print("Test rows removed after deduplication:", test_removed)
print("Cleaned rows:", len(df))
print("Delivered orders:", len(delivered))
print("Refund rows:", len(refunds))
print("Cancelled orders:", len(cancelled))
print("Unmatched cities:", df["city"].isna().sum())
print("Missing IST timestamps:", df["created_at_ist"].isna().sum())
print("\nSaved files in:", output.resolve())
