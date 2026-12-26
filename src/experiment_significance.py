import pandas as pd
import numpy as np
from scipy import stats

orders = pd.read_csv("data/cleaned/delivered_orders.csv")
assignments = pd.read_csv("data/raw/experiment_assignment.csv")

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], utc=True
).dt.tz_convert("Asia/Kolkata")

assignments["assigned_at"] = pd.to_datetime(
    assignments["assigned_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")

night = orders[
    (orders["created_at_ist"] >= launch) &
    (orders["created_at_ist"].dt.hour.isin([0, 1, 2, 3]))
].copy()

data = night.merge(
    assignments[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

data = data[data["created_at_ist"] >= data["assigned_at"]]

user_orders = data.groupby("customer_id").size().rename("night_orders")

result = assignments.set_index("customer_id").join(user_orders)
result["night_orders"] = result["night_orders"].fillna(0)

control = result.loc[
    result["experiment_group"] == "control", "night_orders"
].to_numpy()

treatment = result.loc[
    result["experiment_group"] == "free_delivery", "night_orders"
].to_numpy()

# Welch's t-test for average orders per assigned user
test = stats.ttest_ind(treatment, control, equal_var=False)

difference = treatment.mean() - control.mean()
se = np.sqrt(
    treatment.var(ddof=1) / len(treatment) +
    control.var(ddof=1) / len(control)
)

df = (
    (treatment.var(ddof=1) / len(treatment) +
     control.var(ddof=1) / len(control)) ** 2
    /
    (
        (treatment.var(ddof=1) / len(treatment)) ** 2 / (len(treatment) - 1)
        +
        (control.var(ddof=1) / len(control)) ** 2 / (len(control) - 1)
    )
)

critical = stats.t.ppf(0.975, df)
ci_low = difference - critical * se
ci_high = difference + critical * se

print("===== ORDER FREQUENCY TEST =====")
print("Control mean:", round(control.mean(), 6))
print("Treatment mean:", round(treatment.mean(), 6))
print("Difference:", round(difference, 6))
print("95% CI for difference:", round(ci_low, 6), "to", round(ci_high, 6))
print("Welch t-test p-value:", test.pvalue)

# Conversion-rate test
control_converted = (control > 0).sum()
treatment_converted = (treatment > 0).sum()

p_control = control_converted / len(control)
p_treatment = treatment_converted / len(treatment)
conversion_diff = p_treatment - p_control

pooled = (
    control_converted + treatment_converted
) / (len(control) + len(treatment))

conversion_se = np.sqrt(
    pooled * (1 - pooled) *
    (1 / len(control) + 1 / len(treatment))
)

z = conversion_diff / conversion_se
p_conversion = 2 * (1 - stats.norm.cdf(abs(z)))

print("\n===== CONVERSION TEST =====")
print("Control conversion:", round(p_control * 100, 3), "%")
print("Treatment conversion:", round(p_treatment * 100, 3), "%")
print("Difference:", round(conversion_diff * 100, 3), "percentage points")
print("Two-proportion z-test p-value:", p_conversion)
