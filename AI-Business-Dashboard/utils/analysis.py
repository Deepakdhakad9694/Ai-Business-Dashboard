"""
utils/analysis.py
-----------------
Core data analysis functions for the AI Business Analytics Dashboard.
Handles column detection, KPI computation, aggregations, and insight generation.
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# 1. Column Detection
# ---------------------------------------------------------------------------

def detect_columns(df: pd.DataFrame) -> dict:
    """
    Auto-detect relevant business columns from a DataFrame using fuzzy
    keyword matching (case-insensitive).

    Args:
        df (pd.DataFrame): The uploaded sales DataFrame.

    Returns:
        dict: Mapping of semantic role → actual column name.
              e.g. {"sales": "Sales", "profit": "Profit", "date": "Order Date", ...}
    """
    col_map = {}
    columns_lower = {col.lower().replace(" ", "_"): col for col in df.columns}

    # Keywords for each semantic role
    keywords = {
        "sales":    ["sales", "revenue", "total_sales", "amount", "gmv", "income", "turnover"],
        "profit":   ["profit", "net_profit", "earnings", "gain", "margin", "net_income"],
        "date":     ["date", "order_date", "ship_date", "purchase_date", "transaction_date", "created_at", "time"],
        "category": ["category", "cat", "segment", "department", "type", "group", "division"],
        "product":  ["product", "item", "sku", "product_name", "description", "title", "name"],
        "quantity": ["quantity", "qty", "units", "count", "volume", "pieces", "no_of_items"],
    }

    for role, kws in keywords.items():
        for col_key, original_col in columns_lower.items():
            for kw in kws:
                if kw in col_key:
                    col_map[role] = original_col
                    break
            if role in col_map:
                break

    return col_map


# ---------------------------------------------------------------------------
# 2. KPI Computation
# ---------------------------------------------------------------------------

def compute_kpis(df: pd.DataFrame, col_map: dict) -> dict:
    """
    Compute high-level Key Performance Indicators from the filtered DataFrame.

    Args:
        df (pd.DataFrame): The (possibly filtered) sales DataFrame.
        col_map (dict): Column mapping returned by detect_columns().

    Returns:
        dict: KPI values — total_sales, total_profit, avg_sales,
              total_orders, profit_margin_pct.
    """
    kpis = {
        "total_sales": 0.0,
        "total_profit": 0.0,
        "avg_sales": 0.0,
        "total_orders": len(df),
        "profit_margin_pct": 0.0,
    }

    if "sales" in col_map:
        sales_col = col_map["sales"]
        kpis["total_sales"] = pd.to_numeric(df[sales_col], errors="coerce").sum()
        kpis["avg_sales"] = pd.to_numeric(df[sales_col], errors="coerce").mean()

    if "profit" in col_map:
        profit_col = col_map["profit"]
        kpis["total_profit"] = pd.to_numeric(df[profit_col], errors="coerce").sum()

    # Profit margin %
    if kpis["total_sales"] > 0:
        kpis["profit_margin_pct"] = (kpis["total_profit"] / kpis["total_sales"]) * 100

    return kpis


# ---------------------------------------------------------------------------
# 3. Monthly Revenue
# ---------------------------------------------------------------------------

def get_monthly_revenue(df: pd.DataFrame, col_map: dict) -> pd.DataFrame:
    """
    Group the DataFrame by month-year and sum the sales column.

    Args:
        df (pd.DataFrame): The sales DataFrame.
        col_map (dict): Column mapping from detect_columns().

    Returns:
        pd.DataFrame: Sorted DataFrame with columns ["Month", "Sales"].
                      Returns empty DataFrame if required columns are missing.
    """
    if "date" not in col_map or "sales" not in col_map:
        return pd.DataFrame(columns=["Month", "Sales"])

    date_col = col_map["date"]
    sales_col = col_map["sales"]

    temp = df.copy()
    temp[date_col] = pd.to_datetime(temp[date_col], errors="coerce")
    temp = temp.dropna(subset=[date_col])
    temp["Month"] = temp[date_col].dt.to_period("M")

    monthly = (
        temp.groupby("Month")[sales_col]
        .sum()
        .reset_index()
        .rename(columns={sales_col: "Sales"})
    )
    monthly = monthly.sort_values("Month")
    monthly["Month"] = monthly["Month"].astype(str)
    return monthly


# ---------------------------------------------------------------------------
# 4. Top Products
# ---------------------------------------------------------------------------

def get_top_products(df: pd.DataFrame, col_map: dict, n: int = 5) -> pd.DataFrame:
    """
    Return the top N products by total sales.

    Args:
        df (pd.DataFrame): The sales DataFrame.
        col_map (dict): Column mapping from detect_columns().
        n (int): Number of top products to return. Default is 5.

    Returns:
        pd.DataFrame: DataFrame with columns ["Product", "Sales"].
                      Returns empty DataFrame if required columns are missing.
    """
    if "product" not in col_map or "sales" not in col_map:
        return pd.DataFrame(columns=["Product", "Sales"])

    product_col = col_map["product"]
    sales_col = col_map["sales"]

    top = (
        df.groupby(product_col)[sales_col]
        .sum()
        .reset_index()
        .rename(columns={product_col: "Product", sales_col: "Sales"})
        .sort_values("Sales", ascending=False)
        .head(n)
    )
    return top


# ---------------------------------------------------------------------------
# 5. Category Revenue
# ---------------------------------------------------------------------------

def get_category_revenue(df: pd.DataFrame, col_map: dict) -> pd.DataFrame:
    """
    Group by the category column and sum sales for each category.

    Args:
        df (pd.DataFrame): The sales DataFrame.
        col_map (dict): Column mapping from detect_columns().

    Returns:
        pd.DataFrame: Sorted DataFrame with columns ["Category", "Sales"].
                      Returns empty DataFrame if required columns are missing.
    """
    if "category" not in col_map or "sales" not in col_map:
        return pd.DataFrame(columns=["Category", "Sales"])

    category_col = col_map["category"]
    sales_col = col_map["sales"]

    cat_rev = (
        df.groupby(category_col)[sales_col]
        .sum()
        .reset_index()
        .rename(columns={category_col: "Category", sales_col: "Sales"})
        .sort_values("Sales", ascending=False)
    )
    return cat_rev


# ---------------------------------------------------------------------------
# 6. Worst Month
# ---------------------------------------------------------------------------

def get_worst_month(df: pd.DataFrame, col_map: dict) -> str:
    """
    Find the month-year string with the lowest total sales.

    Args:
        df (pd.DataFrame): The sales DataFrame.
        col_map (dict): Column mapping from detect_columns().

    Returns:
        str: Month-year string (e.g. "2023-01") or "N/A" if unavailable.
    """
    monthly = get_monthly_revenue(df, col_map)
    if monthly.empty:
        return "N/A"
    idx = monthly["Sales"].idxmin()
    return str(monthly.loc[idx, "Month"])


# ---------------------------------------------------------------------------
# 7. Best Month
# ---------------------------------------------------------------------------

def get_best_month(df: pd.DataFrame, col_map: dict) -> str:
    """
    Find the month-year string with the highest total sales.

    Args:
        df (pd.DataFrame): The sales DataFrame.
        col_map (dict): Column mapping from detect_columns().

    Returns:
        str: Month-year string (e.g. "2023-12") or "N/A" if unavailable.
    """
    monthly = get_monthly_revenue(df, col_map)
    if monthly.empty:
        return "N/A"
    idx = monthly["Sales"].idxmax()
    return str(monthly.loc[idx, "Month"])


# ---------------------------------------------------------------------------
# 8. Smart Insight Generation
# ---------------------------------------------------------------------------

def generate_insights(df: pd.DataFrame, col_map: dict) -> list:
    """
    Auto-generate a list of at least 7 human-readable business insight strings
    derived from the data. Missing columns are handled gracefully — the related
    insight is simply skipped.

    Args:
        df (pd.DataFrame): The (possibly filtered) sales DataFrame.
        col_map (dict): Column mapping from detect_columns().

    Returns:
        list[str]: A list of insight strings with relevant emojis.
    """
    insights = []
    monthly = get_monthly_revenue(df, col_map)

    # --- Best month ---
    if not monthly.empty:
        best_idx = monthly["Sales"].idxmax()
        best_month = monthly.loc[best_idx, "Month"]
        best_val = monthly.loc[best_idx, "Sales"]
        insights.append(
            f"📈 **{best_month}** was the best month with ₹{best_val:,.2f} in sales."
        )

    # --- Worst month ---
    if not monthly.empty:
        worst_idx = monthly["Sales"].idxmin()
        worst_month = monthly.loc[worst_idx, "Month"]
        worst_val = monthly.loc[worst_idx, "Sales"]
        insights.append(
            f"📉 **{worst_month}** was the worst month with ₹{worst_val:,.2f} in sales."
        )

    # --- Top-selling product ---
    top_products = get_top_products(df, col_map, n=5)
    if not top_products.empty:
        top_product = top_products.iloc[0]["Product"]
        top_product_sales = top_products.iloc[0]["Sales"]
        insights.append(
            f"🏆 **{top_product}** was the top-selling product with ₹{top_product_sales:,.2f} in sales."
        )

    # --- Top category ---
    cat_rev = get_category_revenue(df, col_map)
    if not cat_rev.empty:
        top_category = cat_rev.iloc[0]["Category"]
        top_cat_sales = cat_rev.iloc[0]["Sales"]
        insights.append(
            f"📦 **{top_category}** generated the highest category revenue of ₹{top_cat_sales:,.2f}."
        )

    # --- Profit margin ---
    kpis = compute_kpis(df, col_map)
    if "profit" in col_map and kpis["total_sales"] > 0:
        insights.append(
            f"💰 Average profit margin stands at **{kpis['profit_margin_pct']:.2f}%**."
        )

    # --- Total orders ---
    insights.append(
        f"🔢 A total of **{kpis['total_orders']:,}** orders were processed."
    )

    # --- Top 3 products revenue share ---
    if not top_products.empty and kpis["total_sales"] > 0:
        top3_sales = top_products.head(3)["Sales"].sum()
        top3_pct = (top3_sales / kpis["total_sales"]) * 100
        insights.append(
            f"📊 Top 3 products contributed **{top3_pct:.1f}%** of total revenue."
        )

    # --- Average order value ---
    if kpis["total_orders"] > 0 and kpis["total_sales"] > 0:
        avg_order = kpis["total_sales"] / kpis["total_orders"]
        insights.append(
            f"🛒 The average order value is **₹{avg_order:,.2f}**."
        )

    # --- Sales growth (last month vs second-to-last) ---
    if len(monthly) >= 2:
        last_sales = monthly.iloc[-1]["Sales"]
        prev_sales = monthly.iloc[-2]["Sales"]
        if prev_sales > 0:
            growth = ((last_sales - prev_sales) / prev_sales) * 100
            direction = "grew" if growth >= 0 else "declined"
            insights.append(
                f"📆 Sales **{direction} by {abs(growth):.1f}%** in the most recent month compared to the previous month."
            )

    # --- Number of unique products ---
    if "product" in col_map:
        num_products = df[col_map["product"]].nunique()
        insights.append(
            f"🗂️ The dataset contains **{num_products}** unique products."
        )

    return insights
