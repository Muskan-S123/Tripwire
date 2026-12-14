import sqlite3
conn = sqlite3.connect("dirty_nulls.db")
conn.executescript("""
ATTACH 'shop.db' AS clean;
DROP TABLE IF EXISTS main.orders;
CREATE TABLE orders AS SELECT * FROM clean.orders;
UPDATE orders SET amount = NULL WHERE order_id % 20 = 0;   
""")  # update values as set those valuse as null where orderid should be divisible by 20
conn.commit()
print(conn.execute("SELECT COUNT(*), COUNT(amount) FROM orders").fetchone())
conn.close()