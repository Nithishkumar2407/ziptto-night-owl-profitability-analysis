import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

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

mapped = df["city"].map(city_mapping)

print("Unmatched city values:")
print(df.loc[mapped.isna(), "city"].value_counts(dropna=False).to_string())

print("\nUnique raw city values:")
print(sorted(df["city"].dropna().unique().tolist()))
