# M7 — AI Judgment: Use, Verification and Limitations

## 1. Where AI helped

AI assisted with several parts of the Zippto Night Owl project:

- **Data preparation:** helped develop Python code for cleaning duplicate records, standardizing city names, separating refunds and converting UTC timestamps to IST.
- **Business analysis:** helped structure SQL queries and calculate night-versus-day performance, contribution margin, repeat rate and refund rate.
- **Experiment analysis:** helped calculate treatment effects, confidence intervals, statistical significance and weekly changes in night-order frequency.
- **Dashboard development:** helped build the Streamlit dashboard, including filters, KPI cards, visualizations and order-level CSV export.
- **Communication:** helped organize the findings into a CFO decision memo.

## 2. How AI-generated outputs were verified

AI-generated code and conclusions were not accepted without checks.

- Compared cleaned row counts against raw dataset counts and documented data-quality removals.
- Checked that duplicate order IDs, duplicate refund IDs, test orders and invalid timestamps were eliminated from the relevant cleaned datasets.
- Reconciled dashboard KPIs against independently calculated analysis results.
- Verified city-level and hour-band contribution margins against the unit-economics calculations.
- Checked experiment denominators against the full assigned-user population, including users with zero night orders.
- Tested the dashboard's filters and downloaded CSV against the selected city and hour-band results.

## 3. One instance where AI was wrong or incomplete

During the initial SQL analysis, an on-time delivery calculation used a fixed threshold of 30 minutes.

This was not the correct definition for the project. The appropriate comparison is each order's actual delivery time against its own promised delivery time:

`delivered_minutes <= promised_minutes`

The calculation was corrected and the dashboard uses the order-specific promised SLA.

This demonstrated why AI-generated business logic must be checked against the dataset definitions rather than accepted automatically.

## 4. What I learned

AI accelerated coding, analysis and documentation, but it did not replace analytical judgment.

The analyst remains responsible for:
- Understanding business definitions.
- Checking assumptions and data quality.
- Validating calculations independently.
- Distinguishing statistical evidence from causal explanations.
- Making the final business recommendation.

**Conclusion:** AI was used as an analytical assistant, while data validation and business decisions remained subject to independent review.