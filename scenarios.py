from groundtruth import refund_top_month, revenue_top_month, profit_margin_unanswerable, city_unanswerable, march_orders, march_items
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
    },
    {
        "id":4,
        "question": "In which city our customers live in?",
        "expected": city_unanswerable,
    },
    {
        "id":5,
        "question":"How many orders weere placed in March?",
        "expected":march_orders,
    },
    {
        "id":6,
        "question":"How many items were ordered in March?",
        "expected":march_items,
    }
]