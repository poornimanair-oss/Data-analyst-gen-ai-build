from pathlib import Path
import pandas as pd

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "1797833337810-zippto_night_owl_v1.1"
)

OUTPUT_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
orders = pd.read_csv(
    DATA_DIR / "orders.csv",
    low_memory=False
)

print("Original order rows:", len(orders))

# 1. Normalize city names
city_mapping = {
    "blr": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

# 2. Normalize timestamps to IST
app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

orders["created_at_ist"] = pd.NaT

orders.loc[app_mask, "created_at_ist"] = pd.to_datetime(
    orders.loc[app_mask, "created_at"],
    format="mixed"
)

orders.loc[legacy_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[legacy_mask, "created_at"],
        format="mixed",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

# 3. Validate duplicate order IDs before removal

print("\n========== DUPLICATE SAFETY CHECK ==========")

duplicate_rows = orders[
    orders.duplicated(subset="order_id", keep=False)
].copy()

variation = duplicate_rows.groupby("order_id").nunique()

check_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "created_at_ist",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

for column in check_columns:
    conflicts = (variation[column] > 1).sum()
    print(f"{column}: {conflicts} conflicting IDs")

# Stop cleaning if important values conflict
if (variation[check_columns] > 1).any().any():
    raise ValueError(
        "Conflicting duplicate records found. Review before removal."
    )

# Keep one record per order ID
orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
)

print("\nRows after duplicate removal:", len(orders))

# 4. Remove test orders for analysis

analysis_orders = orders[
    orders["is_test"] == False
].copy()

print("\n========== TEST ORDER CLEANING ==========")
print("Orders before test removal:", len(orders))
print("Test orders removed:", len(orders) - len(analysis_orders))
print("Analysis-ready orders:", len(analysis_orders))

# Save both datasets
orders.to_csv(
    OUTPUT_DIR / "orders_cleaned.csv",
    index=False
)

analysis_orders.to_csv(
    OUTPUT_DIR / "orders_analysis_ready.csv",
    index=False
)

print("\nCleaning completed!")
print("Both datasets saved successfully.")

# 5. Create delivered orders dataset

delivered_orders = analysis_orders[
    analysis_orders["status"] == "DELIVERED"
].copy()

print("\n========== DELIVERED ORDERS ==========")
print("Delivered orders:", len(delivered_orders))

delivered_orders.to_csv(
    OUTPUT_DIR / "delivered_orders.csv",
    index=False
)

print("Delivered orders dataset saved successfully.")