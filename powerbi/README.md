# Power BI / Tableau Import Guide

## File: `sales_data_powerbi.csv`

This CSV is pre-processed and ready for import into Power BI or Tableau. It contains **8,003 rows** and **26 columns** including pre-calculated fields.

---

## Columns Included

| Column | Type | Description |
|--------|------|-------------|
| Order ID | Text | Unique order identifier |
| Order Date | Date | Order placement date (YYYY-MM-DD) |
| Ship Date | Date | Order shipping date (YYYY-MM-DD) |
| Ship Mode | Text | Shipping method |
| Customer ID | Text | Unique customer identifier |
| Customer Name | Text | Customer full name |
| Segment | Text | Consumer / Corporate / Home Office |
| Country | Text | United States |
| City | Text | City name |
| State | Text | State name |
| Region | Text | East / West / South / Central |
| Product ID | Text | Product identifier |
| Category | Text | Furniture / Office Supplies / Technology |
| Sub-Category | Text | Product sub-category |
| Product Name | Text | Full product name |
| Sales | Decimal | Sale amount in USD |
| Quantity | Integer | Number of items |
| Discount | Decimal | Discount applied (0.0 - 0.3) |
| Profit | Decimal | Profit in USD |
| Profit Margin % | Decimal | (Profit / Sales) × 100 |
| Year | Integer | Year extracted from Order Date |
| Month | Integer | Month number (1-12) |
| Month Name | Text | Full month name |
| Quarter | Integer | Quarter number (1-4) |
| Quarter Label | Text | Q1, Q2, Q3, Q4 |
| Year-Quarter | Text | e.g., "2023-Q4" |

---

## Power BI Import Steps

1. Open **Power BI Desktop**
2. Click **Get Data** → **Text/CSV**
3. Select `sales_data_powerbi.csv`
4. In the preview, verify:
   - Order Date and Ship Date are detected as **Date** type
   - Sales, Profit, Discount are detected as **Decimal Number**
   - Quantity is detected as **Whole Number**
5. Click **Load**

### Suggested Visualizations

| Visual | X-Axis / Category | Values | Filter |
|--------|-------------------|--------|--------|
| **KPI Card** | — | Total Sales, Total Profit | — |
| **Line Chart** | Order Date (Month) | Sales, Profit | Year slicer |
| **Stacked Bar** | Category | Sales | Region slicer |
| **Donut Chart** | Region | Sales | — |
| **Matrix/Table** | Sub-Category | Sales, Profit, Margin % | Category slicer |
| **Map** | State | Sales (bubble size) | — |
| **Treemap** | Category → Sub-Category | Sales | — |

### Recommended Slicers
- **Region** (dropdown)
- **Category** (dropdown)
- **Year** (dropdown or slider)
- **Quarter Label** (buttons)

---

## Tableau Import Steps

1. Open **Tableau Desktop** or **Tableau Public**
2. Click **Connect** → **Text file**
3. Select `sales_data_powerbi.csv`
4. Tableau will auto-detect column types
5. Drag fields to rows/columns to start building

### Tips
- Use `Order Date` as a continuous date field for trend analysis
- Drag `Category` to **Color** for automatic color coding
- Use **Pages** shelf with `Year` for animated playback
- Create calculated fields for KPIs if needed

---

## Key Metrics to Track

- **Total Sales**: SUM(Sales)
- **Total Profit**: SUM(Profit)
- **Profit Margin**: SUM(Profit) / SUM(Sales) × 100
- **Average Order Value**: SUM(Sales) / DISTINCTCOUNT(Order ID)
- **Year-over-Year Growth**: (Current Year Sales - Previous Year Sales) / Previous Year Sales × 100
