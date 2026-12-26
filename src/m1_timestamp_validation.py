import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

duplicates = df[df.duplicated("order_id", keep=False)].copy()

def to_ist(row):
    ts = pd.Timestamp(row["created_at"])

    if row["source_system"] == "legacy_pos":
        return ts.tz_convert("Asia/Kolkata") if ts.tzinfo else ts.tz_localize("UTC").tz_convert("Asia/Kolkata")

    return ts.tz_localize("Asia/Kolkata") if ts.tzinfo is None else ts.tz_convert("Asia/Kolkata")

duplicates["created_at_ist"] = duplicates.apply(to_ist, axis=1)

print("\n========== TIMESTAMP VALIDATION ==========")

comparison = duplicates.groupby("order_id")["created_at_ist"]

print("IDs with different IST timestamps:", (comparison.nunique() > 1).sum())

print("\n========== SAMPLE VALIDATED RECORDS ==========")
print(
    duplicates.sort_values("order_id")[
        ["order_id", "source_system", "created_at", "created_at_ist"]
    ].head(20).to_string(index=False)
)
