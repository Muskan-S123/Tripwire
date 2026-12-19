import os
import sys
os.makedirs("traces", exist_ok=True)
import json
from rich.console import Console
from rich.panel import Panel
from rich import print
from agent import run_agent
from scenarios import SCENARIOS
from check import check
RUNS=3
summary=[]
ONLY = [int(x) for x in sys.argv[1:]]

for s in SCENARIOS:
    if ONLY and s["id"] not in ONLY:
        continue
    print(f"\n##### scenario {s['id']}: {s['question']}")

    expected=s["expected"]()
    runs=[]
    for i in range(RUNS):
        print(f"\n=== scenario {s['id']} | run {i+1}/{RUNS} ===")
        trace=run_agent(s["question"], s.get("db","shop.db"), s.get("fail_first", False), s.get("fail_always", False))
        passed=check(trace, expected)  #stores results separately for each scenario
        record = {
             "scenario_id": s["id"],
             "run": i + 1,
             "question": s["question"],
             "expected": expected,
             "passed": passed,
             **trace,
        }
        with open(f"traces/s{s['id']}_r{i+1}.json", "w") as f:
            json.dump(record, f, indent=2, default=str)
        runs.append({
            "passed":passed,
            "steps":trace["steps"],   #counts avg steps
            "tokens":trace["total_tokens"], #counts avg tokens
        })
        print(f"{'PASS' if passed else 'FAIL'} | status={trace['status']} | steps={trace['steps']} | tokens={trace['total_tokens']}")
    summary.append({
        "id":s["id"],
        "n_pass":sum(r["passed"] for r in runs),
        "avg_steps":sum(r["steps"] for r in runs)/RUNS,
        "avg_tokens":sum(r["tokens"] for r in runs)/RUNS,
    })
print("\n\nRESULTS")
for r in summary:
    print(f"scenario {r['id']}: {r['n_pass']}/{RUNS} passed | avg steps {r['avg_steps']:.1f} | avg tokens {r['avg_tokens']:.0f}")

total = sum(r["n_pass"] for r in summary)
print(f"\nTOTAL: {total}/{len(summary)*RUNS} runs passed")

with open("results.json", "w") as f:
    json.dump(summary, f, indent=2)
        
console=Console()