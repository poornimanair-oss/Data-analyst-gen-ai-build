# Zippto Night Owl – Business & Data Analytics Dashboard

**India AI Open | Round 2 | Data Analyst Track**

An end-to-end data analytics project exploring the business performance, operational efficiency, and profitability of a late-night food delivery service.

## Project Overview

Zippto Night Owl analyzes food delivery operations across day and night periods to understand order trends, revenue performance, delivery efficiency, operating costs, and the impact of a night-time free-delivery experiment.

The project combines exploratory data analysis, business metrics, statistical analysis, and an interactive Streamlit dashboard to translate data into actionable business insights.

## Business Objectives

- Compare day versus night business performance.
- Analyze GMV, revenue, discounts, refunds, and contribution.
- Identify city-level performance differences.
- Evaluate delivery efficiency and operational costs.
- Examine customer repeat behavior using the competition dataset.
- Assess the night-time free-delivery experiment.
- Develop data-driven business recommendations.

## Key Analysis Areas

1. Order and revenue analysis
2. Day versus night performance
3. City-level business performance
4. Delivery and operational efficiency
5. Customer repeat behavior
6. Night-time free-delivery experiment
7. Cost and profitability analysis

## Interactive Dashboard

The project includes a Streamlit dashboard designed to explore business performance through interactive filters, KPI summaries, and visualizations.

### Dashboard Features

- Business performance KPIs
- Revenue and contribution analysis
- City-level performance comparison
- Day versus night analysis
- Hourly order and contribution trends
- Weekly performance trends
- Experiment group comparison
- Ask the Data – rule-based business Q&A
- Aggregate data explorer with CSV export

**Live Dashboard:** [Add Streamlit Cloud URL after deployment]

## Technologies Used

- Python
- Pandas
- NumPy
- Plotly
- Streamlit
- Statistical Analysis
- Git and GitHub

## Project Structure

```text
Data-analyst-gen-ai-build/
│
├── dashboard/
│   └── app.py
│
├── deployment_data/
│   ├── orders_summary.csv
│   └── store_summary.csv
│
├── src/
│   └── analyze_questions.py
│
├── data/                         # Raw competition data (not committed)
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Running the Dashboard Locally

### 1. Clone the repository

```bash
git clone https://github.com/poornimanair-oss/Data-analyst-gen-ai-build.git
```

### 2. Navigate to the project directory

```bash
cd Data-analyst-gen-ai-build
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard uses the aggregated CSV files available in the `deployment_data/` directory.

## Data and Methodology Notes

- Raw competition datasets are excluded from the public repository.
- The deployed dashboard uses aggregated data for exploration and visualization.
- Experiment comparisons are descriptive and should not automatically be interpreted as causal effects.
- Some customer-level metrics and analyses require the original competition dataset and are not available in the aggregate deployment files.
- Contribution metrics should be interpreted according to the cost components included in the analysis.

## Project Report

**Final Analysis Report:** [Add public report link]

## Competition Submission

This repository contains the analytical work, source code, and interactive dashboard developed for the India AI Open Round 2 Data Analyst Build challenge.

---

*Developed as part of the India AI Open Round 2 Data Analyst Build competition.*