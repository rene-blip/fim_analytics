# FIM_analytics

Internship project using data and AI to create meaningful insights! End-to-end revenue analytics using Python, PostgreSQL, SQL and Power BI.

# Flowers In Mind | End-to-End Revenue Analytics

**Python · Pandas · PostgreSQL · SQL · Power BI**

## Project Overview

Developed an end-to-end data analytics workflow for Flowers In Mind, a floral retail and event services business.

The project integrates handwritten sales records and Shopify transactions into a PostgreSQL database, automates data validation using Python, and supports business decision-making through revenue, estimated profitability and revenue variability analysis.

**Objective:** Evaluate revenue contributions across Retail & Gifts, Corporate, Events & Installations, and Landscaping to better understand the business's revenue structure and financial uncertainty.

## Technology Stack

| Technology | Application |
|---|---|
| Python & Pandas | Data extraction, validation and transformation |
| PostgreSQL | Relational data storage |
| SQL | Revenue aggregation and profitability calculations |
| SQLAlchemy | Python–PostgreSQL integration |
| Power BI | Interactive business dashboard |
| Git & GitHub | Version control and documentation |

## Data Pipeline

```text
Excel / Shopify
       |
       v
Python + Pandas
(Data validation and standardisation)
       |
       v
PostgreSQL
(Raw transaction storage)
       |
       v
SQL Analytics
(Revenue and estimated profitability)
       |
       v
Power BI
(Interactive reporting)
```

The pipeline validates record identifiers, product descriptions, dates, revenue amounts and business classifications before loading manual sales data.

It supports repeated imports and automatically detects new annual manual-sales worksheets.

## Business Analysis

### 1. Revenue and Estimated Profitability

Analysed revenue across four business segments using SQL aggregations and management-provided cost assumptions.

- Retail & Corporate: 30% estimated costs
- Events & Landscaping: 20% estimated costs

These ratios are management estimates rather than independently verified expenses.

### 2. Revenue Variability

Calculated monthly mean revenue, standard deviation and coefficient of variation to compare revenue stability across business segments.

The analysis identified greater relative monthly variability in Landscaping and Events & Installations than in Corporate and Retail & Gifts.

### 3. Interactive Dashboard

Developed a Power BI dashboard featuring:

- Revenue and estimated profit KPIs
- Business segment revenue composition
- Monthly revenue trends
- Revenue versus estimated profit comparisons
- Interactive year filtering


## Power BI Dashboard

Interactive dashboard analysing revenue, estimated
profitability and business segment performance.

### 2025 Dashboard

![2025 Revenue Dashboard](reports/fim_analytics 2025 dashboard.png)

### 2026 Dashboard

![2026 Revenue Dashboard](reports/fim_analytics 2026 dashboard.pn)


## Project Structure

```text
src/              Python scripts
sql/              SQL analytical queries
reports/          Approved visualisations
requirements.txt  Python dependencies
README.md         Project documentation
```

## Limitations

- Profitability calculations rely on estimated cost ratios.
- Shopify financial-status, refund and tip treatment requires final reconciliation.
- Historical analysis primarily covers 2025–2026.
- The available monthly history limits reliable forecasting.
- Original business transactions and customer information are excluded from the public repository.

## Future Improvements

- Expand automated data-quality testing.
- Add revenue concentration and customer retention analysis.
- Evaluate simple forecasting baselines when sufficient historical data becomes available.

## Data Privacy

The project uses confidential operational business data. Raw records, customer information and database credentials are not included in this public repository.