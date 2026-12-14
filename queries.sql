-- ============================================================================
-- E-COMMERCE SALES & INVENTORY SQL ANALYSIS (250,000+ RECORDS)
-- Author: Ethan David Díaz Blanco
-- ============================================================================

-- 1. Executive KPI Summary (Net Revenue, Profit Margin & Return Rate)
SELECT 
    COUNT(s.sale_id) AS total_transactions,
    SUM(CASE WHEN s.order_status = 'Completed' THEN 1 ELSE 0 END) AS completed_orders,
    ROUND(
        (SUM(CASE WHEN s.order_status = 'Returned' THEN 1.0 ELSE 0 END) / COUNT(*)) * 100, 
        2
    ) AS return_rate_pct,
    ROUND(SUM(CASE WHEN s.order_status = 'Completed' THEN s.quantity * p.unit_price * (1 - s.discount_pct) ELSE 0 END), 2) AS net_revenue,
    ROUND(SUM(CASE WHEN s.order_status = 'Completed' THEN s.quantity * (p.unit_price * (1 - s.discount_pct) - p.unit_cost) ELSE 0 END), 2) AS net_profit
FROM sales s
INNER JOIN products p ON s.product_id = p.product_id;


-- 2. Revenue & Profit Breakdown by Customer Segment and Region (3-Table JOIN)
SELECT 
    c.region,
    c.segment,
    COUNT(DISTINCT c.customer_id) AS active_customers,
    COUNT(s.sale_id) AS total_orders,
    ROUND(SUM(s.quantity * p.unit_price * (1 - s.discount_pct)), 2) AS segment_revenue
FROM sales s
INNER JOIN customers c ON s.customer_id = c.customer_id
INNER JOIN products p ON s.product_id = p.product_id
WHERE s.order_status = 'Completed'
GROUP BY c.region, c.segment
ORDER BY segment_revenue DESC;


-- 3. Inventory Stockout Risk & Days-of-Supply Classification (CTE)
WITH product_demand AS (
    SELECT 
        product_id,
        SUM(quantity) AS total_units_sold,
        ROUND(SUM(quantity) / 730.0, 2) AS avg_daily_demand
    FROM sales
    WHERE order_status = 'Completed'
    GROUP BY product_id
)
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    p.current_stock,
    p.reorder_level,
    pd.avg_daily_demand,
    ROUND(p.current_stock / NULLIF(pd.avg_daily_demand, 0), 1) AS est_days_of_supply,
    CASE 
        WHEN p.current_stock <= (p.reorder_level * 0.4) THEN 'CRITICAL - Immediate Restock'
        WHEN p.current_stock < p.reorder_level THEN 'WARNING - Below Reorder Point'
        ELSE 'HEALTHY'
    END AS stock_status
FROM products p
LEFT JOIN product_demand pd ON p.product_id = pd.product_id
ORDER BY est_days_of_supply ASC;


-- 4. Top 3 Products per Category by Revenue (Window Function: RANK)
WITH category_product_sales AS (
    SELECT 
        p.category,
        p.product_id,
        p.product_name,
        ROUND(SUM(s.quantity * p.unit_price * (1 - s.discount_pct)), 2) AS revenue,
        RANK() OVER (
            PARTITION BY p.category 
            ORDER BY SUM(s.quantity * p.unit_price * (1 - s.discount_pct)) DESC
        ) AS category_rank
    FROM sales s
    INNER JOIN products p ON s.product_id = p.product_id
    WHERE s.order_status = 'Completed'
    GROUP BY p.category, p.product_id, p.product_name
)
SELECT * 
FROM category_product_sales
WHERE category_rank <= 3;
