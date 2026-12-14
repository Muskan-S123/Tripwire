import json, glob, re
from check import check
def numbers_in(text): #extracts numbers from text
    return [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", str(text))]
# classify each trace
def classify(t):   # t refers to trace
    if t["status"] in ("api_error", "quota_exhausted"):
        return "infra"
    if t["passed"]:
        return "pass"
    if t["status"] != "success":
        return "loop_no_answer"
    
    #check for hallucinated number
    ans_nums=numbers_in(t.get("answer", ""))
    results=" ".join(str(e["result"]) for e in t.get("log", []))
    if t.get("tool_calls", 0)==0 or(
        ans_nums and not any(n in numbers_in(results) for n in ans_nums)
    ):
        return "hallucinated"
    return "silent_wrong_answer"  #agent gave wrong answer without detecting

#read all traces
rows = []
for f in sorted(glob.glob("traces/*.json")):
    t = json.load(open(f))
    t["passed"] = check(t, t["expected"]) 
    rows.append((t["scenario_id"], t["run"], classify(t)))

for sid, run, label in rows:
    print(f"s{sid} r{run}: {label}")

from collections import Counter
print("\n", Counter(l for _, _, l in rows))
    