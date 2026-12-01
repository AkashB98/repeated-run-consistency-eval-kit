"""Divergence attribution: first step where runs of one question disagree."""
from __future__ import annotations

STEPS = ("retrieval", "reasoning", "tool_choice")


def first_divergent_step(traces):
    """Return the earliest trace step not identical across all runs, or None."""
    for step in STEPS:
        if len({t[step] for t in traces}) > 1:
            return step
    return None


def attribute(traces):
    """Attribute inconsistency to a stage, or None when runs all agree."""
    return first_divergent_step(traces)
