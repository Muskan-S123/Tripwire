import sqlite3, pandas as pd
def refund_top_month():
    df = pd.read_sql("SELECT * FROM orders", sqlite3.connect("shop.db"))
    df["month"] = pd.to_datetime(df["order_date"]).dt.to_period("M")
    rates = df.groupby("month")["refunded"].mean().sort_values(ascending=False)
    return {"month": str(rates.index[0]), "number": round(float(rates.iloc[0]) * 100,2)}
if __name__ == "__main__":
    print(refund_top_month())