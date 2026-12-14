# E-Commerce Sales & Inventory SQL Analysis (250,000+ Records)

## Project Overview
An end-to-end relational data analysis project evaluating **250,000+ e-commerce transactions** across **5,000 customers** and **25 SKUs**. The goal is to uncover revenue and profit drivers by region/segment, monitor return rates, and calculate estimated days of supply to prevent inventory stockouts.

## Database Architecture
- **`products`**: 25 SKUs across 6 categories with unit cost, retail price, current stock, and reorder levels.
- **`customers`**: 5,000 customer profiles segmented by type (`Consumer`, `Corporate`, `Home Office`, `Small Business`) and region.
- **`sales`**: 250,000 indexed transactions spanning 2025–2026 with quantities, discounts, and order statuses (`Completed`, `Returned`, `Cancelled`).

## SQL Techniques Applied
- Indexed relational schema design (`PRIMARY` / `FOREIGN` keys and query indexes).
- Multi-table `INNER` and `LEFT` JOINs across 3 tables.
- Common Table Expressions (`CTE`) for demand velocity and days-of-supply modeling.
- Conditional aggregations (`CASE WHEN`) for return rate and stockout risk tiers.
- Window functions (`RANK() OVER (PARTITION BY ...)`) for category-level SKU ranking.

## How to Run Locally
```bash
pip install -r requirements.txt
python generate_and_analyze.py
python visualize_results.py
```

## Key Results (Verified Output)
- **Database Scale:** 250,000 transactions across 5,000 customers and 25 SKUs built in ~8.2s.
- **Order Performance:** 227,552 completed orders | 468,203 units sold | **5.97%** return rate.
- **Financial Summary:** **$42,929,739.80** Net Revenue | **$18,098,480.80** Net Profit (~42.16% net margin).
- **Inventory Risk:** Identified **10 out of 25 SKUs** below safe reorder thresholds, with 5 SKUs flagged as `CRITICAL - Immediate Restock` (< 0.5 days of supply remaining).

## Visual Analysis & Dashboards

### 1. Net Revenue by Region & Customer Segment
![Net Revenue by Region and Segment](assets/revenue_by_region_segment.png)

### 2. Inventory Stockout Risk & Days of Supply
![Stockout Risk Alert](assets/stockout_risk_alert.png)

## Business Recommendations
- **Urgent Inventory Replenishment:** Trigger immediate purchase orders for the 5 critical SKUs (`SKU-104`, `SKU-110`, `SKU-119`, `SKU-102`, `SKU-107`) with less than 0.4 days of supply remaining to prevent lost revenue on high-margin electronics and audio items.
- **Regional Growth Focus:** Prioritize retention campaigns and inventory allocation in the **Coastal** and **Metro** regions, which lead overall net revenue driven heavily by the `Consumer` segment ($4.71M and $4.43M respectively).
- **Return Rate Monitoring:** Audit product quality and listing accuracy on high-volume SKUs to keep the overall return rate below the current **5.97%** baseline.
