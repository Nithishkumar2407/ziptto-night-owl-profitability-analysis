import pandas as pd

df = pd.read_csv("data/cleaned/orders_cleaned_all.csv")

df["created_at_ist"] = pd.to_datetime(
    df["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

print("Last cleaned timestamp:", df["created_at_ist"].max())
print("Last cleaned date:", df["created_at_ist"].max().date())

dates = pd.date_range(
    launch.date(),
    df["created_at_ist"].max().date(),
    freq="D"
)

print("Calendar nights:", len(dates))
print("Expected store-nights:", len(dates) * 16)
print("Expected fixed cost:", len(dates) * 16 * 2300)
