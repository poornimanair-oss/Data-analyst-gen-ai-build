# Zippto Night Owl — 12 Business Questions and Answers

**Analysis period:** 28 September 2026 onwards, unless otherwise stated.

**Definitions:** Night = 00:00–03:59 IST. Results use cleaned data, exclude test orders, and classify refunds using their original delivered orders.

---

### Q1. How many delivered orders remain after cleaning across all 16 weeks?

**Answer:** 316,981 delivered orders.

**Evidence:** `src/analyze_questions.py` — Question 1.

### Q2. What is the net GMV by city since launch?

| Rank | City | Net GMV |
|---:|---|---:|
| 1 | Bengaluru | ₹32,123,771.74 |
| 2 | Mumbai | ₹29,164,027.49 |
| 3 | Gurugram | ₹17,017,372.66 |
| 4 | Hyderabad | ₹16,815,852.52 |

**Evidence:** `src/analyze_questions.py` — Question 2. Net GMV accounts for matched negative refund GMV.

### Q3. What share of delivered orders occurred at night?

**Answer:** 16.89%.

**Evidence:** `src/analyze_questions.py` — Question 3.

### Q4. What was the average order value (AOV) at night versus daytime?

- **Night AOV:** ₹475.08
- **Day AOV:** ₹575.30

**Evidence:** `src/analyze_questions.py` — Question 4.

### Q5. What was the on-time delivery rate at night versus daytime?

- **Night:** 80.31%
- **Day:** 66.58%

**Evidence:** `src/analyze_questions.py` — Question 5.

### Q6. What was the contribution margin per order at night versus daytime?

- **Night:** −₹25.62 per order
- **Day:** ₹94.88 per order

The calculation includes rider cost, ₹7 packaging cost, revenue assumptions, refunds and allocated fixed night-store costs.

**Evidence:** `src/analyze_questions.py` — Question 6.

### Q7. Which city had the most negative night contribution per order?

**Answer:** Hyderabad, at −₹56.49 per night order.

**Evidence:** `src/analyze_questions.py` — Question 7.

### Q8. What percentage of night customers placed at least two night orders?

**Answer:** 85.72%.

7,687 of 8,968 customers with at least one night order placed two or more.

**Evidence:** `src/analyze_questions.py` — Question 8.

### Q9. What was the refund rate at night versus daytime?

Refund rate = refunded GMV / original GMV.

- **Night:** 2.72%
- **Day:** 1.81%

**Evidence:** `src/analyze_questions.py` — Question 9.

### Q10. How many duplicate order rows were removed?

**Answer:** 3,702 duplicate rows.

- Raw rows: 340,249
- Rows after deduplication: 336,547

**Evidence:** `src/analyze_questions.py` — Question 10 and `src/clean_data.py`.

### Q11. How many raw rows had UTC-stamped timestamps?

**Answer:** 102,224 rows.

These are raw `created_at` values ending in `Z`.

**Evidence:** `src/analyze_questions.py` — Question 11.

### Q12. How did night orders per assigned user compare between free-delivery and control groups?

| Experiment group | Night orders | Assigned users | Orders per assigned user |
|---|---:|---:|---:|
| Free delivery | 15,754 | 21,098 | 0.746706 |
| Control | 13,589 | 20,902 | 0.650129 |

**Observed frequency lift:** +14.85%.

**Evidence:** `src/analyze_questions.py` — Question 12 and `src/experiment_analysis.py`.

---

## Experiment Interpretation

- Frequency difference: +0.096577 night orders per assigned customer.
- 95% confidence interval: 0.066960 to 0.126193.
- Welch test p-value: 1.661 × 10⁻¹⁰.
- Conversion difference: +0.35 percentage points; p = 0.383747 (not statistically significant).
- AOV difference: +₹0.99; p = 0.707181 (not statistically significant).
- Free-delivery contribution was reported as ₹34.43 per night order versus ₹