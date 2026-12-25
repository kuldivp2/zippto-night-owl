#dashboard


from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).parent

# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():
    orders = pd.read_csv(BASE_DIR / "dashboard_data.csv")
    experiment = pd.read_csv(BASE_DIR / "experiment_user_metrics.csv")
    return orders, experiment

df, experiment = load_data()

st.title("🌙 Zippto Night Owl")
st.caption("Late-night order performance, profitability and experiment analysis")

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.header("Dashboard Filters")

cities = sorted(df["city"].dropna().unique())
selected_cities = st.sidebar.multiselect(
    "City", cities, default=cities
)

hours = sorted(df["hour_band"].dropna().unique())
selected_hours = st.sidebar.multiselect(
    "Hour Band", hours, default=hours
)

weeks = sorted(df["week"].dropna().unique())
selected_weeks = st.sidebar.multiselect(
    "Week", weeks, default=weeks
)

groups = sorted(df["experiment_group"].dropna().unique())
selected_groups = st.sidebar.multiselect(
    "Experiment Group", groups, default=groups
)

if not selected_cities or not selected_hours or not selected_weeks:
    st.warning("Select at least one city, hour band and week.")
    st.stop()

# Operational metrics use city, hour-band and week filters only.
# Experiment-group selection is applied separately in the experiment section,
# so fixed operating costs are not incorrectly attributed to one experiment arm.
filtered = df[
    df["city"].isin(selected_cities)
    & df["hour_band"].isin(selected_hours)
    & df["week"].isin(selected_weeks)
].copy()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# ==========================================
# FIXED NIGHT STORE COST
# ==========================================

# Each week in the dataset represents seven calendar nights.
selected_nights = len(selected_weeks) * 7

city_store_counts = (
    df[["city", "night_enabled_stores"]]
    .drop_duplicates("city")
)

city_store_counts = city_store_counts[
    city_store_counts["city"].isin(selected_cities)
]

enabled_stores = city_store_counts[
    "night_enabled_stores"
].sum()

fixed_night_cost = enabled_stores * 2300 * selected_nights

# ==========================================
# MAIN KPIs
# ==========================================

total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean()

contribution = filtered["profit_before_store_cost"].sum()

contribution_per_order = contribution / total_orders

customer_orders = filtered.groupby("customer_id")["order_id"].nunique()
repeat_rate = (customer_orders >= 2).mean() * 100

on_time_rate = filtered["on_time"].mean() * 100

c1, c2, c3 = st.columns(3)
c1.metric("Orders", f"{total_orders:,}")
c2.metric("GMV", f"₹{total_gmv:,.0f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")

c4, c5, c6 = st.columns(3)
c4.metric("Variable Contribution / Order", f"₹{contribution_per_order:,.2f}")
c5.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")
c6.metric("On-time Delivery", f"{on_time_rate:.2f}%")

st.caption(
    "Operational metrics are based on selected cities, hours and weeks. "
    "Experiment-group filtering applies only to the experiment section."
)

st.divider()

# ==========================================
# NIGHT PROFITABILITY
# ==========================================

st.subheader("🌙 Night Operating Profitability")

night_orders = filtered[
    filtered["hour_band"] == "Night"
]

if not night_orders.empty:

    night_variable_contribution = (
        night_orders["profit_before_store_cost"].sum()
    )

    night_profit = (
        night_variable_contribution - fixed_night_cost
    )

    night_profit_per_order = (
        night_profit / len(night_orders)
    )

    n1, n2, n3, n4 = st.columns(4)

    n1.metric("Night Orders", f"{len(night_orders):,}")
    n2.metric("Fixed Night Store Cost", f"₹{fixed_night_cost:,.0f}")
    n3.metric("Night Operating Profit", f"₹{night_profit:,.0f}")
    n4.metric("Profit per Night Order", f"₹{night_profit_per_order:,.2f}")

else:
    st.info("No Night orders selected.")

st.caption(
    f"Fixed store cost: {int(enabled_stores)} night-enabled stores "
    f"× ₹2,300 × {selected_nights} nights."
)

st.divider()

# ==========================================
# WEEKLY TREND
# ==========================================

st.subheader("Weekly Order Trend")

weekly = (
    filtered.groupby(["week", "hour_band"])
    .size()
    .reset_index(name="orders")
)

fig_week = px.line(
    weekly,
    x="week",
    y="orders",
    color="hour_band",
    markers=True,
    title="Weekly Orders: Day vs Night"
)

st.plotly_chart(fig_week, use_container_width=True)

# ==========================================
# CITY NIGHT PROFITABILITY
# ==========================================

st.subheader("City-wise Night Profitability")

if not night_orders.empty:

    city_night_orders = (
        night_orders.groupby("city")
        .agg(
            orders=("order_id", "count"),
            variable_contribution=("profit_before_store_cost", "sum")
        )
        .reset_index()
    )

    # Start from every selected city, not only cities with night orders.
    # This ensures fixed store costs are included even for zero-order city-weeks.
    city_night = city_store_counts.merge(
        city_night_orders,
        on="city",
        how="left"
    )

    city_night["orders"] = city_night["orders"].fillna(0).astype(int)
    city_night["variable_contribution"] = (
        city_night["variable_contribution"].fillna(0.0)
    )

    city_night["fixed_store_cost"] = (
        city_night["night_enabled_stores"]
        * 2300
        * selected_nights
    )

    city_night["total_profit"] = (
        city_night["variable_contribution"]
        - city_night["fixed_store_cost"]
    )

    # Profit per order is undefined when a city has zero night orders.
    city_night["profit_per_order"] = (
        city_night["total_profit"] / city_night["orders"].where(
            city_night["orders"] > 0
        )
    )

    fig_city = px.bar(
        city_night.sort_values("profit_per_order"),
        x="city",
        y="profit_per_order",
        color="profit_per_order",
        color_continuous_scale="RdYlGn",
        title="Night Profit per Order After Fixed Costs",
        labels={"profit_per_order": "Profit per order (₹)"}
    )

    st.plotly_chart(fig_city, use_container_width=True)

    st.dataframe(
        city_night.round(2),
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# DAY VS NIGHT COMPARISON
# ==========================================

st.subheader("Day vs Night Performance")

hour_summary = (
    filtered.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        variable_contribution=("profit_before_store_cost", "sum")
    )
    .reset_index()
)

hour_summary["profit_after_fixed_cost"] = (
    hour_summary["variable_contribution"]
)

if "Night" in hour_summary["hour_band"].values:
    hour_summary.loc[
        hour_summary["hour_band"] == "Night",
        "profit_after_fixed_cost"
    ] -= fixed_night_cost

hour_summary["profit_per_order"] = (
    hour_summary["profit_after_fixed_cost"]
    / hour_summary["orders"]
)

st.dataframe(
    hour_summary.round(2),
    use_container_width=True,
    hide_index=True
)

# ==========================================
# FREE DELIVERY EXPERIMENT
# ==========================================

st.divider()
st.subheader("🧪 Free Delivery Experiment")

st.caption(
    "Customer-level results include assigned users who placed zero orders. "
    "Results cover the full experiment period and are independent of "
    "the order-level city, week and hour filters."
)

exp = experiment[
    experiment["experiment_group"].isin(selected_groups)
].copy()

if exp.empty:
    st.info("Select control or free_delivery in the experiment filter.")

else:

    exp["converted"] = exp["placed_orders"] > 0

    exp_summary = (
        exp.groupby("experiment_group")
        .agg(
            assigned_users=("customer_id", "nunique"),
            conversion_rate=("converted", "mean"),
            placed_orders_per_user=("placed_orders", "mean"),
            contribution_per_user=("contribution", "mean"),
            night_contribution_per_user=("night_contribution", "mean"),
            day_contribution_per_user=("day_contribution", "mean"),
            delivered_gmv_per_user=("delivered_gmv", "mean")
        )
        .reset_index()
    )

    exp_summary["conversion_rate"] *= 100

    st.dataframe(
        exp_summary.round(3),
        use_container_width=True,
        hide_index=True
    )

    if {"control", "free_delivery"}.issubset(
        set(exp_summary["experiment_group"])
    ):

        control = exp[
            exp["experiment_group"] == "control"
        ]

        treatment = exp[
            exp["experiment_group"] == "free_delivery"
        ]

        overall_difference = (
            treatment["contribution"].mean()
            - control["contribution"].mean()
        )

        night_difference = (
            treatment["night_contribution"].mean()
            - control["night_contribution"].mean()
        )

        e1, e2 = st.columns(2)

        e1.metric(
            "Overall Contribution Difference / User",
            f"₹{overall_difference:.2f}"
        )

        e2.metric(
            "Night Contribution Difference / User",
            f"₹{night_difference:.2f}"
        )

# ==========================================
# RAW DATA
# ==========================================

with st.expander("View filtered order data"):
    st.dataframe(filtered, use_container_width=True)

st.caption(
    "Night profit includes allocated fixed night-store costs. "
    "Experiment contribution is measured per assigned customer, "
    "including zero-order customers."
)
