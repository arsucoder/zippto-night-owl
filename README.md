# Zippto Night Owl — Night Delivery Profitability Analysis

## Project Overview

Zippto launched midnight-to-4 AM delivery across four cities. This project evaluates whether night delivery creates sustainable business value or operates at a financial loss.

The analysis covers eight weeks after launch and uses order, customer, store, rider, cost and randomized experiment data.

## Business Objectives

- Evaluate night versus day delivery performance.
- Measure contribution margin and unit economics.
- Assess customer repeat behaviour.
- Evaluate the impact of free delivery through a randomized experiment.
- Recommend whether Zippto should expand, optimize or restrict night operations.

## Key Findings

| Metric | Result |
|---|---:|
| Delivered orders since launch | 173,726 |
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night contribution margin/order | −₹21.52 |
| Day contribution margin/order | ₹97.17 |
| Night repeat rate | 85.72% |
| Night on-time delivery | 80.31% |
| Free-delivery frequency lift | 14.79% |

## Repository Structure

```text
zippto-night-owl/
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_business_analysis.ipynb
│   └── 04_dashboard_development.ipynb
├── sql/
├── src/
├── dashboard/
│   └── app.py
├── reports/
│   ├── zippto_cfo_memo.md
│   └── ai_judgment.md
├── requirements.txt
└── README.md
```

## Methodology

1. Audited raw data for duplicate records, test orders, city spelling inconsistencies, timestamp formats and refund records.
2. Standardized timestamps to IST and city names.
3. Prepared cleaned order, refund and delivered-order datasets.
4. Calculated GMV, AOV, on-time delivery, repeat rate and contribution margin.
5. Evaluated the randomized free-delivery experiment.
6. Developed an interactive Streamlit dashboard.

## Contribution Margin Method

Net Revenue:

`0.22 × (GMV − Discount) + Delivery Fee`

Contribution Margin:

`Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost`

Night store costs include the full fixed-cost allocation across night-enabled store-nights, including store-nights with zero orders.

## Dashboard

Run the dashboard locally:

```bash
streamlit run dashboard/app.py
```

## Environment Setup

Create and activate a virtual environment:

```bash
py -m venv .venv
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Main Deliverables

- Data quality audit
- Unit economics analysis
- Twelve business-question answers with SQL
- Randomized experiment readout
- Interactive Streamlit dashboard
- CFO decision memo
- AI judgment documentation

## Business Recommendation

The current night operation has negative fully allocated contribution margin. The analysis recommends targeted optimization rather than blanket expansion or universal free delivery.

See `reports/zippto_cfo_memo.md` for the decision memo.

## Important Notes

- Currency: Indian Rupees (INR).
- Time zone: Asia/Kolkata (IST).
- Night period: 00:00 inclusive to 04:00 exclusive.
- Launch date: 28 September 2026.
- Analysis period: eight weeks after launch.