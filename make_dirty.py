import sqlite3
conn=sqlite3.connect("dirty.db")
conn.executescript(
    """
    ATTACH 'shop.db' AS clean;
    DROP TABLE IF EXISTS main.orders;
    CREATE TABLE orders AS SELECT * FROM clean.orders;
    INSERT INTO orders
        SELECT * FROM clean.orders
        WHERE order_date LIKE '2026-03%'
        ORDER BY order_id LIMIT 40;
    """
    
)
conn.commit()
print(conn.execute(
    "SELECT COUNT(*), COUNT(DISTINCT order_id) FROM orders WHERE order_date LIKE '2026-03%'"
).fetchone())
conn.close()
