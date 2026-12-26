# Zippto Night Owl — Business & Data Analytics Dashboard

**India AI Open | Round 2 | Data Analyst Track**

An end-to-end analytics project exploring the business performance, operational efficiency and profitability of a late-night food-delivery service.

## Live Dashboard

**Streamlit Dashboard:** https://zippto-night-owl-data-analytics.streamlit.app/

## Project Overview

This project combines data cleaning, exploratory analysis, SQL, customer-level experiment analysis and an interactive Streamlit dashboard to translate operational data into business recommendations.

## Key Analysis Areas

- Order, GMV, refund and revenue analysis
- Day versus night performance
- City-level performance and contribution margin
- Delivery efficiency and operating costs
- Customer repeat behaviour
- Free-delivery experiment: conversion, frequency, AOV, contribution and weekly trends
- Data-quality validation and AI-judgement reflection

## Main Deliverables

- **Final Business Report:** [View Final Business Report](https://github.com/poornimanair-oss/zippto-night-owl-analytics/blob/main/reports/final_business_report.md)
- **CFO Decision Memo (PDF):** [View CFO Decision Memo](https://github.com/poornimanair-oss/zippto-night-owl-analytics/blob/main/reports/Zippto_Night_Owl_CFO_Decision_Memo.pdf)
- **CFO Decision Memo (Markdown):** [View CFO Memo](https://github.com/poornimanair-oss/zippto-night-owl-analytics/blob/main/reports/cfo_decision_memo.md)
- **Experiment Analysis:** [View Experiment Analysis](https://github.com/poornimanair-oss/zippto-night-owl-analytics/blob/main/reports/experiment_analysis_report.md)
- **AI Judgement and Validation:** [View AI Judgement](https://github.com/poornimanair-oss/zippto-night-owl-analytics/blob/main/reports/ai_judgment.md)
- **12 Business Questions:** [View Answers and Evidence](https://github.com/poornimanair-oss/zippto-night-owl-analytics/blob/main/reports/12_business_questions_answer_table.md)

## Technologies Used

Python, Pandas, NumPy, SciPy, DuckDB, SQL, Streamlit, Plotly, Git and GitHub.

## Repository Structure

```text
dashboard/          Streamlit dashboard
deployment_data/    Aggregated dashboard-safe CSV files
src/                Cleaning, analysis and experiment scripts
sql/                SQL validation and analytical queries
reports/            Business report, CFO memo and experiment findings
data/               Raw competition data (not committed)
```

## Run Locally

```bash
git clone https://github.com/poornimanair-oss/zippto-night-owl-analytics.git
cd zippto-night-owl-analytics
pip install -r requirements.txt
streamlit run dashboard/app.py
```

The deployed dashboard reads the aggregated CSV files in `deployment_data/`. Raw competition data is excluded from the public repository.

## Methodology Notes

- Night is defined as 00:00–03:59 IST.
- The launch period begins 28 September 2026.
- App timestamps were already in IST; legacy POS timestamps were converted from UTC to IST.
- Refunds are separate negative rows and are linked to original delivered orders for classification.
- The free-delivery assignment mechanism is undocumented; experiment results are therefore described as observed associations, not definitive causal effects.
- The dashboard uses aggregate data. Customer-level repeat and experiment statistics are calculated in the full-data analysis scripts.

---

*India AI Open Round 2 — Data Analyst Build.*