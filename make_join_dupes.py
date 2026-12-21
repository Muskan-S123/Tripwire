import sqlite3
conn = sqlite3.connect("join_dupes.db")
conn.executescript("""
ATTACH 'shop.db' AS clean;
DROP TABLE IF EXISTS main.orders;
DROP TABLE IF EXISTS main.customers;
CREATE TABLE orders AS SELECT * FROM clean.orders;
CREATE TABLE customers AS SELECT * FROM clean.customers;
INSERT INTO customers SELECT * FROM clean.customers WHERE customer_id % 4 = 0;
""")
conn.commit()
print(conn.execute("SELECT COUNT(*), COUNT(DISTINCT customer_id) FROM customers").fetchone())
conn.close()
