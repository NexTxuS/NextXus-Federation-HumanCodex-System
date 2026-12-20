"""Offline, non-executing Genesis prototype. No model or network calls."""
from dataclasses import dataclass
from typing import FrozenSet

PERSPECTIVES = ("plus", "minus", "null", "past", "present", "future")
@dataclass(frozen=True)
class Plan:
    perspectives: tuple
    capabilities: FrozenSet[str]
    execution_allowed: bool = False

def plan(*, contested=False, temporal=False, complex_task=False):
    selected = {"null"}
    capabilities = {"verification", "governance"}
    if contested or complex_task:
        selected.update(("plus", "minus"))
    if temporal or complex_task:
        selected.update(("past", "present", "future"))
        capabilities.add("reasoning")
    return Plan(tuple(p for p in PERSPECTIVES if p in selected),
                frozenset(capabilities))

def directive_status(scope):
    if scope == "collective_specific":
        return "not_applicable"
    if scope in {"constitutional", "federation_wide", "alpha_specific", "advisory", "emergency"}:
        return "pending_authenticated_review"
    return "unknown_scope"
