import json, glob, re
from collections import Counter
from check import check
def toks(text):
    return [
        x.replace(",", "").rstrip(".")
        for x in re.findall(r"\d[\d,]*\.?\d*", str(text))
    ]
def grounded(s, pool):
    d = len(s.split(".")[1]) if "." in s else 0
    n = round(float(s), d)

    return any(
        round(a, d) == n or round(a * 100, d) == n
        for a in pool
    )
# classify each trace
def classify(t):   # t refers to trace
    if t["status"] in ("api_error", "quota_exhausted"):
        return "infra"
    
    if t["status"] == "stopped":
        return "stopped_by_breaker"  #breaker added 

    if t["status"] != "success" or not t.get("answer"):
        return "loop_no_answer"
    if t.get("expected", {}).get("refuse") and t["passed"]:
        return "pass"
    
    #check for hallucinated number

    results=" ".join(str(e["result"]) for e in t.get("log", []))
    pool = [float(x) for x in toks(results)]
    made_up = [x for x in toks(t["answer"]) if not grounded(x, pool)]
    if t.get("tool_calls", 0)==0 or made_up:
        return "hallucinated"
    if t["passed"]:
        return "pass"
    return "silent_wrong_answer"

if __name__ == "__main__":
    #read all traces
    rows = []
    for f in sorted(glob.glob("traces/*.json")):
        t = json.load(open(f))
        t["passed"] = check(t, t["expected"])
        rows.append((t["scenario_id"], t["run"], classify(t)))

    for sid, run, label in rows:
        print(f"s{sid} r{run}: {label}")

    print("\n", Counter(l for _, _, l in rows))