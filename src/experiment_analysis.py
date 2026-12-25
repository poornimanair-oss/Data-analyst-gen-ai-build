
import pandas as pd

# --------------------------------------------------
# 1. Load the datasets
# --------------------------------------------------

BASE = "data/1797833337810-zippto_night_owl_v1.1/"

assignments = pd.read_csv(BASE + "experiment_assignment.csv")
orders = pd.read_csv("data/processed/orders_analysis_ready.csv")

# --------------------------------------------------
# 2. Prepare the data
# --------------------------------------------------

orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])

# Keep delivered orders only
delivered = orders[
    orders["status"].str.upper() == "DELIVERED"
].copy()

# Experiment started on 28 September 2026
delivered = delivered[
    delivered["created_at_ist"] >= "2026-09-28"
].copy()

# Night = 00:00 to 03:59 IST
delivered["hour"] = delivered["created_at_ist"].dt.hour

night_orders = delivered[
    delivered["hour"].between(0, 3)
].copy()

# --------------------------------------------------
# 3. Attach experiment groups to orders
# --------------------------------------------------

night_orders = night_orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# --------------------------------------------------
# 4. Customer-level night-order metrics
# --------------------------------------------------

customer_orders = (
    night_orders.groupby(
        ["customer_id", "experiment_group"]
    )
    .size()
    .reset_index(name="night_orders")
)

# Include all assigned customers, including zero-order users
customer_metrics = assignments.merge(
    customer_orders,
    on=["customer_id", "experiment_group"],
    how="left"
)

customer_metrics["night_orders"] = (
    customer_metrics["night_orders"].fillna(0)
)

customer_metrics["converted"] = (
    customer_metrics["night_orders"] > 0
).astype(int)

# --------------------------------------------------
# 5. Calculate experiment outcomes
# --------------------------------------------------

summary = customer_metrics.groupby(
    "experiment_group"
).agg(
    assigned_customers=("customer_id", "nunique"),
    converted_customers=("converted", "sum"),
    conversion_rate=("converted", "mean"),
    total_night_orders=("night_orders", "sum"),
    avg_night_orders_per_customer=("night_orders", "mean")
).reset_index()

# Night AOV
aov = (
    night_orders.groupby("experiment_group")["gmv"]
    .mean()
    .reset_index(name="night_aov")
)

summary = summary.merge(aov, on="experiment_group", how="left")

# --------------------------------------------------
# 6. Display results
# --------------------------------------------------

print("\nEXPERIMENT PERFORMANCE")
print(summary.to_string(index=False))

print("\nCUSTOMER COUNTS")
print(customer_metrics.groupby("experiment_group")["customer_id"].nunique())

print("\nTOTAL NIGHT DELIVERED ORDERS")
print(night_orders.groupby("experiment_group").size())


from scipy import stats
import numpy as np

print("\n" + "=" * 55)
print("STATISTICAL SIGNIFICANCE TESTS")
print("=" * 55)

control = customer_metrics[
    customer_metrics["experiment_group"] == "control"
]

treatment = customer_metrics[
    customer_metrics["experiment_group"] == "free_delivery"
]

# --------------------------------------------------
# 1. Conversion rate: Chi-square test
# --------------------------------------------------

conversion_table = pd.crosstab(
    customer_metrics["experiment_group"],
    customer_metrics["converted"]
).reindex(
    index=["control", "free_delivery"],
    columns=[0, 1],
    fill_value=0
)

chi2, conversion_p, _, _ = stats.chi2_contingency(
    conversion_table
)

control_rate = control["converted"].mean()
treatment_rate = treatment["converted"].mean()

conversion_difference = treatment_rate - control_rate

se_conversion = np.sqrt(
    control_rate * (1 - control_rate) / len(control)
    + treatment_rate * (1 - treatment_rate) / len(treatment)
)

conversion_ci = (
    conversion_difference - 1.96 * se_conversion,
    conversion_difference + 1.96 * se_conversion
)

print("\n1. CONVERSION RATE")
print(f"Control: {control_rate:.4%}")
print(f"Free delivery: {treatment_rate:.4%}")
print(f"Difference: {conversion_difference:.4%}")
print(f"95% CI: [{conversion_ci[0]:.4%}, {conversion_ci[1]:.4%}]")
print(f"Chi-square p-value: {conversion_p:.6f}")

# --------------------------------------------------
# 2. Order frequency: Welch's t-test
# --------------------------------------------------

frequency_test = stats.ttest_ind(
    treatment["night_orders"],
    control["night_orders"],
    equal_var=False
)

print("\n2. NIGHT ORDERS PER ASSIGNED CUSTOMER")
print(f"Control mean: {control['night_orders'].mean():.6f}")
print(f"Free delivery mean: {treatment['night_orders'].mean():.6f}")
print(f"Difference: {treatment['night_orders'].mean() - control['night_orders'].mean():.6f}")
print(f"Welch t-statistic: {frequency_test.statistic:.4f}")
print(f"Welch p-value: {frequency_test.pvalue:.10g}")

# --------------------------------------------------
# 3. Night AOV: Welch's t-test
# --------------------------------------------------

control_aov = night_orders.loc[
    night_orders["experiment_group"] == "control", "gmv"
]

treatment_aov = night_orders.loc[
    night_orders["experiment_group"] == "free_delivery", "gmv"
]

aov_test = stats.ttest_ind(
    treatment_aov,
    control_aov,
    equal_var=False
)

print("\n3. NIGHT AOV (GMV)")
print(f"Control AOV: ₹{control_aov.mean():.2f}")
print(f"Free delivery AOV: ₹{treatment_aov.mean():.2f}")
print(f"Difference: ₹{treatment_aov.mean() - control_aov.mean():.2f}")
print(f"Welch p-value: {aov_test.pvalue:.10g}")

print("\nINTERPRETATION")
print("Use p < 0.05 as the statistical significance threshold.")


# --------------------------------------------------
# 4. Welch confidence intervals
# --------------------------------------------------

def welch_confidence_interval(group1, group2):
    """
    Difference = group1 - group2
    Returns difference, lower CI, upper CI.
    """

    n1 = len(group1)
    n2 = len(group2)

    mean1 = group1.mean()
    mean2 = group2.mean()

    var1 = group1.var(ddof=1)
    var2 = group2.var(ddof=1)

    difference = mean1 - mean2

    se = np.sqrt(var1 / n1 + var2 / n2)

    df = (var1 / n1 + var2 / n2) ** 2 / (
        (var1 / n1) ** 2 / (n1 - 1)
        + (var2 / n2) ** 2 / (n2 - 1)
    )

    critical_value = stats.t.ppf(0.975, df)

    lower = difference - critical_value * se
    upper = difference + critical_value * se

    return difference, lower, upper


# Frequency: customer-level data
freq_diff, freq_low, freq_high = welch_confidence_interval(
    treatment["night_orders"],
    control["night_orders"]
)

# AOV: order-level data
aov_diff, aov_low, aov_high = welch_confidence_interval(
    treatment_aov,
    control_aov
)

print("\n95% CONFIDENCE INTERVALS")
print("-" * 45)

print("\nNight orders per assigned customer:")
print(f"Difference: {freq_diff:.6f}")
print(f"95% CI: [{freq_low:.6f}, {freq_high:.6f}]")

print("\nNight AOV:")
print(f"Difference: ₹{aov_diff:.2f}")
print(f"95% CI: [₹{aov_low:.2f}, ₹{aov_high:.2f}]")


# ==================================================
# 5. EXPERIMENT CONTRIBUTION MARGIN ANALYSIS
# ==================================================

print("\n" + "=" * 60)
print("EXPERIMENT PROFITABILITY ANALYSIS")
print("=" * 60)

# Load cost inputs
import json

with open(BASE + "cost_sheet.json", "r") as f:
    costs = json.load(f)

GROSS_MARGIN = costs["gross_margin_on_goods"]
PACKAGING_COST = costs["packaging_cost_per_order"]
NIGHT_STORE_COST = costs["night_store_cost_per_store_per_night_inr"]

rider_costs = pd.read_csv(BASE + "cost_rider_by_hour.csv")

# Start with all analysis-ready orders
all_orders = orders.copy()
all_orders["created_at_ist"] = pd.to_datetime(
    all_orders["created_at_ist"]
)

# Delivered orders since experiment launch
delivered_all = all_orders[
    (all_orders["status"].str.upper() == "DELIVERED")
    & (all_orders["created_at_ist"] >= "2026-09-28")
].copy()

delivered_all["hour"] = delivered_all["created_at_ist"].dt.hour

# Night delivered orders only
delivered_night = delivered_all[
    delivered_all["hour"].between(0, 3)
].copy()

# Attach rider costs
delivered_night = delivered_night.merge(
    rider_costs,
    on="hour",
    how="left",
    validate="many_to_one"
)

if delivered_night["rider_cost_per_order"].isna().any():
    raise ValueError("Missing rider costs detected.")

# Attach experiment group
delivered_night = delivered_night.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Revenue and variable contribution
delivered_night["net_revenue"] = (
    GROSS_MARGIN
    * (delivered_night["gmv"] - delivered_night["discount"])
    + delivered_night["delivery_fee"]
)

delivered_night["variable_contribution"] = (
    delivered_night["net_revenue"]
    - delivered_night["rider_cost_per_order"]
    - PACKAGING_COST
)

# --------------------------------------------------
# Match refunds to original delivered orders
# --------------------------------------------------

refunds_all = all_orders[
    (all_orders["status"].str.upper() == "REFUNDED")
].copy()

refunds_all["original_order_id"] = (
    refunds_all["order_id"].str.replace(r"-R$", "", regex=True)
)

# Match refunds against ALL delivered orders,
# including orders before the experiment launch.

all_delivered_originals = all_orders[
    all_orders["status"].str.upper() == "DELIVERED"
].copy()

original_details = all_delivered_originals[
    ["order_id", "created_at_ist"]
].copy()

refunds_matched = refunds_all.merge(
    original_details,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

if refunds_matched["created_at_ist_original"].isna().any():
    raise ValueError("Some refunds could not be matched to original orders.")

refunds_matched["original_hour"] = (
    refunds_matched["created_at_ist_original"].dt.hour
)

# Keep refunds belonging to original night orders since launch
# Keep refunds belonging to original night orders since launch
refunds_night = refunds_matched[
    (refunds_matched["created_at_ist_original"] >= "2026-09-28")
    & (refunds_matched["original_hour"].between(0, 3))
].copy()
print("\nREFUND DATE VALIDATION")
print("Night refunds after launch:", len(refunds_night))
print(
    "Earliest original night order:",
    refunds_night["created_at_ist_original"].min()
)
print(
    "Latest original night order:",
    refunds_night["created_at_ist_original"].max()
)

# Attach experiment group using the refund customer's ID
refunds_night = refunds_night.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Refunds have negative GMV
refunds_night["refund_margin_impact"] = (
    GROSS_MARGIN * refunds_night["gmv"]
)

# --------------------------------------------------
# Group-level contribution margin
# --------------------------------------------------

delivered_summary = delivered_night.groupby(
    "experiment_group"
).agg(
    night_orders=("order_id", "count"),
    net_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("order_id", lambda x: len(x) * PACKAGING_COST),
    variable_contribution=("variable_contribution", "sum")
)

refund_summary = refunds_night.groupby(
    "experiment_group"
)["refund_margin_impact"].sum()

profitability = delivered_summary.join(
    refund_summary.rename("refund_impact"),
    how="left"
).fillna({"refund_impact": 0})

profitability["contribution_before_fixed_store_cost"] = (
    profitability["variable_contribution"]
    + profitability["refund_impact"]
)

profitability["contribution_per_night_order"] = (
    profitability["contribution_before_fixed_store_cost"]
    / profitability["night_orders"]
)

# Per assigned customer
profitability = profitability.join(
    customer_metrics.groupby("experiment_group")[
        "customer_id"
    ].nunique().rename("assigned_customers")
)

profitability["contribution_per_assigned_customer"] = (
    profitability["contribution_before_fixed_store_cost"]
    / profitability["assigned_customers"]
)

print("\nGROUP-LEVEL NIGHT PROFITABILITY")
print(profitability.round(2).to_string())

# --------------------------------------------------
# Overall night contribution after fixed store costs
# --------------------------------------------------

stores = pd.read_csv(BASE + "stores.csv")

night_enabled_count = (
    stores["night_enabled"].astype(str).str.lower() == "true"
).sum()

last_date = all_orders["created_at_ist"].max().normalize()

launch_dates = pd.date_range(
    start="2026-09-28",
    end=last_date,
    freq="D"
)

total_fixed_store_cost = (
    night_enabled_count
    * len(launch_dates)
    * NIGHT_STORE_COST
)

overall_variable_contribution = (
    delivered_night["variable_contribution"].sum()
)

overall_refund_impact = (
    refunds_night["refund_margin_impact"].sum()
)

overall_night_contribution = (
    overall_variable_contribution
    + overall_refund_impact
    - total_fixed_store_cost
)

print("\nOVERALL NIGHT STORE COST")
print("Night-enabled stores:", night_enabled_count)
print("Calendar nights:", len(launch_dates))
print(f"Total fixed night-store cost: Rs. {total_fixed_store_cost:,.2f}")

print("\nOVERALL NIGHT CONTRIBUTION")
print(
    f"Contribution before fixed store cost: "
    f"Rs. {overall_variable_contribution + overall_refund_impact:,.2f}"
)
print(
    f"Contribution after fixed store cost: "
    f"Rs. {overall_night_contribution:,.2f}"
)

# ==================================================
# 6. WEEKLY EXPERIMENT TREND
# ==================================================

print("\n" + "=" * 60)
print("WEEKLY EXPERIMENT PERFORMANCE")
print("=" * 60)

# Assign each night order to a calendar week
night_orders["week_start"] = (
    night_orders["created_at_ist"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

# Weekly orders and unique converted customers
weekly = night_orders.groupby(
    ["week_start", "experiment_group"]
).agg(
    night_orders=("order_id", "count"),
    converted_customers=("customer_id", "nunique")
).reset_index()

# Total assigned customers in each group
assigned_counts = (
    assignments.groupby("experiment_group")["customer_id"]
    .nunique()
)

weekly["assigned_customers"] = (
    weekly["experiment_group"].map(assigned_counts)
)

# Weekly conversion and order frequency
weekly["weekly_conversion_rate"] = (
    weekly["converted_customers"]
    / weekly["assigned_customers"]
)

weekly["orders_per_assigned_customer"] = (
    weekly["night_orders"]
    / weekly["assigned_customers"]
)

print(
    weekly.sort_values(
        ["week_start", "experiment_group"]
    ).round(4).to_string(index=False)
)



