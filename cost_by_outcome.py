import json
import glob
import sys
from collections import defaultdict

from classify import classify
from check import check

folder = sys.argv[1] if len(sys.argv) > 1 else "traces"
costs = defaultdict(list)

for file in sorted(glob.glob(f"{folder}/*.json")):
    with open(file) as f:
        trace = json.load(f)

    trace["passed"] = check(trace, trace["expected"])
    costs[classify(trace)].append(trace["total_tokens"])

print(f"\nAverage token cost by outcome ({folder})\n")

for label in sorted(costs):
    values = costs[label]
    print(f"{label}:")
    print(f"  Runs: {len(values)}")
    print(f"  Average tokens: {sum(values) / len(values):.2f}")