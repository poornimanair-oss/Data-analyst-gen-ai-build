
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

# =========================================================
# ZIPTTO NIGHT OWL — PUBLIC DEPLOYMENT DASHBOARD
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "deployment_data"
ORDERS_FILE = DATA_DIR / "orders_summary.csv"

# =========================================================
# THEME
# =========================================================

BG = "#FFF9E9"
SIDEBAR = "#FFF0C2"
GREEN = "#315C48"
SAGE = "#6F947D"
LIGHT_GREEN = "#A8BFAE"
GOLD = "#D9A441"
TEXT = "#343A32"
GRID = "#E8E0CF"
WHITE = "#FFFFFF"

st.markdown(f"""
<style>
.stApp {{
    background-color: {BG};
    color: {TEXT};
}}
[data-testid="stSidebar"] {{
    background-color: {SIDEBAR};
    border-right: 1px solid #D9CDAA;
}}
h1, h2, h3, h4 {{
    color: {GREEN} !important;
    font-weight: 700 !important;
}}
p, label, .stMarkdown {{
    color: #686B62;
}}
[data-testid="stMetric"] {{
    background-color: {WHITE};
    border: 1px solid #E9E2D1;
    padding: 18px;
    border-radius: 16px;
    min-height: 115px;
}}
[data-testid="stMetricLabel"] {{
    color: #77786F !important;
}}
[data-testid="stMetricValue"] {{
    color: {GREEN} !important;
    font-size: 25px !important;
}}
[data-testid="stChatInput"] textarea {{
    color: {GREEN} !important;
    -webkit-text-fill-color: {GREEN} !important;
    caret-color: {GREEN} !important;
    background-color: {WHITE} !important;
}}
[data-testid="stChatInput"] textarea::placeholder {{
    color: #888888 !important;
    -webkit-text-fill-color: #888888 !important;
}}
[data-testid="stChatMessage"] {{
    background-color: {WHITE};
    border: 1px solid #E9E2D1;
    border-radius: 12px;
}}
.stButton > button {{
    border: 1px solid #D9D0B9;
    border-radius: 9px;
    color: {GREEN};
    background-color: {WHITE};
}}
.stButton > button:hover {{
    border-color: {GREEN};
    color: {GREEN};
}}
.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
}}
hr {{
    border-color: #D9D0B9;
}}
</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPERS
# =========================================================

def money(value):
    return f"₹{value:,.2f}"


def millions(value):
    return f"₹{value / 1_000_000:.2f}M"


def divide(a, b):
    return a / b if b else 0


def chart_style(fig):
    fig.update_layout(
        paper_bgcolor=BG,
        plot_bgcolor=BG,
        font=dict(color=TEXT, family="Arial"),
        title_font=dict(color=GREEN, size=18),
        xaxis=dict(
            showgrid=False,
            linecolor=GRID,
            tickfont=dict(color=TEXT)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=GRID,
            zerolinecolor=GRID,
            tickfont=dict(color=TEXT)
        ),
        legend=dict(
            font=dict(color=TEXT),
            bgcolor=BG
        ),
        margin=dict(l=20, r=20, t=55, b=20)
    )
    return fig


# =========================================================
# LOAD AGGREGATED DATA
# =========================================================

@st.cache_data
def load_data():

    if not ORDERS_FILE.exists():
        raise FileNotFoundError(
            f"Deployment file not found: {ORDERS_FILE}"
        )

    df = pd.read_csv(ORDERS_FILE)

    required = [
        "date", "week_start", "city", "hour",
        "experiment_group", "orders", "gmv",
        "discounts", "delivery_fees", "net_revenue",
        "rider_cost", "variable_contribution",
        "on_time_count", "night_orders",
        "allocated_night_cost"
    ]

    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(
            f"Missing columns in orders_summary.csv: {missing}"
        )

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["week_start"] = pd.to_datetime(
        df["week_start"], errors="coerce"
    )

    numeric = [
        "hour", "orders", "gmv", "discounts",
        "delivery_fees", "net_revenue", "rider_cost",
        "variable_contribution", "on_time_count",
        "night_orders", "allocated_night_cost"
    ]

    for col in numeric:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        ).fillna(0)

    df["city"] = df["city"].fillna("Unknown").astype(str)

    df["experiment_group"] = (
        df["experiment_group"]
        .fillna("Not assigned")
        .astype(str)
    )

    df = df.dropna(
        subset=["date", "week_start"]
    ).copy()

    df["hour"] = df["hour"].astype(int)

    return df


try:
    data = load_data()
except Exception as e:
    st.error(f"Unable to load dashboard: {e}")
    st.stop()

if data.empty:
    st.error("No deployment data is available.")
    st.stop()


# =========================================================
# SIDEBAR FILTERS
# =========================================================

st.sidebar.header("🌙 Dashboard Filters")

valid_dates = data["date"].dropna().dt.date

if valid_dates.empty:
    st.error("No valid dates are available in the deployment data.")
    st.stop()

min_date = min(valid_dates)
max_date = max(valid_dates)

cities = sorted(data["city"].dropna().unique().tolist())
weeks = sorted(data["week_start"].dropna().unique().tolist())
groups = sorted(data["experiment_group"].dropna().unique().tolist())

hour_bands = {
    "All hours": list(range(24)),
    "Night (00:00–03:59)": [0, 1, 2, 3],
    "Early morning (04:00–05:59)": [4, 5],
    "Day (06:00–21:59)": list(range(6, 22)),
    "Late night (22:00–23:59)": [22, 23]
}


# =========================================================
# RESET FILTER CALLBACK
# =========================================================

def reset_filters():
    st.session_state["date_filter"] = (min_date, max_date)
    st.session_state["city_filter"] = cities.copy()
    st.session_state["hour_filter"] = "All hours"
    st.session_state["week_filter"] = weeks.copy()
    st.session_state["experiment_filter"] = groups.copy()


# DATE FILTER
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_filter"
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
    start_date = end_date = date_range[0]
else:
    start_date, end_date = min_date, max_date


# CITY FILTER
selected_cities = st.sidebar.multiselect(
    "City",
    options=cities,
    default=cities,
    key="city_filter"
)


# HOUR FILTER
selected_band = st.sidebar.selectbox(
    "Hour",
    options=list(hour_bands.keys()),
    key="hour_filter"
)

selected_hours = hour_bands[selected_band]


# WEEK FILTER
selected_weeks = st.sidebar.multiselect(
    "Week starting",
    options=weeks,
    default=weeks,
    format_func=lambda x: pd.Timestamp(x).strftime("%d %b %Y"),
    key="week_filter"
)


# EXPERIMENT GROUP FILTER
selected_groups = st.sidebar.multiselect(
    "Experiment group",
    options=groups,
    default=groups,
    key="experiment_filter"
)


# RESET BUTTON
st.sidebar.button(
    "Reset filters",
    on_click=reset_filters,
    use_container_width=False
)


# =========================================================
# FILTER DATA
# =========================================================

filtered = data[
    data["date"].dt.date.between(start_date, end_date)
    & data["city"].isin(selected_cities)
    & data["hour"].isin(selected_hours)
    & data["week_start"].isin(selected_weeks)
    & data["experiment_group"].isin(selected_groups)
].copy()

if filtered.empty:
    st.warning("No data matches the selected filters.")
    st.stop()


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<h1 style="text-align:center;color:#315C48;">
🌙 ZIPTTO NIGHT OWL
</h1>
<p style="text-align:center;">
Business Performance & Profitability Dashboard |
Night Operations Analytics
</p>
""", unsafe_allow_html=True)

st.divider()


# =========================================================
# KPI CALCULATIONS
# =========================================================

orders = filtered["orders"].sum()
gmv = filtered["gmv"].sum()
revenue = filtered["net_revenue"].sum()
rider_cost = filtered["rider_cost"].sum()
variable_contribution = filtered["variable_contribution"].sum()
night_orders = filtered["night_orders"].sum()
on_time_orders = filtered["on_time_count"].sum()
allocated_cost = filtered["allocated_night_cost"].sum()

aov = divide(gmv, orders)
night_share = divide(night_orders, orders) * 100
on_time_rate = divide(on_time_orders, orders) * 100
contribution_per_order = divide(variable_contribution, orders)


# =========================================================
# BUSINESS OVERVIEW
# =========================================================

st.header("Business Overview")

a, b, c, d = st.columns(4)

a.metric("Delivered Orders", f"{orders:,.0f}")
b.metric("Net GMV", millions(gmv))
c.metric("Average Order Value", money(aov))
d.metric("Night Order Share", f"{night_share:.2f}%")

a, b, c, d = st.columns(4)

a.metric("Night Orders", f"{night_orders:,.0f}")
b.metric("On-Time Delivery", f"{on_time_rate:.2f}%")
c.metric("Net Revenue", millions(revenue))
d.metric("Variable Contribution", millions(variable_contribution))

st.divider()


# =========================================================
# PROFITABILITY
# =========================================================

st.header("Profitability Breakdown")

profitability = pd.DataFrame({
    "Metric": [
        "Net revenue",
        "Rider cost",
        "Variable contribution",
        "Allocated active night-store cost"
    ],
    "Amount": [
        revenue,
        -rider_cost,
        variable_contribution,
        -allocated_cost
    ]
})

st.dataframe(
    profitability.style.format({
        "Amount": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Variable contribution is before allocated night-store costs. "
    "Allocated costs cover active store-night orders represented "
    "in the aggregate file. Zero-order store-nights are excluded."
)

st.divider()


# =========================================================
# CITY PERFORMANCE
# =========================================================

st.header("City Performance")

city_summary = (
    filtered.groupby("city", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        GMV=("gmv", "sum"),
        Revenue=("net_revenue", "sum"),
        Contribution=("variable_contribution", "sum"),
        Night_Orders=("night_orders", "sum"),
        On_Time=("on_time_count", "sum")
    )
)

city_summary["AOV"] = (
    city_summary["GMV"]
    / city_summary["Orders"].replace(0, float("nan"))
)

city_summary["Contribution_per_Order"] = (
    city_summary["Contribution"]
    / city_summary["Orders"].replace(0, float("nan"))
)

city_summary["On_Time_Rate"] = (
    city_summary["On_Time"]
    / city_summary["Orders"].replace(0, float("nan")) * 100
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        city_summary,
        x="city",
        y="Orders",
        color="city",
        title="Delivered Orders by City",
        color_discrete_sequence=[GREEN, SAGE, LIGHT_GREEN, GOLD]
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(chart_style(fig), use_container_width=True)

with right:
    fig = px.bar(
        city_summary,
        x="city",
        y="Contribution",
        color="city",
        title="Variable Contribution by City",
        color_discrete_sequence=[GREEN, SAGE, LIGHT_GREEN, GOLD]
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(chart_style(fig), use_container_width=True)

st.dataframe(
    city_summary.style.format({
        "GMV": "₹{:,.2f}",
        "Revenue": "₹{:,.2f}",
        "Contribution": "₹{:,.2f}",
        "AOV": "₹{:,.2f}",
        "Contribution_per_Order": "₹{:,.2f}",
        "On_Time_Rate": "{:.2f}%"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =========================================================
# DAY VS NIGHT
# =========================================================

st.header("Day vs Night Performance")

day_night = filtered.copy()
day_night["Period"] = day_night["hour"].between(0, 3).map(
    {True: "Night", False: "Day"}
)

dn = (
    day_night.groupby("Period", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        GMV=("gmv", "sum"),
        Revenue=("net_revenue", "sum"),
        Contribution=("variable_contribution", "sum")
    )
)

left, right = st.columns(2)

with left:
    fig = px.bar(
        dn, x="Period", y="Orders",
        color="Period",
        title="Delivered Orders: Day vs Night",
        color_discrete_sequence=[SAGE, GREEN]
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

with right:
    fig = px.bar(
        dn, x="Period", y="GMV",
        color="Period",
        title="GMV: Day vs Night",
        color_discrete_sequence=[GOLD, GREEN]
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

st.dataframe(
    dn.style.format({
        "GMV": "₹{:,.2f}",
        "Revenue": "₹{:,.2f}",
        "Contribution": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =========================================================
# HOURLY PERFORMANCE
# =========================================================

st.header("Hourly Performance")

hourly = (
    filtered.groupby("hour", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        GMV=("gmv", "sum"),
        Contribution=("variable_contribution", "sum")
    )
    .sort_values("hour")
)

hourly["Hour"] = hourly["hour"].map(
    lambda x: f"{int(x):02d}:00"
)

left, right = st.columns(2)

with left:
    fig = px.line(
        hourly,
        x="Hour",
        y="Orders",
        markers=True,
        title="Delivered Orders by Hour",
        color_discrete_sequence=[GREEN]
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

with right:
    fig = px.bar(
        hourly,
        x="Hour",
        y="Contribution",
        title="Variable Contribution by Hour",
        color_discrete_sequence=[SAGE]
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

st.divider()


# =========================================================
# WEEKLY PERFORMANCE
# =========================================================

st.header("Weekly Performance")

weekly = (
    filtered.groupby("week_start", as_index=False)
    .agg(
        Orders=("orders", "sum"),
        GMV=("gmv", "sum"),
        Revenue=("net_revenue", "sum"),
        Contribution=("variable_contribution", "sum")
    )
    .sort_values("week_start")
)

weekly["Contribution_per_Order"] = (
    weekly["Contribution"]
    / weekly["Orders"].replace(0, float("nan"))
)

left, right = st.columns(2)

with left:
    fig = px.line(
        weekly,
        x="week_start",
        y="Orders",
        markers=True,
        title="Weekly Delivered Orders",
        color_discrete_sequence=[GREEN]
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

with right:
    fig = px.line(
        weekly,
        x="week_start",
        y="Contribution_per_Order",
        markers=True,
        title="Weekly Contribution per Order",
        color_discrete_sequence=[SAGE]
    )
    st.plotly_chart(chart_style(fig), use_container_width=True)

st.dataframe(
    weekly.style.format({
        "GMV": "₹{:,.2f}",
        "Revenue": "₹{:,.2f}",
        "Contribution": "₹{:,.2f}",
        "Contribution_per_Order": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =========================================================
# EXPERIMENT ANALYSIS
# =========================================================

st.header("Night Free-Delivery Experiment")

night_data = filtered[
    filtered["hour"].between(0, 3)
]

if not night_data.empty:

    experiment = (
        night_data.groupby("experiment_group", as_index=False)
        .agg(
            Night_Orders=("orders", "sum"),
            Night_GMV=("gmv", "sum"),
            Revenue=("net_revenue", "sum"),
            Contribution=("variable_contribution", "sum")
        )
    )

    experiment["AOV"] = (
        experiment["Night_GMV"]
        / experiment["Night_Orders"].replace(0, float("nan"))
    )

    experiment["Contribution_per_Order"] = (
        experiment["Contribution"]
        / experiment["Night_Orders"].replace(0, float("nan"))
    )

    st.dataframe(
        experiment.style.format({
            "Night_GMV": "₹{:,.2f}",
            "Revenue": "₹{:,.2f}",
            "Contribution": "₹{:,.2f}",
            "AOV": "₹{:,.2f}",
            "Contribution_per_Order": "₹{:,.2f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    fig = px.bar(
        experiment,
        x="experiment_group",
        y="Contribution_per_Order",
        color="experiment_group",
        title="Contribution per Night Order",
        color_discrete_sequence=[GREEN, GOLD, SAGE]
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(chart_style(fig), use_container_width=True)

else:
    st.info("No night orders match the current filters.")

st.caption(
    "The aggregated deployment file does not contain customer-level "
    "assignment counts or conversion data. This is a descriptive "
    "order-level comparison, not a causal experiment result."
)

st.divider()


# =========================================================
# ASK THE DATA — ENHANCED BUSINESS ASSISTANT
# =========================================================

def ask_data_engine(question, df):

    q = question.lower().strip()

    if df.empty:
        return "No data is available for the selected filters."

    orders = df["orders"].sum()
    gmv = df["gmv"].sum()
    revenue = df["net_revenue"].sum()
    rider = df["rider_cost"].sum()
    contribution = df["variable_contribution"].sum()
    night = df["night_orders"].sum()
    on_time = df["on_time_count"].sum()
    allocated = df["allocated_night_cost"].sum()

    aov = divide(gmv, orders)
    night_share = divide(night, orders) * 100
    on_time_rate = divide(on_time, orders) * 100
    cm_order = divide(contribution, orders)

    city = (
        df.groupby("city")
        .agg(
            Orders=("orders", "sum"),
            GMV=("gmv", "sum"),
            Contribution=("variable_contribution", "sum")
        )
    )

    city["Contribution_per_Order"] = (
        city["Contribution"]
        / city["Orders"].replace(0, float("nan"))
    )

    hourly = (
        df.groupby("hour")["orders"]
        .sum()
        .sort_index()
    )

    weekly = (
        df.groupby("week_start")["orders"]
        .sum()
        .sort_index()
    )

    # Unavailable metrics
    unavailable = [
        "repeat rate", "repeat customer", "retention",
        "customer conversion", "conversion rate",
        "refund", "refund rate", "unique customer"
    ]

    if any(term in q for term in unavailable):
        return (
            "That metric cannot be accurately calculated from "
            "the public aggregate dataset. Customer, order and "
            "refund-level identifiers are not available."
        )

    # Overall performance
    if any(term in q for term in [
        "overall performance", "business performance",
        "summarize", "summary", "how is zippto doing",
        "explain performance"
    ]):
        best_city = (
            city["Contribution"].idxmax()
            if not city.empty else "Unavailable"
        )

        busiest = (
            int(hourly.idxmax())
            if not hourly.empty else None
        )

        result = (
            "### Business Performance Summary\n\n"
            f"- Delivered orders: **{orders:,.0f}**\n"
            f"- Net GMV: **₹{gmv:,.2f}**\n"
            f"- Average order value: **₹{aov:,.2f}**\n"
            f"- Net revenue: **₹{revenue:,.2f}**\n"
            f"- Variable contribution: **₹{contribution:,.2f}**\n"
            f"- Contribution per order: **₹{cm_order:,.2f}**\n"
            f"- Night order share: **{night_share:.2f}%**\n"
            f"- On-time delivery: **{on_time_rate:.2f}%**\n"
            f"- Highest contribution city: **{best_city}**\n"
        )

        if busiest is not None:
            result += f"- Busiest hour: **{busiest:02d}:00**"

        return result

    # Recommendations
    if any(term in q for term in [
        "recommend", "recommendation", "suggest",
        "what should", "improve", "action plan",
        "business strategy"
    ]):
        suggestions = []

        if cm_order < 0:
            suggestions.append(
                "Contribution per order is negative. Review rider "
                "costs, discounts and order economics."
            )
        else:
            suggestions.append(
                "Track contribution per order as order volume grows."
            )

        if on_time_rate < 80:
            suggestions.append(
                "On-time delivery is below 80%. Investigate delivery "
                "delays and rider availability."
            )
        else:
            suggestions.append(
                "Maintain delivery reliability while monitoring costs."
            )

        if not city.empty:
            worst = city["Contribution_per_Order"].idxmin()
            worst_value = city.loc[worst, "Contribution_per_Order"]

            suggestions.append(
                f"Review {worst}, which has the lowest contribution "
                f"per order (₹{worst_value:,.2f}) in this selection."
            )

        return (
            "### Business Recommendations\n\n"
            + "\n\n".join(
                f"{i+1}. {item}"
                for i, item in enumerate(suggestions)
            )
            + "\n\nThese are data-based suggestions, not proof of cause."
        )

    # City comparison
    if any(term in q for term in [
        "compare cities", "city comparison",
        "compare city", "which city", "best city",
        "worst city", "city performance"
    ]):
        return (
            "### City Performance\n\n"
            + city.to_string(
                formatters={
                    "GMV": lambda x: f"₹{x:,.2f}",
                    "Contribution": lambda x: f"₹{x:,.2f}",
                    "Contribution_per_Order": lambda x: f"₹{x:,.2f}"
                }
            )
        )

    # Hourly trend
    if any(term in q for term in [
        "busiest hour", "peak hour", "hourly trend",
        "hourly performance", "which hour", "compare hours"
    ]):
        if hourly.empty:
            return "No hourly data is available."

        busiest = int(hourly.idxmax())
        quietest = int(hourly.idxmin())

        return (
            "### Hourly Performance\n\n"
            f"- Busiest hour: **{busiest:02d}:00** "
            f"({hourly.max():,.0f} orders)\n"
            f"- Lowest-volume hour: **{quietest:02d}:00** "
            f"({hourly.min():,.0f} orders)"
        )

    # Weekly trends
    if any(term in q for term in [
        "trend", "declining", "decreasing",
        "growth", "weekly performance"
    ]):
        if len(weekly) < 2:
            return "At least two weeks are needed to compare trends."

        first = weekly.iloc[0]
        last = weekly.iloc[-1]

        change = last - first
        pct = divide(change, first) * 100

        direction = (
            "increased" if change > 0
            else "decreased" if change < 0
            else "remained unchanged"
        )

        return (
            "### Weekly Order Trend\n\n"
            f"- First selected week: **{first:,.0f} orders**\n"
            f"- Last selected week: **{last:,.0f} orders**\n"
            f"- Orders **{direction} by {abs(pct):.2f}%** "
            "between these weeks.\n\n"
            "This comparison does not identify the cause of the change."
        )

    # Contribution
    if any(term in q for term in [
        "contribution", "profit", "margin", "profitability"
    ]):
        return (
            "### Contribution Analysis\n\n"
            f"- Variable contribution: **₹{contribution:,.2f}**\n"
            f"- Contribution per order: **₹{cm_order:,.2f}**\n"
            f"- Allocated active night-store cost: **₹{allocated:,.2f}**\n\n"
            "Variable contribution is before allocated night-store costs. "
            "The allocated cost excludes zero-order store-nights. "
            "This is not a complete net-profit calculation."
        )

    # Night analysis
    if any(term in q for term in ["night", "midnight", "overnight"]):
        night_df = df[df["hour"].between(0, 3)]

        night_gmv = night_df["gmv"].sum()
        night_contribution = (
            night_df["variable_contribution"].sum()
        )

        return (
            "### Night Performance\n\n"
            f"- Night orders: **{night:,.0f}**\n"
            f"- Night order share: **{night_share:.2f}%**\n"
            f"- Night GMV: **₹{night_gmv:,.2f}**\n"
            f"- Night AOV: **₹{divide(night_gmv, night):,.2f}**\n"
            f"- Night variable contribution: "
            f"**₹{night_contribution:,.2f}**"
        )

    # Delivery
    if any(term in q for term in [
        "on time", "on-time", "delivery performance",
        "delivery reliability"
    ]):
        return (
            f"On-time delivery rate: **{on_time_rate:.2f}%**\n\n"
            f"On-time orders: {on_time:,.0f} out of {orders:,.0f}."
        )

    # Rider cost
    if "rider" in q or "delivery cost" in q:
        return (
            f"Rider cost: **₹{rider:,.2f}**\n\n"
            f"Rider cost per order: **₹{divide(rider, orders):,.2f}**"
        )

    # AOV
    if any(term in q for term in [
        "aov", "average order value", "average order"
    ]):
        return (
            f"Average Order Value: **₹{aov:,.2f}**\n\n"
            "Calculated as total GMV divided by delivered orders."
        )

    # GMV
    if "gmv" in q:
        return f"Total GMV: **₹{gmv:,.2f}**"

    # Revenue
    if "revenue" in q or "sales" in q:
        return f"Net revenue: **₹{revenue:,.2f}**"

    # Orders
    if "order" in q or "volume" in q or "how many" in q:
        return f"Delivered orders: **{orders:,.0f}**"

    return (
        "I couldn't confidently identify that question.\n\n"
        "Try asking about business performance, city comparisons, "
        "hourly trends, weekly trends, night operations, GMV, AOV, "
        "revenue, contribution, delivery performance or recommendations."
    )


# =========================================================
# ASK THE DATA INTERFACE
# =========================================================

st.header("💬 Ask the Data")

st.caption(
    "Ask business questions about your selected dashboard data."
)

st.markdown("**Suggested questions**")

suggestions = [
    "Summarize business performance",
    "Which city performs best?",
    "Compare cities",
    "Why are orders declining?",
    "Explain night performance",
    "What recommendations do you suggest?",
    "What is our contribution?",
    "Which hour is busiest?"
]

if "ask_data_history" not in st.session_state:
    st.session_state.ask_data_history = []

if "ask_data_pending" not in st.session_state:
    st.session_state.ask_data_pending = None

for start in range(0, len(suggestions), 2):
    cols = st.columns(2)

    for offset, col in enumerate(cols):
        index = start + offset

        if index >= len(suggestions):
            continue

        with col:
            if st.button(
                suggestions[index],
                key=f"ask_suggestion_{index}",
                use_container_width=True
            ):
                st.session_state.ask_data_pending = suggestions[index]
                st.rerun()


# Display existing messages
for message in st.session_state.ask_data_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
user_question = st.chat_input(
    "Ask a business question about your Zippto data...",
    key="zippto_ask_data_input"
)

question = user_question or st.session_state.ask_data_pending

if question:

    st.session_state.ask_data_pending = None

    st.session_state.ask_data_history.append({
        "role": "user",
        "content": question
    })

    response = ask_data_engine(question, filtered)

    st.session_state.ask_data_history.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()


if st.session_state.ask_data_history:
    if st.button("🗑️ Clear Chat History"):
        st.session_state.ask_data_history = []
        st.rerun()


st.divider()


# =========================================================
# ORDER ACTIVITY SUMMARY
# =========================================================

st.header("Order Activity Summary")

activity = (
    filtered.groupby(["city", "hour"], as_index=False)
    .agg(
        Orders=("orders", "sum"),
        GMV=("gmv", "sum"),
        Revenue=("net_revenue", "sum"),
        Discounts=("discounts", "sum"),
        Delivery_Fees=("delivery_fees", "sum")
    )
)

activity["Average_Order_Value"] = (
    activity["GMV"]
    / activity["Orders"].replace(0, float("nan"))
)

activity["Hour"] = activity["hour"].map(
    lambda x: f"{int(x):02d}:00"
)

st.dataframe(
    activity.style.format({
        "GMV": "₹{:,.2f}",
        "Revenue": "₹{:,.2f}",
        "Discounts": "₹{:,.2f}",
        "Delivery_Fees": "₹{:,.2f}",
        "Average_Order_Value": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)


# =========================================================
# AGGREGATED DATA EXPLORER
# =========================================================

st.header("Aggregated Data Explorer")

st.caption(
    "These are the aggregate records matching the current filters."
)

st.dataframe(
    filtered.sort_values(
        ["date", "city", "hour", "experiment_group"]
    ),
    use_container_width=True,
    hide_index=True
)

download = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Aggregate Data",
    data=download,
    file_name="zippto_filtered_analytics.csv",
    mime="text/csv"
)


# =========================================================
# DATA NOTES
# =========================================================

st.divider()

st.subheader("Data Notes")

st.info("""
This dashboard uses aggregated deployment data.

- Customer, order and store identifiers are not included.
- Customer repeat rate and retention cannot be calculated.
- Linked refund analysis is unavailable.
- Customer-level conversion and experiment significance cannot be recalculated.
- Allocated night-store costs exclude zero-order store-nights.
- Variable contribution is before allocated night-store costs.
- Experiment comparisons are descriptive, not proof of causation.
""")

st.markdown(
    f"""
    <div style="text-align:center;color:#686B62;">
        <p><b style="color:{GREEN};">ZIPTTO NIGHT OWL</b></p>
        <p>Business Performance & Profitability Dashboard</p>
        <p>Night Operations Analytics</p>
    </div>
    """,
    unsafe_allow_html=True
)
