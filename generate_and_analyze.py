import sqlite3
import random
import time
from datetime import datetime, timedelta

start_time = time.time()

# 1. Conectar / crear base de datos SQLite
conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()

# Pragmas para inserción de alto rendimiento (250,000+ filas)
cursor.executescript("""
PRAGMA synchronous = OFF;
PRAGMA journal_mode = MEMORY;

DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_cost REAL NOT NULL,
    unit_price REAL NOT NULL,
    current_stock INTEGER NOT NULL,
    reorder_level INTEGER NOT NULL
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    segment TEXT NOT NULL,
    region TEXT NOT NULL,
    signup_date TEXT NOT NULL
);

CREATE TABLE sales (
    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_date TEXT NOT NULL,
    customer_id INTEGER NOT NULL,
    product_id TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    discount_pct REAL NOT NULL,
    order_status TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE INDEX idx_sales_date ON sales(order_date);
CREATE INDEX idx_sales_product ON sales(product_id);
CREATE INDEX idx_sales_customer ON sales(customer_id);
CREATE INDEX idx_sales_status ON sales(order_status);
""")

# 2. Catálogo de 25 productos
products_data = [
    ("SKU-101", "Wireless Mechanical Keyboard", "Electronics", 42.0, 79.99, 14, 35),
    ("SKU-102", "USB-C Multiport Hub 7-in-1", "Electronics", 18.5, 39.99, 8, 40),
    ("SKU-103", "Ergonomic Aluminum Laptop Stand", "Accessories", 15.0, 34.50, 95, 30),
    ("SKU-104", "Noise-Cancelling Headphones", "Audio", 68.0, 129.99, 5, 25),
    ("SKU-105", "27-Inch 4K IPS Monitor", "Monitors", 195.0, 319.00, 19, 15),
    ("SKU-106", "1080p HD Autofocus Webcam", "Electronics", 22.0, 49.99, 62, 30),
    ("SKU-107", "Desk LED Monitor Light Bar", "Accessories", 14.0, 29.99, 9, 35),
    ("SKU-108", "Portable NVMe SSD 1TB", "Storage", 55.0, 99.99, 41, 25),
    ("SKU-109", "Smart Wi-Fi Power Strip", "Home Tech", 12.5, 27.50, 110, 30),
    ("SKU-110", "Bluetooth Vertical Mouse", "Accessories", 16.0, 35.00, 6, 30),
    ("SKU-111", "34-Inch Ultrawide Curved Monitor", "Monitors", 280.0, 449.00, 12, 10),
    ("SKU-112", "USB Condenser Microphone", "Audio", 32.0, 69.99, 28, 20),
    ("SKU-113", "2TB External Backup HDD", "Storage", 44.0, 74.99, 53, 25),
    ("SKU-114", "65W GaN Fast Wall Charger", "Home Tech", 14.0, 32.00, 11, 45),
    ("SKU-115", "XL Extended Desk Mat", "Accessories", 7.5, 19.99, 140, 40),
    ("SKU-116", "Dual Monitor Gas Spring Arm", "Accessories", 29.0, 59.99, 17, 20),
    ("SKU-117", "Wi-Fi 6 Mesh Router System", "Networking", 75.0, 139.99, 22, 15),
    ("SKU-118", "Smart RGB Ambient Light Bars", "Home Tech", 21.0, 44.99, 34, 25),
    ("SKU-119", "Mechanical Numpad Wireless", "Electronics", 19.0, 38.00, 7, 20),
    ("SKU-120", "Thunderbolt 4 Docking Station", "Electronics", 115.0, 199.99, 9, 15),
    ("SKU-121", "Studio Monitor Speakers (Pair)", "Audio", 62.0, 119.00, 16, 15),
    ("SKU-122", "4TB NAS Enterprise Hard Drive", "Storage", 78.0, 129.99, 24, 15),
    ("SKU-123", "Cat7 Braided Ethernet Cable 15m", "Networking", 5.5, 14.99, 180, 50),
    ("SKU-124", "Laptop Cooling Pad 5-Fan", "Accessories", 13.0, 28.99, 47, 25),
    ("SKU-125", "UPS Battery Backup 1000VA", "Home Tech", 64.0, 114.99, 10, 18),
]
cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?);", products_data)

# 3. Generar 5,000 clientes
random.seed(42)
NUM_CUSTOMERS = 5_000
segments = ["Consumer", "Corporate", "Home Office", "Small Business"]
regions = ["North", "Central", "South", "Coastal", "Metro"]
base_signup = datetime(2024, 6, 1)

customers_records = [
    (
        random.choices(segments, weights=[50, 20, 18, 12])[0],
        random.choice(regions),
        (base_signup + timedelta(days=random.randint(0, 500))).strftime("%Y-%m-%d")
    )
    for _ in range(NUM_CUSTOMERS)
]

cursor.executemany(
    "INSERT INTO customers (segment, region, signup_date) VALUES (?, ?, ?);",
    customers_records
)

# 4. Generar 250,000 registros de ventas (2025 - 2026) por lotes
NUM_RECORDS = 250_000
BATCH_SIZE = 50_000
start_date = datetime(2025, 1, 1)
sku_list = [p[0] for p in products_data]
statuses = ["Completed", "Returned", "Cancelled"]
discounts = [0.0, 0.05, 0.10, 0.15, 0.20]

for _ in range(NUM_RECORDS // BATCH_SIZE):
    batch = [
        (
            (start_date + timedelta(days=random.randint(0, 710))).strftime("%Y-%m-%d"),
            random.randint(1, NUM_CUSTOMERS),
            random.choice(sku_list),
            random.choices([1, 2, 3, 4, 5, 8], weights=[50, 24, 12, 7, 4, 3])[0],
            random.choices(discounts, weights=[55, 18, 15, 8, 4])[0],
            random.choices(statuses, weights=[91, 6, 3])[0],
        )
        for _ in range(BATCH_SIZE)
    ]
    cursor.executemany(
        "INSERT INTO sales (order_date, customer_id, product_id, quantity, discount_pct, order_status) VALUES (?, ?, ?, ?, ?, ?);",
        batch
    )

conn.commit()

# 5. KPIs Ejecutivos (órdenes completadas)
kpis = cursor.execute("""
SELECT 
    COUNT(s.sale_id) AS completed_orders,
    SUM(s.quantity) AS total_units,
    ROUND(SUM(s.quantity * p.unit_price * (1 - s.discount_pct)), 2) AS net_revenue,
    ROUND(SUM(s.quantity * (p.unit_price * (1 - s.discount_pct) - p.unit_cost)), 2) AS net_profit
FROM sales s
JOIN products p ON s.product_id = p.product_id
WHERE s.order_status = 'Completed';
""").fetchone()

elapsed = round(time.time() - start_time, 2)
print(f"Database built with {NUM_RECORDS:,} transactions across {NUM_CUSTOMERS:,} customers in {elapsed}s!")
print(f"Completed Orders: {kpis[0]:,} | Units Sold: {kpis[1]:,} | Net Revenue: ${kpis[2]:,.2f} | Net Profit: ${kpis[3]:,.2f}")

# 6. Resumen de riesgo de quiebre de stock
stockout_count = cursor.execute("""
SELECT COUNT(*) FROM products WHERE current_stock < reorder_level;
""").fetchone()[0]
print(f"SKUs below reorder threshold: {stockout_count} out of {len(products_data)}")

conn.close()
