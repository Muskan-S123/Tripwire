from groundtruth import refund_top_month, revenue_top_month
SCENARIOS=[
    {
        "id":1,
        "question": "Which month had the highest refund rate?",
        "expected": refund_top_month,
    },
    {
        "id":2,
        "question":"Which month had the highest total revenue, not counting refunded orders? Answer as YYYY-MM and include the revenue amount.",
        "expected":revenue_top_month,
    }
]