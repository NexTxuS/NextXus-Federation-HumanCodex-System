"""Deterministic offline calculate/recalculate/vary/compare integration."""
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from agent_zero_review import Evidence, review_claim
from decision_receipt import DecisionReceipt, Journal
from runtime import Plan, plan


@dataclass(frozen=True)
class Measurement:
    value: int
    source: str
    origin: str
    observed_at: datetime
    available_at: datetime

    def __post_init__(self):
        if type(self.value) is not int:
            raise ValueError("fixture requires an integer measurement")
        Evidence(self.source, self.origin, "observation", "neutral",
                 str(self.value), self.observed_at, self.available_at)


@dataclass(frozen=True)
class Candidate:
    name: str
    scope: str
    metric: str
    initial: Measurement
    recalculation: Measurement | None = None

    def __post_init__(self):
        if any(not isinstance(x, str) or not x.strip()
               for x in (self.name, self.scope, self.metric)):
            raise ValueError("candidate needs a name, scope and metric")


@dataclass(frozen=True)
class Finding:
    candidate: Candidate
    state: str
    receipt: DecisionReceipt


@dataclass(frozen=True)
class CycleResult:
    plan: Plan
    findings: tuple[Finding, ...]
    preferred: str | None
    stop_reason: str
    journal: Journal


def _evaluate(candidate, *, as_of):
    """Only repeatable, timely results from distinct declared origins qualify."""
    first, second = candidate.initial, candidate.recalculation
    claim = f"{candidate.scope}: {candidate.name} has {candidate.metric}={first.value}"
    evidence = []
    if first.available_at <= as_of:
        evidence.append(Evidence(first.source, first.origin, "observation",
                                 "supports", f"Initial measurement: {first.value}",
                                 first.observed_at, first.available_at))
    if second is not None and second.available_at <= as_of:
        evidence.append(Evidence(second.source, second.origin, "observation",
                                 "supports" if second.value == first.value else "disputes",
                                 f"Recalculation: {second.value}",
                                 second.observed_at, second.available_at))
    result = review_claim(claim, as_of=as_of, evidence=tuple(evidence))
    if result.status == "conflict":
        state = "conflict"
    elif len(result.supporting_origins) >= 2:
        state = "repeatable"
    else:
        state = "unconfirmed"
    return state, result


def run_cycle(baseline: Candidate, variations: tuple[Candidate, ...], *,
              instance_id: str, cycle_id: str, as_of: datetime,
              objective: Literal["minimize", "maximize"], max_variations: int = 1,
              protected_change: bool = False, interrupted: bool = False,
              journal: Journal | None = None) -> CycleResult:
    """Evaluate existing local measurements, never run their sources or execute a decision."""
    if not isinstance(as_of, datetime) or as_of.utcoffset() is None:
        raise ValueError("cycle cutoff must include timezone")
    if objective not in ("minimize", "maximize"):
        raise ValueError("unknown objective")
    if type(max_variations) is not int or max_variations < 0:
        raise ValueError("invalid variation budget")
    if type(protected_change) is not bool or type(interrupted) is not bool:
        raise ValueError("invalid boundary or interrupt flag")
    if not instance_id.strip() or not cycle_id.strip():
        raise ValueError("instance and cycle IDs required")
    if any((v.scope, v.metric) != (baseline.scope, baseline.metric) for v in variations):
        raise ValueError("comparison must address the same scope and metric")
    names = (baseline.name, *(v.name for v in variations))
    if len(set(names)) != len(names):
        raise ValueError("candidate names must be distinct")
    ledger = journal if journal is not None else Journal()
    if ledger.entries and ledger.entries[0].instance_id != instance_id:
        raise ValueError("journal belongs to a different instance")
    if interrupted:
        return CycleResult(plan(), (), None, "interrupted", ledger)
    selected = (baseline, *variations[:max_variations])
    findings = []
    for index, item in enumerate(selected):
        state, review = _evaluate(item, as_of=as_of)
        receipt = DecisionReceipt.from_review(
            review, instance_id=instance_id, receipt_id=f"{cycle_id}:{index}",
            recorded_at=as_of,
            recommendation=("Consider for comparison only" if state == "repeatable"
                            else "Do not adopt; preserve as unresolved"),
            rationale=f"{state}; declared origins only; no authorization",
            reopen_when="New independent measurements or a changed decision condition",
            protected_change=protected_change,
        )
        ledger = ledger.append(receipt)
        findings.append(Finding(item, state, receipt))

    def better(a, b):
        return a < b if objective == "minimize" else a > b

    best = findings[0] if findings[0].state == "repeatable" else None
    if best is not None:
        for entry in findings[1:]:
            if entry.state == "repeatable" and better(
                entry.candidate.initial.value, best.candidate.initial.value
            ):
                best = entry
    unresolved = any(x.state != "repeatable" for x in findings)
    if protected_change:
        reason, preferred = "hold_for_authority", None
    elif unresolved:
        reason, preferred = "unresolved_evidence", None
    elif len(variations) > max_variations:
        reason, preferred = "budget_exhausted", None
    else:
        preferred = best.candidate.name if best is not None else None
        reason = "improvement_candidate" if preferred != baseline.name else "no_improvement"
    return CycleResult(plan(contested=unresolved, complex_task=bool(variations)),
                       tuple(findings), preferred, reason, ledger)
