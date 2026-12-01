"""Assemble the headline report (traces stripped for a compact payload)."""
from __future__ import annotations

from runner import DEFAULT_K, attribution_accuracy, run_corpus


def build_report(k=DEFAULT_K):
    result = run_corpus(k=k)
    slim = [{key: q[key] for key in
             ("id", "planted_stage", "passes", "k", "any_pass", "all_pass",
              "consistent_answers", "attributed_stage")}
            for q in result["per_question"]]
    acc = attribution_accuracy(result)
    claims = {
        "pass_at_k_exceeds_pass_in_all_k": result["pass_at_k"] > result["pass_in_all_k"],
        "stable_questions_all_pass": all(
            q["all_pass"] for q in slim if q["planted_stage"] is None),
        "attribution_recovers_planted_stage": acc["accuracy"] == 1.0 and acc["checked"] >= 6,
        "every_unstable_question_diverges_somewhere": all(
            q["attributed_stage"] is not None for q in slim
            if q["planted_stage"] is not None),
    }
    claims["all_headline_claims_hold"] = all(claims.values())
    return {"k": result["k"], "seed": result["seed"],
            "n_questions": result["n_questions"],
            "pass_at_1": result["pass_at_1"],
            "pass_at_k": result["pass_at_k"],
            "pass_in_all_k": result["pass_in_all_k"],
            "gap_pass_at_k_minus_all": result["gap_pass_at_k_minus_all"],
            "attribution": acc, "per_question": slim, "claims": claims}
