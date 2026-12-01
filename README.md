# repeated-run-consistency-eval-kit

**What this proves about Akash:** he knows a single eval run of a nondeterministic agent is a coin flip dressed as a measurement — so he runs every question K times, reports pass@1, pass@k, and pass-in-all-k side by side, and when the numbers disagree he can point at *which stage* of the agent diverged first: retrieval, reasoning, or tool choice.

Motivated by analytics-engineering eval practice (e.g. Braintrust-style evals checking a data agent's answers against real business questions) and recent work showing single-run agent evals systematically overstate reliability.

> **Synthetic data only.** The company (Northwind Outfitters), its metrics, and every question are deterministic seeded fixtures. No real data, no personal data, no network, no API keys, no LLM calls.

Stdlib-only Python 3. Zero third-party imports.

## The headline (12 questions, K = 8 runs each, seed 42)

| Metric | Value | Meaning |
|---|---|---|
| pass@1 | **0.6354** | average pass rate of a single run |
| pass@k | **1.0000** | fraction of questions solved *at least once* in 8 runs |
| pass-in-all-k | **0.2500** | fraction of questions solved *every* time in 8 runs |
| gap (pass@k − pass-in-all-k) | **0.7500** | the reliability a single run hides |

Read one way, this agent "solves everything" (pass@k = 1.0). Read honestly, only 3 of 12 questions — exactly the planted-stable ones — come back right every time. A single-run eval would report something near 0.64 and call it the agent's score; which of the three numbers a team ships against is a product decision, and this kit makes them choose with the gap on the table.

## How the variance is planted (no vague LLM simulation)

The agent is a scripted three-stage policy over a tiny inline governed-metrics fixture (deliberately *not* a metric layer — a handful of defined metrics is enough context):

1. **Retrieval** — pick the metric the question needs
2. **Reasoning** — pick the operation (total / average / ratio / lookup / trend)
3. **Tool choice** — pick the tool (calculator / sql_query / chart_lookup)

Each stage has its **own seeded noise knob** per question. Nine of the twelve questions plant variance in exactly one stage (knob 0.5, three questions per stage); three are stable (all knobs zero). The planted stage is the golden label. Deviation is seeded per question + run + stage, so every run is reproducible and the eval report is byte-identical across runs.

## Divergence attribution

For each question, a simple step aligner compares the K traces and finds the **first step where runs disagree**. Because only one stage per question has its knob up, the first divergent step should be the planted stage — and the evals check exactly that:

- Attribution checked on **9/9** divergent unstable questions, correct on **9/9** (accuracy 1.0), and correct within each stage separately (3/3 retrieval, 3/3 reasoning, 3/3 tool choice).
- Stable questions never diverge and are never attributed.
- With all knobs forced to zero, every question passes all K runs (pass-in-all-k = 1.0) — the variance is the knobs, not the harness.

In a real agent the aligner is the interesting part (traces differ in length and wording); here traces are fixed-shape, so alignment is exact — see honest limits.

## How this differs from the sibling trace kits

Two sibling kits already exist: **tool-call-trace-replay** and **trace-diff-visualizer**. Both diff *two snapshots* — a trace from before a code change against a trace from after — to answer "what did my change break?" This kit measures something different: **run-to-run variance of the same, unchanged setup**. No code changed between runs; the agent disagrees with *itself*, and the deliverable is the size of that self-disagreement (the pass@k vs pass-in-all-k gap) plus which stage introduces it. Snapshot diffing catches regressions; repeated-run consistency catches unreliability that was always there.

## Quickstart

```bash
python3 demo.py                          # end to end with asserts
python3 cli.py run                       # headline metrics at K=8
python3 cli.py report                    # full report as JSON
python3 cli.py attribute                 # per-question attribution vs planted
python3 cli.py check; echo $?            # 0 = every headline claim holds
python3 -m unittest discover -s tests    # 22 tests
python3 evals/run_evals.py               # 10 golden evals
```

`check` exit codes: **0** = every headline claim holds, **1** = a claim does not hold, **2** = bad input (e.g. K below 2, or a named input file that does not exist). Deliberately skipped: the unbiased pass@k estimator from the literature — with a scripted policy the empirical fractions are the honest, explainable numbers, and an estimator for sampling-without-replacement adds machinery this POC does not need.

## How this maps to a customer POC

- **Pre-declared K and acceptance bar:** the customer fixes K and the ship bar up front — e.g. "no question class ships below pass-in-all-k 0.9" — so consistency is an acceptance criterion, not a post-hoc observation.
- **Stage attribution as the fix list:** a failing POC does not end with "the agent is flaky"; it ends with "retrieval diverges on revenue questions" — a named stage a team can harden (better metric definitions, constrained decoding, tool allowlists) and re-measure.
- **Re-measurement is the deliverable:** after a fix, the same corpus and seeds rerun and the gap either closes or it does not — progress is a number moving, not a vibe.

## Architecture

| Module | Job |
|---|---|
| `context.py` | Tiny inline governed-metrics fixture (fictional company), distractors, tool map, expected answers |
| `corpus.py` | 12 business questions; planted stage + per-stage noise knobs per question |
| `policy.py` | Scripted 3-stage policy; per-stage seeded deviation; trace + pass/fail per run |
| `attribution.py` | Step aligner: first divergent step across a question's K traces |
| `runner.py` | Runs the corpus K times; pass@1 / pass@k / pass-in-all-k; attribution accuracy |
| `report.py` | Headline report + pre-declared claims |
| `cli.py` | `run` / `report` / `attribute` / `check` (exit 0/1/2) / `demo` |
| `demo.py` | End to end with asserts: gap, stable-vs-unstable contrast, attribution, check gate |

## Evals

`python3 evals/run_evals.py` → **10/10 golden evals**, report committed at `evals/eval_report.json`:

- **G1** corpus structure: 12 questions, 3 stable, 3 planted per stage
- **G2** stable questions pass all K runs, never attributed
- **G3** headline gap: pass@k (1.0) strictly exceeds pass-in-all-k (0.25)
- **G4** attribution recovers the planted stage on every divergent unstable question (9/9)
- **G5** attribution correct within each planted stage separately (3/3 each)
- **G6** fully deterministic across full reruns
- **G7** all knobs zero → pass-in-all-k = 1.0
- **G8** aligner: None for identical traces, right step for a hand-built divergence
- **G9** CLI `check` exit codes 0 / 2 / 2 (pass / bad K / missing file)
- **G10** report deterministic across rebuilds

Unit tests: `python3 -m unittest discover -s tests` → **22 tests**, covering hand-checkable expected answers, knob isolation (only the planted stage is noisy), determinism, metric ordering and gap arithmetic, the aligner (earliest step wins), CLI exit codes, and a no-network / stdlib-only guard.

## Scope and honest limits

- **Scripted policy, not a real LLM agent.** The three stages and their deviations are planted at a known rate (0.5); a real agent's variance is messier, correlated across stages, and prompt-dependent. This kit proves the *measurement and attribution machinery*, not any real agent's numbers.
- **Fixed-shape traces.** Every run emits the same three steps, so the aligner is an exact comparison. Real traces vary in length and phrasing and need fuzzy alignment — named here as the production gap, not solved.
- **One planted stage per question.** Real flakiness can come from two stages interacting; the corpus isolates one source per question precisely so attribution has a checkable golden label.
- **Small corpus.** Twelve questions is a demo corpus; a customer POC would run hundreds of real business questions, where pass@1 should also be reported with a confidence interval.
- **The gap depends on K.** pass@k rises and pass-in-all-k falls as K grows; K is a declared parameter (default 8), and comparisons across different K are meaningless.

## Why this project

Agent evals are mostly reported as one number from one run — for a nondeterministic system, that number is close to fiction. This repo shows the honest version: run it K times, show all three numbers, name the gap, and attribute the divergence to the stage that caused it, with golden evals proving the attribution machinery recovers a planted source before anyone trusts it on a real agent.

## License

MIT — see LICENSE.
