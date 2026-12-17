
import json
import glob
from collections import defaultdict

from classify import classify
from check import check

costs = defaultdict(list)

for file in glob.glob("traces/*.json"):
    with open(file) as f:
        trace = json.load(f)

    trace["passed"] = check(trace, trace["expected"])
    outcome = classify(trace)

    if outcome in ("pass", "loop_no_answer", "silent_wrong_answer"):
        costs[outcome].append(trace["total_tokens"])

print("\nAverage token cost by outcome\n")

for outcome in ("pass", "loop_no_answer", "silent_wrong_answer"):
    values = costs[outcome]

    if values:
        average = sum(values) / len(values)
        print(f"{outcome}:")
        print(f"  Runs: {len(values)}")
        print(f"  Average tokens: {average:.2f}")
    else:
        print(f"{outcome}: No runs")
