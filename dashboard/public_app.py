
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="ZIPTTO | Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "public_data"

st.markdown("""
<style>
    .main {
        background-color: #0b1120;
    }
    .block-container {
        padding-top: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #172554, #1e293b);
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #334155;
    }
    h1, h2, h3 {
        color: #f8fafc;
    }
    div[data-testid="stMetric"] {
        background: #172033;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #334155;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# DATA LOADING
# =====================================================

@st.cache_data
def load_data():
    required_files = {
        "city": "city_summary.csv",
        "hourly": "hourly_summary.csv",
        "weekly": "weekly_summary.csv",
        "experiment": "experiment_summary.csv",
        "experiment_weekly": "experiment_weekly.csv",
        "profitability": "contribution_by_city_corrected.csv",
        "profitability_hourly": "contribution_by_city_hour_corrected.csv",
        "refund": "refund_summary.csv"
    }

    data = {}

    for key, filename in required_files.items():
        path = DATA_DIR / filename

        if not path.exists():
            raise FileNotFoundError(f"Missing file: {filename}")

        data[key] = pd.read_csv(path)

    return data


try:
    data = load_data()
except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()


city = data["city"]
hourly = data["hourly"]
weekly = data["weekly"]
experiment = data["experiment"]
experiment_weekly = data["experiment_weekly"]
profitability = data["profitability"]
profitability_hourly = data["profitability_hourly"]
refund = data["refund"]


# =====================================================
# HEADER
# =====================================================

st.title("🌙 ZIPTTO NIGHT OWL")
st.subheader("Midnight Delivery | Profitability & Business Analytics")

st.markdown(
    "An interactive analysis of midnight grocery delivery "
    "performance across four Indian cities."
)

st.caption(
    "Analysis period: 03 August – 23 November 2026 | "
    "Night window: 00:00–04:00 IST"
)

st.divider()


# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.title("?? ZIPTTO NIGHT OWL")

section = st.sidebar.radio(
    "NAVIGATION",
    [
        "Executive Overview",
        "Data Quality (M1)",
        "Night vs Day (M3)",
        "City Profitability (M2)",
        "Hourly Analysis",
        "Experiment Analysis (M4)",
        "Refund Analysis",
        "Methodology & Caveats",
    ],
)

st.sidebar.divider()
st.sidebar.title("Dashboard Filters")

cities = sorted(city["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

periods = ["Night", "Day"]

selected_periods = st.sidebar.multiselect(
    "Select Time Period",
    periods,
    default=periods
)

available_weeks = sorted(weekly["week"].dropna().unique())

selected_weeks = st.sidebar.multiselect(
    "Select Project Weeks",
    available_weeks,
    default=available_weeks
)


available_hour_bands = profitability_hourly["hour_band"].dropna().unique().tolist()
available_hour_bands = sorted(available_hour_bands)

selected_hour_bands = st.sidebar.multiselect(
    "Select Hour Bands",
    available_hour_bands,
    default=[]
)

if not selected_hour_bands:
    selected_hour_bands = available_hour_bands

selected_hours = [
    int(band.split(":")[0])
    for band in selected_hour_bands
]

filtered_city = city[
    city["city"].isin(selected_cities)
    & city["period"].isin(selected_periods)
].copy()

filtered_hourly = hourly[
    hourly["city"].isin(selected_cities)
    & hourly["hour"].isin(selected_hours)
].copy()

filtered_weekly = weekly[
    weekly["week"].isin(selected_weeks)
    & weekly["period"].isin(selected_periods)
].copy()

filtered_profitability = profitability[
    profitability["city"].isin(selected_cities)
].copy()

filtered_profitability_hourly = profitability_hourly[
    profitability_hourly["city"].isin(selected_cities)
    & profitability_hourly["hour_band"].isin(selected_hour_bands)
].copy()

if not selected_cities or not selected_periods:
    st.warning("Select at least one city and one time period.")
    st.stop()


# =====================================================
if section == "Executive Overview":
    # EXECUTIVE OVERVIEW
    # =====================================================

    st.header("📊 Executive Overview")

    total_orders = filtered_city["orders"].sum()
    total_gmv = filtered_city["gmv"].sum()

    night_orders = filtered_city.loc[
        filtered_city["period"] == "Night", "orders"
    ].sum()

    day_orders = filtered_city.loc[
        filtered_city["period"] == "Day", "orders"
    ].sum()

    night_contribution = filtered_profitability[
        "total_contribution"
    ].sum()

    night_cm = filtered_profitability[
        "total_contribution"
    ].sum() / max(
        filtered_profitability["orders"].sum(), 1
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Delivered Orders",
        f"{total_orders:,.0f}"
    )

    col2.metric(
        "Gross Merchandise Value",
        f"₹{total_gmv:,.0f}"
    )

    col3.metric(
        "Night Orders",
        f"{night_orders:,.0f}"
    )

    col4.metric(
        "Night Contribution",
        f"₹{night_contribution:,.0f}"
    )

    col5, col6, col7 = st.columns(3)

    night_aov = filtered_city.loc[
        filtered_city["period"] == "Night", "gmv"
    ].sum() / max(night_orders, 1)

    day_aov = filtered_city.loc[
        filtered_city["period"] == "Day", "gmv"
    ].sum() / max(day_orders, 1)

    with col5:
        st.metric(
            "Night Average Order Value",
            f"₹{night_aov:,.2f}"
        )

    with col6:
        st.metric(
            "Night Contribution / Order",
            f"₹{night_cm:,.2f}"
        )


    with col7:
        st.metric(
            "Overall Night Repeat Rate",
            "85.72%",
            help="7,687 repeat customers out of 8,968 night customers."
        )
    st.divider()


    # =====================================================
elif section == "Data Quality (M1)":
    st.header("Data Quality Audit")

    st.markdown("### Data cleaning summary")

    metrics = [
        ("Raw order rows", "340,249"),
        ("Duplicate order rows removed", "3,702"),
        ("Test orders excluded", "900"),
        ("Cleaned order rows", "335,647"),
        ("Delivered orders", "316,981"),
        ("Refund records", "10,005"),
        ("Cancelled orders", "8,661"),
        ("UTC timestamp rows identified", "102,224"),
    ]

    for i in range(0, len(metrics), 4):
        cols = st.columns(4)
        for col, (label, value) in zip(cols, metrics[i:i+4]):
            col.metric(label, value)

    st.markdown("### Data quality fixes")
    st.markdown("""
    - Removed duplicate order records using order IDs.
    - Excluded test orders from business analysis.
    - Standardised city spellings to four city names.
    - Converted UTC timestamps to Asia/Kolkata (IST).
    - Kept refunds as negative GMV records.
    - Checked missing delivery times against order status.
    """)

    st.info(
        "The cleaned dataset contains 335,647 unique order records. "
        "Only aggregated data is displayed on this public dashboard."
    )


elif section == "Night vs Day (M3)":
    # NIGHT VS DAY
    # =====================================================

    st.header("🌗 Night vs Day Performance")

    period_summary = filtered_city.groupby(
        "period", as_index=False
    ).agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum"),
        on_time_orders=("on_time_orders", "sum"),
        delivery_records=("delivery_time_records", "sum")
    )

    period_summary["on_time_rate"] = (
        period_summary["on_time_orders"]
        / period_summary["delivery_records"].replace(0, pd.NA)
    )

    night_rate = period_summary.loc[
        period_summary["period"] == "Night", "on_time_rate"
    ]
    day_rate = period_summary.loc[
        period_summary["period"] == "Day", "on_time_rate"
    ]

    night_rate = night_rate.iloc[0] if not night_rate.empty else None
    day_rate = day_rate.iloc[0] if not day_rate.empty else None

    rate1, rate2 = st.columns(2)

    with rate1:
        st.metric(
            "Night On-Time Delivery",
            f"{night_rate:.2%}" if pd.notna(night_rate) else "N/A"
        )

    with rate2:
        st.metric(
            "Day On-Time Delivery",
            f"{day_rate:.2%}" if pd.notna(day_rate) else "N/A"
        )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            period_summary,
            x="period",
            y="orders",
            color="period",
            title="Delivered Orders: Night vs Day",
            text_auto=".2s"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            period_summary,
            x="period",
            y="gmv",
            color="period",
            title="GMV: Night vs Day",
            text_auto=".2s"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        period_summary[
            ["period", "orders", "gmv", "on_time_rate"]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.divider()


    # =====================================================
elif section == "City Profitability (M2)":
    # CITY PROFITABILITY
    # =====================================================

    st.header("🏙️ City Profitability")

    profitability_display = filtered_profitability.copy()

    fig = px.bar(
        profitability_display,
        x="city",
        y="contribution_per_order",
        color="contribution_per_order",
        title="Night Contribution per Order by City",
        text_auto=".2f",
        color_continuous_scale="RdYlGn"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        profitability_display,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Night contribution includes allocated fixed store costs, "
        "including zero-order store-nights."
    )

    st.divider()


    # =====================================================
elif section == "Hourly Analysis":
    # HOURLY ANALYSIS
    # =====================================================

    st.header("🕒 Hourly Analysis")

    hourly_group = filtered_hourly.groupby(
        "hour", as_index=False
    ).agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum")
    )

    fig = px.line(
        hourly_group,
        x="hour",
        y="orders",
        markers=True,
        title="Order Distribution by Hour"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig = px.bar(
        filtered_profitability_hourly,
        x="hour_band",
        y="contribution_per_order",
        color="city",
        barmode="group",
        title="Contribution per Order by City and Hour Band"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()


    # =====================================================
    # WEEKLY TRENDS
    # =====================================================

    st.header("📅 Weekly Trends")

    fig = px.line(
        filtered_weekly,
        x="week",
        y="orders",
        color="period",
        markers=True,
        title="Weekly Delivered Orders"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig = px.line(
        filtered_weekly,
        x="week",
        y="average_order_value",
        color="period",
        markers=True,
        title="Weekly Average Order Value"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()


    # =====================================================
elif section == "Experiment Analysis (M4)":
    # EXPERIMENT ANALYSIS
    # =====================================================

    st.header("🧪 Free Delivery Experiment")

    st.markdown(
        "Comparison of customers assigned to the regular control "
        "group and free-delivery treatment group."
    )

    experiment_display = experiment.copy()

    group_options = ["All Groups"] + sorted(
        experiment_display["experiment_group"].unique()
    )

    selected_group = st.selectbox(
        "Experiment Group",
        group_options
    )

    if selected_group != "All Groups":
        experiment_display = experiment_display[
            experiment_display["experiment_group"] == selected_group
        ]

    fig = px.bar(
        experiment_display,
        x="experiment_group",
        y="orders_per_user",
        color="experiment_group",
        title="Night Orders per Assigned User",
        text_auto=".3f"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig = px.bar(
        experiment_display,
        x="experiment_group",
        y="contribution_per_user",
        color="experiment_group",
        title="Contribution per Assigned User",
        text_auto=".2f"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        experiment_display,
        use_container_width=True,
        hide_index=True
    )

    fig = px.line(
        experiment_weekly,
        x="week",
        y="orders",
        color="experiment_group",
        markers=True,
        title="Weekly Experiment Orders"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.warning(
        "Free delivery increased order frequency, but reduced "
        "variable contribution per assigned user. "
        "Avoid a blanket free-delivery strategy."
    )

    st.divider()


    # =====================================================
elif section == "Refund Analysis":
    st.header("Refund Analysis")

    refund_display = refund[
        refund["city"].isin(selected_cities)
        & refund["period"].isin(selected_periods)
    ].copy()

    total_refunds = refund_display["refund_records"].sum()
    total_refund_gmv = refund_display["refund_gmv"].sum()

    col1, col2 = st.columns(2)
    col1.metric("Refund Records", f"{total_refunds:,.0f}")
    col2.metric("Refund GMV", f"?{total_refund_gmv:,.2f}")

    fig = px.bar(
        refund_display,
        x="city",
        y="refund_records",
        color="period",
        barmode="group",
        title="Refund Records by City and Period"
    )
    st.plotly_chart(fig, use_container_width=True)

    fig = px.bar(
        refund_display,
        x="city",
        y="refund_gmv",
        color="period",
        barmode="group",
        title="Refund GMV by City and Period"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(refund_display, use_container_width=True, hide_index=True)

    st.caption(
        "Refund GMV is shown as negative values. "
        "These are refund counts and amounts, not refund rates."
    )


elif section == "Methodology & Caveats":
    # METHODOLOGY
    # =====================================================

    st.header("📘 Methodology & Business Definitions")

    with st.expander("View methodology"):

        st.markdown("""
        **Night definition**

        Orders placed between 00:00 and 03:59 IST.

        **Gross merchandise value (GMV)**

        Total order merchandise value before discounts.

        **Variable contribution**

        Net revenue after discounts, plus delivery fee,
        minus rider cost and packaging cost.

        **Night contribution**

        Variable contribution minus allocated fixed night
        store costs. Zero-order store-nights are included.

        **Experiment analysis**

        Customers are analyzed according to their assigned
        group, including users who placed zero orders.

        **Data privacy**

        This public dashboard uses aggregated data only.
        Customer IDs, order IDs, rider IDs and store IDs
        are not published.
        """)

    st.divider()

    st.markdown("""
    <div style="text-align:center; color:gray;">
        ZIPTTO NIGHT OWL | Business Analytics Project<br>
        Built with Python, Pandas, Plotly and Streamlit
    </div>
    """, unsafe_allow_html=True)
