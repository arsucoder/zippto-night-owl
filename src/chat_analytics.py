
import os
import json
import pandas as pd


# Project paths
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")
RAW_DIR = os.path.join(DATA_DIR, "raw")


# Load datasets
orders = pd.read_csv(
    os.path.join(PROCESSED_DIR, "clean_delivered_orders.csv")
)
orders["order_date"] = pd.to_datetime(orders["order_date"])

stores = pd.read_csv(
    os.path.join(RAW_DIR, "stores.csv")
)

rider_costs = pd.read_csv(
    os.path.join(RAW_DIR, "cost_rider_by_hour.csv")
)

with open(os.path.join(RAW_DIR, "cost_sheet.json"), "r") as file:
    cost_sheet = json.load(file)


# Cost assumptions
GROSS_MARGIN = cost_sheet["gross_margin_on_goods"]
PACKAGING_COST = cost_sheet["packaging_cost_per_order"]
NIGHT_STORE_COST = cost_sheet[
    "night_store_cost_per_store_per_night_inr"
]


def get_city_profitability():
    """Calculate contribution margin by city and hour band."""

    df = orders[orders["since_launch"] == True].copy()

    # Add hourly rider cost
    df = df.merge(rider_costs, on="hour", how="left")

    # Calculate net revenue
    df["net_revenue"] = (
        GROSS_MARGIN * (df["gmv"] - df["discount"])
        + df["delivery_fee"]
    )

    # Calculate variable costs
    df["packaging_cost"] = PACKAGING_COST
    df["rider_cost"] = df["rider_cost_per_order"]

    # Calculate night store cost
    night_stores = stores[stores["night_enabled"] == True]

    number_of_nights = df.loc[
        df["hour_band"] == "Night", "order_date"
    ].nunique()

    total_store_cost = (
        len(night_stores) * number_of_nights * NIGHT_STORE_COST
    )

    store_cost_by_city = (
        night_stores.groupby("city").size()
        * number_of_nights
        * NIGHT_STORE_COST
    )

    # Allocate each city's store cost across its night orders
    city_night_orders = (
        df[df["hour_band"] == "Night"]
        .groupby("city").size()
    )

    df["store_cost"] = 0.0

    for city, store_cost in store_cost_by_city.items():
        city_mask = (
            (df["city"] == city)
            & (df["hour_band"] == "Night")
        )

        order_count = city_night_orders.get(city, 0)

        if order_count > 0:
            df.loc[city_mask, "store_cost"] = (
                store_cost / order_count
            )

    # Calculate contribution margin
    df["contribution_margin"] = (
        df["net_revenue"]
        - df["rider_cost"]
        - df["packaging_cost"]
        - df["store_cost"]
    )

    # Aggregate results
    result = (
        df.groupby(["city", "hour_band"])
        .agg(
            orders=("order_id", "count"),
            net_revenue=("net_revenue", "sum"),
            rider_cost=("rider_cost", "sum"),
            packaging_cost=("packaging_cost", "sum"),
            store_cost=("store_cost", "sum"),
            total_cm=("contribution_margin", "sum")
        )
        .reset_index()
    )

    result["cm_per_order"] = (
        result["total_cm"] / result["orders"]
    )

    return result


def get_hour_band_comparison():
    """Compare day and night business performance."""

    df = orders[orders["since_launch"] == True].copy()

    result = (
        df.groupby("hour_band")
        .agg(
            orders=("order_id", "count"),
            total_gmv=("gmv", "sum"),
            total_discount=("discount", "sum"),
            avg_aov=("gmv", "mean"),
            avg_delivery_fee=("delivery_fee", "mean"),
            on_time_orders=(
                "delivered_minutes",
                lambda x: (
                    x <= df.loc[x.index, "promised_minutes"]
                ).sum()
            )
        )
        .reset_index()
    )

    result["on_time_pct"] = (
        result["on_time_orders"] / result["orders"] * 100
    )

    return result


def get_city_comparison(metric="orders", hour_band="Night"):
    """Compare cities using a selected metric and hour band."""

    df = orders[orders["since_launch"] == True].copy()

    if hour_band.lower() != "all":
        df = df[
            df["hour_band"].str.lower() == hour_band.lower()
        ]

    if metric == "orders":
        result = df.groupby("city").agg(
            value=("order_id", "count")
        )

    elif metric == "gmv":
        result = df.groupby("city").agg(
            value=("gmv", "sum")
        )

    elif metric == "aov":
        result = df.groupby("city").agg(
            value=("gmv", "mean")
        )

    elif metric == "customers":
        result = df.groupby("city").agg(
            value=("customer_id", "nunique")
        )

    else:
        raise ValueError(
            "Supported metrics: orders, gmv, aov, customers"
        )

    return result.sort_values("value", ascending=False).reset_index()


def get_city_margin_ranking(hour_band="Night"):
    """Rank cities by contribution margin per order."""

    profitability = get_city_profitability()

    df = profitability[
        profitability["hour_band"].str.lower()
        == hour_band.lower()
    ].copy()

    return df[
        ["city", "orders", "total_cm", "cm_per_order"]
    ].sort_values(
        "cm_per_order",
        ascending=True
    ).reset_index(drop=True)


def get_city_night_summary():
    """Combine night orders, GMV, customers and profitability by city."""

    night = orders[
        (orders["since_launch"] == True)
        & (orders["hour_band"] == "Night")
    ].copy()

    order_summary = (
        night.groupby("city")
        .agg(
            night_orders=("order_id", "count"),
            night_gmv=("gmv", "sum"),
            unique_customers=("customer_id", "nunique")
        )
        .reset_index()
    )

    margin_summary = get_city_margin_ranking("Night")[
        ["city", "total_cm", "cm_per_order"]
    ]

    result = order_summary.merge(
        margin_summary,
        on="city",
        how="left"
    )

    return result


def get_city_performance_by_period(
    start_date,
    end_date,
    hour_band="All"
):
    """Calculate city performance for a selected date range."""

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    df = orders[
        (orders["order_date"] >= start)
        & (orders["order_date"] < end + pd.Timedelta(days=1))
    ].copy()

    if hour_band.lower() != "all":
        df = df[
            df["hour_band"].str.lower() == hour_band.lower()
        ]

    result = (
        df.groupby("city")
        .agg(
            orders=("order_id", "count"),
            gmv=("gmv", "sum"),
            aov=("gmv", "mean"),
            customers=("customer_id", "nunique")
        )
        .reset_index()
        .sort_values("orders", ascending=False)
    )

    return result
