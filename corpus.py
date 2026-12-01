"""Business-question corpus with a planted variance source per question.

Each question names exactly one stage (retrieval / reasoning / tool_choice)
whose noise knob is turned up, or is stable (all knobs zero). That planted
stage is the golden label the attribution evals must recover.
"""
from __future__ import annotations

from context import expected_answer

STAGES = ("retrieval", "reasoning", "tool_choice")
NOISE = 0.5  # per-run deviation probability on the planted stage

# (id, text, metric, op, planted_stage or None)
_QUESTIONS = [
    ("q01", "What was total revenue over the last four months?", "revenue", "total", None),
    ("q02", "How many orders were placed in total?", "orders", "total", None),
    ("q03", "What is the average monthly active user count?", "active_users", "average", None),
    ("q04", "What was total ad spend?", "ad_spend", "total", "retrieval"),
    ("q05", "How many support tickets were opened in total?", "support_tickets", "total", "retrieval"),
    ("q06", "What is total revenue?", "revenue", "total", "retrieval"),
    ("q07", "What is the average monthly order count?", "orders", "average", "reasoning"),
    ("q08", "What is the return rate as a percentage of orders?", "returns", "ratio", "reasoning"),
    ("q09", "How much did active users grow from first to last month?", "active_users", "trend", "reasoning"),
    ("q10", "What was revenue in the most recent month?", "revenue", "lookup", "tool_choice"),
    ("q11", "How much did support tickets change from first to last month?", "support_tickets", "trend", "tool_choice"),
    ("q12", "What were total returns?", "returns", "total", "tool_choice"),
]


def build_corpus():
    corpus = []
    for qid, text, metric, op, planted in _QUESTIONS:
        knobs = {s: 0.0 for s in STAGES}
        if planted is not None:
            knobs[planted] = NOISE
        corpus.append({
            "id": qid, "text": text, "metric": metric, "op": op,
            "expected": expected_answer(metric, op),
            "planted_stage": planted, "noise": knobs,
        })
    return corpus
