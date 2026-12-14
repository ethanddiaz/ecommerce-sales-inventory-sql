import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Ruta absoluta segura para Windows
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

conn = sqlite3.connect(os.path.join(BASE_DIR, "ecommerce.db"))

# Estilo visual ejecutivo
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8

# ============================================================================
# GRÁFICA 1: Ingresos Netos por Región y Segmento de Cliente
# ============================================================================
q_region = """
SELECT 
    c.region,
    c.segment,
    ROUND(SUM(s.quantity * p.unit_price * (1 - s.discount_pct)) / 1000000.0, 2) AS revenue_millions
FROM sales s
JOIN customers c ON s.customer_id = c.customer_id
JOIN products p ON s.product_id = p.product_id
WHERE s.order_status = 'Completed'
GROUP BY c.region, c.segment
ORDER BY revenue_millions DESC;
"""
df_reg = pd.read_sql_query(q_region, conn)
pivot_reg = df_reg.pivot(index="region", columns="segment", values="revenue_millions")

ax = pivot_reg.plot(
    kind="bar",
    figsize=(9.5, 5.2),
    color=["#0F2942", "#0D9488", "#38BDF8", "#94A3B8"],
    width=0.75
)
plt.title(
    "Net Revenue by Region & Customer Segment ($ Millions)",
    fontsize=13,
    fontweight="bold",
    color="#0F2942",
    pad=38
)
plt.xlabel("Region", fontsize=10, fontweight="bold", color="#334155")
plt.ylabel("Net Revenue ($M USD)", fontsize=10, fontweight="bold", color="#334155")
plt.xticks(rotation=0)
plt.ylim(0, pivot_reg.values.max() * 1.15)
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.legend(
    title="Customer Segment",
    loc="upper center",
    bbox_to_anchor=(0.5, 1.03),
    ncol=4,
    frameon=True,
    facecolor="white"
)
plt.tight_layout()
plt.savefig(os.path.join(ASSETS_DIR, "revenue_by_region_segment.png"), dpi=300)
plt.close()

# ============================================================================
# GRÁFICA 2: Top 10 Productos con Mayor Riesgo de Quiebre de Stock
# ============================================================================
q_stock = """
WITH product_demand AS (
    SELECT 
        product_id,
        ROUND(SUM(quantity) / 730.0, 2) AS avg_daily_demand
    FROM sales
    WHERE order_status = 'Completed'
    GROUP BY product_id
)
SELECT 
    p.product_id || ' - ' || p.product_name AS product_label,
    ROUND(p.current_stock / NULLIF(pd.avg_daily_demand, 0), 2) AS days_of_supply,
    p.current_stock,
    p.reorder_level
FROM products p
JOIN product_demand pd ON p.product_id = pd.product_id
WHERE p.current_stock < p.reorder_level
ORDER BY days_of_supply ASC
LIMIT 10;
"""
df_stock = pd.read_sql_query(q_stock, conn).iloc[::-1]

colors = ["#DC2626" if d < 0.4 else "#F59E0B" for d in df_stock["days_of_supply"]]

fig, ax = plt.subplots(figsize=(9.5, 4.8))
bars = ax.barh(df_stock["product_label"], df_stock["days_of_supply"], color=colors, height=0.65)
ax.set_title(
    "Stockout Risk Alert: Top 10 SKUs Below Reorder Threshold",
    fontsize=13,
    fontweight="bold",
    color="#0F2942",
    pad=14
)
ax.set_xlabel("Estimated Days of Supply Remaining", fontsize=10, fontweight="bold", color="#334155")
ax.grid(axis="x", linestyle="--", alpha=0.4)

for bar, (_, row) in zip(bars, df_stock.iterrows()):
    ax.text(
        bar.get_width() + 0.02,
        bar.get_y() + bar.get_height() / 2,
        f"{row['days_of_supply']}d (Stock: {row['current_stock']}/{row['reorder_level']})",
        va="center",
        fontsize=8.5,
        color="#1E293B",
        fontweight="bold"
    )

ax.set_xlim(0, df_stock["days_of_supply"].max() * 1.38)
plt.tight_layout()
plt.savefig(os.path.join(ASSETS_DIR, "stockout_risk_alert.png"), dpi=300)
plt.close()

conn.close()
print("Charts generated successfully inside /assets folder!")