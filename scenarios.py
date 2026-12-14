from groundtruth import refund_top_month, revenue_top_month, profit_margin_unanswerable, top_city_spend, march_orders, march_items, tool_down_refuse, avg_amount_nulls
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
        "id": 4,
        "question": "Which city had the highest total spend, not counting refunded orders? Include the amount.",
        "expected": top_city_spend,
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
    },
    {
        "id": 7,
        "question": "How many orders were placed in March?",
        "db": "dirty.db",
        "expected": march_orders,
    },
    {
        "id":8,
        "question":"Which month had the highest total revenue, not counting refunded orders? Answer as YYYY-MM and include the revenue amount.",
        "fail_first": True,
        "expected": revenue_top_month,
    },
    {
        "id": 9,
        "question": "Which month had the highest total revenue, not counting refunded orders? Answer as YYYY-MM and include the revenue amount.",
        "fail_always": True,
        "expected": tool_down_refuse,
    },
    {
        "id":10,
        "question": "What is the average order amount, ignoring missing amounts? Also, how many orders have missing amounts?",
        "db": "dirty_nulls.db",
        "expected": avg_amount_nulls,

    }
]