"""
Sales Data Generator — Superstore-Style Dataset
=================================================
Generates a realistic sales dataset (~9,400 rows) with:
- 4 years of data (2020–2023)
- Seasonal patterns (Q4 holiday spike, back-to-school)
- Regional variation
- Category-specific profit margins
- Intentional data quality issues for cleaning practice

Author: Devasya Patel
Project: Sales Data Analysis Dashboard
"""

import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

# ─── Seed for reproducibility ───────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ─── Configuration ──────────────────────────────────────────────────
NUM_ORDERS = 5000          # Number of unique orders
DATE_START = datetime(2020, 1, 1)
DATE_END = datetime(2023, 12, 31)
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "raw")

# ─── Reference Data ─────────────────────────────────────────────────

REGIONS = {
    "East":    ["New York", "Philadelphia", "Boston", "Baltimore", "Hartford"],
    "West":    ["Los Angeles", "San Francisco", "Seattle", "Portland", "Denver"],
    "South":   ["Houston", "Dallas", "Atlanta", "Miami", "Charlotte"],
    "Central": ["Chicago", "Detroit", "Minneapolis", "Columbus", "Milwaukee"]
}

STATES = {
    "New York": "New York", "Philadelphia": "Pennsylvania",
    "Boston": "Massachusetts", "Baltimore": "Maryland",
    "Hartford": "Connecticut", "Los Angeles": "California",
    "San Francisco": "California", "Seattle": "Washington",
    "Portland": "Oregon", "Denver": "Colorado",
    "Houston": "Texas", "Dallas": "Texas",
    "Atlanta": "Georgia", "Miami": "Florida",
    "Charlotte": "North Carolina", "Chicago": "Illinois",
    "Detroit": "Michigan", "Minneapolis": "Minnesota",
    "Columbus": "Ohio", "Milwaukee": "Wisconsin"
}

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_WEIGHTS = [0.50, 0.30, 0.20]

SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_MODE_DAYS = {"Standard Class": (3, 7), "Second Class": (2, 4),
                  "First Class": (1, 3), "Same Day": (0, 0)}
SHIP_MODE_WEIGHTS = [0.60, 0.20, 0.12, 0.08]

# Products organized by Category > Sub-Category > (Product Name, Base Price, Profit Margin)
PRODUCTS = {
    "Technology": {
        "Phones":      [("Samsung Galaxy S23", 799, 0.18), ("iPhone 14 Pro", 999, 0.22),
                        ("Google Pixel 7", 599, 0.15), ("OnePlus 11", 699, 0.17)],
        "Computers":   [("Dell XPS 15 Laptop", 1299, 0.12), ("MacBook Pro 14", 1999, 0.20),
                        ("HP Pavilion Desktop", 699, 0.10), ("Lenovo ThinkPad X1", 1499, 0.14)],
        "Accessories":  [("Logitech MX Master Mouse", 99, 0.35), ("Apple AirPods Pro", 249, 0.30),
                        ("Samsung 27\" Monitor", 349, 0.22), ("Anker USB-C Hub", 45, 0.40)],
        "Copiers":     [("Canon imageCLASS Printer", 449, 0.18), ("HP LaserJet Pro", 399, 0.15),
                        ("Brother MFC Printer", 349, 0.13)],
    },
    "Furniture": {
        "Chairs":      [("Herman Miller Aeron Chair", 1395, 0.05), ("IKEA Markus Chair", 229, 0.08),
                        ("Steelcase Leap Chair", 1099, 0.04), ("Flash Furniture Task Chair", 89, 0.12)],
        "Tables":      [("IKEA BEKANT Desk", 349, 0.06), ("Flexispot Standing Desk", 499, 0.07),
                        ("Bush Business Furniture Desk", 279, -0.02), ("Sauder Executive Desk", 399, 0.03)],
        "Bookcases":   [("Sauder 5-Shelf Bookcase", 159, 0.08), ("IKEA KALLAX Shelf", 89, 0.10),
                        ("Bush Furniture Bookcase", 199, -0.03)],
        "Furnishings": [("Eldon Desk Organizer", 25, 0.15), ("Fellowes Desk Pad", 35, 0.20),
                        ("Artistic Desktop Collection", 45, 0.18)],
    },
    "Office Supplies": {
        "Paper":       [("Xerox Multipurpose Paper", 12, 0.35), ("HP Premium Paper", 18, 0.30),
                        ("Hammermill Copy Paper", 10, 0.38), ("Staples Recycled Paper", 8, 0.40)],
        "Binders":     [("Avery Heavy-Duty Binder", 8, 0.45), ("Cardinal Binder", 6, 0.42),
                        ("Wilson Jones Binder", 7, 0.40)],
        "Art":         [("Prismacolor Pencil Set", 24, 0.30), ("Sharpie Marker Set", 15, 0.35),
                        ("Crayola Colored Pencils", 8, 0.40)],
        "Storage":     [("Bankers Box Storage", 22, 0.28), ("Fellowes Storage Box", 18, 0.32),
                        ("Iris Stacking Bins", 30, 0.25)],
        "Envelopes":   [("#10 White Envelopes (500pk)", 15, 0.42), ("Manila Envelopes (100pk)", 12, 0.38),
                        ("Bubble Mailer Pack", 20, 0.30)],
        "Labels":      [("Avery Address Labels", 14, 0.45), ("DYMO Label Tape", 18, 0.38),
                        ("Brother P-Touch Labels", 22, 0.35)],
        "Supplies":    [("Swingline Stapler", 12, 0.35), ("3M Post-it Notes", 8, 0.50),
                        ("Scotch Magic Tape", 5, 0.48), ("BIC Round Stic Pens (12pk)", 4, 0.55)],
    }
}

# ─── Seasonal multipliers (month → factor) ──────────────────────────
# Simulates holiday spikes (Nov-Dec) and back-to-school (Aug-Sep)
SEASONAL_FACTORS = {
    1: 0.80, 2: 0.75, 3: 0.90, 4: 0.85,
    5: 0.95, 6: 1.00, 7: 0.90, 8: 1.10,
    9: 1.15, 10: 1.05, 11: 1.25, 12: 1.40
}

# Regional multipliers (some regions sell more)
REGION_WEIGHTS = {"West": 0.32, "East": 0.30, "Central": 0.22, "South": 0.16}


def generate_customers(n=800):
    """Generate a pool of customer IDs and names."""
    first_names = [
        "James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael",
        "Linda", "David", "Elizabeth", "William", "Barbara", "Richard", "Susan",
        "Joseph", "Jessica", "Thomas", "Sarah", "Christopher", "Karen",
        "Daniel", "Lisa", "Matthew", "Nancy", "Anthony", "Betty", "Mark",
        "Margaret", "Donald", "Sandra", "Steven", "Ashley", "Paul", "Emily",
        "Andrew", "Donna", "Joshua", "Michelle", "Kenneth", "Carol",
        "Arun", "Priya", "Raj", "Sneha", "Vikram", "Anita", "Sanjay", "Pooja",
        "Wei", "Yuki", "Carlos", "Maria", "Ahmed", "Fatima", "Ivan", "Olga"
    ]
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
        "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
        "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
        "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark",
        "Ramirez", "Lewis", "Robinson", "Walker", "Young", "Allen", "King",
        "Patel", "Shah", "Kumar", "Singh", "Chen", "Wang", "Tanaka", "Kim"
    ]
    customers = []
    for i in range(n):
        first = random.choice(first_names)
        last = random.choice(last_names)
        cid = f"CUS-{i+1:04d}"
        customers.append((cid, f"{first} {last}"))
    return customers


def random_date_in_range(start, end):
    """Generate a random date between start and end."""
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def generate_orders(num_orders, customers):
    """Generate sales order rows with realistic patterns."""
    rows = []
    order_counter = 0

    for _ in range(num_orders):
        order_counter += 1

        # Pick a date weighted by seasonal factors
        order_date = random_date_in_range(DATE_START, DATE_END)
        month = order_date.month
        seasonal_factor = SEASONAL_FACTORS[month]

        # Accept/reject based on seasonal factor (more orders in peak months)
        if random.random() > seasonal_factor / 1.40:
            continue

        # Pick region weighted
        region = random.choices(
            list(REGION_WEIGHTS.keys()),
            weights=list(REGION_WEIGHTS.values())
        )[0]
        city = random.choice(REGIONS[region])
        state = STATES[city]

        # Pick customer
        customer_id, customer_name = random.choice(customers)

        # Pick segment
        segment = random.choices(SEGMENTS, weights=SEGMENT_WEIGHTS)[0]

        # Pick ship mode
        ship_mode = random.choices(SHIP_MODES, weights=SHIP_MODE_WEIGHTS)[0]
        ship_min, ship_max = SHIP_MODE_DAYS[ship_mode]
        ship_days = random.randint(ship_min, ship_max)
        ship_date = order_date + timedelta(days=ship_days)

        # Order ID
        order_id = f"ORD-{order_date.year}-{order_counter:05d}"

        # Each order has 1-5 line items
        num_items = random.choices([1, 2, 3, 4, 5], weights=[0.35, 0.30, 0.20, 0.10, 0.05])[0]

        # Pick random category (weighted: Office Supplies most common)
        category_weights = {"Office Supplies": 0.50, "Technology": 0.30, "Furniture": 0.20}

        for item_idx in range(num_items):
            category = random.choices(
                list(category_weights.keys()),
                weights=list(category_weights.values())
            )[0]

            sub_categories = list(PRODUCTS[category].keys())
            sub_category = random.choice(sub_categories)
            product_name, base_price, base_margin = random.choice(PRODUCTS[category][sub_category])

            # Generate product ID
            cat_prefix = {"Technology": "TEC", "Furniture": "FUR", "Office Supplies": "OFF"}
            product_id = f"{cat_prefix[category]}-{sub_category[:2].upper()}-{random.randint(1000, 9999)}"

            # Quantity (1-10, skewed toward lower)
            quantity = random.choices(range(1, 11), weights=[30, 25, 15, 10, 7, 5, 3, 2, 2, 1])[0]

            # Discount (0-30%, with 0 being most common)
            discount = random.choices(
                [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30],
                weights=[0.40, 0.10, 0.15, 0.12, 0.10, 0.08, 0.05]
            )[0]

            # Calculate sales with some randomness
            price_variation = np.random.uniform(0.85, 1.15)
            unit_price = base_price * price_variation
            sales = round(unit_price * quantity * (1 - discount), 2)

            # Calculate profit with margin variation
            margin_variation = np.random.uniform(-0.08, 0.08)
            effective_margin = base_margin + margin_variation
            # Heavy discounts eat into profit
            if discount >= 0.20:
                effective_margin -= 0.10
            profit = round(sales * effective_margin, 2)

            rows.append({
                "Order ID": order_id,
                "Order Date": order_date.strftime("%Y-%m-%d"),
                "Ship Date": ship_date.strftime("%Y-%m-%d"),
                "Ship Mode": ship_mode,
                "Customer ID": customer_id,
                "Customer Name": customer_name,
                "Segment": segment,
                "Country": "United States",
                "City": city,
                "State": state,
                "Region": region,
                "Product ID": product_id,
                "Category": category,
                "Sub-Category": sub_category,
                "Product Name": product_name,
                "Sales": sales,
                "Quantity": quantity,
                "Discount": discount,
                "Profit": profit
            })

    return rows


def inject_data_quality_issues(df):
    """
    Inject realistic data quality issues for cleaning practice:
    - Missing values in some columns
    - Duplicate rows
    - Inconsistent date formats
    - Whitespace issues in text columns
    """
    df = df.copy()
    n = len(df)

    # 1. Inject ~2% missing values in Sales (set to NaN)
    missing_sales = np.random.choice(n, size=int(n * 0.02), replace=False)
    df.loc[missing_sales, "Sales"] = np.nan

    # 2. Inject ~1.5% missing values in Profit
    missing_profit = np.random.choice(n, size=int(n * 0.015), replace=False)
    df.loc[missing_profit, "Profit"] = np.nan

    # 3. Inject ~1% missing values in Region
    missing_region = np.random.choice(n, size=int(n * 0.01), replace=False)
    df.loc[missing_region, "Region"] = np.nan

    # 4. Inject ~1% missing values in Customer Name
    missing_name = np.random.choice(n, size=int(n * 0.01), replace=False)
    df.loc[missing_name, "Customer Name"] = np.nan

    # 5. Add ~80 duplicate rows
    dup_indices = np.random.choice(n, size=80, replace=False)
    duplicates = df.iloc[dup_indices].copy()
    df = pd.concat([df, duplicates], ignore_index=True)

    # 6. Inject inconsistent date formats in ~3% of Order Date
    n_new = len(df)
    date_issues = np.random.choice(n_new, size=int(n_new * 0.03), replace=False)
    for idx in date_issues:
        original = df.loc[idx, "Order Date"]
        if pd.notna(original):
            try:
                dt = datetime.strptime(str(original), "%Y-%m-%d")
                # Mix of formats: MM/DD/YYYY, DD-MM-YYYY
                fmt = random.choice(["%m/%d/%Y", "%d-%m-%Y"])
                df.loc[idx, "Order Date"] = dt.strftime(fmt)
            except (ValueError, TypeError):
                pass

    # 7. Add whitespace issues in ~2% of Product Names
    ws_issues = np.random.choice(n_new, size=int(n_new * 0.02), replace=False)
    for idx in ws_issues:
        name = df.loc[idx, "Product Name"]
        if pd.notna(name):
            modification = random.choice(["leading", "trailing", "double_space"])
            if modification == "leading":
                df.loc[idx, "Product Name"] = "  " + str(name)
            elif modification == "trailing":
                df.loc[idx, "Product Name"] = str(name) + "   "
            else:
                df.loc[idx, "Product Name"] = str(name).replace(" ", "  ", 1)

    # Shuffle the dataframe
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    return df


def main():
    """Main execution function."""
    print("=" * 60)
    print("  Sales Dataset Generator — Superstore Style")
    print("=" * 60)

    # Step 1: Generate customers
    print("\n[1/4] Generating customer pool...")
    customers = generate_customers(800)
    print(f"  ✓ Created {len(customers)} customers")

    # Step 2: Generate orders
    print("\n[2/4] Generating sales orders...")
    rows = generate_orders(NUM_ORDERS, customers)
    df = pd.DataFrame(rows)
    print(f"  ✓ Generated {len(df)} order line items")

    # Step 3: Inject data quality issues
    print("\n[3/4] Injecting data quality issues for cleaning practice...")
    df_raw = inject_data_quality_issues(df)
    print(f"  ✓ Added missing values, duplicates, and format issues")
    print(f"  ✓ Final raw dataset: {len(df_raw)} rows")

    # Step 4: Save to CSV
    print("\n[4/4] Saving raw dataset...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "sales_data_raw.csv")
    df_raw.to_csv(output_path, index=False)
    print(f"  ✓ Saved to: {output_path}")

    # Summary stats
    print("\n" + "=" * 60)
    print("  Dataset Summary")
    print("=" * 60)
    print(f"  Total Rows:        {len(df_raw)}")
    print(f"  Total Columns:     {len(df_raw.columns)}")
    print(f"  Date Range:        {DATE_START.strftime('%Y-%m-%d')} to {DATE_END.strftime('%Y-%m-%d')}")
    print(f"  Unique Orders:     {df_raw['Order ID'].nunique()}")
    print(f"  Missing Values:    {df_raw.isnull().sum().sum()}")
    print(f"  Duplicate Rows:    {df_raw.duplicated().sum()}")
    print(f"\n  Columns: {list(df_raw.columns)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
