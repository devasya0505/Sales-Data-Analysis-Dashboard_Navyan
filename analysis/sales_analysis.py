"""
Sales Data Analysis & Visualization
=====================================
Analyzes the cleaned sales dataset to extract key metrics, trends,
and business insights. Generates publication-quality visualizations.

Key Metrics:
- Total Sales, Profit, Orders, Avg Order Value
- Top performing products, categories, regions
- Monthly/yearly trends and seasonal patterns
- Profit margin analysis

Author: Devasya Patel
Project: Sales Data Analysis Dashboard
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import json

# ─── Configuration ──────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CLEAN_PATH = os.path.join(BASE_DIR, "data", "cleaned", "sales_data_cleaned.csv")
CHARTS_DIR = os.path.join(os.path.dirname(__file__), "charts")
DASHBOARD_DATA_DIR = os.path.join(BASE_DIR, "dashboard", "data")
POWERBI_DIR = os.path.join(BASE_DIR, "powerbi")

# Chart style configuration
COLORS = {
    "primary":    "#6366f1",  # Indigo
    "secondary":  "#8b5cf6",  # Purple
    "accent":     "#06b6d4",  # Cyan
    "success":    "#10b981",  # Emerald
    "warning":    "#f59e0b",  # Amber
    "danger":     "#ef4444",  # Red
    "bg_dark":    "#0f172a",  # Slate 900
    "bg_card":    "#1e293b",  # Slate 800
    "text":       "#f8fafc",  # Slate 50
    "text_muted": "#94a3b8",  # Slate 400
}

CATEGORY_COLORS = {
    "Technology":      "#06b6d4",
    "Office Supplies": "#8b5cf6",
    "Furniture":       "#f59e0b",
}

REGION_COLORS = {
    "West":    "#06b6d4",
    "East":    "#8b5cf6",
    "Central": "#10b981",
    "South":   "#f59e0b",
}

# Set global matplotlib style
plt.rcParams.update({
    'figure.facecolor': COLORS['bg_dark'],
    'axes.facecolor': COLORS['bg_card'],
    'axes.edgecolor': COLORS['text_muted'],
    'axes.labelcolor': COLORS['text'],
    'text.color': COLORS['text'],
    'xtick.color': COLORS['text_muted'],
    'ytick.color': COLORS['text_muted'],
    'grid.color': '#334155',
    'grid.alpha': 0.5,
    'font.family': 'sans-serif',
    'font.size': 11,
})


def load_data():
    """Load and prepare the cleaned dataset."""
    df = pd.read_csv(CLEAN_PATH, parse_dates=["Order Date", "Ship Date"])
    # Add derived columns
    df["Month"] = df["Order Date"].dt.month
    df["Year"] = df["Order Date"].dt.year
    df["Quarter"] = df["Order Date"].dt.quarter
    df["Year-Month"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Month Name"] = df["Order Date"].dt.strftime("%b")
    df["Profit Margin %"] = (df["Profit"] / df["Sales"] * 100).round(2)
    return df


def print_key_metrics(df):
    """Print overall business KPIs."""
    print("=" * 60)
    print("  KEY BUSINESS METRICS")
    print("=" * 60)

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    total_orders = df["Order ID"].nunique()
    total_quantity = df["Quantity"].sum()
    avg_order_value = total_sales / total_orders
    profit_margin = (total_profit / total_sales) * 100

    print(f"\n  💰 Total Sales:         ${total_sales:>12,.2f}")
    print(f"  📈 Total Profit:        ${total_profit:>12,.2f}")
    print(f"  📦 Total Orders:        {total_orders:>12,}")
    print(f"  🔢 Total Items Sold:    {total_quantity:>12,}")
    print(f"  💵 Avg Order Value:     ${avg_order_value:>12,.2f}")
    print(f"  📊 Overall Profit Margin: {profit_margin:>10.1f}%")

    print(f"\n  By Category:")
    print("  " + "-" * 50)
    for cat in df["Category"].unique():
        cat_df = df[df["Category"] == cat]
        cat_sales = cat_df["Sales"].sum()
        cat_profit = cat_df["Profit"].sum()
        cat_margin = (cat_profit / cat_sales * 100) if cat_sales > 0 else 0
        print(f"    {cat:<20}  Sales: ${cat_sales:>10,.2f}  Profit: ${cat_profit:>10,.2f}  Margin: {cat_margin:.1f}%")

    print(f"\n  By Region:")
    print("  " + "-" * 50)
    for reg in ["West", "East", "Central", "South"]:
        reg_df = df[df["Region"] == reg]
        reg_sales = reg_df["Sales"].sum()
        reg_profit = reg_df["Profit"].sum()
        reg_orders = reg_df["Order ID"].nunique()
        print(f"    {reg:<10}  Sales: ${reg_sales:>10,.2f}  Profit: ${reg_profit:>10,.2f}  Orders: {reg_orders:>5,}")

    print()
    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "total_orders": total_orders,
        "avg_order_value": avg_order_value,
        "profit_margin": profit_margin
    }


def chart_sales_by_category(df):
    """Bar chart: Sales and Profit by Category & Sub-Category."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.suptitle("Sales & Profit by Category", fontsize=18, fontweight='bold', y=0.98)

    # Category summary
    cat_data = df.groupby("Category").agg({"Sales": "sum", "Profit": "sum"}).sort_values("Sales", ascending=True)
    bars = ax1.barh(cat_data.index, cat_data["Sales"], color=[CATEGORY_COLORS.get(c, COLORS['primary']) for c in cat_data.index],
                    height=0.5, edgecolor='none', alpha=0.9)
    ax1.set_title("Total Sales by Category", fontsize=14, pad=12)
    ax1.set_xlabel("Sales ($)")
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}K'))
    for bar, val in zip(bars, cat_data["Sales"]):
        ax1.text(bar.get_width() + cat_data["Sales"].max() * 0.02, bar.get_y() + bar.get_height()/2,
                f'${val:,.0f}', va='center', fontsize=11, color=COLORS['text'])

    # Sub-Category breakdown
    sub_data = df.groupby(["Category", "Sub-Category"]).agg({"Sales": "sum"}).reset_index()
    sub_data = sub_data.sort_values("Sales", ascending=True).tail(12)
    colors = [CATEGORY_COLORS.get(c, COLORS['primary']) for c in sub_data["Category"]]
    bars = ax2.barh(sub_data["Sub-Category"], sub_data["Sales"], color=colors, height=0.6, edgecolor='none', alpha=0.9)
    ax2.set_title("Top Sub-Categories by Sales", fontsize=14, pad=12)
    ax2.set_xlabel("Sales ($)")
    ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}K'))

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "01_sales_by_category.png"), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg_dark'])
    plt.close()
    print("  ✓ Chart 1: Sales by Category & Sub-Category")


def chart_monthly_trend(df):
    """Line chart: Monthly sales trend over time."""
    fig, ax = plt.subplots(figsize=(16, 7))

    monthly = df.groupby(["Year", "Month"]).agg({"Sales": "sum", "Profit": "sum"}).reset_index()
    monthly["Date"] = pd.to_datetime(monthly[["Year", "Month"]].assign(Day=1))
    monthly = monthly.sort_values("Date")

    ax.plot(monthly["Date"], monthly["Sales"], color=COLORS['accent'], linewidth=2.5,
            marker='o', markersize=4, label="Sales", zorder=3)
    ax.fill_between(monthly["Date"], monthly["Sales"], alpha=0.15, color=COLORS['accent'])

    ax.plot(monthly["Date"], monthly["Profit"], color=COLORS['success'], linewidth=2.5,
            marker='s', markersize=4, label="Profit", zorder=3)
    ax.fill_between(monthly["Date"], monthly["Profit"], alpha=0.15, color=COLORS['success'])

    ax.set_title("Monthly Sales & Profit Trend (2020–2023)", fontsize=18, fontweight='bold', pad=15)
    ax.set_xlabel("Date", fontsize=13)
    ax.set_ylabel("Amount ($)", fontsize=13)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}K'))
    ax.legend(fontsize=12, framealpha=0.3, edgecolor='none')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "02_monthly_sales_trend.png"), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg_dark'])
    plt.close()
    print("  ✓ Chart 2: Monthly Sales Trend")


def chart_region_breakdown(df):
    """Pie chart and bar chart: Sales by Region."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    fig.suptitle("Regional Performance", fontsize=18, fontweight='bold', y=0.98)

    region_data = df.groupby("Region").agg({"Sales": "sum", "Profit": "sum", "Order ID": "nunique"}).reset_index()
    region_data.columns = ["Region", "Sales", "Profit", "Orders"]
    region_data = region_data.sort_values("Sales", ascending=False)

    # Pie chart
    colors = [REGION_COLORS.get(r, COLORS['primary']) for r in region_data["Region"]]
    wedges, texts, autotexts = ax1.pie(
        region_data["Sales"], labels=region_data["Region"], autopct='%1.1f%%',
        colors=colors, startangle=90, pctdistance=0.80,
        wedgeprops=dict(width=0.45, edgecolor=COLORS['bg_dark'], linewidth=2)
    )
    for t in texts:
        t.set_fontsize(12)
        t.set_color(COLORS['text'])
    for t in autotexts:
        t.set_fontsize(11)
        t.set_color(COLORS['text'])
        t.set_fontweight('bold')
    ax1.set_title("Sales Distribution by Region", fontsize=14, pad=12)

    # Bar chart — profit by region
    bars = ax2.bar(region_data["Region"], region_data["Profit"], color=colors,
                   edgecolor='none', alpha=0.9, width=0.5)
    ax2.set_title("Profit by Region", fontsize=14, pad=12)
    ax2.set_ylabel("Profit ($)")
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}K'))
    for bar, val in zip(bars, region_data["Profit"]):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + region_data["Profit"].max() * 0.02,
                f'${val:,.0f}', ha='center', fontsize=11, color=COLORS['text'])

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "03_region_breakdown.png"), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg_dark'])
    plt.close()
    print("  ✓ Chart 3: Regional Performance")


def chart_top_products(df):
    """Horizontal bar chart: Top 10 products by profit."""
    fig, ax = plt.subplots(figsize=(14, 7))

    top_products = df.groupby("Product Name").agg({"Profit": "sum", "Sales": "sum", "Quantity": "sum"}).reset_index()
    top_products = top_products.sort_values("Profit", ascending=True).tail(10)

    colors = [COLORS['success'] if p > 0 else COLORS['danger'] for p in top_products["Profit"]]
    bars = ax.barh(top_products["Product Name"], top_products["Profit"], color=colors,
                   height=0.6, edgecolor='none', alpha=0.9)

    ax.set_title("Top 10 Products by Profit", fontsize=18, fontweight='bold', pad=15)
    ax.set_xlabel("Profit ($)", fontsize=13)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}K'))

    for bar, val in zip(bars, top_products["Profit"]):
        offset = top_products["Profit"].max() * 0.02
        ax.text(bar.get_width() + offset, bar.get_y() + bar.get_height()/2,
                f'${val:,.0f}', va='center', fontsize=10, color=COLORS['text'])

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "04_top_products_profit.png"), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg_dark'])
    plt.close()
    print("  ✓ Chart 4: Top 10 Products by Profit")


def chart_seasonal_heatmap(df):
    """Heatmap: Monthly sales pattern by year."""
    fig, ax = plt.subplots(figsize=(14, 6))

    pivot = df.pivot_table(values="Sales", index="Year", columns="Month", aggfunc="sum")
    pivot.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    sns.heatmap(pivot, annot=True, fmt=",.0f", cmap="YlOrRd",
                linewidths=1, linecolor=COLORS['bg_dark'],
                ax=ax, cbar_kws={'label': 'Sales ($)', 'shrink': 0.8})

    ax.set_title("Seasonal Sales Pattern (Monthly Sales by Year)", fontsize=18, fontweight='bold', pad=15)
    ax.set_ylabel("Year", fontsize=13)
    ax.set_xlabel("Month", fontsize=13)

    # Fix the heatmap text color
    for t in ax.texts:
        t.set_color('black')
        t.set_fontsize(9)

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "05_seasonal_heatmap.png"), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg_dark'])
    plt.close()
    print("  ✓ Chart 5: Seasonal Sales Heatmap")


def chart_yearly_growth(df):
    """Bar + Line chart: Yearly sales growth."""
    fig, ax1 = plt.subplots(figsize=(12, 7))

    yearly = df.groupby("Year").agg({"Sales": "sum", "Profit": "sum"}).reset_index()
    yearly["Growth %"] = yearly["Sales"].pct_change() * 100

    # Bar chart for sales
    bars = ax1.bar(yearly["Year"], yearly["Sales"], color=COLORS['primary'],
                   alpha=0.8, width=0.5, label="Sales", edgecolor='none')
    ax1.set_xlabel("Year", fontsize=13)
    ax1.set_ylabel("Total Sales ($)", fontsize=13, color=COLORS['primary'])
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x/1000:.0f}K'))

    for bar, val in zip(bars, yearly["Sales"]):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + yearly["Sales"].max() * 0.02,
                f'${val:,.0f}', ha='center', fontsize=11, color=COLORS['text'])

    # Line chart for growth %
    ax2 = ax1.twinx()
    growth_vals = yearly["Growth %"].fillna(0)
    ax2.plot(yearly["Year"], growth_vals, color=COLORS['accent'], linewidth=3,
             marker='D', markersize=10, label="YoY Growth %", zorder=5)
    ax2.set_ylabel("Year-over-Year Growth (%)", fontsize=13, color=COLORS['accent'])

    for x, y in zip(yearly["Year"], growth_vals):
        if y != 0:
            ax2.annotate(f'{y:.1f}%', (x, y), textcoords="offset points",
                        xytext=(0, 15), ha='center', fontsize=12, fontweight='bold',
                        color=COLORS['accent'])

    ax1.set_title("Yearly Sales & Growth Rate", fontsize=18, fontweight='bold', pad=15)

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=12,
               framealpha=0.3, edgecolor='none')

    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS_DIR, "06_yearly_growth.png"), dpi=150, bbox_inches='tight',
                facecolor=COLORS['bg_dark'])
    plt.close()
    print("  ✓ Chart 6: Yearly Sales Growth")


def export_dashboard_data(df):
    """Export pre-processed data as JSON for the web dashboard."""
    print("\n  Exporting data for web dashboard...")
    os.makedirs(DASHBOARD_DATA_DIR, exist_ok=True)

    # Convert dates to string for JSON serialization
    df_export = df.copy()
    df_export["Order Date"] = df_export["Order Date"].dt.strftime("%Y-%m-%d")
    df_export["Ship Date"] = df_export["Ship Date"].dt.strftime("%Y-%m-%d")

    # Full dataset as JSON
    records = df_export.to_dict(orient="records")
    with open(os.path.join(DASHBOARD_DATA_DIR, "dashboard_data.json"), "w") as f:
        json.dump(records, f)
    print(f"  ✓ dashboard_data.json ({len(records)} records)")

    # Summary statistics for quick loading
    summary = {
        "kpis": {
            "total_sales": round(df["Sales"].sum(), 2),
            "total_profit": round(df["Profit"].sum(), 2),
            "total_orders": int(df["Order ID"].nunique()),
            "total_items": int(df["Quantity"].sum()),
            "avg_order_value": round(df["Sales"].sum() / df["Order ID"].nunique(), 2),
            "profit_margin": round(df["Profit"].sum() / df["Sales"].sum() * 100, 1),
        },
        "categories": df["Category"].unique().tolist(),
        "regions": df["Region"].unique().tolist(),
        "years": sorted(df["Year"].unique().tolist()),
        "segments": df["Segment"].unique().tolist(),
    }
    with open(os.path.join(DASHBOARD_DATA_DIR, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(f"  ✓ summary.json")


def export_powerbi_data(df):
    """Export Power BI-ready CSV with calculated columns."""
    print("\n  Exporting Power BI-ready data...")
    os.makedirs(POWERBI_DIR, exist_ok=True)

    df_pb = df.copy()
    df_pb["Order Date"] = df_pb["Order Date"].dt.strftime("%Y-%m-%d")
    df_pb["Ship Date"] = df_pb["Ship Date"].dt.strftime("%Y-%m-%d")
    df_pb["Month Name"] = df_pb["Month"].map({
        1: "January", 2: "February", 3: "March", 4: "April",
        5: "May", 6: "June", 7: "July", 8: "August",
        9: "September", 10: "October", 11: "November", 12: "December"
    })
    df_pb["Quarter Label"] = "Q" + df_pb["Quarter"].astype(str)
    df_pb["Year-Quarter"] = df_pb["Year"].astype(str) + "-" + df_pb["Quarter Label"]

    # Reorder columns for Power BI
    col_order = [
        "Order ID", "Order Date", "Ship Date", "Ship Mode",
        "Customer ID", "Customer Name", "Segment",
        "Country", "City", "State", "Region",
        "Product ID", "Category", "Sub-Category", "Product Name",
        "Sales", "Quantity", "Discount", "Profit", "Profit Margin %",
        "Year", "Month", "Month Name", "Quarter", "Quarter Label", "Year-Quarter"
    ]
    df_pb = df_pb[[c for c in col_order if c in df_pb.columns]]
    df_pb.to_csv(os.path.join(POWERBI_DIR, "sales_data_powerbi.csv"), index=False)
    print(f"  ✓ sales_data_powerbi.csv ({len(df_pb)} rows, {len(df_pb.columns)} columns)")


def main():
    """Main analysis pipeline."""
    print("\n" + "=" * 60)
    print("  Sales Data Analysis & Visualization")
    print("=" * 60)

    # Load data
    print("\n  Loading cleaned dataset...")
    df = load_data()
    print(f"  ✓ Loaded {len(df)} rows\n")

    # Key metrics
    print_key_metrics(df)

    # Generate charts
    os.makedirs(CHARTS_DIR, exist_ok=True)
    print("\n" + "=" * 60)
    print("  GENERATING VISUALIZATIONS")
    print("=" * 60 + "\n")

    chart_sales_by_category(df)
    chart_monthly_trend(df)
    chart_region_breakdown(df)
    chart_top_products(df)
    chart_seasonal_heatmap(df)
    chart_yearly_growth(df)

    # Export for dashboard
    export_dashboard_data(df)

    # Export for Power BI
    export_powerbi_data(df)

    print("\n" + "=" * 60)
    print("  ✅ Analysis Complete!")
    print("=" * 60)
    print(f"  Charts saved to:         {CHARTS_DIR}")
    print(f"  Dashboard data saved to: {DASHBOARD_DATA_DIR}")
    print(f"  Power BI data saved to:  {POWERBI_DIR}")
    print()


if __name__ == "__main__":
    main()
