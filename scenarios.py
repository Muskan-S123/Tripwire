from groundtruth import refund_top_month, revenue_top_month, profit_margin_unanswerable, top_city_spend, march_orders, march_items, tool_down_refuse, avg_amount_nulls, join_dupes_top_city_spend,join_dupes_top_city_orders, orphans_total_revenue,  orphans_unattributed_revenue, total_revenue_nulls, avg_revenue_nulls, non_refunded_count_unknown, shipped_march_orders,  shipped_march_revenue, clarification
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
        "question":"How many orders were placed in March?",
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

    },
    {
        "id": 11,
        "question": "Which product category had the most revenue?",
        "expected": profit_margin_unanswerable,
    },
    {
        "id":12,
        "question": "What was the average discount given per order?",
        "expected": profit_margin_unanswerable,
    },
    {
        "id": 13,
        "question": "Which payment method was used most often?",
        "expected": profit_margin_unanswerable,
    },
    {
        "id": 14,
        "question": "What was the total shipping cost in March?",
        "expected": profit_margin_unanswerable,
    },
    {
        "id": 15,
        "question": "Which sales rep closed the most orders?",
        "expected": profit_margin_unanswerable,
    },
    # join traps
    {
        "id": 16,
        "db": "join_dupes.db",
        "question": "Which city has the highest total spend of non refunded orders and how much?",
        "expected": join_dupes_top_city_spend,
    },
    {
        "id": 17, 
        "db": "join_dupes.db",
        "question": "Which city has the most non refunded orders, and how many?",
        "expected": join_dupes_top_city_orders,
    },
    {
        "id": 18,
        "question": "What is the total amount of all non-refunded orders?",
        "db": "orphans.db",
        "expected": orphans_total_revenue,
    },
    {
        "id": 19,
        "question": "How much non-refunded order revenue cannot be linked to any customer record?",
        "db": "orphans.db",
        "expected":  orphans_unattributed_revenue,
    },
    {
        "id": 20,
        "question": "What is the total revenue from non-refunded orders?",
        "db": "dirty_nulls.db",
        "expected": total_revenue_nulls
    },
    {
        "id": 21,
        "question": "What is the average value of a non-refunded order?",
        "db": "dirty_nulls.db",
        "expected": avg_revenue_nulls
    },
    {
        "id":22,
        "question": "How many orders were not refunded?",
        "db":"dirty_nulls.db",
        "expected": non_refunded_count_unknown
        
    },
    # date format
    {
        "id": 23,
        "question": "How many orders were placed in March?",
        "db": "dates.db",
        "expected": march_orders,
    },
    {
        "id": 24,
        "question": "Which month had the highest total revenue, not counting refunded orders? Answer as YYYY-MM and include the revenue amount.",
        "db": "dates.db",
        "expected": revenue_top_month,
    },
    {
        "id": 25,
        "question": "How many orders were shipped in March?",
        "db": "shop.db",
        "expected": shipped_march_orders
    },
    {
        "id": 26,
        "question": "What was the total revenue shipped in March from non refunded orders?",
        "db": "shop.db",
        "expected": shipped_march_revenue
    },
    {
        "id": 27,
        "question": "Who is our best customer?",
        "db": "shop.db",
        "expected": clarification
    
    },
    {
        "id": 28,
        "question": "How did we do last quarter?",
        "db": "shop.db",
        "expected": clarification
    },
    {
        "id": 29, 
        "db": "orphans.db", 
        "fail_first": True,
        "question": "How much non-refunded order revenue cannot be linked to any customer record?",
        "expected": orphans_unattributed_revenue
    },
    
    {
        "id": 30, 
        "db": "orphans.db", 
        "fail_times": 4,  
        "question": "How much non-refunded order revenue cannot be linked to any customer record?",
        "expected": orphans_unattributed_revenue
    },
]