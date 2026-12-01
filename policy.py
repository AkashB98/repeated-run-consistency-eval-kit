"""Scripted three-stage data-agent policy with per-stage seeded noise.

Stages: retrieval (pick the metric), reasoning (pick the operation
formula), tool_choice (pick the tool). Each stage consults its own noise
knob from the question: with probability knob, that stage deviates on
this run (seeded per question+run+stage, fully deterministic). A
deviation at any stage makes the final answer wrong — which stage went
first is visible in the trace, and that is what attribution reads.
"""
from __future__ import annotations

import random

from context import DISTRACTORS, TOOL_FOR_OP, TOOLS, expected_answer

BASE_SEED = 42


def _deviates(seed, qid, run_idx, stage, knob):
    if knob <= 0.0:
        return False
    rng = random.Random(f"{seed}:{qid}:{run_idx}:{stage}")
    return rng.random() < knob


def run_once(question, run_idx, seed=BASE_SEED):
    """Run the policy once; return a trace dict with the final answer."""
    qid, noise = question["id"], question["noise"]
    trace = {"question_id": qid, "run": run_idx}

    # Stage 1: retrieval
    metric = question["metric"]
    if _deviates(seed, qid, run_idx, "retrieval", noise["retrieval"]):
        metric = DISTRACTORS[metric]
    trace["retrieval"] = metric

    # Stage 2: reasoning (operation actually applied)
    op = question["op"]
    if _deviates(seed, qid, run_idx, "reasoning", noise["reasoning"]):
        op = "total" if op != "total" else "average"
    trace["reasoning"] = op

    # Stage 3: tool choice
    tool = TOOL_FOR_OP[question["op"]]
    if _deviates(seed, qid, run_idx, "tool_choice", noise["tool_choice"]):
        tool = next(t for t in TOOLS if t != tool)
    trace["tool_choice"] = tool

    # Final answer: correct only if retrieval+reasoning were right AND
    # the right tool ran (a wrong tool returns a stale/lookup value).
    if metric != question["metric"] or op != question["op"]:
        answer = expected_answer(metric, op)
    elif tool != TOOL_FOR_OP[question["op"]]:
        answer = expected_answer(question["metric"], "lookup")
        if answer == question["expected"]:  # lookup ops: force a wrong value
            answer = expected_answer(question["metric"], "total")
    else:
        answer = question["expected"]
    trace["answer"] = answer
    trace["passed"] = answer == question["expected"]
    return trace
