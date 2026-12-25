# M7 — AI Judgment and Validation

## 1. Where AI Helped

AI tools were used as an analytical assistant during the Zippto Night Owl project.

They helped with:

- Structuring the data-cleaning workflow and identifying potential data-quality issues.
- Developing Python and SQL queries for data validation, business analysis and experiment evaluation.
- Explaining statistical methods, including confidence intervals, Welch's t-test and chi-square testing.
- Organising findings into business recommendations and helping structure the final report.

AI was used to accelerate analysis, not as a replacement for independent verification.

## 2. How AI-Generated Results Were Checked

Important outputs were checked against the underlying data and independently validated.

Examples:

- **Duplicate records:** Compared raw row counts, unique order IDs and duplicate order IDs before and after cleaning.
- **Timestamp handling:** Checked app and legacy POS timestamps separately. Legacy timestamps were converted from UTC to IST, while app timestamps were retained in IST.
- **City standardisation:** Checked the original city labels and verified that they were consistently mapped to four standardised cities.
- **Business metrics:** Recalculated order counts, AOV, on-time delivery, repeat rate and contribution margin using the cleaned dataset.
- **Experiment analysis:** Included all assigned customers, including customers with zero night orders, and independently checked statistical test results and confidence intervals.
- **SQL validation:** Compared SQL row counts, joins and aggregations with the Python analysis.

## 3. An Example of Where AI Could Be Wrong

A key risk was treating all timestamps as UTC.

The dataset contained two timestamp conventions: app timestamps were already in IST, while legacy POS timestamps were marked in UTC. Applying a UTC conversion to both sources would shift app orders incorrectly and could place orders in the wrong hour band.

This matters because the project defines night operations as orders placed between 00:00 and 04:00 IST.

The issue was addressed by identifying the source system and applying the appropriate timestamp treatment to each source. Normalised timestamps were then checked across duplicate order IDs.

## 4. Human Judgment and Limitations

AI-generated explanations and statistical interpretations were not accepted without checking the data.

In particular:

- A higher observed order frequency in the free-delivery group was not automatically treated as proof that free delivery caused the increase.
- The experiment assignment mechanism was not documented, so randomisation could not be independently verified.
- Profitability calculations were restricted to the cost components supplied in the competition dataset.
- Business recommendations were based on validated metrics and the stated analytical assumptions.

## 5. Final Reflection

AI was useful for improving productivity, structuring analysis and exploring possible explanations. However, data validation, statistical interpretation and business decisions required human review.

The central lesson from this project is that **AI can assist analysis, but the analyst remains responsible for checking the evidence and defending the conclusions.**