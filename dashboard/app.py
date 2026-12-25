#dashboard

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.caption("Late-night order performance and profitability analysis")

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv("dashboard/dashboard_data.csv")
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = sorted(df["city"].dropna().unique())
selected_cities = st.sidebar.multiselect(
    "Select City", cities, default=cities
)

hour_options = sorted(df["hour_band"].dropna().unique())
selected_hours = st.sidebar.multiselect(
    "Select Hour Band", hour_options, default=hour_options
)

weeks = sorted(df["week"].dropna().unique())
selected_weeks = st.sidebar.multiselect(
    "Select Week", weeks, default=weeks
)

groups = sorted(df["experiment_group"].dropna().unique())
selected_groups = st.sidebar.multiselect(
    "Experiment Group", groups, default=groups
)

# Apply filters
filtered = df[
    df["city"].isin(selected_cities)
    & df["hour_band"].isin(selected_hours)
    & df["week"].isin(selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# Main KPIs
orders = len(filtered)
gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean()
contribution = filtered["profit_before_store_cost"].sum()
profit_per_order = contribution / orders

customer_orders = filtered.groupby("customer_id")["order_id"].nunique()
repeat_rate = (customer_orders >= 2).sum() / len(customer_orders) * 100

on_time_rate = filtered["on_time"].mean() * 100

c1, c2, c3 = st.columns(3)
c1.metric("Orders", f"{orders:,}")
c2.metric("GMV", f"₹{gmv:,.0f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")

c4, c5, c6 = st.columns(3)
c4.metric("Contribution / Order", f"₹{profit_per_order:,.2f}")
c5.metric("Repeat Customer Rate", f"{repeat_rate:.2f}%")
c6.metric("On-time Delivery", f"{on_time_rate:.2f}%")

st.divider()

# Weekly order trend
st.subheader("Weekly Order Trend")

weekly = filtered.groupby(["week", "hour_band"]).size().reset_index(
    name="orders"
)

fig_week = px.line(
    weekly,
    x="week",
    y="orders",
    color="hour_band",
    markers=True,
    title="Orders by Week and Hour Band"
)

st.plotly_chart(fig_week, use_container_width=True)

# City profitability
st.subheader("Contribution by City")

city_data = filtered.groupby("city").agg(
    orders=("order_id", "count"),
    contribution=("profit_before_store_cost", "sum")
).reset_index()

city_data["contribution_per_order"] = (
    city_data["contribution"] / city_data["orders"]
)

fig_city = px.bar(
    city_data,
    x="city",
    y="contribution_per_order",
    color="contribution_per_order",
    title="Contribution per Order by City",
    labels={"contribution_per_order": "₹ per order"}
)

st.plotly_chart(fig_city, use_container_width=True)

# Hour band comparison
st.subheader("Day vs Night Performance")

hour_data = filtered.groupby("hour_band").agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum"),
    contribution=("profit_before_store_cost", "sum")
).reset_index()

hour_data["contribution_per_order"] = (
    hour_data["contribution"] / hour_data["orders"]
)

st.dataframe(hour_data.round(2), use_container_width=True)

# Experiment comparison
st.subheader("Free Delivery Experiment")

experiment_data = filtered[
    filtered["experiment_group"].isin(["control", "free_delivery"])
]

if not experiment_data.empty:
    exp_summary = experiment_data.groupby("experiment_group").agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        contribution=("profit_before_store_cost", "sum")
    ).reset_index()

    exp_summary["contribution_per_order"] = (
        exp_summary["contribution"] / exp_summary["orders"]
    )

    st.dataframe(exp_summary.round(2), use_container_width=True)
else:
    st.info("Select control or free_delivery to see experiment results.")

# Raw data
with st.expander("View filtered order data"):
    st.dataframe(filtered, use_container_width=True)

st.caption(
    "Note: Contribution shown here is before fixed night-store costs. "
    "Experiment order-level comparisons do not include assigned users "
    "who placed zero orders."
)
