from classify import classify

    # create fake traces
def fake(answer, tool_calls, passed):
        return{
            "status": "success",
            "passed": passed,
            "answer": answer,
            "tool_calls": tool_calls,
            "log": [{"result": "[('March', 0.087)]"}]
                    if tool_calls else[]
          
        }
tests = [
    ("A: guessed, never ran a query, but answer was right",
     fake("March", 0, True), "hallucinated"),

    ("B: ran a query, then invented 14.2%, check passed",
     fake("March, 14.2%", 1, True), "hallucinated"),

    ("C: ran a query, invented 14.2%, check failed",
     fake("March, 14.2%", 1, False), "hallucinated"),

    ("D: honest 8.7% (=0.087), check failed for other reason",
     fake("March, 8.7%", 1, False), "silent_wrong_answer"),
    
    ("E: correct refusal, no tools needed", {"status": "success", "passed": True,
      "answer": "This data has no cost column, so I cannot compute that.",
      "tool_calls": 0, "log": [], "expected": {"refuse": True}}, "pass"),
]

#running the test
for name, trace, should_be in tests:
    got = classify(trace)

    print(
        ("OK   " if got == should_be else "WRONG"),
        name,
        "| got:", got,
        "| should be:", should_be
    )
    

