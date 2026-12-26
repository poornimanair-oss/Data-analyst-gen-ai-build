from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. File paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "1797833337810-zippto_night_owl_v1.1"
PROCESSED_DIR = ROOT / "data" / "processed"

orders = pd.read_csv(PROCESSED_DIR / "orders_analysis_ready.csv")
stores = pd.read_csv(DATA_DIR / "stores.csv")
customers = pd.read_csv(DATA_DIR / "customers.csv")
experiment = pd.read_csv(DATA_DIR / "experiment_assignment.csv")
rider_costs = pd.read_csv(DATA_DIR / "cost_rider_by_hour.csv")

# --------------------------------------------------
# 2. Prepare timestamps
# --------------------------------------------------

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])

orders["order_date"] = orders["created_at_ist"].dt.date
orders["hour"] = orders["created_at_ist"].dt.hour

LAUNCH_DATE = pd.Timestamp("2026-09-28")

orders["since_launch"] = (
    orders["created_at_ist"] >= LAUNCH_DATE
)

orders["is_night"] = orders["hour"].between(0, 3)

# --------------------------------------------------
# 3. Separate delivered orders and refunds
# --------------------------------------------------

delivered = orders[orders["status"] == "DELIVERED"].copy()
refunds = orders[orders["status"] == "REFUNDED"].copy()

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

original_details = delivered[
    ["order_id", "created_at_ist", "city", "store_id"]
].copy()

refunds = refunds.merge(
    original_details,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

# Use original order details for refund classification
refunds["original_date"] = refunds["created_at_ist_original"].dt.date
refunds["original_hour"] = (
    refunds["created_at_ist_original"].dt.hour
)

refunds["original_is_night"] = (
    refunds["original_hour"].between(0, 3)
)

# --------------------------------------------------
# 4. Keep since-launch analysis records
# --------------------------------------------------

delivered_launch = delivered[
    delivered["created_at_ist"] >= LAUNCH_DATE
].copy()

refunds_launch = refunds[
    refunds["created_at_ist_original"] >= LAUNCH_DATE
].copy()

# --------------------------------------------------
# 5. Add rider cost to delivered orders
# --------------------------------------------------

delivered_launch = delivered_launch.merge(
    rider_costs,
    left_on="hour",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

# --------------------------------------------------
# 6. Basic validation
# --------------------------------------------------

print("\n========== ANALYSIS DATA CHECK ==========")

print("Delivered orders since launch:", len(delivered_launch))
print("Refunds linked to original orders:", len(refunds_launch))

unmatched_refunds = (
    refunds_launch["created_at_ist_original"].isna().sum()
)

print("Unmatched refunds:", unmatched_refunds)

if unmatched_refunds > 0:
    raise ValueError(
        "Some refunds could not be matched to original orders."
    )

print("\nNight/day delivered orders:")
print(delivered_launch["is_night"].value_counts().to_string())

print("\nNight/day refunds (classified by original order):")
print(refunds_launch["original_is_night"].value_counts().to_string())

print("\nMissing rider costs:", delivered_launch["rider_cost_per_order"].isna().sum())

print("\nAnalysis preparation complete.")

# ==================================================
# QUESTIONS 1–5: CORE BUSINESS METRICS
# ==================================================

print("\n\n========== QUESTION 1 ==========")

q1 = len(delivered)

print("Total delivered orders after cleaning:", q1)


# --------------------------------------------------
# QUESTION 2: Net GMV by city since launch
# --------------------------------------------------

print("\n========== QUESTION 2 ==========")

city_gmv = (
    delivered_launch.groupby("city")["gmv"].sum()
    + refunds_launch.groupby("city_original")["gmv"].sum()
)

city_gmv = city_gmv.fillna(0).sort_values(ascending=False)

print("Net GMV by city:")
print(city_gmv.to_string())

print("\nCity ranking:")
for rank, (city, value) in enumerate(city_gmv.items(), start=1):
    print(f"{rank}. {city}: Rs. {value:,.2f}")


# --------------------------------------------------
# QUESTION 3: Night order share
# --------------------------------------------------

print("\n========== QUESTION 3 ==========")

night_orders = delivered_launch["is_night"].sum()
total_orders = len(delivered_launch)

night_share = (night_orders / total_orders) * 100

print("Night orders:", night_orders)
print("Total delivered orders:", total_orders)
print(f"Night order share: {night_share:.2f}%")


# --------------------------------------------------
# QUESTION 4: Night vs day AOV
# --------------------------------------------------

print("\n========== QUESTION 4 ==========")

aov = delivered_launch.groupby("is_night")["gmv"].mean()

print(f"Day AOV: Rs. {aov.get(False, 0):,.2f}")
print(f"Night AOV: Rs. {aov.get(True, 0):,.2f}")


# --------------------------------------------------
# QUESTION 5: On-time delivery percentage
# --------------------------------------------------

print("\n========== QUESTION 5 ==========")

delivered_launch["is_on_time"] = (
    delivered_launch["delivered_minutes"]
    <= delivered_launch["promised_minutes"]
)

on_time = delivered_launch.groupby("is_night")["is_on_time"].mean() * 100

print(f"Day on-time delivery: {on_time.get(False, 0):.2f}%")
print(f"Night on-time delivery: {on_time.get(True, 0):.2f}%")

print("\nQuestions 1–5 calculations complete.")


# ==================================================
# QUESTIONS 6–7: CONTRIBUTION MARGIN
# ==================================================

print("\n========== QUESTIONS 6–7 ==========")

GROSS_MARGIN = 0.22
PACKAGING_COST = 7.0
NIGHT_STORE_COST = 2300.0

# Variable contribution from delivered orders
delivered_launch["net_revenue"] = (
    GROSS_MARGIN
    * (delivered_launch["gmv"] - delivered_launch["discount"])
    + delivered_launch["delivery_fee"]
)

delivered_launch["variable_contribution"] = (
    delivered_launch["net_revenue"]
    - delivered_launch["rider_cost_per_order"]
    - PACKAGING_COST
)

# Refund adjustment: 22% of negative refunded GMV
refunds_launch["refund_margin_impact"] = (
    GROSS_MARGIN * refunds_launch["gmv"]
)

# Total refund impact by original night/day category
refund_impact = (
    refunds_launch.groupby("original_is_night")
    ["refund_margin_impact"].sum()
)

# Fixed night-store cost for every enabled store-night
night_enabled_stores = stores[stores["night_enabled"] == True].copy()

dates = pd.date_range(
    "2026-09-28",
    "2026-11-23",
    freq="D"
).date

store_night_grid = pd.MultiIndex.from_product(
    [night_enabled_stores["store_id"], dates],
    names=["store_id", "night_date"]
)

night_order_counts = (
    delivered_launch[delivered_launch["is_night"]]
    .groupby(["store_id", "order_date"])
    .size()
    .reindex(store_night_grid, fill_value=0)
)

total_night_store_cost = (
    len(store_night_grid) * NIGHT_STORE_COST
)

# Night contribution after refunds and all fixed store costs
night_variable = delivered_launch.loc[
    delivered_launch["is_night"],
    "variable_contribution"
].sum()

night_refund_impact = refund_impact.get(True, 0)

night_total_contribution = (
    night_variable
    + night_refund_impact
    - total_night_store_cost
)

night_order_count = delivered_launch["is_night"].sum()

night_cm_per_order = (
    night_total_contribution / night_order_count
)

# Day contribution: no night-store fixed cost
day_variable = delivered_launch.loc[
    ~delivered_launch["is_night"],
    "variable_contribution"
].sum()

day_refund_impact = refund_impact.get(False, 0)

day_total_contribution = day_variable + day_refund_impact

day_order_count = (~delivered_launch["is_night"]).sum()

day_cm_per_order = day_total_contribution / day_order_count

print(f"Night contribution margin/order: Rs. {night_cm_per_order:,.2f}")
print(f"Day contribution margin/order: Rs. {day_cm_per_order:,.2f}")

print("\nNight fixed store cost:", f"Rs. {total_night_store_cost:,.2f}")
print("Night refund margin impact:", f"Rs. {night_refund_impact:,.2f}")
print("Day refund margin impact:", f"Rs. {day_refund_impact:,.2f}")

# --------------------------------------------------
# QUESTION 7: City with most negative night CM/order
# --------------------------------------------------

city_night_variable = (
    delivered_launch[delivered_launch["is_night"]]
    .groupby("city")["variable_contribution"]
    .sum()
)

city_night_refunds = (
    refunds_launch[refunds_launch["original_is_night"]]
    .groupby("city_original")["refund_margin_impact"]
    .sum()
)

# Fixed costs for each city's night-enabled stores
store_city = night_enabled_stores.set_index("store_id")["city"]

city_store_cost = (
    night_enabled_stores.groupby("city")["store_id"].nunique()
    * len(dates)
    * NIGHT_STORE_COST
)

city_night_orders = (
    delivered_launch[delivered_launch["is_night"]]
    .groupby("city").size()
)

city_night_cm = (
    city_night_variable
    .add(city_night_refunds, fill_value=0)
    .sub(city_store_cost, fill_value=0)
    .div(city_night_orders)
)

city_night_cm = city_night_cm.sort_values()

print("\nNight contribution margin per order by city:")
print(city_night_cm.to_string())

print("\nCity with most negative night CM/order:")
print(city_night_cm.index[0], f"(Rs. {city_night_cm.iloc[0]:,.2f})")


# ==================================================
# QUESTIONS 8–9: NIGHT REPEAT RATE AND REFUND RATE
# ==================================================

print("\n========== QUESTION 8 ==========")

# Count delivered night orders per customer since launch
night_customer_orders = (
    delivered_launch[delivered_launch["is_night"]]
    .groupby("customer_id")["order_id"]
    .nunique()
)

customers_with_night_orders = len(night_customer_orders)

repeat_night_customers = (
    night_customer_orders >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers / customers_with_night_orders
) * 100

print("Customers with at least one night order:",
      customers_with_night_orders)

print("Customers with 2 or more night orders:",
      repeat_night_customers)

print(f"Night repeat rate: {night_repeat_rate:.2f}%")


# --------------------------------------------------
# QUESTION 9: Refund rate for night and day
# --------------------------------------------------

print("\n========== QUESTION 9 ==========")

# Original delivered GMV by night/day
original_gmv = (
    delivered_launch.groupby("is_night")["gmv"].sum()
)

# Refund GMV by original order's night/day category
refunded_gmv = (
    refunds_launch.groupby("original_is_night")["gmv"].sum()
)

# Refund records have negative GMV.
# Use absolute value for the refunded amount.
night_refund_rate = (
    abs(refunded_gmv.get(True, 0))
    / original_gmv.get(True, 0)
) * 100

day_refund_rate = (
    abs(refunded_gmv.get(False, 0))
    / original_gmv.get(False, 0)
) * 100

print("Night original GMV:",
      f"Rs. {original_gmv.get(True, 0):,.2f}")

print("Night refunded GMV:",
      f"Rs. {abs(refunded_gmv.get(True, 0)):,.2f}")

print(f"Night refund rate: {night_refund_rate:.2f}%")

print("\nDay original GMV:",
      f"Rs. {original_gmv.get(False, 0):,.2f}")

print("Day refunded GMV:",
      f"Rs. {abs(refunded_gmv.get(False, 0)):,.2f}")

print(f"Day refund rate: {day_refund_rate:.2f}%")

print("\nQuestions 8–9 calculations complete.")



# ==================================================
# QUESTIONS 10–12: DATA QUALITY AND EXPERIMENT
# ==================================================

print("\n========== QUESTION 10 ==========")

raw_orders = pd.read_csv(DATA_DIR / "orders.csv")
cleaned_orders = pd.read_csv(PROCESSED_DIR / "orders_cleaned.csv")

duplicate_rows_removed = len(raw_orders) - len(cleaned_orders)

print("Raw order rows:", len(raw_orders))
print("Rows after duplicate removal:", len(cleaned_orders))
print("Duplicate rows removed:", duplicate_rows_removed)


# --------------------------------------------------
# QUESTION 11: Raw UTC timestamp rows
# --------------------------------------------------

print("\n========== QUESTION 11 ==========")

utc_rows = (
    raw_orders["created_at"]
    .astype(str)
    .str.strip()
    .str.endswith("Z")
    .sum()
)

print("Raw rows with UTC-marked timestamps:", utc_rows)


# --------------------------------------------------
# QUESTION 12: Free-delivery experiment
# --------------------------------------------------

print("\n========== QUESTION 12 ==========")

# Count night orders per customer since launch
customer_night_counts = (
    delivered_launch[delivered_launch["is_night"]]
    .groupby("customer_id")["order_id"]
    .nunique()
    .rename("night_orders")
)

# Start with every assigned customer, including those
# who did not place any orders.
experiment_data = experiment.merge(
    customer_night_counts,
    left_on="customer_id",
    right_index=True,
    how="left",
    validate="one_to_one"
)

# Validate experiment assignment data
if experiment_data["night_orders"].isna().any():
    raise ValueError("Missing night-order counts after filling zeros.")

if experiment_data["customer_id"].nunique() != len(experiment_data):
    raise ValueError("Duplicate customers found in experiment data.")

print("All assigned customers included:", len(experiment_data))
print("Experiment groups:", experiment_data["experiment_group"].unique())

# Average night orders per assigned customer
experiment_results = (
    experiment_data.groupby("experiment_group")["night_orders"]
    .agg(["count", "sum", "mean"])
)

print("Experiment group results:")
print(experiment_results.to_string())

free_delivery_mean = experiment_results.loc[
    "free_delivery", "mean"
]

control_mean = experiment_results.loc[
    "control", "mean"
]

experiment_lift = (
    (free_delivery_mean - control_mean)
    / control_mean
) * 100

print(f"\nFree-delivery average: {free_delivery_mean:.6f}")
print(f"Control average: {control_mean:.6f}")
print(f"Percentage lift: {experiment_lift:.2f}%")

print("\nQuestions 10–12 calculations complete.")


from scipy import stats
import numpy as np

print("\n========== Q12: STATISTICAL VALIDATION ==========")

free = experiment_data.loc[
    experiment_data["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

control = experiment_data.loc[
    experiment_data["experiment_group"] == "control",
    "night_orders"
].to_numpy()

n_free = len(free)
n_control = len(control)

mean_free = np.mean(free)
mean_control = np.mean(control)

variance_free = np.var(free, ddof=1)
variance_control = np.var(control, ddof=1)

difference = mean_free - mean_control
print(f"Absolute difference in night orders per user: {difference:.4f}")
print(f"Relative lift: {experiment_lift:.2f}%")

# Welch's independent two-sample t-test
test_result = stats.ttest_ind(
    free,
    control,
    equal_var=False,
    alternative="two-sided"
)

# 95% confidence interval for the difference in means
se = np.sqrt(
    variance_free / n_free +
    variance_control / n_control
)

df = (
    (variance_free / n_free + variance_control / n_control) ** 2
    /
    (
        (variance_free / n_free) ** 2 / (n_free - 1)
        +
        (variance_control / n_control) ** 2 / (n_control - 1)
    )
)

critical_value = stats.t.ppf(0.975, df)

lower = difference - critical_value * se
upper = difference + critical_value * se

print(f"Free delivery users: {n_free}")
print(f"Control users: {n_control}")
print(f"Free delivery mean: {mean_free:.6f}")
print(f"Control mean: {mean_control:.6f}")
print(f"Difference: {difference:.6f}")
print(f"95% confidence interval: ({lower:.6f}, {upper:.6f})")
print(f"T-statistic: {test_result.statistic:.4f}")
print(f"P-value: {test_result.pvalue:.3e}")

alpha = 0.05

if test_result.pvalue < alpha:
    print("Result: Statistically significant at the 5% level.")
else:
    print("Result: Not statistically significant at the 5% level.")

print(
    "Interpretation: The free-delivery group had a statistically "
    "different average number of night orders per assigned customer."
)

print(
    "Caution: The assignment mechanism is not documented, "
    "so this result does not establish causation."
)


# ==================================================
# ADDITIONAL VALIDATION: Q6 AND Q7
# ==================================================

print("\n========== CONTRIBUTION MARGIN VALIDATION ==========")

# 1. Check night-enabled store counts by city
print("\nNight-enabled stores by city:")
print(
    night_enabled_stores.groupby("city")["store_id"]
    .nunique()
    .to_string()
)

# 2. Check whether night orders occurred at non-enabled stores
night_store_check = delivered_launch[
    delivered_launch["is_night"]
].merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left",
    validate="many_to_one"
)

print("\nNight orders at stores not marked night-enabled:")
print(
    night_store_check["night_enabled"]
    .value_counts(dropna=False)
    .to_string()
)

# 3. Check store-night coverage
print("\nStore-night grid:")
print("Total store-nights:", len(store_night_grid))
print("Store-nights with zero orders:", (night_order_counts == 0).sum())
print("Store-nights with orders:", (night_order_counts > 0).sum())

# 4. Check missing original order matches for refunds
print("\nRefund matching validation:")
print("Total refunds since launch:", len(refunds_launch))
unmatched_refunds = (
    refunds_launch["created_at_ist_original"].isna().sum()
)

print("Refunds without matching original order:", unmatched_refunds)

if unmatched_refunds > 0:
    raise ValueError("Unmatched refunds detected.")


# 5. Check whether any refund order IDs were duplicated
print(
    "Duplicate refund IDs:",
    refunds_launch["order_id_refund"].duplicated().sum()
)

# 6. Check missing contribution margin inputs
print("\nMissing values in night delivered orders:")
print(
    night_store_check[
        ["gmv", "discount", "delivery_fee",
         "rider_cost_per_order", "promised_minutes"]
    ].isna().sum().to_string()
)

print("\nContribution margin validation complete.")



