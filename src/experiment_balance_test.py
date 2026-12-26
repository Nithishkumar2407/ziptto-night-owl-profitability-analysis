import pandas as pd
from scipy.stats import chi2_contingency

assignments = pd.read_csv("data/raw/experiment_assignment.csv")
customers = pd.read_csv("data/raw/customers.csv")

data = assignments.merge(
    customers[["customer_id", "city"]],
    on="customer_id",
    how="left"
)

table = pd.crosstab(data["city"], data["experiment_group"])

chi2, p_value, dof, expected = chi2_contingency(table)

print("===== CITY RANDOMISATION BALANCE TEST =====")
print("Chi-square statistic:", round(chi2, 4))
print("Degrees of freedom:", dof)
print("P-value:", p_value)

if p_value < 0.05:
    print("Conclusion: City distribution differs significantly between groups.")
else:
    print("Conclusion: No statistically significant city-distribution difference.")

print("\nExpected counts:")
print(pd.DataFrame(expected, index=table.index, columns=table.columns).round(2))
