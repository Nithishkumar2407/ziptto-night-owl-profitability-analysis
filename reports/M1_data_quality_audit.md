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



