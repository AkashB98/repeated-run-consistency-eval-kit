"""Golden evals. Deterministic; eval_report.json byte-identical across runs."""
from __future__ import annotations

import io
import json
import os
import sys
from contextlib import redirect_stderr, redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from attribution import attribute  # noqa: E402
from cli import main as cli_main  # noqa: E402
from corpus import build_corpus  # noqa: E402
from policy import run_once  # noqa: E402
from report import build_report  # noqa: E402
from runner import attribution_accuracy, run_corpus  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = []


def check(name, passed, detail=""):
    RESULTS.append({"name": name, "passed": bool(passed), "detail": detail})
    print(f"  [{'PASS' if passed else 'FAIL'}] {name}"
          + (f" - {detail}" if detail else ""))
    return passed


def _run_cli(argv):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        return cli_main(argv)


def main():
    print("== golden evals: repeated-run-consistency-eval-kit ==")
    report = build_report()
    corpus = build_corpus()
    result = run_corpus()

    planted = [q for q in corpus if q["planted_stage"]]
    check("G1 corpus structure: 12 questions, 3 stable, 3 planted per stage",
          len(corpus) == 12
          and sum(1 for q in corpus if q["planted_stage"] is None) == 3
          and all(sum(1 for q in planted if q["planted_stage"] == s) == 3
                  for s in ("retrieval", "reasoning", "tool_choice")),
          f"n={len(corpus)} planted={len(planted)}")

    check("G2 stable questions pass all K runs; no divergence attributed",
          all(q["all_pass"] and q["attributed_stage"] is None
              for q in result["per_question"] if q["planted_stage"] is None),
          "stable ids=" + ",".join(q["id"] for q in result["per_question"]
                                   if q["planted_stage"] is None))

    check("G3 headline gap: pass@k strictly exceeds pass-in-all-k",
          report["pass_at_k"] > report["pass_in_all_k"]
          and report["gap_pass_at_k_minus_all"] > 0,
          f"pass@1={report['pass_at_1']} pass@k={report['pass_at_k']} "
          f"all={report['pass_in_all_k']} gap={report['gap_pass_at_k_minus_all']}")

    acc = attribution_accuracy(result)
    check("G4 attribution recovers the planted stage on every divergent "
          "unstable question", acc["accuracy"] == 1.0 and acc["checked"] >= 6,
          f"checked={acc['checked']} correct={acc['correct']}")

    by_stage = {}
    for q in result["per_question"]:
        if q["planted_stage"]:
            by_stage.setdefault(q["planted_stage"], []).append(
                q["attributed_stage"] == q["planted_stage"])
    check("G5 attribution correct within each planted stage separately",
          len(by_stage) == 3 and all(all(v) for v in by_stage.values()),
          f"stages={ {s: sum(v) for s, v in sorted(by_stage.items())} }")

    again = run_corpus()
    check("G6 fully deterministic: two full runs are identical",
          json.dumps(result, sort_keys=True) == json.dumps(again, sort_keys=True),
          "seeded per question+run+stage")

    zero = [dict(q, noise={s: 0.0 for s in q["noise"]}) for q in corpus]
    zres = run_corpus(corpus=zero)
    check("G7 with all noise knobs at zero every question passes all K runs",
          zres["pass_in_all_k"] == 1.0 and zres["pass_at_1"] == 1.0,
          f"pass_in_all_k={zres['pass_in_all_k']}")

    traces = [run_once(corpus[0], i) for i in range(8)]
    check("G8 aligner returns None for identical traces and the right step "
          "for a hand-built divergence",
          attribute(traces) is None
          and attribute([dict(traces[0], reasoning="average"), traces[0]])
          == "reasoning",
          "hand-built reasoning divergence attributed to reasoning")

    codes = (_run_cli(["check"]), _run_cli(["check", "--k", "1"]),
             _run_cli(["check", "--input", "/tmp/no-such-rrcek-xyz.json"]))
    check("G9 CLI check exit codes 0 / 2 / 2 (pass / bad k / missing file)",
          codes == (0, 2, 2), f"codes={codes}")

    check("G10 report deterministic across rebuilds",
          json.dumps(report, sort_keys=True)
          == json.dumps(build_report(), sort_keys=True), "byte-identical payload")

    passed = sum(1 for r in RESULTS if r["passed"])
    payload = {"total": len(RESULTS), "passed": passed,
               "failed": len(RESULTS) - passed, "results": RESULTS,
               "headline": {"k": report["k"], "n_questions": report["n_questions"],
                            "pass_at_1": report["pass_at_1"],
                            "pass_at_k": report["pass_at_k"],
                            "pass_in_all_k": report["pass_in_all_k"],
                            "gap_pass_at_k_minus_all": report["gap_pass_at_k_minus_all"],
                            "attribution": report["attribution"],
                            "claims": report["claims"]}}
    with open(os.path.join(HERE, "eval_report.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"\n{passed}/{len(RESULTS)} golden evals passed")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
