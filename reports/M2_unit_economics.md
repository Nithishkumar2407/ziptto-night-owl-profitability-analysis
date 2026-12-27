# M2 – Unit Economics Analysis

## Objective
Evaluate whether ZIPTTO NIGHT OWL midnight deliveries are profitable across four cities.

## Methodology

Net Revenue = 22% × (GMV − Discount) + Delivery Fee

Variable Contribution = Net Revenue − Rider Cost − Packaging Cost

Contribution = Variable Contribution − Allocated Night Store Fixed Cost

Contribution Margin per Order = Contribution / Delivered Orders

## Cost Assumptions

- Gross margin: 22%
- Packaging cost: ₹7 per order
- Rider cost:
  - 00:00–03:59: ₹58
  - 04:00–05:59: ₹42
  - 06:00–21:59: ₹34
  - 22:00–23:59: ₹42
- Night store fixed cost: ₹2,300 per store-night.
- Fixed costs include zero-order store-nights.

## Night vs Day Results

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Net revenue | ₹33,36,581.57 | ₹2,00,67,264.76 |
| Variable contribution | ₹14,29,286.57 | ₹1,40,30,313.76 |
| Fixed night store cost | ₹20,97,600 | ₹0 |
| Total contribution | -₹6,68,313.43 | ₹1,40,30,313.76 |
| Contribution per order | -₹22.78 | ₹97.17 |

## Night Profitability by City

| City | Orders | Total Contribution | Contribution per Order |
|---|---:|---:|---:|
| Bengaluru | 10,070 | -₹27,015.72 | -₹2.68 |
| Gurugram | 5,239 | -₹2,74,579.95 | -₹52.41 |
| Hyderabad | 5,061 | -₹2,73,096.17 | -₹53.96 |
| Mumbai | 8,973 | -₹93,621.58 | -₹10.43 |

## Fixed Cost Treatment

The analysis covers 57 inclusive calendar nights from the launch date through the latest cleaned order date.

- Night-enabled stores: 16
- Total store-nights: 912
- Total night fixed cost: ₹20,97,600
- Zero-order store-night cost: ₹36,800

Fixed costs are allocated even when a store has no delivered orders.

## Business Findings

1. Night delivery is not currently contribution-positive after fixed store costs.
2. Hyderabad and Gurugram have the weakest night contribution per order.
3. Bengaluru is closest to break-even.
4. Day operations generate substantially higher contribution per order.
5. Night operations need city-specific cost controls and demand improvements.

## Recommendation

Do not expand midnight operations uniformly across all cities. Prioritize improving store utilization, rider efficiency and order density. Evaluate each city against contribution margin before expanding.

## Supporting Files

- contribution_by_city_corrected.csv
- contribution_by_city_hour_corrected.csv

