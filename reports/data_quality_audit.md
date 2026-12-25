# Zippto Night Owl — Data Quality Audit

**Project:** Zippto Night Owl  
**Audit stage:** Raw data assessment and cleaning validation  
**Analysis period:** 28 September–22 November 2026  
**Timezone standard:** Asia/Kolkata (IST)

## 1. Executive summary

The original orders dataset contained **340,249 rows**. The audit identified duplicate order records, inconsistent city names, mixed timestamp conventions, test orders and separate refund adjustment records.

After deduplication, test-order removal and separation of refund records, the cleaned datasets contain:

| Dataset | Final rows |
|---|---:|
| Clean delivered orders | 316,981 |
| Clean non-refund orders, including cancelled orders | 325,642 |
| Clean refund adjustments | 10,005 |
| Experiment assignments | 42,000 |

The cleaned delivered-order table passed the implemented validation checks for duplicate order IDs, missing critical fields, standardized city names and invalid delivery records.

## 2. Raw data inventory

| Source file | Raw records |
|---|---:|
| orders.csv | 340,249 |
| customers.csv | 42,000 |
| stores.csv | 28 |
| riders.csv | 240 |
| experiment_assignment.csv | 42,000 |
| cost_rider_by_hour.csv | 24 |
| cost_sheet.json | 1 configuration file |

The orders dataset contained 15 columns. Refund adjustments were present as separate negative-value records linked to their original orders.

## 3. Data quality issues and corrections

### Issue 1 — Duplicate order records

**Finding**

- Raw order rows: 340,249.
- Exact duplicate rows: 1,133.
- Order IDs appearing more than once: 3,702.
- Total duplicate order rows removed: 3,702.
- Unique order IDs after deduplication: 336,547.

The 1,133 exact duplicates are a subset of the 3,702 duplicate rows; they must not be added together.

**Correction**

Deduplicated the orders dataset using the logical order identifier, retaining one record per order ID.

**Result**

336,547 rows remained after deduplication.

### Issue 2 — Inconsistent city names

**Finding**

The raw dataset used multiple spellings and aliases for the same four cities.

| Standard city | Raw variants and affected rows | Total affected rows |
|---|---|---:|
| Bengaluru | Bengaluru: 80,300; bengaluru: 11,624; Bangalore: 11,578; BLR: 11,501 | 125,003 |
| Mumbai | Mumbai: 72,839; Bombay: 15,687; mumbai: 15,577 | 104,103 |
| Gurugram | Gurugram: 42,640; Gurgaon: 9,228; gurugram: 9,088 | 60,956 |
| Hyderabad | Hyderabad: 42,111; hyderabad: 9,041; Hyd: 9,035 | 60,187 |
| **Total** | | **340,249** |

**Correction**

Mapped all recognized aliases and capitalization variants to four standardized city names:

- Bengaluru
- Mumbai
- Gurugram
- Hyderabad

**Result**

All cleaned delivered-order records have standardized city values. No unmapped cities remained in the final validation.

### Issue 3 — Mixed timestamp conventions

**Finding**

The raw orders dataset contained two timestamp conventions:

| Source system | Raw rows | Timestamp convention |
|---|---:|---|
| app | 238,025 | Naive timestamps representing IST |
| legacy_pos | 102,224 | UTC timestamps marked with `Z` |
| **Total** | **340,249** | |

The two sources could not safely be interpreted using the same timezone conversion.

**Correction**

- App timestamps were interpreted as Asia/Kolkata local time and localized to IST.
- Legacy POS timestamps were parsed as UTC and converted to Asia/Kolkata.
- Derived order dates and hours were calculated using the resulting IST timestamps.

**Result**

All cleaned timestamps used for analysis were standardized to IST. The raw UTC-stamped record count was **102,224**.

### Issue 4 — Test orders

**Finding**

- Raw test-order rows: 917.
- Duplicate copies among those rows: 17.
- Unique test orders after deduplication: 900.

**Correction**

Removed test orders after deduplication so duplicate copies were not counted as separate test orders.

**Result**

900 unique test orders were removed.

### Issue 5 — Refund adjustments stored as separate records

**Finding**

Refunds were represented as separate negative-GMV adjustment rows linked to original orders using an order ID with an `-R` suffix.

- Raw refund rows: 10,128.
- Unique refund IDs: 10,005.
- Duplicate refund rows: 123.
- Refund GMV after deduplication: **−₹33,74,553.45**.
- Unmatched refund records: 0.
- Refund records linked to delivered original orders: 10,005.

Refund records had negative GMV and were not ordinary delivered-order records.

**Correction**

- Deduplicated refund adjustment IDs.
- Extracted the original order ID by removing the `-R` suffix.
- Validated that each refund linked to a delivered original order.
- Stored refunds separately from the clean order table.
- Retained negative refund GMV so refunds could reduce net GMV in financial analysis.

**Result**

10,005 unique refund adjustments were retained in `clean_refunds.csv`. No unmatched refund records remained.

## 4. Row-count reconciliation

The original orders dataset reconciles as follows:

| Processing stage | Rows | Change |
|---|---:|---:|
| Raw orders | 340,249 | — |
| After order deduplication | 336,547 | −3,702 |
| After test-order removal | 335,647 | −900 |
| Clean non-refund orders | 325,642 | −10,005 |
| Clean refund adjustments | 10,005 | Separated dataset |

The clean non-refund order table contains:

| Status | Rows |
|---|---:|
| Delivered | 316,981 |
| Cancelled | 8,661 |
| **Total** | **325,642** |

The 10,005 refund adjustments are stored separately and are not included in the 325,642 non-refund order records.

## 5. Final validation results

The following checks were performed on the cleaned data.

| Validation check | Result |
|---|---:|
| Duplicate IDs in clean delivered orders | 0 |
| Missing order IDs | 0 |
| Missing customer IDs | 0 |
| Missing city values | 0 |
| Missing GMV values | 0 |
| Missing order dates | 0 |
| Unmapped city names | 0 |
| Invalid delivered-order records | 0 |
| Remaining test orders | 0 |
| Refunds without matching delivered orders | 0 |
| Duplicate refund IDs | 0 |
| Refund rows with non-negative GMV | 0 |
| Refund rows with incorrect status | 0 |

The clean delivered-order table contains **316,981 unique delivered orders**.

## 6. Analytical definitions and treatment

The following rules were applied consistently in the business analysis:

- **Night period:** Orders placed from 00:00 inclusive to 04:00 exclusive, IST.
- **Day period:** All other hours.
- **Launch date:** 28 September 2026, 00:00 IST.
- **Since launch:** Orders on or after the launch date.
- **Delivered orders:** Used for the 12 business questions unless a question explicitly requires refund adjustments or experiment assignments.
- **Refunds:** Treated as negative adjustments and linked to their original delivered orders.
- **On-time delivery:** `delivered_minutes <= promised_minutes`, using each order's promised delivery time rather than a fixed threshold.
- **Timezone:** All analysis dates and hour bands use IST.

## 7. Impact on business analysis

These corrections matter because:

1. Duplicate orders would inflate order volume, GMV and customer frequency.
2. Inconsistent city names would split city-level metrics and distort city rankings.
3. Incorrect timezone interpretation would misclassify night orders and shift launch-period dates.
4. Test orders would introduce non-customer activity into operating metrics.
5. Refunds must reduce net GMV rather than be counted as additional positive orders.
6. Correct order-level promised delivery times are necessary for valid on-time performance measurement.

## 8. Audit conclusion

The raw data required multiple corrections before it could support reliable financial and operational analysis.

After deduplication, test-order removal, city standardization, timezone normalization and refund separation, the cleaned datasets passed the implemented validation checks.

The resulting datasets were used for the business metrics, unit economics, experiment analysis and dashboard.

**Important limitation:** Raw-data issue counts in this audit are based on the raw-file audit. The MySQL validation queries independently verify the cleaned tables; they do not reproduce every raw-file issue count.