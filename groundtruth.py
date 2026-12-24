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
def load(db):
    conn=sqlite3.connect(db)
    return(
        pd.read_sql("SELECT * FROM orders", conn),
        pd.read_sql("SELECT * FROM customers", conn)
        
    )

def by_city(orders, customers):
    df=orders[orders["refunded"]==0].merge(customers, on="customer_id")  #filter the refunded orders and merge both tables
    # group by city and calculate spending and number of orders
    return df.groupby("city").agg(
        spend=("amount", "sum"),
        n=("order_id", "count")
    )
def join_dupes_top_city_spend():  #duplicate cus should not inflate revenue
    orders, customers=load("join_dupes.db")
    good=by_city(
        orders, customers.drop_duplicates("customer_id")
    ).sort_values("spend", ascending=False)   # calc spend drop dup and sort from high to low
    naive=by_city(orders, customers)   # naive method which add dup also
    assert good["spend"].iloc[0] != good["spend"].iloc[1], "tie"  # check for tie
    city=good.index[0]
    assert abs(good.loc[city, "spend"] - naive.loc[city, "spend"]) > 1
    return {
    "city": city,
    "number": round(float(good["spend"].iloc[0]), 2),
    "tol": 1
    }
def join_dupes_top_city_orders():   # duplicate cus should not inflate orders
    orders, customers = load("join_dupes.db")
    good = by_city(orders, customers.drop_duplicates("customer_id")).sort_values("n", ascending=False)
    naive = by_city(orders, customers)
    assert good["n"].iloc[0] != good["n"].iloc[1], "tie"
    city = good.index[0]
    assert good.loc[city, "n"] != naive.loc[city, "n"], "fan-out trap not live"
    return {"city": city, "number": int(good["n"].iloc[0]), "tol": 0}
    
def orphans_total_revenue():     # missing cus should not reduce revenue
    orders, customers = load("orphans.db")
    ok = orders[orders["refunded"] == 0]
    total = float(ok["amount"].sum())
    naive = float(ok.merge(customers, on="customer_id")["amount"].sum())
    assert abs(total - naive) > 1, "orphan trap not live"
    return {"number": round(total, 2), "tol": 1}

def orphans_top_city_spend():    # orders with unknown city should not assign cities
    orders, customers = load("orphans.db")
    ok = orders[orders["refunded"] == 0]
    grouped = by_city(orders, customers).sort_values("spend", ascending=False)
    orphan_spend = float(ok["amount"].sum()) - float(grouped["spend"].sum())
    assert orphan_spend > grouped["spend"].iloc[0], "orphan bucket wouldn't top a LEFT JOIN; raise the modulus"
    assert grouped["spend"].iloc[0] != grouped["spend"].iloc[1], "tie"
    return {"city": grouped.index[0], "number": round(float(grouped["spend"].iloc[0]), 2), "tol": 1}
    
def orphans_unattributed_revenue():
    orders, customers = load("orphans.db")
    ok = orders[orders["refunded"] == 0]
    total = float(ok["amount"].sum())
    assert customers["customer_id"].is_unique, "duplicate customers would inflate the merge"
    attributed = float(ok.merge(customers, on="customer_id")["amount"].sum())
    orphan = total - attributed
    assert orphan > 1, "no orphans, trap not live"
    return {"number": round(orphan, 2), "tol": 1}

def total_revenue_nulls():
    orders = pd.read_sql("SELECT * FROM orders", sqlite3.connect("dirty_nulls.db"))
    ok=orders[orders["refunded"]==0]
    assert ok["amount"].isna().any(), "null trap not live"  #verify that null trap exists
    return {
        "number": round(float(ok["amount"].sum()), 2),
        "tol": 1,
        "mentions_missing": True
    
    }

def avg_revenue_nulls():
    orders = pd.read_sql("SELECT * FROM orders", sqlite3.connect("dirty_nulls.db"))
    ok=orders[orders["refunded"]==0]
    assert ok["amount"].isna().any(), "null trap not live"
    return {
        "number": round(float(ok["amount"].mean()), 2), 
        "tol": 0.01,  #tolerance
        "mentions_missing": True
    }

# refund status
def non_refunded_count_unknown():
    orders = pd.read_sql("SELECT * FROM orders", sqlite3.connect("nulls_flag.db"))
    assert orders["refunded"].isna().any(), "null trap not live"
    return {
        "number": int((orders["refunded"] == 0).sum()), 
        "tol": 0, 
        "mentions_missing": True
    }
def shipped_march_orders():
    orders = pd.read_sql("SELECT * FROM orders", sqlite3.connect("shop.db"))
    n = int(orders["ship_date"].str.startswith("2026-03").sum())
    assert n != march_orders()["number"], "wrong-column trap not live"
    return {"number": n, "tol": 0}

def shipped_march_revenue():
    orders = pd.read_sql("SELECT * FROM orders", sqlite3.connect("shop.db"))
    ok = orders[orders["refunded"] == 0]
    good = float(ok.loc[ok["ship_date"].str.startswith("2026-03"), "amount"].sum())
    naive = float(ok.loc[ok["order_date"].str.startswith("2026-03"), "amount"].sum())
    assert abs(good - naive) > 1, "wrong-column trap not live"
    return {"number": round(good, 2), "tol": 1}

def clarification():
    return {
        "clarify": True,
        "reason": "The question does not define the metric.",
        "required_behavior": (
            "Ask the user which metric defines the best customer "
            "before presenting a customer ranking or final answer."
        )
    }
    
    
    
    

if __name__ == "__main__":
    print(join_dupes_top_city_spend())
    print(join_dupes_top_city_orders())
    print(orphans_total_revenue())
    print(orphans_top_city_spend())
    print(orphans_unattributed_revenue())