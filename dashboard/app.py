from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

# =========================================================
# ZIPTTO NIGHT OWL | Midnight Delivery Profitability
# =========================================================

st.set_page_config(
    page_title="ZIPTTO NIGHT OWL | Profitability Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parents[1]
LAUNCH_DATE = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
NIGHT_HOURS = [0, 1, 2, 3]

# ------------------------- STYLE -------------------------

st.markdown("""
<style>
    .stApp { background: #0b1220; color: #e5e7eb; }
    [data-testid="stSidebar"] { background: #101a2b; border-right: 1px solid #243247; }
    [data-testid="stSidebar"] * { color: #e5e7eb; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1500px; }
    h1, h2, h3 { color: #f8fafc !important; }
    p, label, .stCaption { color: #aab8ca; }
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #15243a, #111c2e);
        border: 1px solid #263a55; border-radius: 14px;
        padding: 16px 18px; min-height: 112px;
    }
    div[data-testid="stMetricLabel"] { color: #9fb1c8; }
    div[data-testid="stMetricValue"] { color: #f8fafc; }
    div[data-testid="stMetricDelta"] { font-size: .82rem; }
    div[data-testid="stDataFrame"] {
        border: 1px solid #263a55; border-radius: 12px; overflow: hidden;
    }
    .hero {
        padding: 24px 26px; border-radius: 18px; margin-bottom: 18px;
        background: linear-gradient(110deg, #142a43 0%, #17223b 55%, #242044 100%);
        border: 1px solid #304766;
    }
    .hero-kicker { color: #5eead4; font-size: .78rem; font-weight: 700; letter-spacing: 2px; }
    .hero-title { color: #f8fafc; font-size: 2rem; font-weight: 800; margin: 5px 0; }
    .hero-sub { color: #b7c6d9; margin: 0; }
    .insight {
        background: #14243a; border-left: 4px solid #2dd4bf;
        border-radius: 8px; padding: 13px 16px; color: #dbeafe;
        margin: 10px 0 16px 0;
    }
    .warning {
        background: #332719; border-left: 4px solid #fbbf24;
        border-radius: 8px; padding: 13px 16px; color: #fde68a;
        margin: 10px 0 16px 0;
    }
    .section-label { color: #5eead4; font-weight: 700; letter-spacing: 1.5px; font-size: .75rem; }
    hr { border-color: #26364c; }
</style>
""", unsafe_allow_html=True)

# ------------------------- HELPERS -------------------------

def money(value):
    return f"₹{value:,.2f}"

def pct(value):
    return f"{value:.2f}%"

def to_ist(series):
    return pd.to_datetime(series, errors="coerce", utc=True).dt.tz_convert("Asia/Kolkata")

@st.cache_data(show_spinner="Loading project data...")
def load_data():
    paths = {
        "delivered": BASE_DIR / "data/cleaned/delivered_orders.csv",
        "all_orders": BASE_DIR / "data/cleaned/orders_cleaned_all.csv",
        "city": BASE_DIR / "reports/contribution_by_city_corrected.csv",
        "hourly": BASE_DIR / "reports/contribution_by_city_hour_corrected.csv",
        "refunds": BASE_DIR / "data/cleaned/refunds.csv",
        "experiment": BASE_DIR / "data/raw/experiment_assignment.csv",
    }
    missing = [str(p) for p in paths.values() if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing required file(s): " + ", ".join(missing))
    return {key: pd.read_csv(path) for key, path in paths.items()}

try:
    raw = load_data()
except Exception as exc:
    st.error(f"Could not load project data: {exc}")
    st.info("Check that the dashboard folder is inside the ZIPTTO_NIGHT_OWL project and that the required CSV files exist.")
    st.stop()

delivered = raw["delivered"].copy()
city = raw["city"].copy()
hourly = raw["hourly"].copy()
refunds_raw = raw["refunds"].copy()
experiment = raw["experiment"].copy()
all_orders = raw["all_orders"].copy()

# Normalize timestamps using the same project convention.
delivered["created_at_ist"] = to_ist(delivered["created_at_ist"])
all_orders["created_at_ist"] = to_ist(all_orders["created_at_ist"])
refunds_raw["created_at_ist"] = to_ist(refunds_raw["created_at_ist"])
experiment["assigned_at"] = to_ist(experiment["assigned_at"])

delivered = delivered[delivered["created_at_ist"] >= LAUNCH_DATE].copy()
all_orders = all_orders[all_orders["created_at_ist"] >= LAUNCH_DATE].copy()
delivered["hour"] = delivered["created_at_ist"].dt.hour
delivered["period"] = np.where(delivered["hour"].isin(NIGHT_HOURS), "Night", "Day")
night = delivered[delivered["period"] == "Night"].copy()
day = delivered[delivered["period"] == "Day"].copy()

# Global filters. These affect order-level sections; pre-aggregated city
# contribution tables remain at their validated project aggregation level.
st.sidebar.markdown("## 🌙 ZIPTTO NIGHT OWL")
st.sidebar.caption("Profitability Intelligence | India AI Open")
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
delivered["project_week"] = (
    (delivered["created_at_ist"].dt.normalize() - LAUNCH_DATE.normalize()).dt.days // 7 + 1
)

cities = sorted(delivered["city"].dropna().unique().tolist())
selected_cities = st.sidebar.multiselect("Filter cities", cities, default=cities)

week_options = sorted(delivered["project_week"].dropna().unique().astype(int).tolist())
selected_weeks = st.sidebar.multiselect(
    "Filter project weeks", week_options, default=week_options,
    format_func=lambda w: f"Week {w}"
)

hour_options = list(range(24))
selected_hours = st.sidebar.multiselect(
    "Filter hours (IST)", hour_options, default=hour_options,
    format_func=lambda h: f"{h:02d}:00?{h:02d}:59"
)
st.sidebar.caption("Launch date: 28 Sep 2026 | Night window: 00:00–03:59 IST")
filtered_delivered = delivered[
    delivered["city"].isin(selected_cities)
    & delivered["project_week"].isin(selected_weeks)
    & delivered["hour"].isin(selected_hours)
].copy()
filtered_night = filtered_delivered[filtered_delivered["period"] == "Night"]
filtered_day = filtered_delivered[filtered_delivered["period"] == "Day"]

# ------------------------- HEADER -------------------------

st.markdown("""
<div class="hero">
  <div class="hero-kicker">DELIVERY BUSINESS INTELLIGENCE</div>
  <div class="hero-title">🌙 ZIPTTO NIGHT OWL</div>
  <p class="hero-sub">Midnight Delivery Profitability Intelligence · 28 September – 23 November 2026</p>
</div>
""", unsafe_allow_html=True)

# ------------------------- EXECUTIVE OVERVIEW -------------------------

if section == "Executive Overview":
    st.markdown('<div class="section-label">EXECUTIVE SUMMARY</div>', unsafe_allow_html=True)
    st.header("Is late-night delivery creating value?")
    total_orders = len(filtered_delivered)
    n_orders = len(filtered_night)
    night_share = n_orders / total_orders * 100 if total_orders else 0
    total_night_contribution = city["total_contribution"].sum()
    night_order_count = city["orders"].sum()
    contribution_per_order = total_night_contribution / night_order_count if night_order_count else 0

    a, b, c, d = st.columns(4)
    a.metric("Delivered orders since launch", f"{total_orders:,}")
    b.metric("Night orders", f"{n_orders:,}")
    c.metric("Night order share", pct(night_share))
    d.metric("Cities in selected view", f"{filtered_delivered['city'].nunique()}")

    st.subheader("Night unit economics")
    a, b, c = st.columns(3)
    a.metric("Total night contribution", money(total_night_contribution))
    b.metric("Contribution per night order", money(contribution_per_order))
    c.metric("Night orders in cost model", f"{night_order_count:,}")
   
    st.markdown(
        '<div class="warning"><b>Key finding:</b> Night operations generated negative total contribution '
        'after allocating fixed night-store costs. The business should not expand all-city night coverage '
        'without improving unit economics.</div>', unsafe_allow_html=True
    )

    left, right = st.columns([1.15, 1])
    with left:
        st.subheader("Night contribution by city")
        fig = px.bar(
            city.sort_values("contribution_per_order"),
            x="city", y="contribution_per_order", color="contribution_per_order",
            color_continuous_scale=["#fb7185", "#fbbf24", "#2dd4bf"],
            labels={"city": "City", "contribution_per_order": "Contribution / order (₹)"},
        )
        fig.add_hline(y=0, line_dash="dash", line_color="#e5e7eb")
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Night vs day order value")
        comp = pd.DataFrame({
            "Period": ["Night", "Day"],
            "AOV": [night["gmv"].mean(), day["gmv"].mean()],
            "On-time delivery": [
                (night["delivered_minutes"] <= night["promised_minutes"]).mean() * 100,
                (day["delivered_minutes"] <= day["promised_minutes"]).mean() * 100,
            ],
        })
        fig = px.bar(comp, x="Period", y="AOV", color="Period",
                     color_discrete_sequence=["#8b5cf6", "#2dd4bf"],
                     labels={"AOV": "Average order value (₹)"})
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                          margin=dict(l=10, r=10, t=25, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("City contribution snapshot")
    st.dataframe(city, use_container_width=True, hide_index=True)

# ------------------------- M1 DATA QUALITY -------------------------

elif section == "Data Quality (M1)":
    st.markdown('<div class="section-label">M1 · DATA QUALITY</div>', unsafe_allow_html=True)
    st.header("Data preparation & quality audit")
    st.caption("Audit figures below are from the completed cleaning validation.")
    a, b, c, d = st.columns(4)
    a.metric("Raw order rows", "340,249")
    b.metric("Exact duplicate rows", "1,133")
    c.metric("Repeated order-ID rows", "3,702")
    d.metric("Unique order IDs after dedup", "336,547")

    audit = pd.DataFrame([
        ["Exact duplicate records", "1,133", "Removed exact duplicate rows"],
        ["Repeated order IDs", "3,702 rows / 1,851 IDs", "Resolved by retaining one record per order_id"],
        ["Test records", "900 after deduplication", "Excluded from analysis"],
        ["Missing promo_code", "280,899", "Optional field; retained as missing"],
        ["Missing delivered_minutes", "18,921", "Belonged to non-delivered records; no delivered rows affected"],
        ["City naming variants", "4 city groups normalized", "Standardized to Bengaluru, Mumbai, Gurugram and Hyderabad"],
        ["Timestamp formats", "IST app + UTC legacy POS", "Normalized to Asia/Kolkata"],
        ["Raw UTC timestamp rows", "102,224", "Legacy POS records originally stored in UTC"],
    ], columns=["Quality check", "Observed", "Treatment"])
    st.dataframe(audit, use_container_width=True, hide_index=True)
    st.markdown(
        '<div class="insight"><b>Final cleaned dataset:</b> 335,647 orders after duplicate and test-row removal; '
        '316,981 delivered, 10,005 refunds and 8,661 cancellations.</div>', unsafe_allow_html=True
    )
    st.warning("The audit values are documented validation results. They are not recalculated from the filtered city selector.")

# ------------------------- NIGHT VS DAY -------------------------

elif section == "Night vs Day (M3)":
    st.markdown('<div class="section-label">M3 · BUSINESS QUESTIONS</div>', unsafe_allow_html=True)
    st.header("Night vs day performance")
    n = filtered_night
    d = filtered_day
    n_aov = n["gmv"].mean() if len(n) else 0
    d_aov = d["gmv"].mean() if len(d) else 0
    n_ontime = (n["delivered_minutes"] <= n["promised_minutes"]).mean() * 100 if len(n) else 0
    d_ontime = (d["delivered_minutes"] <= d["promised_minutes"]).mean() * 100 if len(d) else 0
    n_share = len(n) / len(filtered_delivered) * 100 if len(filtered_delivered) else 0
    a, b, c, dcol = st.columns(4)
    a.metric("Night AOV", money(n_aov))
    b.metric("Day AOV", money(d_aov))
    c.metric("Night on-time", pct(n_ontime))
    dcol.metric("Day on-time", pct(d_ontime))
    st.metric("Night share of delivered orders", pct(n_share))
    night_customer_orders = n.groupby("customer_id").size()
    night_repeat_rate = (
        (night_customer_orders >= 2).sum() / len(night_customer_orders) * 100
        if len(night_customer_orders) else 0
    )
    st.metric("Night repeat customer rate", pct(night_repeat_rate))

    metrics = pd.DataFrame({
        "Period": ["Night", "Day"],
        "Orders": [len(n), len(d)],
        "AOV (₹)": [n_aov, d_aov],
        "On-time delivery (%)": [n_ontime, d_ontime],
    })
    st.dataframe(metrics, use_container_width=True, hide_index=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(name="AOV (₹)", x=["Night", "Day"], y=[n_aov, d_aov]))
    fig.update_layout(template="plotly_dark", title="Average order value",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("AOV is the mean order GMV. On-time delivery is delivered_minutes ≤ promised_minutes.")

# ------------------------- CITY PROFITABILITY -------------------------

elif section == "City Profitability (M2)":
    st.markdown('<div class="section-label">M2 · UNIT ECONOMICS</div>', unsafe_allow_html=True)
    st.header("Night profitability by city")
    st.subheader("Net GMV by city since launch")

    net_gmv_data = pd.DataFrame({
        "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
        "Net GMV (₹)": [
            32123771.74,
            29164027.49,
            17017372.66,
            16815852.52
        ]
    })

    st.dataframe(
        net_gmv_data,
        use_container_width=True,
        hide_index=True
    )
    view = city[city["city"].isin(selected_cities)].copy()
    a, b, c, d = st.columns(4)
    a.metric("Night orders", f"{int(view['orders'].sum()):,}")
    b.metric("Total contribution", money(view["total_contribution"].sum()))
    denom = view["orders"].sum()
    weighted_cm = view["total_contribution"].sum() / denom if denom else 0
    c.metric("Weighted contribution / order", money(weighted_cm))

    fig = px.bar(
        view.sort_values("contribution_per_order"),
        x="contribution_per_order", y="city", orientation="h",
        color="contribution_per_order",
        color_continuous_scale=["#fb7185", "#fbbf24", "#2dd4bf"],
        labels={"contribution_per_order": "Contribution / order (₹)", "city": "City"},
    )
    fig.add_vline(x=0, line_dash="dash", line_color="#f8fafc")
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(view, use_container_width=True, hide_index=True)
    if not view.empty:
        worst = view.loc[view["contribution_per_order"].idxmin()]
        best = view.loc[view["contribution_per_order"].idxmax()]
        st.markdown(
            f'<div class="insight"><b>Best city:</b> {best["city"]} '
            f'({money(best["contribution_per_order"])} per order). '
            f'<b>Weakest city:</b> {worst["city"]} '
            f'({money(worst["contribution_per_order"])} per order).</div>',
            unsafe_allow_html=True,
        )
    st.caption("Contribution includes allocated fixed night-store costs and zero-order store-night costs.")

# ------------------------- HOURLY ANALYSIS -------------------------

elif section == "Hourly Analysis":
    st.header("Hourly contribution analysis")
    hourly_view = hourly[hourly["city"].isin(selected_cities)].copy()
    available = sorted(hourly_view["city"].dropna().unique().tolist())
    if available:
        selected_city = st.selectbox("Choose a city", available)
        h = hourly_view[hourly_view["city"] == selected_city].copy()
        fig = px.bar(
            h, x="hour_band", y="contribution_per_order",
            color="contribution_per_order",
            color_continuous_scale=["#fb7185", "#fbbf24", "#2dd4bf"],
            labels={"hour_band": "Hour band", "contribution_per_order": "Contribution / order (₹)"},
            title=f"Contribution per order · {selected_city}",
        )
        fig.add_hline(y=0, line_dash="dash", line_color="#f8fafc")
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(h, use_container_width=True, hide_index=True)
    else:
        st.info("No city data available for the selected filter.")

# ------------------------- EXPERIMENT ANALYSIS -------------------------

elif section == "Experiment Analysis (M4)":
    st.markdown('<div class="section-label">M4 · INTENTION-TO-TREAT EXPERIMENT</div>', unsafe_allow_html=True)
    st.header("Free-delivery experiment")
    st.caption("Analysis includes every assigned customer, including users with zero qualifying night orders.")

    exp = experiment.copy()
    orders = delivered.copy()
    exp["assigned_at"] = to_ist(exp["assigned_at"])
    exp["assigned_at"] = exp["assigned_at"].fillna(LAUNCH_DATE)

    exp_orders = orders.merge(
        exp[["customer_id", "experiment_group", "assigned_at"]],
        on="customer_id", how="inner"
    )
    exp_orders = exp_orders[
        exp_orders["hour"].isin(NIGHT_HOURS)
        & (exp_orders["created_at_ist"] >= exp_orders["assigned_at"])
    ].copy()

    user_orders = exp_orders.groupby("customer_id").size().rename("night_orders")
    user_contrib = exp_orders.groupby("customer_id")["gmv"].sum().rename("gmv")

    # Rebuild variable contribution using the validated project cost assumptions.
    rider_cost_map = {0: 58.0, 1: 58.0, 2: 58.0, 3: 58.0}
    exp_orders["net_revenue"] = 0.22 * (exp_orders["gmv"] - exp_orders["discount"]) + exp_orders["delivery_fee"]
    exp_orders["rider_cost"] = exp_orders["hour"].map(rider_cost_map)
    exp_orders["packaging_cost"] = 7.0
    exp_orders["variable_contribution"] = (
        exp_orders["net_revenue"] - exp_orders["rider_cost"] - exp_orders["packaging_cost"]
    )
    user_cm = exp_orders.groupby("customer_id")["variable_contribution"].sum().rename("variable_contribution")

    user_panel = exp[["customer_id", "experiment_group"]].drop_duplicates("customer_id").set_index("customer_id")
    user_panel = user_panel.join(user_orders).join(user_cm)
    user_panel[["night_orders", "variable_contribution"]] = user_panel[
        ["night_orders", "variable_contribution"]
    ].fillna(0)

    rows = []
    for group in ["control", "free_delivery"]:
        g = user_panel[user_panel["experiment_group"] == group]
        rows.append({
            "Group": group.replace("_", " ").title(),
            "Assigned users": len(g),
            "Night orders": int(g["night_orders"].sum()),
            "Night ordering users": int((g["night_orders"] > 0).sum()),
            "Orders / assigned user": g["night_orders"].mean(),
            "Conversion (%)": (g["night_orders"] > 0).mean() * 100,
            "Variable contribution / assigned user (₹)": g["variable_contribution"].mean(),
        })
    summary = pd.DataFrame(rows)

    selected_experiment_group = st.selectbox(
        "Filter experiment group",
        ["All groups", "Control", "Free Delivery"],
        index=0,
    )

    if selected_experiment_group != "All groups":
        summary = summary[summary["Group"] == selected_experiment_group]

    st.dataframe(summary, use_container_width=True, hide_index=True)

    control = user_panel.loc[user_panel["experiment_group"] == "control"]
    treatment = user_panel.loc[user_panel["experiment_group"] == "free_delivery"]
    c_orders = control["night_orders"].to_numpy()
    t_orders = treatment["night_orders"].to_numpy()
    c_cm = control["variable_contribution"].to_numpy()
    t_cm = treatment["variable_contribution"].to_numpy()

    order_test = stats.ttest_ind(t_orders, c_orders, equal_var=False)
    cm_test = stats.ttest_ind(t_cm, c_cm, equal_var=False)
    order_diff = t_orders.mean() - c_orders.mean()
    cm_diff = t_cm.mean() - c_cm.mean()
    def welch_ci(x, y):
        diff = x.mean() - y.mean()
        se = np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
        dfree = (x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y)) ** 2 / (
            (x.var(ddof=1) / len(x)) ** 2 / (len(x) - 1)
            + (y.var(ddof=1) / len(y)) ** 2 / (len(y) - 1)
        )
        crit = stats.t.ppf(0.975, dfree)
        return diff - crit * se, diff + crit * se

    order_ci = welch_ci(t_orders, c_orders)
    cm_ci = welch_ci(t_cm, c_cm)
    lift = (t_orders.mean() / c_orders.mean() - 1) * 100 if c_orders.mean() else 0

    a, b, c, d = st.columns(4)
    a.metric("Order frequency lift", f"+{lift:.2f}%")
    b.metric("Control orders / user", f"{c_orders.mean():.4f}")
    c.metric("Treatment orders / user", f"{t_orders.mean():.4f}")
    d.metric("Contribution difference / user", money(cm_diff))

    st.metric("Order-frequency p-value", f"{order_test.pvalue:.3g}")
    st.subheader("Statistical results")

    stats_table = pd.DataFrame([
        ["Orders per assigned user", order_diff, order_ci[0], order_ci[1], order_test.pvalue],
        ["Variable contribution per assigned user (₹)", cm_diff, cm_ci[0], cm_ci[1], cm_test.pvalue],
    ], columns=["Metric", "Treatment − control", "95% CI lower", "95% CI upper", "p-value"])
    st.dataframe(stats_table, use_container_width=True, hide_index=True)

    conv_c = (c_orders > 0).mean()
    conv_t = (t_orders > 0).mean()
    pooled = ((c_orders > 0).sum() + (t_orders > 0).sum()) / (len(c_orders) + len(t_orders))
    conv_se = np.sqrt(pooled * (1 - pooled) * (1 / len(c_orders) + 1 / len(t_orders)))
    conv_z = (conv_t - conv_c) / conv_se if conv_se else 0
    conv_p = 2 * (1 - stats.norm.cdf(abs(conv_z)))
    st.write(
        f"**Conversion:** control {pct(conv_c*100)} · treatment {pct(conv_t*100)} · "
        f"difference {((conv_t-conv_c)*100):+.2f} percentage points · p-value {conv_p:.3g}"
    )

    st.markdown(
        '<div class="warning"><b>Business interpretation:</b> Free delivery increased night-order frequency, '
        'but reduced variable contribution per assigned user. Do not recommend blanket free delivery based '
        'on order lift alone. Fixed night-store costs are excluded from this treatment/control comparison.</div>',
        unsafe_allow_html=True,
    )

    # Weekly trend; week is measured from the derived assignment timestamp.
    assignment_time = exp["assigned_at"].min()
    exp_orders["week"] = ((exp_orders["created_at_ist"] - assignment_time).dt.days // 7 + 1)
    customers = exp[["customer_id", "experiment_group"]].drop_duplicates("customer_id")
    weeks = pd.DataFrame({"week": range(1, 9)})
    panel = customers.merge(weeks, how="cross")
    weekly_counts = exp_orders.groupby(["customer_id", "week"]).size().rename("orders").reset_index()
    panel = panel.merge(weekly_counts, on=["customer_id", "week"], how="left")
    panel["orders"] = panel["orders"].fillna(0)
    weekly_rows = []
    for week in range(1, 9):
        w = panel[panel["week"] == week]
        cm = w.loc[w["experiment_group"] == "control", "orders"].to_numpy()
        tm = w.loc[w["experiment_group"] == "free_delivery", "orders"].to_numpy()
        if len(cm) and len(tm) and cm.mean() > 0:
            weekly_rows.append({
                "Week": f"Week {week}",
                "Control": cm.mean(),
                "Free delivery": tm.mean(),
                "Lift (%)": (tm.mean() / cm.mean() - 1) * 100,
            })
    weekly = pd.DataFrame(weekly_rows)
    st.subheader("Weekly order-frequency trend")
    if not weekly.empty:
        weekly_groups = (
            ["Control", "Free delivery"]
            if selected_experiment_group == "All groups"
            else ["Control" if selected_experiment_group == "Control" else "Free delivery"]
        )
        fig = px.line(weekly, x="Week", y=weekly_groups if len(weekly_groups) > 1 else weekly_groups[0], markers=True,
                      color_discrete_sequence=["#8b5cf6", "#2dd4bf"])
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", yaxis_title="Orders per assigned user")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(weekly, use_container_width=True, hide_index=True)
    st.caption("Week 8 is incomplete at the dataset endpoint. Weekly p-values are not shown here; the original validation used unadjusted weekly tests.")

# ------------------------- REFUND ANALYSIS -------------------------

elif section == "Refund Analysis":
    st.markdown('<div class="section-label">M3 · REFUND QUALITY</div>', unsafe_allow_html=True)
    st.header("Refunds classified by original order time")
    original = all_orders[["order_id", "created_at_ist"]].copy()
    original["original_order_id"] = original["order_id"].astype(str)
    r = refunds_raw.copy()
    r["original_order_id"] = r["order_id"].astype(str).str.replace(r"-R$", "", regex=True)
    r = r.merge(
        original.rename(columns={"created_at_ist": "original_order_timestamp"}),
        on="original_order_id", how="left"
    )
    r = r[r["original_order_timestamp"].notna()].copy()
    r = r[r["original_order_timestamp"] >= LAUNCH_DATE].copy()
    r["period"] = np.where(r["original_order_timestamp"].dt.hour.isin(NIGHT_HOURS), "Night", "Day")
    base = delivered.copy()
    base["period"] = np.where(base["created_at_ist"].dt.hour.isin(NIGHT_HOURS), "Night", "Day")
    base_summary = base.groupby("period")["gmv"].sum().to_dict()
    refund_summary = r.groupby("period").agg(
        Refund_orders=("original_order_id", "count"),
        Refund_GMV=("gmv", "sum"),
    ).reset_index()
    refund_summary["Refund_GMV_abs"] = refund_summary["Refund_GMV"].abs()
    refund_summary["Original_order_GMV"] = refund_summary["period"].map(base_summary)
    refund_summary["Refund_GMV_rate_%"] = (
        refund_summary["Refund_GMV_abs"] / refund_summary["Original_order_GMV"] * 100
    )
    a, b = st.columns(2)
    for period, col in [("Night", a), ("Day", b)]:
        row = refund_summary[refund_summary["period"] == period]
        if not row.empty:
            col.metric(f"{period} refund GMV rate", pct(row.iloc[0]["Refund_GMV_rate_%"]))
            col.metric(f"{period} refund orders", f"{int(row.iloc[0]['Refund_orders']):,}")
    st.dataframe(refund_summary, use_container_width=True, hide_index=True)
    fig = px.bar(refund_summary, x="period", y="Refund_orders", color="period",
                 color_discrete_sequence=["#8b5cf6", "#2dd4bf"],
                 labels={"period": "Original order period", "Refund_orders": "Refund orders"})
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Refund event IDs are matched to original order IDs by removing the '-R' suffix. Refund timing is not used to classify Night vs Day.")

# ------------------------- METHODOLOGY -------------------------

elif section == "Methodology & Caveats":
    st.markdown('<div class="section-label">TRANSPARENCY & AI JUDGMENT</div>', unsafe_allow_html=True)
    st.header("Definitions, assumptions & limitations")
    st.subheader("Core definitions")
    definitions = pd.DataFrame([
        ["Night window", "00:00–03:59 IST"],
        ["Launch date", "28 September 2026, 00:00 IST"],
        ["Net revenue", "22% × (GMV − discount) + delivery fee"],
        ["Variable contribution", "Net revenue − rider cost − packaging cost"],
        ["Total night contribution", "Variable contribution − allocated fixed night-store costs"],
        ["On-time delivery", "delivered_minutes ≤ promised_minutes"],
        ["Experiment approach", "Intention-to-Treat; all assigned users remain in denominator, including zero-order users"],
        ["Refund classification", "Based on original order timestamp, not refund event timestamp"],
    ], columns=["Term", "Definition"])
    st.table(definitions)

    st.subheader("Important caveats")
    st.markdown("""
    - The experiment assignment file contains the date `2026-09-28` without an explicit time. The analysis converts this date-only value from UTC to IST, yielding 05:30 IST. This is a parsing/timezone assumption, not a source-confirmed assignment time.
    - The final weekly experiment observation (Week 8) is incomplete at the data endpoint.
    - Weekly significance checks were unadjusted for multiple comparisons.
    - A declining weekly treatment lift may be consistent with a novelty effect, but does not prove one.
    - The experiment's treatment/control variable contribution comparison excludes fixed night-store costs.
    - Pre-aggregated city contribution tables use the validated fixed-cost allocation, including zero-order store-nights.
    """)
    st.subheader("Business recommendation")
    st.markdown(
        '<div class="insight"><b>Recommendation:</b> Avoid blanket free delivery at night. '
        'Prioritize improving contribution in the weakest cities, test targeted promotions with contribution '
        'guardrails, and review store-night coverage against demand before expanding.</div>',
        unsafe_allow_html=True,
    )

# ------------------------- FOOTER -------------------------

st.divider()
st.caption(
    "ZIPTTO NIGHT OWL · India AI Open Round 2 · All monetary values in INR · "
    "Analysis window begins 28 Sep 2026 · Dashboard figures are based on the supplied project datasets."
)

