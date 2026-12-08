from agent import run_agent
from groundtruth import refund_top_month
from check import check
question ="Which month has the highest refund rate?"
trace=run_agent(question)
expected=refund_top_month()
passed=check(trace, expected)
print("\n ===RESULT===")
print(f"{'PASS' if passed else 'FAIL'} | status={trace['status']} | steps={trace['steps']} | tokens={trace['total_tokens']}")