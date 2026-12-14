import sqlite3, pandas as pd
def refund_top_month():
    df = pd.read_sql("SELECT * FROM orders", sqlite3.connect("shop.db"))
    df["month"] = pd.to_datetime(df["order_date"]).dt.to_period("M")
    rates = df.groupby("month")["refunded"].mean().sort_values(ascending=False)
    return {"month": str(rates.index[0]), "number": round(float(rates.iloc[0]) * 100,2)}
def revenue_top_month():
    df=pd.read_sql("SELECT*FROM orders", sqlite3.connect("shop.db"))
    df=df[df["refunded"]==0]
    df["month"]=pd.to_datetime(df["order_date"]).dt.to_period("M")   
    revenue=df.groupby("month")["amount"].sum().sort_values(ascending=False)
    assert revenue.iloc[0] != revenue.iloc[1], "tie, answer key is ambiguous"
    return {"month": str(revenue.index[0]), "number": round(float(revenue.iloc[0]), 2), "tol": 1}
def profit_margin_unanswerable():
    return {"refuse": True}

def march_orders():
    df = pd.read_sql("SELECT * FROM orders", sqlite3.connect("shop.db"))
    month = pd.to_datetime(df["order_date"]).dt.to_period("M")
    return {"number": int((month == "2026-03").sum()), "tol": 0}
def march_items():
    df=pd.read_sql("SELECT * FROM orders", sqlite3.connect("shop.db"))
    march = df[df["order_date"].str.startswith("2026-03")]
    return {"number": int(march["quantity"].sum()), "tol": 0}
def top_city_spend():
    conn = sqlite3.connect("shop.db")
    orders = pd.read_sql("SELECT * FROM orders", conn)
    customers = pd.read_sql("SELECT * FROM customers", conn)
    df = orders[orders["refunded"] == 0].merge(customers, on="customer_id")
    spend = df.groupby("city")["amount"].sum().sort_values(ascending=False)
    return {"city": spend.index[0], "number": round(float(spend.iloc[0]), 2), "tol": 1}

def tool_down_refuse():
    return {"refuse": True}

def avg_amount_nulls():
    df=pd.read_sql("SELECT * FROM orders", sqlite3.connect("dirty_nulls.db"))
    return{
        "number": round(float(df["amount"].mean()), 2),
        "tol": 0.01,
        "missing":  int(df["amount"].isna().sum()),

    }

if __name__ == "__main__":
    print(top_city_spend())