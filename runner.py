"""Run every question K times and compute consistency metrics."""
from __future__ import annotations

from attribution import attribute
from corpus import build_corpus
from policy import BASE_SEED, run_once

DEFAULT_K = 8


def run_corpus(k=DEFAULT_K, seed=BASE_SEED, corpus=None):
    corpus = corpus if corpus is not None else build_corpus()
    per_question = []
    for q in corpus:
        traces = [run_once(q, i, seed=seed) for i in range(k)]
        passes = sum(1 for t in traces if t["passed"])
        per_question.append({
            "id": q["id"], "text": q["text"],
            "planted_stage": q["planted_stage"],
            "expected": q["expected"],
            "passes": passes, "k": k,
            "pass_at_1_single": traces[0]["passed"],
            "any_pass": passes >= 1,
            "all_pass": passes == k,
            "consistent_answers": len({t["answer"] for t in traces}) == 1,
            "attributed_stage": attribute(traces),
            "traces": traces,
        })
    n = len(per_question)
    total_runs = n * k
    total_passes = sum(q["passes"] for q in per_question)
    return {
        "k": k, "seed": seed, "n_questions": n,
        "pass_at_1": round(total_passes / total_runs, 4),
        "pass_at_k": round(sum(1 for q in per_question if q["any_pass"]) / n, 4),
        "pass_in_all_k": round(sum(1 for q in per_question if q["all_pass"]) / n, 4),
        "gap_pass_at_k_minus_all": round(
            sum(1 for q in per_question if q["any_pass"]) / n
            - sum(1 for q in per_question if q["all_pass"]) / n, 4),
        "per_question": per_question,
    }


def attribution_accuracy(result):
    """Over questions with a planted stage AND observed divergence, how
    often attribution recovers the planted stage."""
    checked = correct = 0
    for q in result["per_question"]:
        if q["planted_stage"] is not None and q["attributed_stage"] is not None:
            checked += 1
            correct += q["attributed_stage"] == q["planted_stage"]
    return {"checked": checked, "correct": correct,
            "accuracy": round(correct / checked, 4) if checked else None}
