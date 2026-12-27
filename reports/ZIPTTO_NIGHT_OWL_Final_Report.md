# ZIPTTO NIGHT OWL – Final Project Report


---

# M1 – Data Quality Audit



## 1. Raw Dataset



- Original order rows: 340,249

- Exact duplicate rows identified: 1,133

- Repeated order-ID excess rows identified: 3,702

- Unique order IDs after deduplication: 336,547



## 2. Duplicate Records



- Identified 1,851 order IDs appearing exactly twice.

- Their business fields matched, apart from city spelling and timestamp representation.

- Timestamps matched after timezone normalization.

- Retained one record per order ID.



## 3. Test Orders



- Test rows before deduplication: 917

- Test rows after deduplication: 900

- Test orders excluded from the analysis.



## 4. City Standardization



| Original values | Standardized city |

|---|---|

| Bengaluru, bengaluru, Bangalore, BLR | Bengaluru |

| Mumbai, mumbai, Bombay | Mumbai |

| Gurugram, gurugram, Gurgaon | Gurugram |

| Hyderabad, hyderabad, Hyd | Hyderabad |



## 5. Timestamp Standardization



**Raw timestamp audit:**



- App timestamp rows: 238,025.

- Legacy POS timestamp rows: 102,224.

- Raw UTC-formatted timestamp rows (identified by the `Z` suffix): 102,224.



**Cleaned dataset:**



- App timestamps: 234,761 rows, localized to Asia/Kolkata (IST).

- Legacy POS timestamps: 100,886 rows, converted from UTC to Asia/Kolkata (IST).

- Total cleaned timestamps: 335,647.

- All 335,647 exported IST timestamps parsed successfully, with zero invalid timestamps.

- All exported timestamps carry the +05:30 IST offset.



## 6. Missing Values



- Raw dataset missing promo_code: 280,899.

- Cleaned dataset missing promo_code: 277,075 (optional field).

- Raw dataset missing delivered_minutes: 18,921.

- Cleaned dataset missing delivered_minutes: 18,666.

- All 18,666 missing delivered_minutes records in the cleaned dataset belong to refunded (10,005) or cancelled (8,661) orders.

- No delivered orders were affected by missing delivered_minutes.



## 7. Final Cleaned Dataset



| Category | Rows |

|---|---:|

| All cleaned orders | 335,647 |

| Delivered orders | 316,981 |

| Refunded orders | 10,005 |

| Cancelled orders | 8,661 |



## 8. Cleaning Output



The cleaning process generated:



- `data/cleaned/orders_cleaned_all.csv`

- `data/cleaned/delivered_orders.csv`

- `data/cleaned/refunds.csv`

- `data/cleaned/cancelled_orders.csv`



## 9. Data Quality Outcome



The cleaned dataset excludes duplicate order IDs and test orders, standardizes city names and timestamps, and separates delivered, refunded, and cancelled orders for analysis.





---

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



---

# M3 – Business Questions and Answers

Analysis period: Since 28 September 2026, 00:00 IST, unless otherwise specified.
Night definition: 00:00–03:59 IST.
Data basis: Cleaned and delivered orders.

| Q | Business question | Calculation / query logic | Final answer |
|---|---|---|---|
| 1 | How many delivered orders remain after cleaning? | Count all cleaned delivered orders across the dataset. | 316,981 orders |
| 2 | What is net GMV by city since launch? | Delivered GMV plus signed negative refund GMV, grouped by original order city. | Bengaluru: ₹32,123,771.74; Mumbai: ₹29,164,027.49; Gurugram: ₹17,017,372.66; Hyderabad: ₹16,815,852.52 |
| 3 | What share of orders since launch are night orders? | Night delivered orders / all delivered orders since launch × 100. | 16.89% (29,343 / 173,726) |
| 4 | What is average order value at night versus day? | Average GMV per delivered order, grouped by night/day. | Night: ₹475.08; Day: ₹575.30 |
| 5 | What percentage of deliveries are on time? | Delivered orders where delivered_minutes <= promised_minutes, divided by delivered orders in each period. | Night: 80.31%; Day: 66.58% |
| 6 | What is contribution margin per order at night versus day? | Net revenue minus rider cost, packaging and applicable night store costs, divided by delivered orders. Includes zero-order store-night costs. | Night: -₹22.78; Day: ₹97.17 |
| 7 | Which city has the most negative night contribution margin per order? | Compare city-level night contribution after all applicable fixed costs, divided by night orders. | Hyderabad: -₹53.96 per order |
| 8 | What is the night repeat rate? | Customers with 2 or more night orders / customers with at least 1 night order × 100. | 85.72% (7,687 / 8,968 customers) |
| 9 | What is the refund GMV percentage for night versus day? | Absolute refunded GMV / original delivered GMV, classified using original order timestamp. | Night: 2.72%; Day: 1.81% |
| 10 | How many duplicate order rows were removed? | Count excess rows from repeated order IDs during cleaning. | 3,702 rows |
| 11 | How many raw rows contain UTC timestamps? | Count raw order timestamps represented in UTC format. | 102,224 rows |
| 12 | How many night orders per assigned user occurred in free-delivery versus control? | ITT: post-assignment night orders / all assigned users, including zero-order users. Relative lift = (treatment average / control average - 1) × 100. | Control: 0.6375; Free delivery: 0.7317; Relative lift: +14.79% |

## Q12 Experiment group details

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Users with night orders | 4,417 | 4,526 |
| Post-assignment night orders | 13,324 | 15,438 |
| Night orders per assigned user | 0.6375 | 0.7317 |
| Conversion rate | 21.13% | 21.45% |

## Important methodology notes

- All timestamps are interpreted in Asia/Kolkata.
- Refunds are linked to their original orders and classified using the original order timestamp.
- Net GMV uses the signed negative refund GMV.
- Night contribution includes all 16 night-enabled stores and zero-order store-nights.
- The experiment analysis uses an intention-to-treat denominator, including customers who placed zero orders.
- The experiment assignment file contains date-only assignment values. The current script interprets these as midnight UTC (05:30 IST). This timing assumption requires confirmation from the source documentation.
- The analysis covers the available dataset through 23 November 2026.


---

# M4 – Free Delivery Experiment Analysis

## 1. Experiment objective

Evaluate whether free delivery increases night-time ordering and whether the additional orders improve contribution.

## 2. Experiment population

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Users with night orders | 4,417 | 4,526 |
| Post-assignment night orders | 13,324 | 15,438 |
| Zero-order users | 16,485 | 16,572 |

Total assigned users: 42,000.

## 3. Primary ITT results

| Metric | Control | Free delivery |
|---|---:|---:|
| Night orders per assigned user | 0.6375 | 0.7317 |
| Conversion rate | 21.13% | 21.45% |

Relative lift in night orders per assigned user: +14.79%.

The treatment group generated more night orders per assigned user than the control group.

## 4. Statistical significance

| Metric | Result |
|---|---|
| Difference in orders per assigned user | +0.0943 |
| 95% confidence interval | +0.0652 to +0.1234 |
| p-value | 2.23 × 10^-10 |
| Conversion-rate difference | +0.32 percentage points |
| Conversion-rate p-value | 0.423 |

The increase in orders per assigned user is statistically significant. The conversion-rate difference is not statistically significant at the 5% level.

## 5. Contribution impact

| Metric | Control | Free delivery |
|---|---:|---:|
| Variable contribution per assigned user | ₹39.53 | ₹27.23 |

Difference in variable contribution per assigned user: -₹12.30.

95% confidence interval: -₹13.95 to -₹10.64.

p-value: 5.19 × 10^-48.

The treatment group generated more orders but lower variable contribution per assigned user.

Note: This experiment comparison excludes fixed night store costs. Those costs are included separately in the M2 overall night profitability analysis.

## 6. Business interpretation

Free delivery increased night order frequency by 14.79%, but the additional order volume did not translate into better variable contribution.

The results indicate that the additional delivery activity and reduced delivery-fee revenue outweighed the incremental benefit from order volume.

## 7. Recommendation

Do not introduce blanket free delivery for all night customers.

Instead:
- Test targeted offers for selected customer segments.
- Set minimum order value or contribution-margin conditions.
- Monitor contribution per assigned user, not just order growth.
- Evaluate city-level profitability before expanding promotions.

## 8. Limitations and assumptions

- The analysis uses an intention-to-treat approach, including assigned users with zero orders.
- Orders placed before the recorded assignment timestamp are excluded.
- The assignment file contains date-only values. The current analysis interprets these as midnight UTC (05:30 IST). This timing assumption requires confirmation from source documentation.
- The weekly analysis indicates that the order lift declined over time. Week 8 is incomplete, and weekly p-values were not adjusted for multiple comparisons.
- A declining lift may indicate a novelty effect, but this analysis alone cannot prove that explanation.
- City allocation balance was checked, but one balance check does not prove that every aspect of randomization was successful.

## 9. Final conclusion

Free delivery increased night ordering frequency, but reduced variable contribution per assigned user. The business should prioritize profitable, targeted promotions rather than blanket free delivery.

## Additional metric – Average Order Value

| Metric | Control | Free delivery |
|---|---:|---:|
| Average order value (GMV per night order) | ₹474.72 | ₹475.33 |

The average order values were very similar between the two groups. The higher order frequency in the free-delivery group did not produce a meaningful increase in average order value.



---

# CFO Decision Memo – ZIPTTO NIGHT OWL

**To:** Chief Financial Officer  
**Subject:** Night Delivery Profitability and Free-Delivery Experiment  
**Analysis period:** 28 September – 23 November 2026

## Decision

Do not expand free delivery across all night orders. Night operations are currently contribution-negative after rider, packaging and night-store costs. Continue only with targeted improvements and contribution guardrails.

## Three evidence points

**1. Night operations are loss-making.**

- Night delivered orders: 29,343.
- Total night contribution: -₹6,68,313.43.
- Contribution per night order: -₹22.78.
- Day contribution per order: ₹97.17.

**2. Profitability differs by city.**

- Bengaluru: -₹2.68 per night order.
- Mumbai: -₹10.43.
- Gurugram: -₹52.41.
- Hyderabad: -₹53.96.

Hyderabad and Gurugram need priority review. Bengaluru is closest to night profitability.

**3. Free delivery increased frequency but reduced contribution.**

- Orders per assigned user increased by 14.79%.
- Conversion difference was only +0.32 percentage points and was not statistically significant.
- Variable contribution per assigned user decreased from ₹39.53 to ₹27.23.
- Difference: -₹12.30 per assigned user.

## Recommended actions

1. Avoid a blanket free-delivery rollout.
2. Test targeted offers with minimum order value and contribution guardrails.
3. Review night-store coverage and operating costs in Hyderabad and Gurugram.
4. Monitor contribution per order and per assigned user before expanding the experiment.

## Risks and limitations

- Experiment assignment timestamps are date-only; the analysis uses an explicitly disclosed timestamp assumption.
- Week 8 is incomplete, so novelty effects are not proven.
- Experiment contribution comparison excludes fixed night-store costs.
- Results describe the observed analysis period and should not be treated as a guarantee of future performance.

**CFO conclusion:** Improve city-level economics and validate targeted promotions before scaling night operations.


---

# M7 – AI Usage and Judgment

## Where AI helped

AI assistance was used to support the analysis workflow, including:
- Structuring the data-cleaning and analysis workflow.
- Helping develop and debug Python analysis scripts.
- Explaining statistical comparisons for the free-delivery experiment.
- Organising findings into business reports and dashboard sections.

## How the results were checked

AI-generated suggestions and calculations were not accepted without verification.

Checks included:
- Comparing raw, cleaned and delivered row counts.
- Checking duplicate order IDs after cleaning.
- Validating timestamp conversion to IST.
- Recalculating night-store costs across the full calendar period.
- Reconciling hourly and city-level contribution totals.
- Checking experiment group sizes and statistical outputs against the source data.

## One important mistake caught

An initial contribution-cost calculation used the last delivered-order date to determine the fixed night-store cost period. This omitted zero-order store-nights.

The calculation was corrected using the last timestamp in the complete cleaned order dataset and a calendar covering all night-enabled stores. The corrected total fixed night-store cost was ₹20,97,600, including ₹36,800 for zero-order store-nights.

Another validation caught that counting legacy POS source rows was not the same as counting actual UTC-formatted timestamps. The verified raw UTC timestamp count is 102,224.

## My judgment

AI was useful for speeding up coding, debugging and organising the analysis. However, I treated its outputs as suggestions rather than unquestionable facts.

I checked important results against the source datasets, independent calculations and reconciliation checks. Final business conclusions were based on verified calculations and documented limitations.
