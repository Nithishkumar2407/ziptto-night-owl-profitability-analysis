import pandas as pd

df = pd.read_csv("data/cleaned/orders_cleaned_all.csv")

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

print("All cleaned orders:", len(df))
print("First timestamp:", df["created_at_ist"].min())
print("Last timestamp:", df["created_at_ist"].max())

end_date = df["created_at_ist"].max().date()
start_date = launch.date()

night_count = (end_date - start_date).days + 1

print("Analysis start date:", start_date)
print("Analysis end date:", end_date)
print("Calendar nights:", night_count)
print("Expected store-nights:", night_count * 16)
print("Expected fixed night store cost:", night_count * 16 * 2300)
