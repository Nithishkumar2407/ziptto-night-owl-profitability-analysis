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

