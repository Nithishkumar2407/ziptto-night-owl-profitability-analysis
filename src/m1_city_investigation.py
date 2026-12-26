import pandas as pd

files = ["orders.csv", "customers.csv", "stores.csv", "riders.csv"]

for filename in files:
    df = pd.read_csv("data/raw/" + filename)

    print("\n==========", filename, "==========")
    print(df["city"].value_counts(dropna=False).to_string())

