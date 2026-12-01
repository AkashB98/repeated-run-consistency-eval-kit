"""CLI: run / report / attribute / check / demo.

Exit codes: check 0 = claims hold, 1 = a claim fails, 2 = bad input.
Others: 0 = success, 2 = usage/IO error. Synthetic data only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from report import build_report  # noqa: E402
from runner import DEFAULT_K, attribution_accuracy, run_corpus  # noqa: E402

EXIT_OK, EXIT_FAIL, EXIT_ERROR = 0, 1, 2


def _dump(obj):
    print(json.dumps(obj, indent=2, sort_keys=True))


def cmd_run(args):
    if args.k < 2:
        print("error: k must be >= 2", file=sys.stderr)
        return EXIT_ERROR
    r = run_corpus(k=args.k)
    _dump({"k": r["k"], "pass_at_1": r["pass_at_1"], "pass_at_k": r["pass_at_k"],
           "pass_in_all_k": r["pass_in_all_k"],
           "gap_pass_at_k_minus_all": r["gap_pass_at_k_minus_all"]})
    return EXIT_OK


def cmd_report(args):
    if args.k < 2:
        print("error: k must be >= 2", file=sys.stderr)
        return EXIT_ERROR
    _dump(build_report(k=args.k))
    return EXIT_OK


def cmd_attribute(args):
    r = run_corpus(k=args.k)
    _dump({"attribution": attribution_accuracy(r),
           "per_question": [{"id": q["id"], "planted_stage": q["planted_stage"],
                             "attributed_stage": q["attributed_stage"]}
                            for q in r["per_question"]]})
    return EXIT_OK


def cmd_check(args):
    if getattr(args, "input", None) and not os.path.exists(args.input):
        print(f"error: input not found: {args.input}", file=sys.stderr)
        return EXIT_ERROR
    if args.k < 2:
        print("error: k must be >= 2", file=sys.stderr)
        return EXIT_ERROR
    report = build_report(k=args.k)
    for name, held in sorted(report["claims"].items()):
        print(f"  {name}: {held}")
    if report["claims"]["all_headline_claims_hold"]:
        print("check PASS: all headline claims hold on the seeded data")
        return EXIT_OK
    print("check FAIL: a headline claim does not hold")
    return EXIT_FAIL


def cmd_demo(args):
    import demo as demo_mod
    try:
        return demo_mod.run()
    except AssertionError as exc:
        print(f"demo FAILED: {exc}", file=sys.stderr)
        return EXIT_FAIL


def build_parser():
    p = argparse.ArgumentParser(prog="cli.py",
        description="Repeated-run consistency eval kit (synthetic data only).")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, helptext in (("run", cmd_run, "K runs + headline metrics"),
                               ("report", cmd_report, "full report as JSON"),
                               ("attribute", cmd_attribute, "divergence attribution"),
                               ("check", cmd_check, "CI gate: 0/1/2")):
        sp = sub.add_parser(name, help=helptext)
        sp.add_argument("--k", type=int, default=DEFAULT_K)
        if name == "check":
            sp.add_argument("--input", default=None)
        sp.set_defaults(func=fn)
    sub.add_parser("demo", help="run the end-to-end demo").set_defaults(func=cmd_demo)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
