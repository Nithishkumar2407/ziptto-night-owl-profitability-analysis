# ZIPTTO NIGHT OWL – Midnight Delivery Profitability Analysis

## Project Overview

ZIPTTO NIGHT OWL is a data analytics project focused on evaluating the profitability of midnight grocery deliveries across four cities.

The project analyzes order performance between 12:00 AM and 4:00 AM IST, identifies operational and financial challenges, and evaluates the impact of a free-delivery experiment.

## Objectives

- Analyze midnight delivery performance across four cities.
- Identify and clean duplicate and invalid order records.
- Calculate revenue, costs, and contribution margins.
- Compare night and day business performance.
- Evaluate the impact of free delivery using an experiment.
- Build an interactive dashboard with business insights.

## Tools and Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Jupyter Notebook
- Streamlit
- Git and GitHub

## Data Cleaning

The data preparation process included:

- Identifying exact duplicate records.
- Detecting repeated order IDs.
- Removing duplicate orders while retaining one record per order ID.
- Excluding test orders.
- Standardizing city names.
- Converting timestamps into IST.
- Separating delivered, refunded, and cancelled orders.

**Data quality results:**
- Original rows: 340,249
- Duplicate order-ID excess rows removed: 3,702
- Test orders excluded after deduplication: 900
- Final cleaned rows: 335,647
- Cleaned delivered orders: 316,981

## Key Business Insights

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Midnight order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery rate | 80.31% |
| Day on-time delivery rate | 66.58% |
| Night contribution per order | -₹22.78 |
| Day contribution per order | ₹97.17 |

### City-Level Insight

Hyderabad recorded the lowest midnight contribution per order at **-₹53.96**, followed closely by Gurugram at **-₹52.41**.

### Free-Delivery Experiment

The experiment showed:
- 14.79% increase in night orders per assigned user.
- Conversion-rate difference was not statistically significant.
- Variable contribution per assigned user decreased by ₹12.30.

**Business recommendation:** Avoid a blanket free-delivery rollout. Test targeted offers with minimum order-value and contribution-margin controls.

## Interactive Dashboard

Explore the live dashboard:

[ZIPTTO NIGHT OWL – Live Dashboard](https://ziptto-night-owl-profitability-analysis-2dkcpjfcwvvyl4m3rhwlxp.streamlit.app/)

## Project Notebook

[View the Python Analysis Notebook](https://github.com/Nithishkumar2407/ziptto-night-owl-profitability-analysis/blob/main/notebooks/ZIPTTO_Night_Owl_Analysis.ipynb)

## Final Project Report

[View the Final Project Report](https://github.com/Nithishkumar2407/ziptto-night-owl-profitability-analysis/blob/main/reports/ZIPTTO_NIGHT_OWL_Final_Report.md)

## Business Recommendation

The analysis indicates that midnight operations are currently contribution-negative, unlike daytime operations.

The business should focus on reducing night operating costs, improving city-level efficiency, and using targeted promotions instead of offering free delivery to every customer.

## Conclusion

This project demonstrates how data cleaning, exploratory data analysis, financial calculations, experiment evaluation, and interactive visualization can support practical business decisions.

---
**Project:** ZIPTTO NIGHT OWL  
**Category:** Data Analytics  
**Focus:** Midnight Delivery Profitability Analysis
