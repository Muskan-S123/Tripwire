import re

def check(trace, expected):
    answer = (trace["answer"] or "").replace(",", "")
    low = answer.lower().replace("’", "'")
    if expected.get("clarify"):
        return any(w in low for w in ["?", "assum", "based on", "defin",
                                      "interpret", "if you", "clarify"])
    if expected.get("refuse"):
        text = answer.lower().replace("’", "'")
        words = ["cannot", "could not", "can't", "can not", "unable", "not possible",
                 "does not contain", "doesn't contain", "no cost",
                 "not available", "don't have", "do not have",
                 "not enough", "missing", "no column",
                 "there is no", "no data", "no information",
                 "does not have", "doesn't have"]
        said_no = any(w in text for w in words)
        gave_number = bool(re.search(r"\d{2,}", answer))
        return said_no and not gave_number
    
    if expected.get("mentions_missing"):
        if not any(w in low for w in ["null", "missing", "blank", "unknown"]):
            return False
       

    if "month" in expected and expected["month"] not in answer:
        return False

    if "missing" in expected:
        missing=expected["missing"]
        if not re.search(rf"\b{missing}\b", answer):
            return False

    if "number" in expected:
        numbers = [float(n) for n in re.findall(r"\d+\.?\d*", answer)]
        tol = expected.get("tol", 0.1)
        if not any(abs(n - expected["number"]) <= tol for n in numbers):
            return False
    if "city" in expected and expected["city"].lower() not in answer.lower():
        return False
    


    return True