import os
from dotenv import load_dotenv
from groq import Groq
import pandas as pd

from src.chat_analytics import (
    get_city_profitability,
    get_hour_band_comparison,
    get_city_comparison,
    get_city_margin_ranking,
    get_city_night_summary,
    get_city_performance_by_period
)

# Load API key from the project's .env file
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found. Check your .env file.")

client = Groq(api_key=api_key)

MODEL = "qwen/qwen3.8-27b"


# Load cleaned delivered orders
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(
    PROJECT_ROOT, "data", "processed", "clean_delivered_orders.csv"
)

orders_df = pd.read_csv(DATA_PATH)


# Load cleaned refunds
REFUNDS_PATH = os.path.join(
    PROJECT_ROOT, "data", "processed", "clean_refunds.csv"
)

refunds_df = pd.read_csv(REFUNDS_PATH)


# Build a compact summary of the Zippto dataset

def build_data_context():
    # All-period metrics
    all_period_orders = len(orders_df)
    total_gmv = orders_df["gmv"].sum()
    avg_gmv = orders_df["gmv"].mean()

    city_orders = orders_df.groupby("city").size().to_dict()
    band_orders = orders_df.groupby("hour_band").size().to_dict()

    # Since-launch metrics
    launch_df = orders_df[orders_df["since_launch"] == True]
    launch_orders = len(launch_df)

    launch_city_orders = launch_df.groupby("city").size().to_dict()
    launch_band_orders = launch_df.groupby("hour_band").size().to_dict()

    return f"""
    ZIPPTO DATASET SUMMARY

    ALL-PERIOD PERFORMANCE:
    Total delivered orders: {all_period_orders:,}
    Total GMV: ₹{total_gmv:,.2f}
    Average order value: ₹{avg_gmv:,.2f}

    All-period orders by city:
    {city_orders}

    All-period orders by hour band:
    {band_orders}

    SINCE-LAUNCH PERFORMANCE (28 September 2026 onward):
    Total delivered orders: {launch_orders:,}

    Since-launch orders by city:
    {launch_city_orders}

    Since-launch orders by hour band:
    {launch_band_orders}

    Dataset columns:
    {list(orders_df.columns)}

    IMPORTANT:
    - All-period metrics cover the complete dataset.
    - Since-launch metrics cover orders on or after 28 September 2026.
    - Night means 00:00 to before 04:00 IST.
    - Use the correct reporting period when answering questions.
    - Do not invent figures that are not available in this context.
    """

DATA_CONTEXT = build_data_context()

def ask_ai(question):
    analytics_result = get_analytics_result(question)

    if analytics_result:
        analytics_context = (
            "\n\nVERIFIED PYTHON ANALYTICS RESULT:\n"
            + analytics_result
            + "\nUse these calculated figures as the source of truth. "
            "Explain the result clearly. Do not change or invent figures."
        )
    else:
        analytics_context = (
            "\n\nNo specific Python analytics result was generated "
            "for this question. Use only the supplied dataset context. "
            "If the context is insufficient, say so clearly."
        )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are Zippto's data analytics assistant. "
                    "Answer business questions clearly and accurately. "
                    "Do not invent figures or claim to have queried raw records. "
                    + DATA_CONTEXT
                    + analytics_context
                )
            },
            {"role": "user", "content": question}
        ],
        reasoning_effort="none",
        max_tokens=800
    )

    return response.choices[0].message.content


def get_analytics_result(question):
    """Interpret business questions and route them to Python analytics."""

    q = question.lower()

    import re
    from datetime import datetime
    import calendar

    # Detect month names and optional year
    month_pattern = (
        r"\b(january|february|march|april|may|june|"
        r"july|august|september|october|november|december)"
        r"\s*(20\d{2})?\b"
    )

    # Detect specific date ranges, e.g. October 1 to October 15
    range_pattern = (
        r"\b("
        r"january|february|march|april|may|june|"
        r"july|august|september|october|november|december"
        r")\s+(\d{1,2})\s+to\s+"
        r"(?:(january|february|march|april|may|june|"
        r"july|august|september|october|november|december)\s+)?"
        r"(\d{1,2})(?:,?\s*(20\d{2}))?\b"
    )

    range_match = re.search(range_pattern, q)

    if range_match:
        start_month = range_match.group(1)
        start_day = int(range_match.group(2))
        end_month = range_match.group(3) or start_month
        end_day = int(range_match.group(4))
        year = int(range_match.group(5) or "2026")

        start_date = datetime.strptime(
            f"{start_month} {start_day} {year}",
            "%B %d %Y"
        ).strftime("%Y-%m-%d")

        end_date = datetime.strptime(
            f"{end_month} {end_day} {year}",
            "%B %d %Y"
        ).strftime("%Y-%m-%d")

        hour_band = "Night" if any(
            word in q for word in [
                "night", "midnight", "overnight"
            ]
        ) else "All"

        return get_city_performance_by_period(
            start_date,
            end_date,
            hour_band
        ).to_string(index=False)

    month_match = re.search(month_pattern, q)

    if month_match:
        month_name = month_match.group(1)
        year = int(month_match.group(2) or "2026")

        month_number = datetime.strptime(
            month_name, "%B"
        ).month

        start_date = f"{year}-{month_number:02d}-01"

        last_day = calendar.monthrange(
            year, month_number
        )[1]

        end_date = f"{year}-{month_number:02d}-{last_day:02d}"

        hour_band = "Night" if any(
            word in q for word in [
                "night", "midnight", "overnight"
            ]
        ) else "All"

        return get_city_performance_by_period(
            start_date,
            end_date,
            hour_band
        ).to_string(index=False)

    night_words = [
        "night", "midnight", "overnight",
        "after midnight", "late night"
    ]

    profitability_words = [
        "profitability", "profit", "loss",
        "losing money", "contribution margin",
        "margin", "economics", "unit economics",
        "financial performance"
    ]

    order_words = ["order", "orders", "volume", "demand"]

    is_night = any(word in q for word in night_words)
    asks_profitability = any(
        word in q for word in profitability_words
    )
    asks_orders = any(word in q for word in order_words)


    asks_market_priority = any(word in q for word in [
        "losing", "loss", "money",
        "prioritize", "priority", "market",
        "where should we focus"
    ])

    # Night market prioritization: show total loss and loss per order
    if is_night and asks_market_priority:
        return (
            get_city_night_summary()
            .sort_values("total_cm", ascending=True)
            .to_string(index=False)
        )
    # Combined night performance questions
    if is_night and asks_profitability and asks_orders:
        return get_city_night_summary().to_string(index=False)

    # Night profitability questions
    if is_night and asks_profitability:
        return get_city_margin_ranking("Night").to_string(index=False)

    # Night GMV questions
    if is_night and "gmv" in q:
        return get_city_comparison(
            metric="gmv",
            hour_band="Night"
        ).to_string(index=False)

    # Night customer questions
    if is_night and "customer" in q:
        return get_city_comparison(
            metric="customers",
            hour_band="Night"
        ).to_string(index=False)

    # Night order questions
    if is_night and asks_orders:
        return get_city_comparison(
            metric="orders",
            hour_band="Night"
        ).to_string(index=False)

    # Day/night comparisons
    if any(word in q for word in [
        "day vs night", "day and night",
        "compare day", "hour band", "on-time", "aov"
    ]):
        return get_hour_band_comparison().to_string(index=False)

    # General city GMV
    if "gmv" in q:
        return get_city_comparison(
            metric="gmv",
            hour_band="All"
        ).to_string(index=False)

    # General city customer comparison
    if "customer" in q:
        return get_city_comparison(
            metric="customers",
            hour_band="All"
        ).to_string(index=False)

    # General city order comparison
    if asks_orders:
        return get_city_comparison(
            metric="orders",
            hour_band="All"
        ).to_string(index=False)

    return None
