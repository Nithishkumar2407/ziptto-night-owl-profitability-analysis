from pathlib import Path

path = Path("src/answer_business_questions.py")
text = path.read_text(encoding="utf-8-sig")

old = '''refunds = refunds.merge(
    orders[["order_id", "created_at_ist", "city"]],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    validate="one_to_one"
)

refunds_since = refunds[
    refunds["created_at_ist"] >= launch
]'''

new = '''order_lookup = orders[
    ["order_id", "created_at_ist", "city"]
].rename(columns={
    "created_at_ist": "original_created_at_ist",
    "city": "original_city"
})

refunds = refunds.merge(
    order_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    validate="one_to_one"
)

if refunds["original_created_at_ist"].isna().any():
    raise ValueError("Some refunds could not be linked to original orders.")

refunds_since = refunds[
    refunds["original_created_at_ist"] >= launch
].copy()'''

if old not in text:
    raise ValueError("Expected code block not found. File was not changed.")

text = text.replace(old, new)
text = text.replace(
    'refunds_since["created_at_ist"].dt.hour',
    'refunds_since["original_created_at_ist"].dt.hour'
)

path.write_text(text, encoding="utf-8")
print("Refund merge correction saved successfully.")
