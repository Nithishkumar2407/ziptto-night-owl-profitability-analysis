import pandas as pd

refunds = pd.read_csv("data/cleaned/refunds.csv")
orders = pd.read_csv("data/cleaned/delivered_orders.csv")

print("Refund rows:", len(refunds))
print("\nRefund sample:")
print(refunds[["order_id", "gmv", "created_at", "city"]].head(15).to_string(index=False))

print("\nRefund order ID examples:")
print(refunds["order_id"].head(20).tolist())

print("\nDelivered order ID examples:")
print(orders["order_id"].head(10).tolist())

print("\nRefund GMV summary:")
print(refunds["gmv"].describe())

print("\nRefund IDs matching delivered IDs exactly:",
      refunds["order_id"].isin(orders["order_id"]).sum())
