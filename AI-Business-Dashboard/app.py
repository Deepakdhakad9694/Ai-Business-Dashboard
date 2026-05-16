"""
app.py
------
AI Business Analytics Dashboard — Simple Version
"""
import io
import streamlit as st
import pandas as pd

from utils.analysis import (
    detect_columns,
    compute_kpis,
    get_monthly_revenue,
    get_top_products,
    get_category_revenue,
    generate_insights,
)
from utils.charts import (
    plot_sales_trend,
    plot_monthly_revenue,
    plot_category_breakdown,
    plot_top_products,
    plot_profit_margin,
)

st.set_page_config(
    page_title="Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

@st.cache_data
def load_data(file) -> pd.DataFrame:
    return pd.read_csv(file)

st.title("📊 AI Business Analytics Dashboard")
st.write("Upload your sales CSV and get instant insights.")

uploaded_file = st.file_uploader("Upload CSV", type=["csv"])

if uploaded_file is None:
    st.info("Please upload a CSV file to begin. Example: Superstore Sales, Amazon Sales.")
    st.stop()

df_raw = load_data(uploaded_file)
col_map = detect_columns(df_raw)

st.sidebar.header("Filters")
df_filtered = df_raw.copy()

if "date" in col_map:
    date_col = col_map["date"]
    df_filtered[date_col] = pd.to_datetime(df_filtered[date_col], errors="coerce")
    df_filtered = df_filtered.dropna(subset=[date_col])
    mn, mx = df_filtered[date_col].min().date(), df_filtered[date_col].max().date()
    dr = st.sidebar.date_input("Date Range", value=(mn, mx), min_value=mn, max_value=mx)
    if isinstance(dr, (list, tuple)) and len(dr) == 2:
        s, e = dr
        df_filtered = df_filtered[
            (df_filtered[date_col].dt.date >= s) &
            (df_filtered[date_col].dt.date <= e)
        ]

if "category" in col_map:
    cat_col = col_map["category"]
    all_cats = sorted(df_filtered[cat_col].dropna().unique().tolist())
    sel_cats = st.sidebar.multiselect("Category", options=all_cats, default=all_cats)
    if sel_cats:
        df_filtered = df_filtered[df_filtered[cat_col].isin(sel_cats)]

if st.sidebar.button("Reset Filters"):
    st.cache_data.clear()
    st.rerun()

st.subheader("Key Performance Indicators")
kpis = compute_kpis(df_filtered, col_map)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"${kpis['total_sales']:,.2f}")
k2.metric("Total Profit", f"${kpis['total_profit']:,.2f}")
k3.metric("Avg Order Value", f"${kpis['avg_sales']:,.2f}")
k4.metric("Total Orders", f"{kpis['total_orders']:,}")

st.subheader("Charts")
monthly_df = get_monthly_revenue(df_filtered, col_map)
category_df = get_category_revenue(df_filtered, col_map)

c1, c2 = st.columns(2)
with c1:
    st.pyplot(plot_sales_trend(monthly_df))
with c2:
    st.pyplot(plot_category_breakdown(category_df))

st.subheader("Smart Insights")
insights = generate_insights(df_filtered, col_map)
if not insights:
    st.warning("Not enough data to generate insights.")
else:
    for insight in insights:
        st.write(f"- {insight}")

st.subheader("More Charts")
products_df = get_top_products(df_filtered, col_map, n=5)
c3, c4 = st.columns(2)
with c3:
    st.pyplot(plot_top_products(products_df))
with c4:
    st.pyplot(plot_profit_margin(df_filtered, col_map))
