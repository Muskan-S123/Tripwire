import re

def check(trace, expected):
    answer = (trace["answer"] or "").replace(",", "")

    if "month" in expected and expected["month"] not in answer:
        return False

    if "number" in expected:
        numbers = [float(n) for n in re.findall(r"\d+\.?\d*", answer)]
        tol = expected.get("tol", 0.1)
        if not any(abs(n - expected["number"]) <= tol for n in numbers):
            return False

    return True