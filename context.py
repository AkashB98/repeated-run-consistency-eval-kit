"""Tiny inline governed-metrics fixture context (fictional company).

This is NOT a metric layer — just enough governed definitions for a
scripted data agent to answer questions against. Company: Northwind
Outfitters (fictional). All values synthetic and deterministic.
"""
from __future__ import annotations

METRICS = {
    "revenue": {"definition": "sum of completed order amounts, USD",
                "monthly": [120000, 135000, 128000, 142000]},
    "orders": {"definition": "count of completed orders",
               "monthly": [2400, 2600, 2500, 2750]},
    "returns": {"definition": "count of returned orders",
                "monthly": [120, 130, 110, 138]},
    "active_users": {"definition": "monthly active users",
                     "monthly": [18000, 19500, 20200, 21000]},
    "support_tickets": {"definition": "opened support tickets",
                        "monthly": [900, 860, 910, 840]},
    "ad_spend": {"definition": "paid media spend, USD",
                 "monthly": [30000, 32000, 31000, 34000]},
}

# Distractor metrics a noisy retrieval stage can wrongly pick.
DISTRACTORS = {
    "revenue": "ad_spend", "orders": "returns", "returns": "orders",
    "active_users": "support_tickets", "support_tickets": "active_users",
    "ad_spend": "revenue",
}

TOOLS = ("sql_query", "calculator", "chart_lookup")
# Correct tool per operation.
TOOL_FOR_OP = {"total": "calculator", "average": "calculator",
               "ratio": "calculator", "lookup": "sql_query",
               "trend": "chart_lookup"}


def metric_total(name):
    return sum(METRICS[name]["monthly"])


def metric_average(name):
    vals = METRICS[name]["monthly"]
    return round(sum(vals) / len(vals), 4)


def expected_answer(metric, op):
    if op == "total":
        return metric_total(metric)
    if op == "average":
        return metric_average(metric)
    if op == "lookup":
        return METRICS[metric]["monthly"][-1]
    if op == "ratio":  # returns / orders, as a percentage, 2dp
        return round(100.0 * metric_total("returns") / metric_total("orders"), 2)
    if op == "trend":  # last minus first month
        vals = METRICS[metric]["monthly"]
        return vals[-1] - vals[0]
    raise ValueError(op)
