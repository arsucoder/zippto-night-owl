import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from chatbot.chat_engine import ask_ai

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🦉",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("data/processed/clean_delivered_orders.csv")
    assignments = pd.read_csv("data/raw/experiment_assignment.csv")

    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    assignments["assigned_at"] = pd.to_datetime(
        assignments["assigned_at"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    df = df[df["since_launch"] == True].copy()

    df = df.merge(
        assignments[["customer_id", "experiment_group", "assigned_at"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    df["experiment_group"] = df["experiment_group"].fillna("Not assigned")
    df["after_assignment"] = (
        df["assigned_at"].notna()
        & (df["created_at_ist"] >= df["assigned_at"])
    )

    rider_cost = {
        0:58, 1:58, 2:58, 3:58,
        4:42, 5:42,
        6:34, 7:34, 8:34, 9:34,
        10:34, 11:34, 12:34, 13:34,
        14:34, 15:34, 16:34, 17:34,
        18:34, 19:34, 20:34, 21:34,
        22:42, 23:42
    }

    df["rider_cost"] = df["hour"].map(rider_cost)
    df["net_revenue"] = (
        0.22 * (df["gmv"] - df["discount"]) + df["delivery_fee"]
    )
    df["packaging_cost"] = 7.0

    stores = pd.read_csv("data/raw/stores.csv")
    night_stores = (
        stores[stores["night_enabled"]]
        .groupby("city")["store_id"].nunique()
    )
    night_counts = (
        df[df["hour_band"] == "Night"]
        .groupby("city")["order_id"].nunique()
    )

    df["night_store_cost"] = 0.0

    for city, count in night_counts.items():
        store_count = night_stores.get(city, 0)
        if count > 0:
            allocation = store_count * 2300 * 56 / count
            mask = (df["city"] == city) & (df["hour_band"] == "Night")
            df.loc[mask, "night_store_cost"] = allocation

    df["contribution_margin"] = (
        df["net_revenue"]
        - df["rider_cost"]
        - df["packaging_cost"]
        - df["night_store_cost"]
    )

    df["on_time"] = (
        df["delivered_minutes"] <= df["promised_minutes"]
    )

    df["week"] = df["created_at_ist"].dt.strftime("%G-W%V")
    df["date"] = df["created_at_ist"].dt.date.astype(str)

    return df

df = load_data()

st.title("🦉 Zippto Night Owl Analytics")
st.caption("Midnight–4 AM delivery performance | Since 28 September 2026")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(df["city"].dropna().unique().tolist())
city = st.sidebar.selectbox("City", cities)

bands = ["All"] + sorted(df["hour_band"].dropna().unique().tolist())
band = st.sidebar.selectbox("Hour Band", bands)

weeks = sorted(df["week"].dropna().unique().tolist())
selected_weeks = st.sidebar.multiselect(
    "Weeks",
    weeks,
    default=weeks
)

groups = ["All"] + sorted(df["experiment_group"].dropna().unique().tolist())
group = st.sidebar.selectbox("Experiment Group", groups)

filtered = df.copy()

if city != "All":
    filtered = filtered[filtered["city"] == city]

if band != "All":
    filtered = filtered[filtered["hour_band"] == band]

if selected_weeks:
    filtered = filtered[filtered["week"].isin(selected_weeks)]
else:
    filtered = filtered.iloc[0:0]

if group != "All":
    filtered = filtered[filtered["experiment_group"] == group]

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

# KPI calculations
orders = filtered["order_id"].nunique()
gmv = filtered["gmv"].sum()
aov = gmv / orders if orders else 0
cm_order = filtered["contribution_margin"].sum() / orders if orders else 0
on_time = filtered["on_time"].mean() * 100

night = filtered[filtered["hour_band"] == "Night"]
night_customer_counts = night.groupby("customer_id")["order_id"].nunique()
repeat_rate = (
    (night_customer_counts >= 2).mean() * 100
    if len(night_customer_counts) else 0
)

st.subheader("Performance Overview")

cols = st.columns(3)
metrics = [
    ("Delivered Orders", f"{orders:,}"),
    ("GMV", f"₹{gmv:,.0f}"),
    ("AOV", f"₹{aov:,.2f}"),
    ("CM / Order", f"₹{cm_order:,.2f}"),
    ("Night Repeat", f"{repeat_rate:.2f}%"),
    ("On-time", f"{on_time:.2f}%")
]

# for col, (label, value) in zip(cols, metrics):
#     col.metric(label, value)
for i, (label, value) in enumerate(metrics):
    cols[i % 3].metric(label, value)

st.divider()

# Hour band comparison
st.subheader("Day vs Night Economics")

band_summary = (
    filtered.groupby("hour_band")
    .agg(
        orders=("order_id", "nunique"),
        GMV=("gmv", "sum"),
        AOV=("gmv", "mean"),
        CM_per_order=("contribution_margin", "mean"),
        On_time_pct=("on_time", "mean")
    )
    .reset_index()
)

band_summary["On_time_pct"] *= 100

c1, c2 = st.columns(2)

with c1:
    fig = px.bar(
        band_summary,
        x="hour_band",
        y="orders",
        color="hour_band",
        title="Delivered Orders by Hour Band"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig = px.bar(
        band_summary,
        x="hour_band",
        y="CM_per_order",
        color="hour_band",
        title="Contribution Margin per Order (₹)"
    )
    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    band_summary.style.format({
        "GMV": "₹{:,.2f}",
        "AOV": "₹{:,.2f}",
        "CM_per_order": "₹{:,.2f}",
        "On_time_pct": "{:.2f}%"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()

# Weekly trend
st.subheader("Weekly Order Trends")

weekly = (
    filtered.groupby(["week", "hour_band"])
    .agg(orders=("order_id", "nunique"))
    .reset_index()
)

fig = px.line(
    weekly,
    x="week",
    y="orders",
    color="hour_band",
    markers=True,
    title="Weekly Delivered Orders"
)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# City profitability
st.subheader("City-Level Profitability")

city_summary = (
    filtered.groupby(["city", "hour_band"])
    .agg(
        orders=("order_id", "nunique"),
        total_cm=("contribution_margin", "sum"),
        cm_per_order=("contribution_margin", "mean")
    )
    .reset_index()
)

c1, c2 = st.columns(2)

with c1:
    fig = px.bar(
        city_summary,
        x="city",
        y="cm_per_order",
        color="hour_band",
        barmode="group",
        title="Contribution Margin per Order by City"
    )
    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

with c2:
    fig = px.bar(
        city_summary,
        x="city",
        y="total_cm",
        color="hour_band",
        barmode="group",
        title="Total Contribution Margin by City"
    )
    fig.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(city_summary, use_container_width=True, hide_index=True)

st.divider()

# Experiment comparison
st.subheader("Experiment Performance")

experiment_filtered = filtered[
    filtered["after_assignment"]
].copy()

if not experiment_filtered.empty:
    exp_summary = (
        experiment_filtered.groupby("experiment_group")
        .agg(
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            GMV=("gmv", "sum"),
            AOV=("gmv", "mean"),
            CM_per_order=("contribution_margin", "mean")
        )
        .reset_index()
    )

    fig = px.bar(
        exp_summary,
        x="experiment_group",
        y="orders",
        color="experiment_group",
        title="Post-assignment Night and Day Orders by Group"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(exp_summary, use_container_width=True, hide_index=True)
else:
    st.info("No post-assignment orders for the selected filters.")

st.divider()

# Order-level drill-down
st.subheader("Order-Level Drill-down")

detail_columns = [
    "order_id", "customer_id", "city", "created_at_ist",
    "hour_band", "gmv", "discount", "delivery_fee",
    "rider_cost", "night_store_cost",
    "contribution_margin", "delivered_minutes",
    "promised_minutes", "on_time", "experiment_group"
]

st.dataframe(
    filtered[detail_columns].sort_values(
        "created_at_ist", ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

csv = filtered[detail_columns].to_csv(index=False).encode("utf-8")

st.download_button(
    "Download filtered order data",
    data=csv,
    file_name="zippto_filtered_orders.csv",
    mime="text/csv"
)

st.caption(
    "Note: Contribution margin includes allocated night store costs. "
    "Night store costs assume 16 enabled stores operating for 56 nights."
)


# -----------------------------------
# Zippto AI Chatbot
# -----------------------------------

st.markdown("""

<style>
div[data-testid="stPopover"] {
    position: fixed !important;
    right: 25px !important;
    bottom: 45px !important;
    left: auto !important;
    width: fit-content !important;
    max-width: fit-content !important;
    z-index: 999999 !important;
}

div[data-testid="stPopover"] button {
    width: auto !important;
}
</style>
""", unsafe_allow_html=True)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.popover("💬 Ask Zippto AI"):
    st.subheader("Zippto Data Assistant")
    st.caption("Ask questions about orders, cities, GMV and performance.")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    question = st.text_input(
        "Your question",
        key="zippto_chat_question",
        placeholder="e.g. Which city has the most orders?"
    )

    if st.button("Send", key="zippto_chat_send"):
        if question.strip():
            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.spinner("Analyzing Zippto data..."):
                try:
                    answer = ask_ai(question)
                except Exception as e:
                    answer = f"Sorry, an error occurred: {e}"

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()
