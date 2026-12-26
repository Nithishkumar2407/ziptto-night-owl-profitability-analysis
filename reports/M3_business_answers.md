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
