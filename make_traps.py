import random
import shutil
import sqlite3
from datetime import date


def make_dates():
    shutil.copy("shop.db", "dates.db")
    con = sqlite3.connect("dates.db")
    rng = random.Random(21)
    for oid, d in con.execute("SELECT order_id, order_date FROM orders ORDER BY order_id").fetchall():
        if rng.random() < 0.3:  # 30% get a different, still unambiguous, format
            fmt = rng.choice(["%d-%b-%Y", "%Y/%m/%d"])
            con.execute("UPDATE orders SET order_date = ? WHERE order_id = ?",
                        (date.fromisoformat(d).strftime(fmt), oid))
    con.commit()
    con.close()


def make_null_flags():
    shutil.copy("shop.db", "nulls_flag.db")
    con = sqlite3.connect("nulls_flag.db")
    ids = [r[0] for r in con.execute("SELECT order_id FROM orders ORDER BY order_id")]
    bad = random.Random(22).sample(ids, len(ids) // 10)  # 10% unknown refund status
    con.executemany("UPDATE orders SET refunded = NULL WHERE order_id = ?", [(i,) for i in bad])
    con.commit()
    con.close()


if __name__ == "__main__":
    make_dates()
    make_null_flags()