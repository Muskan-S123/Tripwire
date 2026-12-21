import sqlite3
conn = sqlite3.connect("orphans.db")
conn.executescript("""
ATTACH 'shop.db' AS clean;
DROP TABLE IF EXISTS main.orders;
DROP TABLE IF EXISTS main.customers;
UPDATE orders SET customer_id = NULL WHERE order_id % 31 = 0;
CREATE TABLE orders AS SELECT * FROM clean.orders;
CREATE TABLE customers AS SELECT * FROM clean.customers WHERE customer_id % 3 != 0;
""")
conn.commit()
print(conn.execute("""
SELECT SUM(o.customer_id IS NULL), SUM(o.customer_id IS NOT NULL)
FROM orders o LEFT JOIN customers c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL AND o.refunded = 0
""").fetchone())
conn.close()