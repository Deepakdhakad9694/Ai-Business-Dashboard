"""
utils/charts.py
---------------
Simple Matplotlib charts
"""
import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("Agg")

def _empty(msg="No data available"):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.text(0.5, 0.5, msg, ha="center", va="center")
    plt.tight_layout()
    return fig

def plot_sales_trend(monthly_df: pd.DataFrame):
    if monthly_df is None or monthly_df.empty: return _empty()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(monthly_df["Month"].astype(str), monthly_df["Sales"])
    ax.set_title("Monthly Sales Trend")
    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig

def plot_category_breakdown(category_df: pd.DataFrame):
    if category_df is None or category_df.empty: return _empty()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.pie(category_df["Sales"], labels=category_df["Category"], autopct="%1.1f%%")
    ax.set_title("Revenue by Category")
    plt.tight_layout()
    return fig

def plot_monthly_revenue(monthly_df: pd.DataFrame):
    if monthly_df is None or monthly_df.empty: return _empty()
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(monthly_df["Month"].astype(str), monthly_df["Sales"], marker='o')
    ax.set_title("Monthly Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    return fig

def plot_top_products(products_df: pd.DataFrame):
    if products_df is None or products_df.empty: return _empty()
    fig, ax = plt.subplots(figsize=(8, 4))
    sorted_df = products_df.sort_values("Sales", ascending=True)
    ax.barh(sorted_df["Product"], sorted_df["Sales"])
    ax.set_title("Top Products")
    plt.tight_layout()
    return fig

def plot_profit_margin(df: pd.DataFrame, col_map: dict):
    if not {"category", "sales", "profit"}.issubset(col_map.keys()): return _empty("Profit/Category required")
    sc, pc, cc = col_map["sales"], col_map["profit"], col_map["category"]
    temp = df.copy()
    temp[sc] = pd.to_numeric(temp[sc], errors="coerce")
    temp[pc] = pd.to_numeric(temp[pc], errors="coerce")
    grouped = temp.groupby(cc)[[sc, pc]].sum().reset_index()
    grouped["Margin"] = (grouped[pc] / grouped[sc]) * 100
    grouped = grouped.dropna(subset=["Margin"]).sort_values("Margin")
    if grouped.empty: return _empty()
    
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(grouped[cc].astype(str), grouped["Margin"])
    ax.set_title("Profit Margin (%)")
    plt.tight_layout()
    return fig
