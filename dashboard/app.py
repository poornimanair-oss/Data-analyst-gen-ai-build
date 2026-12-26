from pathlib import Path
import json

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_DIR / "1797833337810-zippto_night_owl_v1.1"

ORDERS_FILE = PROCESSED_DIR / "orders_analysis_ready.csv"
STORES_FILE = RAW_DIR / "stores.csv"
ASSIGNMENTS_FILE = RAW_DIR / "experiment_assignment.csv"
COST_FILE = RAW_DIR / "cost_sheet.json"

LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_START = 0
NIGHT_END = 3


# =========================================================
# THEME
# =========================================================

BG_COLOR = "#FFF9E9"
SIDEBAR_COLOR = "#FFF0C2"
GREEN = "#315C48"
SAGE = "#6F947D"
LIGHT_GREEN = "#A8BFAE"
GOLD = "#D9A441"
TEXT_COLOR = "#343A32"
GRID_COLOR = "#E8E0CF"
WHITE = "#FFFFFF"


st.markdown(
    f"""
    <style>
        .stApp {{
            background-color: {BG_COLOR};
            color: {TEXT_COLOR};
        }}

        [data-testid="stSidebar"] {{
            background-color: {SIDEBAR_COLOR};
            border-right: 1px solid #D9CDAA;
        }}

        h1, h2, h3 {{
            color: {GREEN} !important;
            font-weight: 700 !important;
        }}

        p, label, .stMarkdown {{
            color: #686B62;
        }}

        [data-testid="stMetric"] {{
            background-color: {WHITE};
            border: 1px solid #E9E2D1;
            padding: 20px 18px;
            border-radius: 16px;
            box-shadow: 0 3px 12px rgba(70, 75, 55, 0.06);
            min-height: 120px;
        }}

        [data-testid="stMetricLabel"] {{
            color: #77786F !important;
            font-size: 14px !important;
        }}

        [data-testid="stMetricValue"] {{
            color: {GREEN} !important;
            font-size: 25px !important;
            font-weight: 650 !important;
        }}

        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {{
            background-color: {WHITE};
            border-radius: 8px;
        }}

        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
        }}

        hr {{
            border-color: #D9D0B9;
        }}

        [data-testid="stDataFrame"] {{
            background-color: {WHITE};
            border-radius: 10px;
        }}
    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def money_millions(value):
    return f"₹{value / 1_000_000:.2f}M"


def money(value):
    return f"₹{value:,.2f}"


def style_chart(fig):
    """Apply the dashboard's cream and forest-green chart theme."""

    fig.update_layout(
        paper_bgcolor=BG_COLOR,
        plot_bgcolor=BG_COLOR,
        font=dict(
            color=TEXT_COLOR,
            family="Arial"
        ),
        title_font=dict(
            color=GREEN,
            size=18
        ),
        xaxis=dict(
            showgrid=False,
            linecolor=GRID_COLOR,
            tickfont=dict(color=TEXT_COLOR)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=GRID_COLOR,
            zerolinecolor=GRID_COLOR,
            tickfont=dict(color=TEXT_COLOR)
        ),
        legend=dict(
            font=dict(color=TEXT_COLOR),
            bgcolor=BG_COLOR
        ),
        margin=dict(l=20, r=20, t=55, b=20)
    )

    return fig


def rider_cost_for_hour(hour):
    if hour <= 3:
        return 58.0
    elif hour <= 5:
        return 42.0
    elif hour <= 21:
        return 34.0
    return 42.0


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    orders = pd.read_csv(ORDERS_FILE)
    stores = pd.read_csv(STORES_FILE)
    assignments = pd.read_csv(ASSIGNMENTS_FILE)

    with open(COST_FILE, "r", encoding="utf-8") as file:
        costs = json.load(file)

    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"],
        errors="coerce"
    )

    orders = orders.dropna(
        subset=["created_at_ist"]
    ).copy()

    orders["order_date"] = (
        orders["created_at_ist"].dt.date
    )

    orders["order_hour"] = (
        orders["created_at_ist"].dt.hour
    )

    orders["week_start"] = (
        orders["created_at_ist"]
        .dt.to_period("W-SUN")
        .apply(lambda x: x.start_time.date())
    )

    orders["is_night"] = (
        orders["order_hour"].between(
            NIGHT_START, NIGHT_END
        )
    )

    # Attach experiment assignment to each customer.
    if "experiment_group" in assignments.columns:

        orders = orders.merge(
            assignments[
                ["customer_id", "experiment_group"]
            ],
            on="customer_id",
            how="left",
            validate="many_to_one"
        )

    else:
        orders["experiment_group"] = "Unknown"

    orders["experiment_group"] = (
        orders["experiment_group"]
        .fillna("Unknown")
    )

    stores["night_enabled"] = (
        stores["night_enabled"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
    )

    return orders, stores, costs


try:
    orders, stores, costs = load_data()

except Exception as error:
    st.error(f"Could not load the project data: {error}")
    st.info(
        "Check that the processed orders, stores, "
        "experiment assignments and cost sheet are "
        "in their expected project folders."
    )
    st.stop()


# =========================================================
# VALIDATE AND PREPARE ORDER DATA
# =========================================================

required_columns = [
    "order_id",
    "customer_id",
    "city",
    "store_id",
    "created_at_ist",
    "order_hour",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes"
]

missing_columns = [
    column for column in required_columns
    if column not in orders.columns
]

if missing_columns:
    st.error(
        f"Missing required order columns: {missing_columns}"
    )
    st.stop()


numeric_columns = [
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes"
]

for column in numeric_columns:
    orders[column] = pd.to_numeric(
        orders[column],
        errors="coerce"
    ).fillna(0)


orders["status"] = (
    orders["status"].astype(str).str.upper()
)

delivered_all = orders[
    orders["status"] == "DELIVERED"
].copy()

refunds_all = orders[
    orders["status"] == "REFUNDED"
].copy()


if delivered_all.empty:
    st.error("No delivered orders were found.")
    st.stop()


# =========================================================
# REFUND LINKING
# =========================================================

refunds_all["original_order_id"] = (
    refunds_all["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

original_lookup = (
    delivered_all[
        [
            "order_id",
            "created_at_ist",
            "city",
            "store_id",
            "customer_id"
        ]
    ]
    .drop_duplicates("order_id")
)

refunds_all = refunds_all.merge(
    original_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original")
)

refunds_all["original_date"] = (
    refunds_all["created_at_ist_original"]
)

refunds_all["original_city"] = (
    refunds_all["city_original"]
)

refunds_all["original_store_id"] = (
    refunds_all["store_id_original"]
)
# Cost configuration — define these before calculating refund impact.
gross_margin_rate = float(costs["gross_margin_on_goods"])
packaging_cost = float(costs["packaging_cost_per_order"])
night_store_cost = float(costs["night_store_cost_per_store_per_night_inr"])

# Refund impact is the negative gross-margin component of refunded GMV.
refunds_all["refund_impact"] = (
    -gross_margin_rate * refunds_all["gmv"].abs()
)

refunds_all["refund_date_only"] = (
    pd.to_datetime(
        refunds_all["original_date"],
        errors="coerce"
    ).dt.date
)


# =========================================================
# COST CALCULATIONS
# =========================================================

gross_margin_rate = float(
    costs["gross_margin_on_goods"]
)

packaging_cost = float(
    costs["packaging_cost_per_order"]
)

night_store_cost = float(
    costs["night_store_cost_per_store_per_night_inr"]
)


delivered_all["rider_cost"] = (
    delivered_all["order_hour"]
    .apply(rider_cost_for_hour)
)

delivered_all["net_revenue"] = (
    gross_margin_rate
    * (
        delivered_all["gmv"]
        - delivered_all["discount"]
    )
    + delivered_all["delivery_fee"]
)

delivered_all["variable_contribution"] = (
    delivered_all["net_revenue"]
    - delivered_all["rider_cost"]
    - packaging_cost
)

delivered_all["date_only"] = (
    delivered_all["created_at_ist"].dt.date
)


# =========================================================
# SIDEBAR FILTERS
# =========================================================

st.sidebar.title("🌙 Dashboard Filters")

# Only use dates from the launch period onward.
launch_date_only = LAUNCH_DATE.date()

available_dates = orders.loc[
    orders["order_date"] >= launch_date_only,
    "order_date"
].dropna()

if available_dates.empty:
    st.error(
        "No delivered orders are available on or after "
        "the launch date."
    )
    st.stop()


min_date = min(available_dates)
max_date = max(available_dates)

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if (
    isinstance(date_range, (tuple, list))
    and len(date_range) == 2
):
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date


cities = sorted(
    delivered_all.loc[
        delivered_all["date_only"] >= launch_date_only,
        "city"
    ].dropna().unique()
)

selected_cities = st.sidebar.multiselect(
    "City",
    cities,
    default=cities
)


hour_options = {
    "All hours": None,
    "Night (00:00–03:59)": "night",
    "Early morning (04:00–05:59)": "early",
    "Day (06:00–21:59)": "day",
    "Late night (22:00–23:59)": "late"
}

selected_hour_band = st.sidebar.selectbox(
    "Hour band",
    list(hour_options.keys())
)


# Only include weeks that overlap the launch period.
launch_orders = delivered_all[
    delivered_all["date_only"] >= launch_date_only
].copy()

weeks = sorted(
    launch_orders["week_start"].dropna().unique()
)

selected_weeks = st.sidebar.multiselect(
    "Week starting",
    weeks,
    default=weeks
)


groups = sorted(
    launch_orders["experiment_group"].dropna().unique()
)

selected_groups = st.sidebar.multiselect(
    "Experiment group",
    groups,
    default=groups
)


# =========================================================
# APPLY DATE, CITY, WEEK AND GROUP FILTERS
# =========================================================

filtered = delivered_all[
    (delivered_all["date_only"] >= start_date)
    & (delivered_all["date_only"] <= end_date)
    & (delivered_all["date_only"] >= launch_date_only)
    & (delivered_all["city"].isin(selected_cities))
    & (delivered_all["week_start"].isin(selected_weeks))
    & (delivered_all["experiment_group"].isin(selected_groups))
].copy()


# Apply hour filter.
if selected_hour_band == "Night (00:00–03:59)":
    filtered = filtered[
        filtered["is_night"]
    ]

elif selected_hour_band == "Early morning (04:00–05:59)":
    filtered = filtered[
        filtered["order_hour"].between(4, 5)
    ]

elif selected_hour_band == "Day (06:00–21:59)":
    filtered = filtered[
        filtered["order_hour"].between(6, 21)
    ]

elif selected_hour_band == "Late night (22:00–23:59)":
    filtered = filtered[
        filtered["order_hour"].between(22, 23)
    ]


# =========================================================
# FIXED NIGHT STORE COST
# =========================================================

# Fixed cost is based on enabled stores and calendar nights.
# It is not based on the number of orders.

operating_stores = stores[
    stores["night_enabled"]
    & stores["city"].isin(selected_cities)
].copy()

period_start = max(
    pd.Timestamp(start_date),
    LAUNCH_DATE
)

period_end = pd.Timestamp(end_date)

if period_end < period_start:
    number_of_nights = 0
else:
    number_of_nights = len(
        pd.date_range(
            start=period_start,
            end=period_end,
            freq="D"
        )
    )

fixed_night_cost = (
    len(operating_stores)
    * number_of_nights
    * night_store_cost
)


# Allocate each store-night's cost across all its
# delivered night orders, before group/week/hour filters.

allocation_orders = delivered_all[
    (delivered_all["date_only"] >= period_start.date())
    & (delivered_all["date_only"] <= period_end.date())
    & (delivered_all["city"].isin(selected_cities))
    & (delivered_all["is_night"])
].copy()

allocation_counts = (
    allocation_orders
    .groupby(["store_id", "date_only"])
    .size()
    .to_dict()
)


def get_allocated_store_cost(row):

    if not row["is_night"]:
        return 0.0

    count = allocation_counts.get(
        (row["store_id"], row["date_only"]),
        0
    )

    if count == 0:
        return 0.0

    return night_store_cost / count


filtered["allocated_night_cost"] = (
    filtered.apply(
        get_allocated_store_cost,
        axis=1
    )
)


# =========================================================
# REFUND FILTERING
# =========================================================

selected_refunds = refunds_all[
    refunds_all["original_date"].notna()
    & (
        refunds_all["refund_date_only"]
        >= start_date
    )
    & (
        refunds_all["refund_date_only"]
        <= end_date
    )
    & (
        refunds_all["original_city"]
        .isin(selected_cities)
    )
    & (
        refunds_all["refund_date_only"]
        >= launch_date_only
    )
].copy()


if not selected_refunds.empty:

    selected_refunds["original_hour"] = (
        pd.to_datetime(
            selected_refunds["original_date"]
        ).dt.hour
    )

    selected_refunds["original_week"] = (
        pd.to_datetime(
            selected_refunds["original_date"]
        )
        .dt.to_period("W-SUN")
        .apply(lambda x: x.start_time.date())
    )

    # Apply hour filter using original order time.
    if selected_hour_band == "Night (00:00–03:59)":
        selected_refunds = selected_refunds[
            selected_refunds["original_hour"].between(0, 3)
        ]

    elif selected_hour_band == "Early morning (04:00–05:59)":
        selected_refunds = selected_refunds[
            selected_refunds["original_hour"].between(4, 5)
        ]

    elif selected_hour_band == "Day (06:00–21:59)":
        selected_refunds = selected_refunds[
            selected_refunds["original_hour"].between(6, 21)
        ]

    elif selected_hour_band == "Late night (22:00–23:59)":
        selected_refunds = selected_refunds[
            selected_refunds["original_hour"].between(22, 23)
        ]

    # Apply week filter.
    selected_refunds = selected_refunds[
        selected_refunds["original_week"].isin(selected_weeks)
    ].copy()

    # Recover the original order's experiment group.
    group_lookup = (
        delivered_all
        .drop_duplicates("order_id")
        .set_index("order_id")["experiment_group"]
    )

    selected_refunds["experiment_group"] = (
        selected_refunds["original_order_id"]
        .map(group_lookup)
    )

    selected_refunds = selected_refunds[
        selected_refunds["experiment_group"].isin(
            selected_groups
        )
    ].copy()


refund_impact_total = (
    selected_refunds["refund_impact"].sum()
    if not selected_refunds.empty
    else 0.0
)

# =========================================================
# HEADER
# =========================================================

st.markdown(
    """
    <h1 style="text-align:center; color:#315C48;">
        🌙 Zippto Night Owl
    </h1>
    <p style="text-align:center; color:#686B62;">
        Business Performance & Profitability Dashboard |
        Night Operations | India AI Open
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()


# =========================================================
# CHECK FILTER RESULTS
# =========================================================

if filtered.empty:
    st.warning(
        "No delivered orders match the selected filters. "
        "Please adjust the date, city, week, hour or experiment filters."
    )
    st.stop()


# =========================================================
# DETERMINE WHETHER THE VIEW IS THE FULL SELECTED SCOPE
# =========================================================

all_weeks_selected = set(selected_weeks) == set(weeks)
all_groups_selected = set(selected_groups) == set(groups)
all_hours_selected = selected_hour_band == "All hours"

full_scope_view = (
    all_weeks_selected
    and all_groups_selected
    and all_hours_selected
)

# For the full selected city/date period, use the complete fixed
# operating cost, including zero-order store-nights.
#
# For a narrowed view, use only the allocated cost attached to
# the orders in that view. Do not charge an entire shared fixed
# cost to a selected hour band or experiment group.

if full_scope_view:
    fixed_cost_for_view = fixed_night_cost
else:
    fixed_cost_for_view = (
        filtered["allocated_night_cost"].sum()
    )


# =========================================================
# KPI CALCULATIONS
# =========================================================

order_count = len(filtered)

net_gmv = (
    filtered["gmv"] - filtered["discount"]
).sum()

aov = filtered["gmv"].mean()

night_orders = int(
    filtered["is_night"].sum()
)

night_share = (
    night_orders / order_count * 100
    if order_count else 0
)

repeat_customers = (
    filtered.groupby("customer_id").size()
)

repeat_rate = (
    (repeat_customers >= 2).mean() * 100
    if len(repeat_customers) else 0
)

on_time = (
    (
        filtered["delivered_minutes"]
        <= filtered["promised_minutes"]
    ).mean() * 100
)

net_revenue = filtered["net_revenue"].sum()

rider_total = filtered["rider_cost"].sum()

packaging_total = order_count * packaging_cost

variable_contribution_total = (
    filtered["variable_contribution"].sum()
)

contribution = (
    variable_contribution_total
    + refund_impact_total
    - fixed_cost_for_view
)

margin_per_order = (
    contribution / order_count
    if order_count else 0
)


# =========================================================
# BUSINESS PERFORMANCE
# =========================================================

st.header("Business Performance")

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Delivered Orders",
    f"{order_count:,}"
)

k2.metric(
    "Net GMV",
    money_millions(net_gmv)
)

k3.metric(
    "Average Order Value",
    money(aov)
)

k4.metric(
    "Contribution Margin / Order",
    money(margin_per_order)
)

k5, k6, k7, k8 = st.columns(4)

k5.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

k6.metric(
    "Repeat Customer Rate",
    f"{repeat_rate:.2f}%"
)

k7.metric(
    "On-time Delivery",
    f"{on_time:.2f}%"
)

k8.metric(
    "Total Contribution Margin",
    money_millions(contribution)
)

if full_scope_view:
    st.caption(
        "Contribution margin includes variable contribution, "
        "linked refund impact and the full night-store fixed cost "
        "for the selected cities and date range. Zero-order "
        "store-nights are included."
    )
else:
    st.caption(
        "This is a filtered subset. Shared night-store fixed costs "
        "are represented only by the allocated costs attached to "
        "orders in this view. The full zero-order store-night cost "
        "is included in the overall city/date operating-period view."
    )

st.divider()


# =========================================================
# PROFITABILITY BREAKDOWN
# =========================================================

st.header("Profitability Breakdown")

profitability = pd.DataFrame({
    "Metric": [
        "Net revenue",
        "Rider cost",
        "Packaging cost",
        "Refund impact",
        "Night-store fixed cost",
        "Contribution margin"
    ],
    "Amount (₹)": [
        net_revenue,
        -rider_total,
        -packaging_total,
        refund_impact_total,
        -fixed_cost_for_view,
        contribution
    ]
})

st.dataframe(
    profitability.style.format({
        "Amount (₹)": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

if full_scope_view:
    st.caption(
        f"Full night-store fixed cost: {money(fixed_night_cost)}. "
        "This includes all night-enabled stores in the selected "
        "cities for every calendar night in the selected date range, "
        "including nights with zero delivered orders."
    )
else:
    st.caption(
        "The filtered view uses the allocated share of store-night "
        "costs associated with its selected orders. It does not "
        "assign the entire shared operating cost to a subset."
    )

st.divider()


# =========================================================
# DAY VS NIGHT PERFORMANCE
# =========================================================

st.header("Day vs Night Performance")

day_night = filtered.copy()

day_night["Period"] = (
    day_night["is_night"]
    .map({
        True: "Night",
        False: "Day"
    })
)

day_night_summary = (
    day_night.groupby("Period")
    .agg(
        Orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        AOV=("gmv", "mean"),
        Net_Revenue=("net_revenue", "sum"),
        Rider_Cost=("rider_cost", "sum"),
        Customers=("customer_id", "nunique"),
        Allocated_Night_Cost=(
            "allocated_night_cost",
            "sum"
        )
    )
    .reset_index()
)

day_night_summary["Packaging_Cost"] = (
    day_night_summary["Orders"] * packaging_cost
)

# Calculate on-time delivery without groupby.apply.
day_night["on_time_flag"] = (
    day_night["delivered_minutes"]
    <= day_night["promised_minutes"]
)

on_time_by_period = (
    day_night.groupby("Period")["on_time_flag"]
    .mean()
    .mul(100)
)

day_night_summary["On_time_percent"] = (
    day_night_summary["Period"]
    .map(on_time_by_period)
)

# Attribute refunds to the original order's day/night period.
if not selected_refunds.empty:

    selected_refunds["Period"] = (
        selected_refunds["original_hour"]
        .between(0, 3)
        .map({
            True: "Night",
            False: "Day"
        })
    )

    refund_by_period = (
        selected_refunds.groupby("Period")["refund_impact"]
        .sum()
    )

else:
    refund_by_period = pd.Series(dtype=float)

day_night_summary["Refund_Impact"] = (
    day_night_summary["Period"]
    .map(refund_by_period)
    .fillna(0.0)
)

day_night_summary["Contribution"] = (
    day_night_summary["Net_Revenue"]
    - day_night_summary["Rider_Cost"]
    - day_night_summary["Packaging_Cost"]
    + day_night_summary["Refund_Impact"]
    - day_night_summary["Allocated_Night_Cost"]
)

day_night_summary["Margin_per_order"] = (
    day_night_summary["Contribution"]
    / day_night_summary["Orders"]
)

st.dataframe(
    day_night_summary[
        [
            "Period",
            "Orders",
            "GMV",
            "AOV",
            "Refund_Impact",
            "Allocated_Night_Cost",
            "Contribution",
            "Margin_per_order",
            "On_time_percent",
            "Customers"
        ]
    ].style.format({
        "GMV": "₹{:,.2f}",
        "AOV": "₹{:,.2f}",
        "Refund_Impact": "₹{:,.2f}",
        "Allocated_Night_Cost": "₹{:,.2f}",
        "Contribution": "₹{:,.2f}",
        "Margin_per_order": "₹{:,.2f}",
        "On_time_percent": "{:.2f}%"
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Day/night contribution uses the allocated night-store cost "
    "attached to delivered night orders. The overall profitability "
    "section separately includes zero-order store-night costs."
)

st.divider()


# =========================================================
# CITY PERFORMANCE
# =========================================================

st.header("City Performance")

city_summary = (
    filtered.groupby("city")
    .agg(
        Orders=("order_id", "count"),
        Net_GMV=("gmv", "sum"),
        AOV=("gmv", "mean"),
        Revenue=("net_revenue", "sum"),
        Rider_Cost=("rider_cost", "sum")
    )
    .reset_index()
)

city_summary["Packaging_Cost"] = (
    city_summary["Orders"] * packaging_cost
)

city_summary["Contribution_before_refunds"] = (
    city_summary["Revenue"]
    - city_summary["Rider_Cost"]
    - city_summary["Packaging_Cost"]
)

city_summary["Margin_per_order"] = (
    city_summary["Contribution_before_refunds"]
    / city_summary["Orders"]
)

city_col1, city_col2 = st.columns(2)

with city_col1:

    fig_city_orders = px.bar(
        city_summary,
        x="city",
        y="Orders",
        title="Delivered Orders by City",
        color="city",
        color_discrete_sequence=[
            GREEN,
            SAGE,
            LIGHT_GREEN,
            GOLD
        ],
        labels={
            "city": "City",
            "Orders": "Delivered Orders"
        }
    )

    fig_city_orders.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        style_chart(fig_city_orders),
        use_container_width=True
    )


with city_col2:

    fig_city_margin = px.bar(
        city_summary,
        x="city",
        y="Margin_per_order",
        title="Variable Contribution per Order by City",
        color="city",
        color_discrete_sequence=[
            GREEN,
            SAGE,
            LIGHT_GREEN,
            GOLD
        ],
        labels={
            "city": "City",
            "Margin_per_order": "Contribution per Order (₹)"
        }
    )

    fig_city_margin.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        style_chart(fig_city_margin),
        use_container_width=True
    )


st.dataframe(
    city_summary.style.format({
        "Net_GMV": "₹{:,.2f}",
        "AOV": "₹{:,.2f}",
        "Revenue": "₹{:,.2f}",
        "Rider_Cost": "₹{:,.2f}",
        "Contribution_before_refunds": "₹{:,.2f}",
        "Margin_per_order": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "City-level contribution is before refund impact and "
    "night-store fixed costs. The profitability breakdown "
    "shows the adjusted overall contribution."
)

st.divider()


# =========================================================
# HOURLY DEMAND
# =========================================================

st.header("Hourly Demand")

hourly = (
    filtered.groupby("order_hour")
    .size()
    .reindex(range(24), fill_value=0)
    .reset_index(name="Orders")
)

fig_hourly = px.bar(
    hourly,
    x="order_hour",
    y="Orders",
    title="Delivered Orders by Hour",
    labels={
        "order_hour": "Hour of Day (IST)",
        "Orders": "Delivered Orders"
    },
    color_discrete_sequence=[GREEN]
)

fig_hourly.update_xaxes(
    tickmode="linear",
    dtick=1
)

st.plotly_chart(
    style_chart(fig_hourly),
    use_container_width=True
)

st.divider()


# =========================================================
# WEEKLY PERFORMANCE
# =========================================================

st.header("Weekly Performance")

weekly = (
    filtered.groupby("week_start")
    .agg(
        Orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        Revenue=("net_revenue", "sum"),
        Rider_Cost=("rider_cost", "sum")
    )
    .reset_index()
)

weekly["Packaging_Cost"] = (
    weekly["Orders"] * packaging_cost
)

weekly["Contribution"] = (
    weekly["Revenue"]
    - weekly["Rider_Cost"]
    - weekly["Packaging_Cost"]
)

weekly["Margin_per_order"] = (
    weekly["Contribution"] / weekly["Orders"]
)

weekly["week_start"] = pd.to_datetime(
    weekly["week_start"]
)

w1, w2 = st.columns(2)

with w1:

    fig_weekly_orders = px.line(
        weekly,
        x="week_start",
        y="Orders",
        markers=True,
        title="Weekly Delivered Orders",
        color_discrete_sequence=[GREEN],
        labels={
            "week_start": "Week Starting",
            "Orders": "Delivered Orders"
        }
    )

    st.plotly_chart(
        style_chart(fig_weekly_orders),
        use_container_width=True
    )


with w2:

    fig_weekly_margin = px.line(
        weekly,
        x="week_start",
        y="Margin_per_order",
        markers=True,
        title="Weekly Variable Contribution per Order",
        color_discrete_sequence=[SAGE],
        labels={
            "week_start": "Week Starting",
            "Margin_per_order": "Contribution per Order (₹)"
        }
    )

    st.plotly_chart(
        style_chart(fig_weekly_margin),
        use_container_width=True
    )


st.dataframe(
    weekly.style.format({
        "GMV": "₹{:,.2f}",
        "Revenue": "₹{:,.2f}",
        "Rider_Cost": "₹{:,.2f}",
        "Packaging_Cost": "₹{:,.2f}",
        "Contribution": "₹{:,.2f}",
        "Margin_per_order": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Weekly contribution is before refund impact and shared "
    "night-store fixed costs."
)

st.divider()

# =========================================================
# NIGHT FREE-DELIVERY EXPERIMENT
# =========================================================

st.header("Night Free-Delivery Experiment")

experiment_orders = filtered[
    filtered["is_night"]
].copy()

if not experiment_orders.empty:

    experiment_summary = (
        experiment_orders.groupby("experiment_group")
        .agg(
            Night_Orders=("order_id", "count"),
            Customers=("customer_id", "nunique"),
            Night_GMV=("gmv", "sum"),
            AOV=("gmv", "mean"),
            Variable_Contribution=(
                "variable_contribution",
                "sum"
            )
        )
        .reset_index()
    )

    experiment_summary["Margin_per_order"] = (
        experiment_summary["Variable_Contribution"]
        / experiment_summary["Night_Orders"]
    )

    st.dataframe(
        experiment_summary.style.format({
            "Night_GMV": "₹{:,.2f}",
            "AOV": "₹{:,.2f}",
            "Variable_Contribution": "₹{:,.2f}",
            "Margin_per_order": "₹{:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    experiment_chart = px.bar(
        experiment_summary,
        x="experiment_group",
        y="Margin_per_order",
        color="experiment_group",
        title="Variable Contribution per Night Order by Experiment Group",
        color_discrete_sequence=[
            GREEN,
            SAGE,
            LIGHT_GREEN
        ],
        labels={
            "experiment_group": "Experiment Group",
            "Margin_per_order": "Contribution per Order (₹)"
        }
    )

    experiment_chart.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        style_chart(experiment_chart),
        use_container_width=True
    )

    st.caption(
        "Experiment-group contribution is before shared night-store "
        "fixed costs and refund impact. Shared fixed costs are not "
        "arbitrarily assigned to either experiment group."
    )
        # =========================================================
    # EXPERIMENT INTERPRETATION
    # Full-period statistical results: 28 Sep - 23 Nov 2026
    # =========================================================

    st.subheader("Experiment Results & Business Interpretation")

    st.caption(
        "The statistical results below refer to the full experiment "
        "period (28 Sep–23 Nov 2026), not necessarily the current "
        "sidebar-filtered table."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Night Order Frequency Lift",
        "+14.85%"
    )

    c2.metric(
        "Conversion Rate Difference",
        "+0.35 percentage points"
    )

    c3.metric(
        "AOV Difference",
        "+₹0.99"
    )

    st.markdown("**Statistical Significance**")

    significance = pd.DataFrame({
        "Metric": [
            "Night order frequency",
            "Customer conversion rate",
            "Average order value"
        ],
        "Observed result": [
            "+14.85%",
            "+0.3531 percentage points",
            "+₹0.99"
        ],
        "P-value": [
            "1.66 × 10⁻¹⁰",
            "0.3837",
            "0.7070"
        ],
        "Conclusion": [
            "Statistically significant",
            "Not statistically significant",
            "Not statistically significant"
        ]
    })

    st.dataframe(
        significance,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Business Interpretation**")

    st.markdown(
        """
        - The free-delivery group recorded higher night order frequency.
        - The conversion-rate difference was not statistically significant.
        - Average order value remained almost unchanged.
        - Contribution per night order was lower in the free-delivery
          group (₹37.26) than in the control group (₹61.99).
        - Higher order frequency did not translate into higher
          contribution per order.

        **Recommendation:** Evaluate the free-delivery strategy carefully.
        Any rollout should consider incremental order frequency alongside
        delivery costs and contribution margin.
        """
    )

    st.caption(
        "These are observed group differences. The assignment mechanism "
        "has not been confirmed as randomized, so the results should not "
        "be interpreted as proof of causation."
    )

else:
    st.info(
        "No night orders match the current filters."
    )

st.divider()

# =========================================================
# ASK THE DATA — INTERACTIVE BUSINESS Q&A
# =========================================================

st.divider()

st.header("Ask the Data")
st.caption(
    "Ask questions about the data currently selected in your dashboard. "
    "Answers are calculated directly from the filtered dataset."
)

def answer_data_question(question, data):
    q = question.lower().strip()

    if data.empty:
        return (
            "There are no orders matching the current dashboard filters. "
            "Try changing the date, city or hour selections."
        )

    order_count = len(data)

    # Total GMV
    if any(word in q for word in ["gmv", "revenue", "sales"]):
        if "gmv" not in data.columns:
            return "GMV information is not available in the filtered data."

        total_gmv = data["gmv"].sum()
        return (
            f"**Total GMV is ₹{total_gmv:,.2f}.** "
            f"This is based on {order_count:,} orders matching your current filters."
        )

    # Average order value
    if any(word in q for word in ["aov", "average order value", "average order"]):
        if "gmv" not in data.columns:
            return "GMV information is not available to calculate AOV."

        aov = data["gmv"].sum() / order_count

        return (
            f"**Average order value is ₹{aov:,.2f}.** "
            f"Calculated as total GMV divided by {order_count:,} filtered orders."
        )

    # City comparison
    if any(word in q for word in ["city", "cities", "location"]):
        if "city" not in data.columns:
            return "City information is not available in this dataset."

        city_orders = (
            data.groupby("city")
            .size()
            .sort_values(ascending=False)
        )

        result = city_orders.rename("Orders").reset_index()

        return (
            "**Orders by city:**\n\n"
            + result.to_markdown(index=False)
        )

    # Night order analysis
    if any(word in q for word in ["night", "midnight", "overnight"]):
        if "is_night" not in data.columns:
            return "Night-order classification is not available."

        night_orders = data[data["is_night"]]
        night_count = len(night_orders)
        night_share = night_count / order_count * 100

        return (
            f"**Night orders: {night_count:,}**\n\n"
            f"Night orders represent **{night_share:.2f}%** "
            f"of the currently filtered orders."
        )

    # Contribution analysis
    if any(word in q for word in ["contribution", "margin", "profit"]):
        if "variable_contribution" not in data.columns:
            return (
                "Contribution information is not available "
                "in the filtered data."
            )

        total_contribution = data["variable_contribution"].sum()
        contribution_per_order = total_contribution / order_count

        return (
            f"**Variable contribution: ₹{total_contribution:,.2f}.**\n\n"
            f"Variable contribution per order: "
            f"**₹{contribution_per_order:,.2f}.**\n\n"
            "Note: This figure excludes shared fixed night-store costs."
        )

    # Order count
    if any(word in q for word in ["orders", "order count", "how many"]):
        return (
            f"**There are {order_count:,} orders** "
            "matching your current dashboard filters."
        )

    return (
        "I couldn't identify that question yet. Try asking about "
        "total orders, GMV, average order value, city-wise orders, "
        "night orders or contribution margin."
    )


# Suggested questions
st.markdown("**Try asking:**")

suggested_questions = [
    "What is the total GMV?",
    "What is the average order value?",
    "Which city has the most orders?",
    "How many night orders are there?",
    "What is the contribution margin?"
]

suggestion_columns = st.columns(3)

for index, suggestion in enumerate(suggested_questions):
    with suggestion_columns[index % 3]:
        if st.button(suggestion, key=f"ask_suggestion_{index}"):
            st.session_state["ask_data_question"] = suggestion



# Chat history
if "ask_data_history" not in st.session_state:
    st.session_state["ask_data_history"] = []

if "ask_data_question" not in st.session_state:
    st.session_state["ask_data_question"] = None

# Clear chat history
clear_col, _ = st.columns([1, 5])

with clear_col:
    if st.button("Clear chat", key="clear_ask_data"):
        st.session_state["ask_data_history"] = []
        st.session_state["ask_data_question"] = None
        st.rerun()

# Display previous messages
for message in st.session_state["ask_data_history"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Question input
user_question = st.chat_input(
    "Ask something about your Zippto data...",
    key="zippto_ask_data_input"
)

# Handle typed or suggested questions
question_to_answer = (
    user_question
    or st.session_state["ask_data_question"]
)

if question_to_answer:
    st.session_state["ask_data_question"] = None

    st.session_state["ask_data_history"].append({
        "role": "user",
        "content": question_to_answer
    })

    answer = answer_data_question(question_to_answer, filtered)

    st.session_state["ask_data_history"].append({
        "role": "assistant",
        "content": answer
    })

    st.rerun()


# =========================================================
# ORDER ACTIVITY SUMMARY
# =========================================================

st.header("Order Activity Summary")

activity_summary = (
    filtered.groupby(["city", "order_hour"])
    .agg(
        Orders=("gmv", "count"),
        GMV=("gmv", "sum"),
        Average_Order_Value=("gmv", "mean"),
        Total_Discounts=("discount", "sum"),
        Delivery_Fees=("delivery_fee", "sum")
    )
    .reset_index()
    .sort_values(["city", "order_hour"])
)

st.dataframe(
    activity_summary.style.format({
        "GMV": "₹{:,.2f}",
        "Average_Order_Value": "₹{:,.2f}",
        "Total_Discounts": "₹{:,.2f}",
        "Delivery_Fees": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#686B62;">
        <p><b style="color:#315C48;">Zippto Night Owl</b></p>
        <p>Business Performance & Profitability Dashboard</p>
        <p>India AI Open | Night Operations Analysis</p>
    </div>
    """,
    unsafe_allow_html=True
)

