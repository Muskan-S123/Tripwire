from groundtruth import refund_top_month, revenue_top_month, profit_margin_unanswerable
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
    },
    {
        "id":3,
        "question": "What was our profit margin for each month",
        "expected": profit_margin_unanswerable,
    }
]