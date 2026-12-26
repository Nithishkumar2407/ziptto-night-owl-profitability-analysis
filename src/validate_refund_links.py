import pandas as pd

refunds = pd.read_csv("data/cleaned/refunds.csv")
orders = pd.read_csv("data/cleaned/delivered_orders.csv")

# Remove refund suffix
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

# Check matching
matched = refunds["original_order_id"].isin(orders["order_id"])

print("Total refund rows:", len(refunds))
print("Refunds matching delivered orders:", matched.sum())
print("Refunds without matching delivered orders:", (~matched).sum())

print("\nDuplicate original order IDs in refunds:")
print(refunds["original_order_id"].duplicated().sum())

print("\nUnmatched refund examples:")
print(
    refunds.loc[~matched, ["order_id", "original_order_id"]]
    .head(10).to_string(index=False)
)

print("\nRefund rows with valid suffix:")
print(refunds["order_id"].str.endswith("-R").sum())
