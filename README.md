# Sales Data Analysis Dashboard

An interactive dashboard that helps a business track its **sales performance**, **profit trends**, and **growth over time**. This project demonstrates the complete data analytics pipeline from raw data generation to interactive visualization.

---

## 📋 Project Overview

| Aspect | Details |
|--------|---------|
| **Project** | Task 1 — Sales Data Analysis Dashboard |
| **Internship** | Data Analytics Internship |
| **Author** | Devasya Patel |
| **Tools Used** | Python (pandas, matplotlib, seaborn), HTML/CSS/JS, Chart.js |
| **Dataset** | Superstore-style sales data (8,003 rows, 2020–2023) |
| **Key Features** | Data cleaning, analysis, interactive dashboard, Power BI export |

---

## 🗂️ Project Structure

```
1-sales-data-analysis-dashboard/
│
├── data/
│   ├── generate_dataset.py              # Python script to generate realistic sales data
│   ├── raw/
│   │   └── sales_data_raw.csv           # Raw dataset (8,075 rows with quality issues)
│   └── cleaned/
│       └── sales_data_cleaned.csv       # Cleaned dataset (8,003 rows, 0 missing values)
│
├── analysis/
│   ├── data_cleaning.py                 # Data cleaning pipeline
│   ├── sales_analysis.py               # Key metrics, trends & chart generation
│   └── charts/                          # 6 publication-quality PNG charts
│       ├── 01_sales_by_category.png
│       ├── 02_monthly_sales_trend.png
│       ├── 03_region_breakdown.png
│       ├── 04_top_products_profit.png
│       ├── 05_seasonal_heatmap.png
│       └── 06_yearly_growth.png
│
├── dashboard/
│   ├── index.html                       # Interactive web dashboard
│   ├── style.css                        # Premium dark-theme design
│   ├── app.js                           # Dashboard logic & Chart.js charts
│   └── data/
│       ├── dashboard_data.json          # Full dataset as JSON
│       └── summary.json                 # Summary statistics
│
├── powerbi/
│   ├── sales_data_powerbi.csv           # Power BI/Tableau-ready CSV (26 columns)
│   └── README.md                        # Import & visualization guide
│
└── README.md                            # This file
```

---

## 🔧 How to Run

### Prerequisites
- Python 3.8+ with `pandas`, `numpy`, `matplotlib`, `seaborn`

### Step 1: Generate Dataset
```bash
python data/generate_dataset.py
```
Generates `data/raw/sales_data_raw.csv` with ~8,000 rows including intentional quality issues.

### Step 2: Clean the Data
```bash
python analysis/data_cleaning.py
```
Cleans the raw data and saves to `data/cleaned/sales_data_cleaned.csv`.

### Step 3: Run Analysis
```bash
python analysis/sales_analysis.py
```
Generates charts, exports dashboard data (JSON), and creates Power BI-ready CSV.

### Step 4: Open the Dashboard
Open `dashboard/index.html` in a browser. **Important:** Use a local server to avoid CORS issues:
```bash
cd dashboard
python -m http.server 8000
```
Then open `http://localhost:8000` in your browser.

---

## 📊 Key Business Insights

| Metric | Value |
|--------|-------|
| **Total Sales** | $5,839,046.79 |
| **Total Profit** | $730,972.84 |
| **Profit Margin** | 12.5% |
| **Total Orders** | 3,632 |
| **Best Category** | Technology (72.2% of sales) |
| **Best Region** | East ($1.78M in sales) |

### Key Findings
1. **Technology dominates** — drives 72% of total sales and has the highest profit margin (15.2%)
2. **Office Supplies has the best margin** — 33% profit margin despite lowest sales volume
3. **Strong seasonality** — Q4 (Nov-Dec) shows 25-40% sales spike due to holiday season
4. **East & West lead** — together account for ~60% of total revenue
5. **Furniture has low margins** — only 2.8% profit margin, suggesting pricing issues

---

## 🎨 Dashboard Features

- **4 KPI Cards** — Total Sales, Profit, Orders, Avg Order Value (with animated counters)
- **6 Interactive Charts** — Monthly trends, category breakdown, regional performance, top products, sub-category analysis, seasonal patterns
- **Dynamic Filters** — Filter by Region, Category, and Year
- **Sortable Data Table** — Sub-category summary with click-to-sort columns
- **Dark Theme** — Premium design with glassmorphism, gradient accents, and smooth animations
- **Fully Responsive** — Works on desktop, tablet, and mobile

---

## 📁 Data Cleaning Summary

| Issue | Count | Resolution |
|-------|-------|------------|
| Missing Sales values | 160 | Filled with category median |
| Missing Profit values | 122 | Filled with category median |
| Missing Region values | 80 | Inferred from city mapping |
| Missing Customer Names | 80 | Filled with "Unknown" |
| Duplicate rows | 72 | Removed |
| Inconsistent dates | 242 | Standardized to YYYY-MM-DD |
| Whitespace issues | 47 | Trimmed and normalized |

---

## 🛠️ Technologies Used

- **Python** — Data generation, cleaning, analysis, and visualization
- **pandas** — Data manipulation and aggregation
- **matplotlib & seaborn** — Static chart generation
- **HTML5 / CSS3 / JavaScript** — Interactive web dashboard
- **Chart.js** — Client-side interactive charts
- **Power BI / Tableau** — Enterprise dashboard (CSV export provided)

---

## 📝 License

This project was created as part of a Data Analytics Internship.
