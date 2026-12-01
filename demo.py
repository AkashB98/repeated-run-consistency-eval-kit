"""End-to-end demo: corpus -> K runs per question -> headline gap ->
divergence attribution vs planted stages. SYNTHETIC DATA ONLY."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cli import EXIT_OK, main as cli_main  # noqa: E402
from report import build_report  # noqa: E402


def run():
    print("== repeated-run-consistency-eval-kit demo ==")
    report = build_report()
    print(f"\n== 1. corpus: {report['n_questions']} business questions, "
          f"K={report['k']} runs each ==")
    for q in report["per_question"]:
        print(f"   {q['id']}: planted={q['planted_stage'] or 'stable':<12} "
              f"passes={q['passes']}/{q['k']} attributed={q['attributed_stage']}")
    print("\n== 2. headline: the same agent, three honest numbers ==")
    print(f"   pass@1        = {report['pass_at_1']}")
    print(f"   pass@k        = {report['pass_at_k']}  (solved at least once in K)")
    print(f"   pass-in-all-k = {report['pass_in_all_k']}  (solved every time)")
    print(f"   gap           = {report['gap_pass_at_k_minus_all']}")
    assert report["pass_at_k"] > report["pass_in_all_k"]
    assert all(q["all_pass"] for q in report["per_question"]
               if q["planted_stage"] is None)
    print("\n== 3. divergence attribution vs planted stage ==")
    acc = report["attribution"]
    print(f"   checked={acc['checked']} correct={acc['correct']} "
          f"accuracy={acc['accuracy']}")
    assert acc["accuracy"] == 1.0
    print("\n== 4. CLI check gate ==")
    code = cli_main(["check"])
    print(f"   check exit={code}")
    assert code == EXIT_OK
    assert report["claims"]["all_headline_claims_hold"] is True
    print("\nDemo OK: single-run scores overstate reliability; the gap and "
          "its stage attribution are the deliverable.")
    return 0


if __name__ == "__main__":
    sys.exit(run())
