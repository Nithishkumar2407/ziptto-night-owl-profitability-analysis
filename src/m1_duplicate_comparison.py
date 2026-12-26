import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

duplicates = df[df.duplicated("order_id", keep=False)].copy()

print("\n========== SOURCE COMBINATIONS ==========")
print(pd.crosstab(
    duplicates["order_id"],
    duplicates["source_system"]
).value_counts())

print("\n========== DIFFERENCES BY COLUMN ==========")

for col in df.columns:
    if col == "order_id":
        continue

    counts = duplicates.groupby("order_id")[col].nunique(dropna=False)
    print(f"{col}: {(counts > 1).sum()} IDs have different values")

print("\n========== SOURCE PAIR COUNTS ==========")
print(
    duplicates.groupby("order_id")["source_system"]
    .apply(lambda x: " + ".join(sorted(x)))
    .value_counts()
)

