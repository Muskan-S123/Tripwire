import random, sqlite3
from datetime import date, timedelta
import pandas as pd
random.seed(42)
ship_rng=random.Random(7)
qty_rng=random.Random(11)
city_rng=random.Random(13)
# making database and table
conn=sqlite3.connect("shop.db")
conn.executescript(  # send sql to create table
    """
    DROP TABLE IF EXISTS orders;
    CREATE TABLE orders (
        order_id    INTEGER PRIMARY KEY,
        order_date  TEXT,
        customer_id INTEGER,
        amount      REAL,
        refunded    INTEGER,
        ship_date   TEXT,
        quantity    INTEGER
        
    );
    DROP TABLE IF EXISTS customers;
    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        city        TEXT
    );
    
    """
)
start=date(2026,1,1)
rows=[]
# generating 5000 fake orders and pick a random day and refund probability
for i in range (1,5001):
    d=start+timedelta(days=random.randint(0,364))
    p=0.15 if d.month == 7 else 0.05
    rows.append(
        (
        i,
        d.isoformat(), 
        random.randint(1, 800), 
        round(random.uniform(5, 200), 2), 
        int(random.random()<p),
        (d+timedelta(days=ship_rng.randint(2,10))).isoformat(),
        qty_rng.randint(1,5),
       
        )
    )
conn.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", rows) #insert 5000 values into the table
conn.commit()
cities= ["Ahmedabad", "Mumbai", "Delhi", "Pune", "Surat"]
customers = [(i, city_rng.choice(cities)) for i in range(1, 801)]
conn.executemany("INSERT INTO customers VALUES (?,?)", customers)
conn.commit()
        
df=pd.read_sql("SELECT*FROM orders", conn) # tells pandas which database to read
df["month"] = pd.to_datetime(df["order_date"]).dt.month
rates = df.groupby("month")["refunded"].mean()
print("Refund rate by month:\n", rates.round(4))
print("\nGROUND TRUTH -> month with highest refund rate:", rates.idxmax())
conn.close()
