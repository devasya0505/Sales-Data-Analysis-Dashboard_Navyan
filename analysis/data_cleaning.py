"""
Data Cleaning Script — Sales Data
===================================
Loads the raw sales dataset, identifies and fixes data quality issues:
1. Explore dataset structure
2. Handle missing values
3. Remove duplicate rows
4. Fix inconsistent date formats
5. Clean text columns (whitespace, casing)
6. Validate data types
7. Export cleaned dataset

Author: Devasya Patel
Project: Sales Data Analysis Dashboard
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# ─── Paths ──────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "sales_data_raw.csv")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "cleaned")
CLEAN_PATH = os.path.join(CLEAN_DIR, "sales_data_cleaned.csv")


def explore_data(df):
    """Step 1: Explore and understand the dataset structure."""
    print("=" * 60)
    print("  STEP 1: Data Exploration")
    print("=" * 60)

    print(f"\n  Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\n  Columns & Data Types:")
    print("  " + "-" * 40)
    for col in df.columns:
        print(f"    {col:<20} {str(df[col].dtype):<12}  (nulls: {df[col].isnull().sum()})")

    print(f"\n  Missing Values Summary:")
    print("  " + "-" * 40)
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if len(missing) > 0:
        for col, count in missing.items():
            pct = (count / len(df)) * 100
            print(f"    {col:<20} {count:>5} missing  ({pct:.1f}%)")
    else:
        print("    No missing values found!")

    print(f"\n  Duplicate Rows: {df.duplicated().sum()}")

    print(f"\n  Numerical Summary:")
    print(df[["Sales", "Quantity", "Discount", "Profit"]].describe().to_string())
    print()


def handle_missing_values(df):
    """Step 2: Handle missing values appropriately."""
    print("=" * 60)
    print("  STEP 2: Handling Missing Values")
    print("=" * 60)

    initial_nulls = df.isnull().sum().sum()
    print(f"\n  Total missing values before: {initial_nulls}")

    # Sales: Fill with median sales for the same Category + Sub-Category
    if df["Sales"].isnull().sum() > 0:
        count = df["Sales"].isnull().sum()
        df["Sales"] = df.groupby(["Category", "Sub-Category"])["Sales"].transform(
            lambda x: x.fillna(x.median())
        )
        # If still NaN (entire group is NaN), use overall median
        df["Sales"] = df["Sales"].fillna(df["Sales"].median())
        print(f"  ✓ Sales: Filled {count} missing values with category median")

    # Profit: Fill with median profit for the same Category + Sub-Category
    if df["Profit"].isnull().sum() > 0:
        count = df["Profit"].isnull().sum()
        df["Profit"] = df.groupby(["Category", "Sub-Category"])["Profit"].transform(
            lambda x: x.fillna(x.median())
        )
        df["Profit"] = df["Profit"].fillna(df["Profit"].median())
        print(f"  ✓ Profit: Filled {count} missing values with category median")

    # Region: Infer from City if possible, else fill with mode
    if df["Region"].isnull().sum() > 0:
        count = df["Region"].isnull().sum()
        # Build city-to-region mapping from non-null rows
        city_region = df.dropna(subset=["Region"]).groupby("City")["Region"].first().to_dict()
        df["Region"] = df.apply(
            lambda row: city_region.get(row["City"], row["Region"])
            if pd.isnull(row["Region"]) else row["Region"],
            axis=1
        )
        # Remaining NaN → mode
        df["Region"] = df["Region"].fillna(df["Region"].mode()[0])
        print(f"  ✓ Region: Filled {count} missing values using city mapping")

    # Customer Name: Fill with "Unknown"
    if df["Customer Name"].isnull().sum() > 0:
        count = df["Customer Name"].isnull().sum()
        df["Customer Name"] = df["Customer Name"].fillna("Unknown")
        print(f"  ✓ Customer Name: Filled {count} missing values with 'Unknown'")

    final_nulls = df.isnull().sum().sum()
    print(f"\n  Total missing values after: {final_nulls}")
    return df


def remove_duplicates(df):
    """Step 3: Remove duplicate rows."""
    print("\n" + "=" * 60)
    print("  STEP 3: Removing Duplicates")
    print("=" * 60)

    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    removed = before - after
    print(f"\n  Rows before: {before}")
    print(f"  Rows after:  {after}")
    print(f"  ✓ Removed {removed} duplicate rows")
    return df


def fix_date_formats(df):
    """Step 4: Standardize date formats to YYYY-MM-DD."""
    print("\n" + "=" * 60)
    print("  STEP 4: Fixing Date Formats")
    print("=" * 60)

    def parse_date(date_str):
        """Try multiple date formats and return standardized date."""
        if pd.isnull(date_str):
            return pd.NaT

        date_str = str(date_str).strip()
        formats = [
            "%Y-%m-%d",      # 2023-01-15 (standard)
            "%m/%d/%Y",      # 01/15/2023 (US format)
            "%d-%m-%Y",      # 15-01-2023 (EU format)
            "%Y/%m/%d",      # 2023/01/15
            "%d/%m/%Y",      # 15/01/2023
        ]
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return pd.NaT

    # Fix Order Date
    original_dates = df["Order Date"].copy()
    df["Order Date"] = df["Order Date"].apply(parse_date)
    fixed_order = (original_dates != df["Order Date"].astype(str)).sum()
    print(f"\n  ✓ Order Date: Standardized {fixed_order} date entries")

    # Fix Ship Date
    original_dates = df["Ship Date"].copy()
    df["Ship Date"] = df["Ship Date"].apply(parse_date)
    fixed_ship = (original_dates != df["Ship Date"].astype(str)).sum()
    print(f"  ✓ Ship Date: Standardized {fixed_ship} date entries")

    # Convert to proper datetime
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])

    # Validate: Ship Date should be >= Order Date
    invalid = df[df["Ship Date"] < df["Order Date"]]
    if len(invalid) > 0:
        print(f"  ⚠ Found {len(invalid)} rows where Ship Date < Order Date — swapping dates")
        mask = df["Ship Date"] < df["Order Date"]
        df.loc[mask, ["Order Date", "Ship Date"]] = df.loc[mask, ["Ship Date", "Order Date"]].values

    print(f"  ✓ Date range: {df['Order Date'].min().strftime('%Y-%m-%d')} to {df['Order Date'].max().strftime('%Y-%m-%d')}")
    return df


def clean_text_columns(df):
    """Step 5: Clean text columns — trim whitespace, fix casing."""
    print("\n" + "=" * 60)
    print("  STEP 5: Cleaning Text Columns")
    print("=" * 60)

    text_columns = ["Customer Name", "Product Name", "City", "State",
                    "Region", "Category", "Sub-Category", "Segment",
                    "Ship Mode", "Country"]

    total_fixed = 0
    for col in text_columns:
        if col in df.columns:
            original = df[col].copy()
            # Strip whitespace
            df[col] = df[col].astype(str).str.strip()
            # Collapse multiple spaces into one
            df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
            # Title case for names
            if col in ["Customer Name", "City", "State", "Country"]:
                df[col] = df[col].str.title()

            changed = (original.astype(str).str.strip() != df[col]).sum()
            if changed > 0:
                total_fixed += changed

    print(f"\n  ✓ Fixed whitespace/formatting in {total_fixed} text entries")
    return df


def validate_data_types(df):
    """Step 6: Ensure correct data types."""
    print("\n" + "=" * 60)
    print("  STEP 6: Validating Data Types")
    print("=" * 60)

    # Numeric columns
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").astype(int)
    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")

    print(f"\n  Data Types after validation:")
    for col in df.columns:
        print(f"    {col:<20} {str(df[col].dtype)}")

    # Quick sanity checks
    print(f"\n  Sanity Checks:")
    neg_sales = (df["Sales"] < 0).sum()
    print(f"    Negative Sales: {neg_sales}")
    neg_qty = (df["Quantity"] <= 0).sum()
    print(f"    Zero/Negative Quantity: {neg_qty}")
    high_discount = (df["Discount"] > 1).sum()
    print(f"    Discount > 100%: {high_discount}")

    return df


def final_summary(df):
    """Print final cleaned dataset summary."""
    print("\n" + "=" * 60)
    print("  FINAL CLEANED DATASET SUMMARY")
    print("=" * 60)
    print(f"\n  Total Rows:        {len(df)}")
    print(f"  Total Columns:     {len(df.columns)}")
    print(f"  Missing Values:    {df.isnull().sum().sum()}")
    print(f"  Duplicate Rows:    {df.duplicated().sum()}")
    print(f"  Date Range:        {df['Order Date'].min().strftime('%Y-%m-%d')} to {df['Order Date'].max().strftime('%Y-%m-%d')}")
    print(f"  Unique Orders:     {df['Order ID'].nunique()}")
    print(f"  Unique Products:   {df['Product Name'].nunique()}")
    print(f"  Unique Customers:  {df['Customer ID'].nunique()}")
    print(f"  Categories:        {df['Category'].unique().tolist()}")
    print(f"  Regions:           {df['Region'].unique().tolist()}")
    print(f"\n  Key Metrics:")
    print(f"    Total Sales:     ${df['Sales'].sum():,.2f}")
    print(f"    Total Profit:    ${df['Profit'].sum():,.2f}")
    print(f"    Avg Order Value: ${df['Sales'].mean():,.2f}")
    print(f"    Profit Margin:   {(df['Profit'].sum() / df['Sales'].sum() * 100):.1f}%")
    print("=" * 60)


def main():
    """Main cleaning pipeline."""
    print("\n" + "=" * 60)
    print("  Sales Data Cleaning Pipeline")
    print("=" * 60)

    # Load raw data
    print(f"\n  Loading raw data from: {RAW_PATH}")
    df = pd.read_csv(RAW_PATH)
    print(f"  ✓ Loaded {len(df)} rows\n")

    # Step 1: Explore
    explore_data(df)

    # Step 2: Handle missing values
    df = handle_missing_values(df)

    # Step 3: Remove duplicates
    df = remove_duplicates(df)

    # Step 4: Fix date formats
    df = fix_date_formats(df)

    # Step 5: Clean text columns
    df = clean_text_columns(df)

    # Step 6: Validate data types
    df = validate_data_types(df)

    # Final summary
    final_summary(df)

    # Save cleaned data
    os.makedirs(CLEAN_DIR, exist_ok=True)

    # Format dates as strings for CSV
    df["Order Date"] = df["Order Date"].dt.strftime("%Y-%m-%d")
    df["Ship Date"] = df["Ship Date"].dt.strftime("%Y-%m-%d")

    df.to_csv(CLEAN_PATH, index=False)
    print(f"\n  ✓ Cleaned data saved to: {CLEAN_PATH}")
    print(f"  ✓ Cleaning complete!\n")


if __name__ == "__main__":
    main()
