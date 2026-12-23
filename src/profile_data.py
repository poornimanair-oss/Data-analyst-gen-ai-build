from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = (
    PROJECT_DIR
    / "data"
    / "1797833337810-zippto_night_owl_v1.1"
)

orders = pd.read_csv(DATA_DIR / "orders.csv", low_memory=False)

print("\n========== ORDER STATUS ==========")
print(orders["status"].value_counts(dropna=False))

print("\n========== SOURCE SYSTEMS ==========")
print(orders["source_system"].value_counts(dropna=False))

print("\n========== SOURCE SYSTEM AND TIMESTAMP EXAMPLES ==========")
for source, group in orders.groupby("source_system"):
    print(f"\n{source}")
    print(group["created_at"].head(5).to_list())

print("\n========== TEST ORDERS ==========")
print(orders["is_test"].value_counts(dropna=False))

print("\n========== DUPLICATE ANALYSIS ==========")
print("Exact duplicate rows:", orders.duplicated().sum())
print("Repeated order IDs:", orders["order_id"].duplicated().sum())

print("\n========== REFUND ROWS ==========")
refunds = orders[orders["status"] == "REFUNDED"]
print("Refund rows:", len(refunds))
print(refunds.head(10).to_string(index=False))

print("\n========== CITY SPELLINGS IN ORDERS ==========")
print(sorted(orders["city"].dropna().unique()))

print("\n========== NEGATIVE GMV ROWS ==========")
print("Negative GMV rows:", (orders["gmv"] < 0).sum())

print("\n========== PROFILE COMPLETED ==========")

print("\n========== DUPLICATE ORDER ID INVESTIGATION ==========")

# Find all rows with repeated order IDs
duplicate_rows = orders[
    orders.duplicated(subset="order_id", keep=False)
].copy()

print("Rows belonging to repeated order IDs:", len(duplicate_rows))

# Show the most frequently repeated IDs
print("\nMost frequently repeated order IDs:")
print(
    duplicate_rows["order_id"]
    .value_counts()
    .head(15)
)

# Examine the first few repeated IDs
sample_ids = duplicate_rows["order_id"].value_counts().head(5).index

for order_id in sample_ids:
    print(f"\nRecords for order ID: {order_id}")

    print(
        duplicate_rows[
            duplicate_rows["order_id"] == order_id
        ].to_string(index=False)
    )

print("\n========== DUPLICATE INVESTIGATION COMPLETED ==========")

print("\n========== DUPLICATE PATTERN SUMMARY ==========")

duplicate_rows = orders[
    orders.duplicated(subset="order_id", keep=False)
].copy()

# Count unique values per column within each order ID
variation = duplicate_rows.groupby("order_id").nunique()

# Exclude order_id because it is the grouping key
for column in orders.columns:
    if column == "order_id":
        continue

    count = (variation[column] > 1).sum()
    print(f"{column}: {count} order IDs differ")

print("\n========== DUPLICATE GROUP SIZE ==========")

print(
    duplicate_rows.groupby("order_id")
    .size()
    .value_counts()
    .sort_index()
)

print("\n========== COMPLETED ==========")

print("\n========== TIMESTAMP DUPLICATE CHECK ==========")

duplicate_rows = orders[
    orders.duplicated(subset="order_id", keep=False)
].copy()

for order_id, group in duplicate_rows.groupby("order_id"):
    if group["created_at"].nunique() > 1:
        print(f"\nOrder ID: {order_id}")
        print(group[["created_at", "source_system"]].to_string(index=False))

        if order_id == duplicate_rows[
            duplicate_rows["created_at"].duplicated(keep=False)
        ]["order_id"].iloc[0]:
            break

print("\n========== CORRECTED TIMESTAMP VALIDATION ==========")

duplicate_rows = orders[
    orders.duplicated(subset="order_id", keep=False)
].copy()

app_mask = duplicate_rows["source_system"] == "app"
legacy_mask = duplicate_rows["source_system"] == "legacy_pos"

# App timestamps are already IST
app_times = pd.to_datetime(
    duplicate_rows.loc[app_mask, "created_at"],
    format="mixed"
)

# Legacy POS timestamps are UTC, so convert them to IST
legacy_times = (
    pd.to_datetime(
        duplicate_rows.loc[legacy_mask, "created_at"],
        format="mixed",
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

duplicate_rows["created_at_ist"] = pd.NaT

duplicate_rows.loc[app_mask, "created_at_ist"] = app_times
duplicate_rows.loc[legacy_mask, "created_at_ist"] = legacy_times

timestamp_check = (
    duplicate_rows.groupby("order_id")["created_at_ist"].nunique()
)

print(
    "Duplicate IDs with matching timestamps:",
    (timestamp_check == 1).sum()
)

print(
    "Duplicate IDs with different timestamps:",
    (timestamp_check > 1).sum()
)

print("\n========== VALIDATION COMPLETED ==========")

print("\n========== DUPLICATE BUSINESS VALUE VALIDATION ==========")

check_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

variation = duplicate_rows.groupby("order_id")[check_columns].nunique()

for column in check_columns:
    conflicts = (variation[column] > 1).sum()
    print(f"{column}: {conflicts} conflicting order IDs")

    print("\n========== REFUND LINK VALIDATION ==========")

refunds = orders[orders["status"] == "REFUNDED"].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

original_ids = set(
    orders.loc[
        orders["status"] != "REFUNDED", "order_id"
    ]
)

refunds["original_exists"] = refunds["original_order_id"].isin(
    original_ids
)

print("Total refund rows:", len(refunds))
print("Refunds with matching original IDs:", refunds["original_exists"].sum())
print("Refunds without matching original IDs:", (~refunds["original_exists"]).sum())

print("\nRefund examples:")
print(
    refunds[
        ["order_id", "original_order_id", "gmv", "original_exists"]
    ].head(10).to_string(index=False)
)

print("\n========== REFUND DUPLICATE CHECK ==========")

refund_counts = refunds["original_order_id"].value_counts()

print("Unique original orders with refunds:", len(refund_counts))
print("Original orders with multiple refund rows:", (refund_counts > 1).sum())

print("\nRefund count distribution:")
print(refund_counts.value_counts().sort_index())

print("\n========== DUPLICATE CITY AND SOURCE CHECK ==========")

print("City differences:")
print(
    duplicate_rows.groupby("order_id")["city"]
    .nunique()
    .value_counts()
)

print("\nSource system combinations:")
print(
    duplicate_rows.groupby("order_id")["source_system"]
    .agg(lambda x: " + ".join(sorted(x)))
    .value_counts()
)

print("\n========== CITY DIFFERENCE EXAMPLES ==========")

city_variation = duplicate_rows.groupby("order_id")["city"].nunique()

different_city_ids = city_variation[city_variation > 1].index

print(
    duplicate_rows[
        duplicate_rows["order_id"].isin(different_city_ids)
    ][
        ["order_id", "city", "source_system"]
    ].head(30).to_string(index=False)
)

print("\n========== CITY NORMALIZATION VALIDATION ==========")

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

orders["city_clean"] = (
    orders["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

print("Original unique cities:", orders["city"].nunique())
print("Normalized unique cities:", orders["city_clean"].nunique())

print("\nNormalized city counts:")
print(orders["city_clean"].value_counts(dropna=False))

print("\nUnmapped city values:")
print(
    orders.loc[
        orders["city_clean"].isna(), "city"
    ].value_counts(dropna=False)
)