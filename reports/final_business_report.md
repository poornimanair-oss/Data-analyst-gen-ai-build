
# Zippto Night Owl
## Business Analysis Report

**Competition:** India AI Open – Round 2  
**Track:** Data Analyst (Build)  
**Analysis period:** 3 August 2026 – 23 November 2026  
**Launch date:** 28 September 2026  
**Prepared by:** Poornima Nair

---

# 1. Executive Summary

This project analyzes Zippto's night-time delivery operations to understand order patterns, customer behavior, delivery performance, refunds, and contribution margins.

The analysis uses the supplied order, customer, store, rider, experiment assignment, and cost datasets. Data preparation includes duplicate removal, city standardization, timestamp normalization, and test-order exclusion.

### Key Findings

- **316,981** delivered orders remained after data cleaning.
- **16.89%** of delivered orders since launch were placed during the night window (00:00–04:00 IST).
- Night-time average order value was **₹475.08**, compared with **₹575.30** during the day.
- Night on-time delivery performance was **80.31%**, compared with **66.58%** during the day.
- Night contribution margin averaged **−₹25.62 per order**, compared with **₹94.88 per day order**.
- Hyderabad recorded the most negative night contribution margin per order at **−₹56.49**.
- The night repeat-customer rate was **85.72%**.
- The observed night-order refund rate was **2.72%**, compared with **1.81%** during the day.
- The free-delivery experiment group recorded an observed **14.85% increase** in night orders per assigned customer compared with control.

### Overall Business Observation

Night-time delivery demonstrates stronger on-time performance and substantial repeat-customer engagement. However, its negative contribution margin indicates that the current operating cost structure requires attention.

The analysis suggests that Zippto should investigate city-level night operations, optimize store-night costs, and evaluate promotional effectiveness alongside profitability.


---

# 2. Dataset Overview

The analysis uses the following datasets supplied with Zippto Night Owl v1.1:

| Dataset | Purpose |
|---|---|
| orders.csv | Order transactions, delivery performance, refunds and timestamps |
| customers.csv | Customer information |
| stores.csv | Store and night-enabled status |
| riders.csv | Rider information |
| experiment_assignment.csv | Free-delivery experiment assignments |
| cost_sheet.json | Gross margin, packaging and night store costs |
| cost_rider_by_hour.csv | Hourly rider cost per order |

The raw order dataset contains approximately 340,000 rows covering 16 weeks of operations.

# 3. Data Preparation and Cleaning

Data cleaning was performed before calculating the business metrics.

## 3.1 Duplicate Removal

- Raw order rows: 340,249
- Rows after duplicate removal: 336,547
- Duplicate order rows removed: 3,702

Duplicate order IDs were checked for consistency across business fields before retaining one record.

## 3.2 City Standardization

Multiple spellings and abbreviations were consolidated into four standard city names:

- Bengaluru
- Mumbai
- Gurugram
- Hyderabad

The original 13 city representations were reduced to four standardized cities.

## 3.3 Timestamp Normalization

The dataset contains timestamps from two source systems:

- App timestamps were already in IST.
- Legacy POS timestamps were UTC-marked and converted to IST.

Raw UTC-marked timestamp rows: 102,224.

Timestamp normalization was necessary to correctly classify night and day orders.

## 3.4 Test Order Exclusion

Test orders were excluded from the analysis.

The cleaned analysis-ready dataset contains 335,647 rows after duplicate removal and test-order exclusion.

## 3.5 Refund Handling

Refunds were represented as separate negative transaction rows linked to their original orders.

For analysis:
- Refunds were matched to their original delivered orders.
- Original order timestamps and cities were used to classify refunds into night/day and city groups.
- Refund amounts were retained as negative GMV.
- Refund matching validation identified zero unmatched refunds among 5,677 refunds since launch.

### Night Operations Validation

SQL validation confirmed that all 29,343 delivered night orders originated from the 16 night-enabled stores. These stores recorded 32,291 night transactions, including 29,343 delivered, 1,695 refunded and 1,253 cancelled orders.

The 12 non-night-enabled stores recorded 1,251 night transactions, all of which were refunded. No delivered or cancelled night orders were observed at these stores.

This confirms that all completed night deliveries in the analysis were associated with designated night-enabled stores. Refunded records were retained because they are relevant to the financial and refund analysis.

# 4. Analysis Definitions

The following definitions were applied consistently:

| Metric definition | Rule |
|---|---|
| Night order | Order placed between 00:00 and 04:00 IST |
| Day order | Order outside the night window |
| Launch period | 28 September 2026 onwards |
| Delivered orders | Only delivered orders included in operational metrics |
| Net GMV | Delivered GMV minus refunded GMV |
| On-time delivery | Delivered minutes less than or equal to promised minutes |

All analysis uses cleaned data, excludes test orders and accounts for the mixed timestamp sources.


---

# 5. Contribution Margin Methodology

Contribution margin was calculated to evaluate the profitability of night and day delivery operations.

## 5.1 Revenue Calculation

Net revenue per delivered order was calculated using the supplied gross margin assumption:

Net Revenue = 22% × (GMV − Discount) + Delivery Fee

## 5.2 Variable Cost Calculation

The following variable costs were deducted:

- Rider cost per order, based on delivery hour.
- Packaging cost of ₹7 per order.

## 5.3 Night Store Cost Allocation

The supplied cost sheet specifies a fixed night store cost of ₹2,300 per night-enabled store per night.

This cost applies even when a store receives zero night orders.

The analysis accounts for:

- 16 night-enabled stores.
- 57 calendar nights since launch.
- 912 total store-nights.
- 896 store-nights with orders.
- 16 store-nights without orders.

Total fixed night store cost:

₹2,300 × 912 = ₹20,97,600

Fixed costs were included for all applicable store-nights rather than only store-nights with orders.

## 5.4 Refund Impact

Refunds were included as negative GMV transactions.

Their impact on contribution margin was calculated using the supplied 22% gross margin assumption.

Original delivery costs remain associated with the delivered order.

## 5.5 Contribution Margin Formula

Contribution Margin = Net Revenue − Rider Cost − Packaging Cost − Allocated Night Store Cost − Refund Impact

For day orders, the night store cost component is not applicable.

# 6. Business Performance Results

## 6.1 Overall Night vs Day Comparison

| Metric | Night | Day |
|---|---:|---:|
| Average Order Value | ₹475.08 | ₹575.30 |
| On-time Delivery | 80.31% | 66.58% |
| Contribution Margin / Order | −₹25.62 | ₹94.88 |
| Refund Rate | 2.72% | 1.81% |

## 6.2 City-wise Net GMV Since Launch

| Rank | City | Net GMV |
|---:|---|---:|
| 1 | Bengaluru | ₹32,123,771.74 |
| 2 | Mumbai | ₹29,164,027.49 |
| 3 | Gurugram | ₹17,017,372.66 |
| 4 | Hyderabad | ₹16,815,852.52 |

## 6.3 Night Contribution Margin by City

| City | Night Contribution Margin / Order |
|---|---:|
| Bengaluru | −₹5.61 |
| Mumbai | −₹13.36 |
| Gurugram | −₹55.24 |
| Hyderabad | −₹56.49 |

Hyderabad recorded the most negative night contribution margin per order.


---

# 7. Customer Behavior Analysis

## 7.1 Night Order Share

Night orders accounted for 16.89% of delivered orders since launch.

This indicates that night operations represent a meaningful part of Zippto's delivery activity.

## 7.2 Night Repeat Rate

- Customers with at least one night order: 8,968
- Customers with two or more night orders: 7,687
- Night repeat rate: 85.72%

The high repeat rate indicates strong recurring engagement among customers who use the night service.

## 7.3 Refund Rate Comparison

| Metric | Night | Day |
|---|---:|---:|
| Original GMV | ₹13,940,154.26 | ₹83,063,651.18 |
| Refunded GMV | ₹378,998.28 | ₹1,503,782.75 |
| Refund Rate | 2.72% | 1.81% |

Night orders recorded a higher refund rate than day orders, suggesting an opportunity to investigate night-time service quality and fulfillment issues.

# 8. Free-Delivery Experiment Analysis

The experiment compares customers assigned to two groups:

- Free delivery group
- Control group

The analysis includes all assigned customers, including those with zero night orders.

## 8.1 Experiment Results

| Metric | Free Delivery | Control |
|---|---:|---:|
| Assigned customers | 21,098 | 20,902 |
| Night orders | 15,754 | 13,589 |
| Average night orders per assigned customer | 0.746706 | 0.650129 |

Observed percentage lift:

14.85%

## 8.2 Statistical Validation

A Welch independent two-sample t-test was used to compare customer-level night-order averages.

| Statistical metric | Result |
|---|---:|
| Difference in means | 0.096577 |
| 95% confidence interval | 0.066960 to 0.126193 |
| T-statistic | 6.3914 |
| P-value | 1.661 × 10⁻¹⁰ |

The difference was statistically significant at the 5% level.

## 8.3 Interpretation and Limitations

The free-delivery group recorded a higher average number of night orders per assigned customer than the control group.

However, the available dataset documentation does not specify the customer assignment mechanism. Therefore, the result should be interpreted as an observed association rather than definitive causal evidence.

Statistical significance alone does not establish that the promotion improved profitability. Its incremental revenue and delivery costs should also be evaluated.


---

# 9. Business Recommendations

Based on the analysis, the following actions are recommended.

## 9.1 Review Night-Time Operating Costs

Night operations currently have a negative average contribution margin of ₹25.62 per order.

Zippto should investigate rider costs, store operating expenses, and order density to identify opportunities to improve night-time unit economics.

## 9.2 Prioritize City-Level Profitability Improvements

Hyderabad and Gurugram have the most negative night contribution margins per order.

Management should investigate store-level demand, delivery costs, and night order density in these cities before expanding night operations.

Bengaluru and Mumbai have comparatively better night contribution margins, although both remain negative.

## 9.3 Improve Night-Time Order Economics

Night AOV is lower than day AOV.

Zippto could evaluate minimum basket thresholds, relevant product bundles, and targeted promotions to improve order value without reducing customer retention.

## 9.4 Investigate Night-Time Refunds

The night refund rate is higher than the day refund rate.

The company should investigate refund reasons, order accuracy, product availability, and fulfillment issues during night operations.

## 9.5 Evaluate Free-Delivery Promotion Profitability

The free-delivery group recorded an observed 14.85% increase in night orders per assigned customer.

Before scaling the promotion, Zippto should evaluate incremental contribution margin, promotion costs, and customer retention.

## 9.6 Preserve Strong Night-Time Service Performance

Night-time on-time delivery performance was higher than day-time performance.

Zippto should investigate the operational practices contributing to this result and assess whether they can be applied to daytime operations.

# 10. Limitations

The analysis has the following limitations:

- The available documentation does not describe the experiment assignment mechanism.
- Statistical significance does not establish causality.
- The analysis covers the supplied 16-week dataset only.
- Refunds are separate transaction rows and were linked to original orders for classification.
- Contribution margin uses the cost assumptions supplied in the competition dataset.
- The analysis does not establish the long-term profitability of the free-delivery promotion.

# 11. Conclusion

The analysis highlights a clear difference between night-time customer engagement and night-time unit economics.

Night operations demonstrate strong repeat-customer engagement and better on-time delivery performance. However, their negative contribution margin indicates that operating costs require careful management.

The strongest opportunity is to improve night-time profitability through city-level operational optimization, better refund management, and evidence-based promotion decisions.

Zippto should focus on profitable growth rather than increasing night order volume alone.

---

**End of Report**

