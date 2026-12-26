from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "1797833337810-zippto_night_owl_v1.1"
PROCESSED = ROOT / "data" / "processed"
OUTPUT = ROOT / "deployment_data"

OUTPUT.mkdir(exist_ok=True)

orders = pd.read_csv(PROCESSED / "orders_analysis_ready.csv")
assignments = pd.read_csv(RAW / "experiment_assignment.csv")

with open(RAW / "cost_sheet.json", encoding="utf-8") as f:
    costs = json.load(f)

# Attach experiment group locally
orders = orders.merge(
    assignments[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)
orders = orders.dropna(subset=["created_at_ist"]).copy()

for col in ["gmv", "discount", "delivery_fee",
            "promised_minutes", "delivered_minutes"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce").fillna(0)

orders["status"] = orders["status"].astype(str).str.upper()

# Keep delivered orders only for the performance summary
delivered = orders[orders["status"] == "DELIVERED"].copy()

delivered["date"] = delivered["created_at_ist"].dt.strftime("%Y-%m-%d")
delivered["hour"] = delivered["created_at_ist"].dt.hour
delivered["week_start"] = (
    delivered["created_at_ist"]
    .dt.to_period("W-SUN")
    .dt.start_time.dt.strftime("%Y-%m-%d")
)

delivered["is_night"] = delivered["hour"].between(0, 3)
delivered["on_time_count"] = (
    delivered["delivered_minutes"] <= delivered["promised_minutes"]
).astype(int)

delivered["rider_cost"] = delivered["hour"].apply(
    lambda h: 58 if h <= 3 else 42 if h <= 5 else 34 if h <= 21 else 42
)

gross_margin = float(costs["gross_margin_on_goods"])
packaging_cost = float(costs["packaging_cost_per_order"])

delivered["net_revenue"] = (
    gross_margin * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

delivered["variable_contribution"] = (
    delivered["net_revenue"]
    - delivered["rider_cost"]
    - packaging_cost
)

# Allocate store-night costs locally before removing store IDs
night_cost = float(costs["night_store_cost_per_store_per_night_inr"])

allocation = (
    delivered[delivered["is_night"]]
    .groupby(["store_id", "date"])
    .size()
    .rename("night_order_count")
    .reset_index()
)

delivered = delivered.merge(
    allocation, on=["store_id", "date"], how="left"
)

delivered["allocated_night_cost"] = 0.0
mask = delivered["is_night"] & delivered["night_order_count"].gt(0)
delivered.loc[mask, "allocated_night_cost"] = (
    night_cost / delivered.loc[mask, "night_order_count"]
)

# Export aggregated measures only — no customer/order/store IDs
dimensions = ["date", "week_start", "city", "hour", "experiment_group"]

summary = (
    delivered.groupby(dimensions, dropna=False)
    .agg(
        orders=("gmv", "size"),
        gmv=("gmv", "sum"),
        discounts=("discount", "sum"),
        delivery_fees=("delivery_fee", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        variable_contribution=("variable_contribution", "sum"),
        on_time_count=("on_time_count", "sum"),
        night_orders=("is_night", "sum"),
        allocated_night_cost=("allocated_night_cost", "sum"),
    )
    .reset_index()
)

summary.to_csv(OUTPUT / "orders_summary.csv", index=False)

# Store counts by city, without exporting store identifiers
stores = pd.read_csv(RAW / "stores.csv")
stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.lower()
    .isin(["true", "1", "yes"])
)

(
    stores[stores["night_enabled"]]
    .groupby("city")
    .size()
    .reset_index(name="night_enabled_store_count")
    .to_csv(OUTPUT / "store_summary.csv", index=False)
)

print("Corrected deployment files created in:", OUTPUT)
print("Orders:", len(summary), "aggregate rows")
print("No customer, order or store IDs were exported.")