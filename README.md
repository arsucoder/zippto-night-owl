# Zippto Night Owl 
### Night-Time Delivery Analytics | Unit Economics | A/B Testing | AI-Powered Business Intelligence

**Zippto Night Owl** is an end-to-end business analytics project investigating the profitability and growth impact of midnight-to-4 AM delivery operations across four cities.

The project combines data cleaning, SQL analytics, unit economics, randomized experiment evaluation, interactive visualization, forecasting capabilities and an AI-powered analytics assistant to help business stakeholders make evidence-based decisions.

---

## Live Dashboard

Zippto-night-owl - https://zippto-night-owl-arslan-eqbal.streamlit.app/

---

## 📌 Project Overview

Zippto launched a midnight-to-4 AM delivery service across four cities. After eight weeks, the business faced a strategic question:

**Does night-time delivery create sustainable growth, or is it destroying contribution margin?**

The CFO suspected that night operations were unprofitable, while the Growth team argued that overnight availability could build customer habits and increase retention.

To investigate this, the analysis evaluates operational performance, customer behavior, contribution margin and a randomized free-delivery experiment.

### Business objectives

- Evaluate night-time versus daytime order performance.
- Measure revenue, discounts and contribution margin.
- Identify cities with the weakest night-time unit economics.
- Measure repeat ordering among night-time customers.
- Evaluate the impact of free delivery using randomized experiment data.
- Assess whether the experiment's effect persists over time.
- Translate analytical findings into actionable business recommendations.

---

## 🎯 Key Findings

The analysis uses cleaned, delivered-order data and the business-defined reporting period.

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Order GMV | ₹83.06M | ₹13.94M |
| Average order value | ₹575.30 | ₹475.08 |
| Contribution margin/order | ₹97.17 | -₹21.52 |
| On-time delivery | 66.58% | 80.31% |

### Key business insights

**1. Night operations are loss-making on a fully allocated basis.**

Night contribution margin is -₹21.52 per order, compared with ₹97.17 during the day. The night calculation includes rider costs, packaging and allocated fixed night-store costs.

**2. Night-time demand represents a meaningful share of business activity.**

Night orders account for 16.89% of delivered orders since launch.

**3. Night customers demonstrate strong repeat behavior.**

The night repeat rate is 85.72% among customers with at least one night order since launch.

**4. Night delivery has better on-time performance.**

Night on-time delivery is 80.31%, compared with 66.58% during the day.

**5. City-level profitability differs substantially.**

Hyderabad has the weakest night contribution margin per order at -₹52.14. Gurugram records the largest total night contribution loss, approximately ₹2.65 lakh.

**6. Free delivery increases night-order frequency, but not necessarily profitable growth.**

The randomized experiment shows a 14.85% increase in night orders per assigned user for the free-delivery group. However, the contribution margin per assigned user is substantially lower in that group.

**7. The experiment effect weakens over time.**

The weekly frequency lift declines from 36.57% in the first week to approximately zero by the eighth week. This suggests that the initial effect may partly reflect novelty rather than a sustained behavioral change.

---

## 📊 Project Deliverables

| Deliverable | Description |
|---|---|
| Data quality audit | Duplicate detection, city standardization, timestamp correction, test-order removal and refund validation |
| Business metrics | SQL analysis answering 12 business questions |
| Unit economics | Revenue, rider costs, packaging, night-store allocation and contribution margin |
| Experiment analysis | Randomization checks, conversion, frequency, AOV, confidence intervals and significance testing |
| Interactive dashboard | City, time-band, week and experiment-group filters, KPI cards and order-level drill-down |
| CFO report | Consolidated findings, risks and strategic recommendations |
| AI judgment report | Documentation of AI assistance, validation and identified errors |
| AI analytics assistant | Natural-language questions answered using Python-calculated analytics |

---

## 🧮 Methodology

### 1. Data cleaning and quality assurance

The raw dataset contains more than 340,000 order records.

The cleaning process includes:

- Identification and removal of duplicate order records.
- Standardization of city names.
- Conversion of UTC timestamps into Indian Standard Time (IST).
- Removal of test orders.
- Separation of refund adjustment records from delivered orders.
- Validation of customer, order and city identifiers.
- Validation of delivery-duration and refund relationships.

Important cleaning results:

| Data quality check | Result |
|---|---:|
| Raw order rows | 340,249 |
| Duplicate order rows removed | 3,702 |
| Unique test orders removed | 900 |
| Clean delivered orders | 316,981 |
| Clean refund records | 10,005 |
| Raw UTC-stamped order rows | 102,224 |

Exact duplicate rows (1,133) are a subset of the 3,702 duplicate order rows, not an additional count.

### 2. Business metrics

The analysis answers 12 questions covering:

1. Total delivered orders across the complete reporting period.
2. Net GMV by city since launch.
3. Night order share.
4. Day versus night average order value.
5. Day versus night on-time delivery.
6. Contribution margin per order.
7. City with the weakest night contribution margin.
8. Night customer repeat rate.
9. Refund rate by time band.
10. Duplicate order rows removed.
11. Raw UTC timestamp count.
12. Free-delivery experiment impact on night-order frequency.

### 3. Unit economics

Contribution margin is calculated as:

**Net Revenue**

`22% × (GMV − Discount) + Delivery Fee`

**Contribution Margin**

`Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost`

The analysis includes fixed night-store costs for all 16 night-enabled stores across the 56-night reporting period, including store-nights with zero orders.

This is a fully allocated contribution-margin view, not necessarily the short-run avoidable cash cost of operating at night.

### 4. Experiment analysis

The experiment compares customers randomly assigned to:

- `free_delivery`
- `control`

The analysis evaluates:

- Randomization balance.
- Night-order conversion.
- Night orders per assigned user.
- Average order value.
- Contribution margin per assigned user.
- Confidence intervals and statistical significance.
- Weekly changes in experiment lift.

The analysis distinguishes between increased order frequency and profitable incremental growth.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytical calculations |
| Pandas, NumPy | Data cleaning and analysis |
| MySQL 8.0 | Relational database and SQL analysis |
| SQL | Business metrics, unit economics and experiment queries |
| SciPy, Statsmodels | Statistical testing and inference |
| Jupyter Notebook | Exploratory analysis and documentation |
| Streamlit | Interactive analytics dashboard |
| Plotly | Interactive visualizations |
| Groq API | AI-powered natural-language explanations |
| Git and GitHub | Version control and project publishing |

---

## 📁 Repository Structure

```text
zippto-night-owl/
│
├── data/
│   ├── raw/
│   │   ├── orders.csv
│   │   ├── customers.csv
│   │   ├── stores.csv
│   │   ├── riders.csv
│   │   ├── experiment_assignment.csv
│   │   ├── cost_rider_by_hour.csv
│   │   └── cost_sheet.json
│   │
│   └── processed/
│       ├── clean_orders.csv
│       ├── clean_delivered_orders.csv
│       └── clean_refunds.csv
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_business_analysis.ipynb
│   └── 04_dashboard_development.ipynb
│
├── sql/
│   ├── 01_data_quality.sql
│   ├── 02_business_metrics.sql
│   ├── 03_unit_economics.sql
│   └── 04_experiment_analysis.sql
│
├── src/
│   ├── chat_analytics.py
│   ├── experiment_statistics.py
│   └── import_to_mysql.py
│
├── chatbot/
│   └── chat_engine.py
│
├── dashboard/
│   └── app.py
│
├── reports/
│   ├── data_quality_audit.md
│   ├── zippto_cfo_memo.md
│   ├── ai_judgement.md
│   └── zippto_cfo_report.pdf
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 🚀 Run the Project Locally

### Prerequisites

- Python 3.10 or later.
- Git.
- MySQL 8.0 (required only if using the database import and SQL workflow).
- A Groq API key (required for the AI assistant).

### 1. Clone the repository

```bash
git clone https://github.com/arsucoder/zippto-night-owl.git
cd zippto-night-owl
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
py -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
MYSQL_PASSWORD=your_mysql_password
```

Replace the placeholder values with your own credentials.

Never commit `.env` or expose API keys in source code.

### 5. Launch the dashboard

From the project root:

```powershell
py -m streamlit run dashboard/app.py
```

Streamlit will provide a local URL, usually:

`http://localhost:8501`

---

## 🤖 AI-Powered Analytics Assistant

The project includes a natural-language analytics assistant integrated into the Streamlit dashboard.

Users can ask business questions such as:

- Which city has the weakest night-time profitability?
- Compare night orders across cities in October.
- How does night-time AOV compare with daytime AOV?
- Which market should receive priority for operational improvements?
- Show city performance over a selected date range.

### How it works

1. The user submits a natural-language question.
2. Python identifies the relevant analytical request.
3. The analytics module calculates the requested metrics.
4. Verified results are passed to the Groq language model.
5. The AI explains the results in business-friendly language.

The AI is used for interpretation and explanation. Python remains the source of truth for numerical calculations.

---

## 📈 Dashboard

The Streamlit dashboard includes:

- Delivered orders, GMV and AOV.
- Contribution margin per order.
- Night customer repeat rate.
- On-time delivery percentage.
- Day versus night performance.
- Weekly performance trends.
- City-level profitability.
- Experiment-group comparison.
- Order-level drill-down and CSV export.
- Natural-language analytics assistant.

---

## 📄 Reports and Documentation

Detailed project documentation is available in the `reports/` folder:

- `data_quality_audit.md` — cleaning decisions and validation results.
- `zippto_cfo_memo.md` — executive decision and recommendations.
- `zippto_cfo_report.pdf` — consolidated analytical report.
- `ai_judgement.md` — evaluation of AI assistance and validation.

---

## 💡 Business Recommendation

The analysis does not support blanket expansion of night-time delivery or unrestricted free-delivery incentives.

A more defensible strategy is to:

1. Optimize night operations city by city.
2. Investigate Hyderabad's particularly weak night contribution margin.
3. Review Gurugram's fixed-cost burden and operating model.
4. Preserve night availability where repeat demand and operational performance justify it.
5. Avoid broad free-delivery subsidies until incremental contribution economics improve.
6. Continue monitoring experiment performance to distinguish sustained habit formation from novelty effects.

The key strategic distinction is between **growing order frequency and creating profitable customer behavior**.

---

## ⚠️ Analytical Assumptions and Limitations

- Night is defined as 00:00–04:00 IST, with 04:00 excluded.
- Since-launch analysis begins on 28 September 2026.
- Delivered orders are used for the business performance analysis.
- Refund adjustments are treated separately and linked to their original orders.
- Fixed night-store cost is fully allocated across the relevant night operations, including zero-order store-nights.
- Fully allocated contribution margin should not be interpreted as avoidable short-run cash cost.
- Experiment results are based on the available assignment and observation period.
- A declining weekly treatment effect does not by itself establish the cause of that decline.
- Historical results do not guarantee future performance.

---

## 👤 Author

**Arslan**  
Data Analytics | Python | AI-Chatbot | MySQL | Business Intelligence 

Developed with ❤️ by arsu

*Built as an end-to-end analytics case study connecting data engineering, business intelligence, experimentation and AI-assisted decision support.*
