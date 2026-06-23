"""
Rossmann Store Sales — Business Intelligence Dashboard
--------------------------------------------------------
A Streamlit app for exploring store performance, customer traffic,
and promotion effectiveness across the Rossmann store network.

Run with:
    streamlit run business_dashboard.py
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# --------------------------------------------------------------------------
# Path setup
# --------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

DATA_DIR = ROOT_DIR / "rossmann-store-sales"
# --------------------------------------------------------------------------
# Page configuration & global style
# --------------------------------------------------------------------------
st.set_page_config(
    page_title="Store Sales | Business Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["axes.edgecolor"] = "#444444"
plt.rcParams["font.size"] = 11

CUSTOM_CSS = """
<style>
    .main { background-color: #f7f9fb; }

    h1, h2, h3 { font-family: 'Segoe UI', sans-serif; color: #1c2b4a; }

    /* KPI cards */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e3e7ee;
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    div[data-testid="stMetricLabel"] { font-weight: 600; color: #5b6b82; }

    /* Section divider spacing */
    hr { margin: 1.6rem 0; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e3e7ee;
    }

    .section-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1c2b4a;
        margin-top: 0.6rem;
        margin-bottom: 0.2rem;
    }
    .section-caption {
        color: #6b7686;
        font-size: 0.92rem;
        margin-bottom: 0.8rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data loading (cached so the app doesn't re-read CSVs on every interaction)
# --------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading store data…")
def load_data():
    sales_path = DATA_DIR / "train.csv"
    store_path = DATA_DIR / "store.csv"

    if not sales_path.exists() or not store_path.exists():
        return None, None

    df = pd.read_csv(sales_path)

    df.columns = (
    df.columns
      .str.replace('"', '', regex=False)
      .str.replace('(', '', regex=False)
      .str.replace(')', '', regex=False)
      .str.strip()
    )

    store = pd.read_csv(store_path)

    # The raw CSV stores Date as text — convert once, here, so every
    # downstream .dt accessor call works without re-parsing.
    df["Date"] = pd.to_datetime(df["Date"])
    # df = df.dropna(subset=["Date"])
    df["Month"] = df["Date"].dt.month
    df["Year"] = df["Date"].dt.year
    df["MonthName"] = df["Date"].dt.strftime("%b")

    return df, store


df, store = load_data()

if df is None:
    st.error(
        f"Could not find the source data files in `{DATA_DIR}`. "
        "Make sure `new_df_to_train.csv` and `store.csv` are present in that folder."
    )
    st.stop()


# --------------------------------------------------------------------------
# Sidebar — filters
# --------------------------------------------------------------------------
st.sidebar.markdown("## 🏬 Filters")

store_options = sorted(df["Store"].unique().tolist())
selected_stores = st.sidebar.multiselect(
    "Store(s)", options=store_options, default=[],
    help="Leave empty to include all stores."
)

promo_filter = st.sidebar.radio(
    "Promotion status", options=["All", "Promo only", "No promo"], index=0
)

date_min, date_max = df["Date"].min(), df["Date"].max()
date_range = st.sidebar.date_input(
    "Date range",
    value=(date_min.date(), date_max.date()),
    min_value=date_min.date(),
    max_value=date_max.date(),
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Data source: Rossmann Store Sales · "
    f"{len(df):,} rows · {df['Store'].nunique():,} stores"
)

# Apply filters
filtered = df.copy()
if selected_stores:
    filtered = filtered[filtered["Store"].isin(selected_stores)]
if promo_filter == "Promo only":
    filtered = filtered[filtered["Promo"] == 1]
elif promo_filter == "No promo":
    filtered = filtered[filtered["Promo"] == 0]
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    filtered = filtered[(filtered["Date"] >= start_date) & (filtered["Date"] <= end_date)]

if filtered.empty:
    st.warning("No data matches the current filters. Try widening your selection.")
    st.stop()


# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------
st.title("📊 Rossmann Store Sales — Business Dashboard")
st.caption(
    "Store performance, customer traffic, and promotion effectiveness, "
    "updated live from filtered selections."
)

# --------------------------------------------------------------------------
# KPI row
# --------------------------------------------------------------------------
total_sales = filtered["Sales"].sum()
total_customers = filtered["Customers"].sum()
avg_basket = total_sales / total_customers if total_customers else 0
active_stores = filtered["Store"].nunique()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"€{total_sales:,.0f}")
k2.metric("Total Customers", f"{total_customers:,.0f}")
k3.metric("Avg. Revenue / Customer", f"€{avg_basket:,.2f}")
k4.metric("Stores in View", f"{active_stores:,}")

st.markdown("---")


# --------------------------------------------------------------------------
# Helper: every chart gets its own figure so plots never bleed together
# --------------------------------------------------------------------------
def new_fig(figsize=(7, 4.2)):
    fig, ax = plt.subplots(figsize=figsize)
    return fig, ax


# --------------------------------------------------------------------------
# Section 1 — Store performance
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">Store Performance</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-caption">Which stores draw the most traffic, '
    'and which convert that traffic into the most revenue per customer?</div>',
    unsafe_allow_html=True,
)

c1, c2 = st.columns(2)

with c1:
    st.subheader("Top 10 Stores by Avg. Customers")
    avg_cust_store = (
        filtered.groupby("Store")["Customers"]
        .mean()
        .reset_index()
        .sort_values("Customers", ascending=False)
        .head(10)
    )
    fig, ax = new_fig()
    sns.barplot(data=avg_cust_store, x="Store", y="Customers", order=avg_cust_store["Store"].astype(str), ax=ax, color="#3b6ea5")
    ax.set_xlabel("Store Number")
    ax.set_ylabel("Avg. Customers per Day")
    ax.set_xticklabels(avg_cust_store["Store"].astype(str))
    st.pyplot(fig)
    plt.close(fig)

with c2:
    st.subheader("Top 10 Stores by Revenue per Customer")
    rev_per_cust = (
        filtered.groupby("Store")
        .agg(total_sale=("Sales", "sum"), total_cust=("Customers", "sum"))
        .reset_index()
    )
    rev_per_cust = rev_per_cust[rev_per_cust["total_cust"] > 0]
    rev_per_cust["rev_per_cust"] = rev_per_cust["total_sale"] / rev_per_cust["total_cust"]
    rev_per_cust = rev_per_cust.sort_values("rev_per_cust", ascending=False).head(10)

    fig, ax = new_fig()
    sns.barplot(data=rev_per_cust, x="Store", y="rev_per_cust", order=rev_per_cust["Store"].astype(str), ax=ax, color="#5a8f69")
    ax.set_xlabel("Store Number")
    ax.set_ylabel("Avg. Revenue per Customer (€)")
    ax.set_xticklabels(rev_per_cust["Store"].astype(str))
    st.pyplot(fig)
    plt.close(fig)

st.markdown("---")

# --------------------------------------------------------------------------
# Section 2 — Seasonality
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">Seasonality &amp; Traffic Trends</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-caption">How does customer traffic and revenue move across the calendar year?</div>',
    unsafe_allow_html=True,
)

c3, c4 = st.columns(2)

with c3:
    st.subheader("Monthly Customers vs. Sales")
    monthly = (
        filtered.groupby("Month")
        .agg(Customers=("Customers", "sum"), Sales=("Sales", "sum"))
        .reset_index()
        .sort_values("Month")
    )
    fig, ax = new_fig()
    sns.barplot(data=monthly, x="Month", y="Customers", ax=ax, color="#3b6ea5")
    ax2 = ax.twinx()
    sns.lineplot(data=monthly, x="Month", y="Sales", ax=ax2, color="#d97b29", marker="o", linewidth=2)
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Customers", color="#3b6ea5")
    ax2.set_ylabel("Total Sales (€)", color="#d97b29")
    ax.set_title("Bars = Customers · Line = Sales")
    st.pyplot(fig)
    plt.close(fig)

with c4:
    st.subheader("Monthly Sales Trend")
    month_trend = filtered.groupby("Month")["Sales"].sum().reset_index().sort_values("Month")
    fig, ax = new_fig()
    sns.lineplot(data=month_trend, x="Month", y="Sales", marker="o", ax=ax, color="#3b6ea5", linewidth=2.2)
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Sales (€)")
    ax.set_xticks(range(1, 13))
    st.pyplot(fig)
    plt.close(fig)

st.markdown("---")

# --------------------------------------------------------------------------
# Section 3 — Promotion effectiveness
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">Promotion Effectiveness</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-caption">Do promotions actually move the needle on traffic and revenue, '
    'and does that effect hold across store types, assortments, and competition density?</div>',
    unsafe_allow_html=True,
)

promo_avg = filtered.loc[filtered["Promo"] == 1, "Sales"].mean()
non_promo_avg = filtered.loc[filtered["Promo"] == 0, "Sales"].mean()
lift = ((promo_avg - non_promo_avg) / non_promo_avg) * 100 if non_promo_avg else np.nan

lc1, lc2, lc3 = st.columns(3)
lc1.metric("Avg. Sales — Promo", f"€{promo_avg:,.0f}" if pd.notna(promo_avg) else "—")
lc2.metric("Avg. Sales — No Promo", f"€{non_promo_avg:,.0f}" if pd.notna(non_promo_avg) else "—")
lc3.metric("Sales Lift from Promotion", f"{lift:,.1f}%" if pd.notna(lift) else "—")

c5, c6 = st.columns(2)

with c5:
    st.subheader("Avg. Customers: Promo vs. No Promo")
    promo_impact = filtered.groupby("Promo")["Customers"].mean().reset_index()
    promo_impact["Promo"] = promo_impact["Promo"].map({0: "No Promo", 1: "Promo"})
    fig, ax = new_fig()
    sns.barplot(data=promo_impact, x="Promo", y="Customers", ax=ax, palette=["#9aa5b1", "#3b6ea5"])
    ax.set_xlabel("")
    ax.set_ylabel("Avg. Customers")
    st.pyplot(fig)
    plt.close(fig)

# Merge with store metadata for the remaining breakdowns.
# Rossmann's store.csv shares the "Store" key with the sales data —
# this must be specified explicitly so the join doesn't guess.
if "Store" in store.columns:
    merge_df = filtered.merge(store, how="left", on="Store")
else:
    merge_df = filtered.copy()
    st.warning("`store.csv` has no `Store` column — skipping store-attribute breakdowns.")

with c6:
    if "StoreType" in merge_df.columns:
        st.subheader("Avg. Sales by Store Type: Promo vs. No Promo")
        promo_store_type = (
            merge_df.groupby(["StoreType", "Promo"])["Sales"].mean().reset_index()
        )
        promo_store_type["Promo"] = promo_store_type["Promo"].map({0: "No Promo", 1: "Promo"})
        fig, ax = new_fig()
        sns.barplot(data=promo_store_type, x="StoreType", y="Sales", hue="Promo", ax=ax, palette=["#9aa5b1", "#3b6ea5"])
        ax.set_xlabel("Store Type")
        ax.set_ylabel("Avg. Sales (€)")
        st.pyplot(fig)
        plt.close(fig)

if "CompetitionDistance" in merge_df.columns:
    st.subheader("Promotion Effectiveness by Competition Distance")
    merge_df["Competition_bucket"] = pd.cut(
        merge_df["CompetitionDistance"],
        bins=[0, 1000, 5000, 10000, 200000],
        labels=["Near", "Medium", "Far", "Very Far"],
    )
    competition_promo = (
        merge_df.groupby(["Competition_bucket", "Promo"], observed=True)["Sales"]
        .mean()
        .reset_index()
    )
    competition_promo["Promo"] = competition_promo["Promo"].map({0: "No Promo", 1: "Promo"})

    fig, ax = new_fig(figsize=(9, 4.2))
    sns.barplot(
        data=competition_promo, x="Competition_bucket", y="Sales", hue="Promo",
        ax=ax, palette=["#9aa5b1", "#3b6ea5"],
    )
    ax.set_xlabel("Distance to Nearest Competitor")
    ax.set_ylabel("Avg. Sales (€)")
    st.pyplot(fig)
    plt.close(fig)
    # Note: a pie chart isn't a meaningful way to compare promo vs. non-promo
    # sales across competition buckets — a grouped bar (above) communicates
    # the comparison far more clearly, so the pie chart from the original
    # version has been dropped rather than patched.

if "Assortment" in merge_df.columns:
    st.subheader("Promotion Effectiveness by Assortment Type")
    assortment_promo = (
        merge_df.groupby(["Assortment", "Promo"])["Sales"].mean().reset_index()
    )
    assortment_promo["Promo"] = assortment_promo["Promo"].map({0: "No Promo", 1: "Promo"})
    fig, ax = new_fig(figsize=(8, 4.2))
    sns.barplot(
        data=assortment_promo, x="Assortment", y="Sales", hue="Promo",
        ax=ax, palette=["#9aa5b1", "#3b6ea5"],
    )
    ax.set_xlabel("Assortment Type")
    ax.set_ylabel("Avg. Sales (€)")
    st.pyplot(fig)
    plt.close(fig)

st.markdown("---")

# --------------------------------------------------------------------------
# Section 4 — Raw data sample
# --------------------------------------------------------------------------
st.markdown('<div class="section-title">Sample of Underlying Data</div>', unsafe_allow_html=True)
st.dataframe(filtered.sample(min(10, len(filtered))), use_container_width=True)