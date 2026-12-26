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
