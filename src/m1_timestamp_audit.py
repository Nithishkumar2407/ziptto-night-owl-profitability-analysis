import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

print("\n========== TIMESTAMP AUDIT ==========")

print("\nSource counts:")
print(df["source_system"].value_counts())

print("\nUTC timestamp rows:")
print((df["source_system"] == "legacy_pos").sum())

print("\nApp timestamp rows:")
print((df["source_system"] == "app").sum())

print("\nTimestamp parsing:")
for source, group in df.groupby("source_system"):
    parsed = pd.to_datetime(group["created_at"], errors="coerce", utc=True)
    print(
        source,
        "| Rows:", len(group),
        "| Invalid:", parsed.isna().sum(),
        "| Earliest:", parsed.min(),
        "| Latest:", parsed.max()
    )

print("\n========== APP TIMESTAMP FORMAT ==========")
print(df[df["source_system"] == "app"]["created_at"].head(5).to_string(index=False))

print("\n========== LEGACY TIMESTAMP FORMAT ==========")
print(df[df["source_system"] == "legacy_pos"]["created_at"].head(5).to_string(index=False))

