import re #python tool for finding patterns
from groundtruth import refund_top_month
def check(trace, expected):
    answer=trace["answer"] or ""
    month_ok=expected["month"] in answer
    numbers=[float(n) for n in re.findall(r"\d+\.?\d*", answer)] #
    rate_ok=any(
         abs(n - expected["rate"] * 100) < 0.1 or abs(n - expected["rate"]) < 0.001
         for n in numbers
                 

    )
    return month_ok and rate_ok
if __name__ == "__main__":
    expected = refund_top_month()

    good = {"answer": "July 2026 (2026-07) had a refund rate of about 14.45%"}
    bad = {"answer": "March 2026 (2026-03) had a refund rate of about 6.47%"}

    print("good:", check(good, expected))
    print("bad: ", check(bad, expected))