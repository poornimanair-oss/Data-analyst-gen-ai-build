
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "orders_analysis_ready.csv"
)

LAUNCH_DATE = pd.Timestamp("2026-09-28").date()

# ==================================================
# 2. DASHBOARD HEADER
# ==================================================

st.title("🌙 Zippto Night Owl Analytics")

st.caption(
    "Night Operations | Business Performance | Unit Economics"
)

st.divider()

# ==================================================
# 3. LOAD DATA
# ==================================================

@st.cache_data
def load_data():

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "order_id",
        "customer_id",
        "city",
        "status",
        "gmv",
        "discount",
        "delivery_fee",
        "created_at_ist",
        "delivered_minutes",
        "promised_minutes"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"],
        errors="coerce"
    )

    df["order_date"] = (
        df["created_at_ist"].dt.date
    )

    df["order_hour"] = (
        df["created_at_ist"].dt.hour
    )

    numeric_columns = [
        "gmv",
        "discount",
        "delivery_fee",
        "delivered_minutes",
        "promised_minutes"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df["is_night"] = (
        df["order_hour"].between(0, 3)
    )

    return df


try:

    orders = load_data()

except Exception as error:

    st.error(f"Dataset loading error: {error}")
    st.stop()


# ==================================================
# 4. SIDEBAR FILTERS
# ==================================================

st.sidebar.header("Dashboard Filters")

cities = sorted(
    orders["city"].dropna().unique()
)

selected_cities = st.sidebar.multiselect(
    "Select City",
    options=cities,
    default=cities
)

min_date = orders["order_date"].min()
max_date = orders["order_date"].max()

default_start = max(
    min_date,
    LAUNCH_DATE
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(default_start, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) != 2:
    st.info("Please select both a start and end date.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()


# ==================================================
# 5. FILTER DATA
# ==================================================

filtered = orders[
    orders["city"].isin(selected_cities)
    & orders["order_date"].between(
        start_date,
        end_date
    )
].copy()

delivered = filtered[
    filtered["status"] == "DELIVERED"
].copy()

night = delivered[
    delivered["is_night"]
].copy()

day = delivered[
    ~delivered["is_night"]
].copy()


# ==================================================
# 6. KPI CALCULATIONS
# ==================================================

total_orders = len(delivered)

total_gmv = delivered["gmv"].sum()

net_gmv = (
    delivered["gmv"] - delivered["discount"]
).sum()

aov = (
    delivered["gmv"].mean()
    if total_orders > 0 else 0
)

night_orders = len(night)

night_share = (
    night_orders / total_orders * 100
    if total_orders > 0 else 0
)

# Night repeat rate
night_customer_orders = (
    night.groupby("customer_id")["order_id"]
    .count()
)

night_customers = len(night_customer_orders)

repeat_customers = (
    night_customer_orders >= 2
).sum()

night_repeat_rate = (
    repeat_customers / night_customers * 100
    if night_customers > 0 else 0
)

# On-time delivery
valid_delivery = delivered.dropna(
    subset=[
        "delivered_minutes",
        "promised_minutes"
    ]
)

on_time_count = (
    valid_delivery["delivered_minutes"]
    <= valid_delivery["promised_minutes"]
).sum()

on_time_rate = (
    on_time_count / len(valid_delivery) * 100
    if len(valid_delivery) > 0 else 0
)


# ==================================================
# 7. KPI DISPLAY
# ==================================================

st.subheader("Business Performance Overview")

st.caption(
    f"Analysis period: {start_date} to {end_date}"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Net GMV",
    f"₹{net_gmv:,.0f}"
)

col3.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

col5.metric(
    "Night Repeat Rate",
    f"{night_repeat_rate:.2f}%"
)

col6.metric(
    "On-Time Delivery",
    f"{on_time_rate:.2f}%"
)

st.divider()


# ==================================================
# 8. DAY VS NIGHT COMPARISON
# ==================================================

st.subheader("Day vs Night Performance")

def calculate_on_time(df):

    valid = df.dropna(
        subset=[
            "delivered_minutes",
            "promised_minutes"
        ]
    )

    if len(valid) == 0:
        return 0

    return (
        (
            valid["delivered_minutes"]
            <= valid["promised_minutes"]
        ).mean() * 100
    )


comparison = pd.DataFrame({

    "Period": ["Day", "Night"],

    "Delivered Orders": [
        len(day),
        len(night)
    ],

    "Average GMV": [
        day["gmv"].mean() if len(day) else 0,
        night["gmv"].mean() if len(night) else 0
    ],

    "On-Time Delivery %": [
        calculate_on_time(day),
        calculate_on_time(night)
    ]

})

st.dataframe(
    comparison.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()


# ==================================================
# 9. HOURLY DEMAND ANALYSIS
# ==================================================

st.subheader("Hourly Order Demand")

hourly = (
    delivered.groupby("order_hour")
    .agg(
        orders=("order_id", "count")
    )
    .reindex(range(24), fill_value=0)
    .rename_axis("order_hour")
    .reset_index()
)

fig_hourly = px.bar(
    hourly,
    x="order_hour",
    y="orders",
    title="Delivered Orders by Hour",
    labels={
        "order_hour": "Hour of Day (IST)",
        "orders": "Delivered Orders"
    }
)

fig_hourly.update_layout(
    xaxis=dict(
        tickmode="linear",
        dtick=1
    )
)

st.plotly_chart(
    fig_hourly,
    use_container_width=True
)

st.divider()


# ==================================================
# 10. CITY-WISE NIGHT ORDERS
# ==================================================

st.subheader("Night Orders by City")

city_night = (
    night.groupby("city")
    .agg(
        night_orders=("order_id", "count")
    )
    .reset_index()
)

fig_city = px.bar(
    city_night,
    x="city",
    y="night_orders",
    title="Delivered Night Orders by City",
    labels={
        "city": "City",
        "night_orders": "Night Orders"
    }
)

st.plotly_chart(
    fig_city,
    use_container_width=True
)

st.divider()


# ==================================================
# 11. CITY PERFORMANCE
# ==================================================

st.subheader("City Performance")

city_performance = (
    delivered.groupby("city")
    .agg(
        delivered_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        average_order_value=("gmv", "mean")
    )
    .reset_index()
)

city_net_gmv = (
    delivered.assign(
        net_gmv=(
            delivered["gmv"]
            - delivered["discount"]
        )
    )
    .groupby("city")["net_gmv"]
    .sum()
    .rename("net_gmv")
    .reset_index()
)

city_performance = city_performance.merge(
    city_net_gmv,
    on="city",
    how="left"
)

st.dataframe(
    city_performance.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()


# ==================================================
# 12. DATASET INFORMATION
# ==================================================

with st.expander("View Dataset Information"):

    st.write(
        "Total source records:",
        f"{len(orders):,}"
    )

    st.write(
        "Filtered records:",
        f"{len(filtered):,}"
    )

    st.write(
        "Delivered records:",
        f"{len(delivered):,}"
    )

    st.write(
        "Night delivered records:",
        f"{len(night):,}"
    )

    st.write(
        "Available columns:",
        orders.columns.tolist()
    )

    st.dataframe(
        filtered.head(10),
        use_container_width=True
    )


# ==================================================
# 13. FOOTER
# ==================================================

st.divider()

st.caption(
    "Zippto Night Owl Analytics | "
    "Night = 00:00–03:59 IST | "
    "Net GMV = GMV − Discounts | "
    "AOV = Average GMV per delivered order"
)
