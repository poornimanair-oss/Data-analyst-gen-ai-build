# M4 — Night Free-Delivery Experiment Analysis

## 1. Objective

Evaluate the observed relationship between the free-delivery experiment and night-order performance (00:00–03:59 IST), including conversion, order frequency, average order value (AOV), contribution margin and weekly trends.

The experiment groups were `control` and `free_delivery`.

**Experiment period:** 28 September 2026 onwards, through the available dataset period.

**Analysis population:** 42,000 assigned customers, including customers who placed no night orders.

## 2. Experiment Performance

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned customers | 20,902 | 21,098 |
| Converted customers | 4,426 | 4,542 |
| Conversion rate | 21.18% | 21.53% |
| Night orders | 13,589 | 15,754 |
| Orders per assigned customer | 0.6501 | 0.7467 |
| Night AOV (GMV) | ₹474.54 | ₹475.54 |

The free-delivery group recorded 2,165 more night orders than the control group.

## 3. Statistical Testing

A significance threshold of p < 0.05 was used.

### 3.1 Conversion Rate

- Control: 21.18%
- Free delivery: 21.53%
- Difference: +0.35 percentage points
- 95% confidence interval: −0.43 to +1.14 percentage points
- Chi-square p-value: 0.383747

**Finding:** No statistically significant conversion-rate difference was detected.

### 3.2 Night Orders per Assigned Customer

- Control: 0.650129
- Free delivery: 0.746706
- Difference: +0.096577 orders per assigned customer
- Observed relative lift: +14.85%
- 95% confidence interval: 0.066960 to 0.126193
- Welch p-value: 1.66 × 10⁻¹⁰

**Finding:** The free-delivery group had a statistically significant higher average number of night orders per assigned customer.

### 3.3 Average Order Value

- Control AOV: ₹474.54
- Free-delivery AOV: ₹475.54
- Difference: +₹0.99
- 95% confidence interval: −₹4.19 to +₹6.18
- Welch p-value: 0.707181

**Finding:** No statistically significant AOV difference was detected.

## 4. Contribution Margin Analysis

Contribution was calculated using:

**Net revenue = 22% × (GMV − discount) + delivery fee**

**Variable contribution = Net revenue − rider cost − packaging cost**

Refund impact was calculated using the negative GMV of matched refund records and the 22% gross-margin assumption.

| Metric | Control | Free delivery |
|---|---:|---:|
| Night orders | 13,589 | 15,754 |
| Net revenue | ₹17,25,602.99 | ₹16,10,978.58 |
| Rider cost | ₹7,88,162.00 | ₹9,13,732.00 |
| Packaging cost | ₹95,123.00 | ₹1,10,278.00 |
| Refund impact | −₹38,799.70 | −₹44,579.92 |
| Contribution before fixed store cost | ₹8,03,518.29 | ₹5,42,388.66 |
| Contribution per night order | ₹59.13 | ₹34.43 |
| Contribution per assigned customer | ₹38.44 | ₹25.71 |

The free-delivery group recorded lower contribution per night order despite having more night orders.

The difference in contribution per order was approximately −₹24.70 compared with control.

### Overall Night Operations Cost

- Night-enabled stores: 16
- Calendar nights: 57
- Fixed cost per store-night: ₹2,300
- Total fixed night-store cost: ₹20,97,600

Overall night contribution:

- Contribution before fixed store cost: ₹13,45,906.95
- Contribution after fixed store cost: **−₹7,51,693.05**

The shared fixed store cost is reported separately and is not arbitrarily allocated between experiment groups.

## 5. Weekly Experiment Trend

Weekly orders per assigned customer:

| Week starting | Control | Free delivery |
|---|---:|---:|
| 28 Sep 2026 | 0.0794 | 0.1084 |
| 05 Oct 2026 | 0.0789 | 0.1003 |
| 12 Oct 2026 | 0.0851 | 0.0954 |
| 19 Oct 2026 | 0.0790 | 0.0904 |
| 26 Oct 2026 | 0.0801 | 0.0883 |
| 02 Nov 2026 | 0.0815 | 0.0917 |
| 09 Nov 2026 | 0.0819 | 0.0880 |
| 16 Nov 2026 | 0.0843 | 0.0842 |

The free-delivery group had higher weekly order frequency during the first seven reported weeks. The difference narrowed over time, and the final reported week showed almost identical order frequency.

This trend is consistent with a possible novelty effect, but does not establish that novelty caused the decline.

## 6. Business Interpretation

The experiment results indicate a trade-off between order frequency and profitability.

1. The free-delivery group recorded a higher average number of night orders per assigned customer.
2. Conversion rate and AOV did not show statistically significant differences.
3. Contribution per night order was lower in the free-delivery group.
4. The weekly order-frequency advantage weakened over the observed period.
5. Overall night operations remained contribution-negative after fixed night-store costs.

## 7. Limitations

- The experiment assignment mechanism is not documented, so randomisation cannot be verified.
- Statistical differences should be described as observed associations rather than causal effects.
- The weekly analysis is descriptive and does not independently establish a novelty effect.
- Fixed night-store costs are shared operating costs and have not been allocated to experiment groups.
- Contribution calculations use the cost assumptions supplied in the competition dataset; unprovided costs are not included.

## 8. Conclusion

The free-delivery group showed a statistically significant increase in night orders per assigned customer, but did not show a statistically significant improvement in conversion or AOV.

The group also recorded lower contribution per night order. The observed order-frequency advantage narrowed over time.

**Business recommendation:** Do not recommend unrestricted free delivery based solely on the increase in night-order frequency. Further evaluation should focus on whether targeted incentives can generate incremental demand while maintaining positive contribution economics.

---

**Analysis script:** `src/experiment_analysis.py`