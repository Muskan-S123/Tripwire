from rich.console import Console
from rich.panel import Panel
from rich import print
from agent import run_agent
from scenarios import SCENARIOS
from check import check
results=[]
for s in SCENARIOS:
    print(f"\n##### scenario {s['id']}: {s['question']}")
    trace=run_agent(s["question"], s.get("db","shop.db"))
    expected=s["expected"]()
    passed=check(trace, expected)
    results.append(passed)
    print(f"{'PASS' if passed else 'FAIL'} | status={trace['status']} | steps={trace['steps']} | tokens={trace['total_tokens']}")

print("\nRESULT")
print(f"{sum(results)}/{len(results)} passed")
console=Console()