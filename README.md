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
