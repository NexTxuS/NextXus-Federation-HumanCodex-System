"""Offline evidence triage for Hydraen Alpha. No I/O, scoring or action authority."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

Kind = Literal["observation", "inference", "assumption"]
Direction = Literal["supports", "disputes", "neutral"]
Status = Literal["unsupported", "supports_only", "disputes_only", "conflict"]


def _require_aware(value: datetime) -> None:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timestamps must include a timezone")


@dataclass(frozen=True)
class Evidence:
    source: str                 # Where a reviewer can locate the report.
    origin: str                 # Its declared underlying source, not the publisher.
    kind: Kind
    direction: Direction
    summary: str
    observed_at: datetime
    available_at: datetime

    def __post_init__(self):
        if any(not s.strip() for s in (self.source, self.origin, self.summary)):
            raise ValueError("source, origin and summary must be present")
        if self.kind not in ("observation", "inference", "assumption"):
            raise ValueError("unknown evidence kind")
        if self.direction not in ("supports", "disputes", "neutral"):
            raise ValueError("unknown evidence direction")
        _require_aware(self.observed_at)
        _require_aware(self.available_at)
        if self.observed_at > self.available_at:
            raise ValueError("an observation cannot be available before it occurred")


@dataclass(frozen=True)
class Check:
    question: str
    changes_decision: bool
    blocked_until: str | None = None

    def __post_init__(self):
        if not self.question.strip():
            raise ValueError("the check needs a question")
        if self.blocked_until is not None and not self.blocked_until.strip():
            raise ValueError("a blocked check needs a condition for resuming")


@dataclass(frozen=True)
class Review:
    claim: str
    as_of: datetime
    status: Status
    available: tuple[Evidence, ...]
    not_yet_available: tuple[Evidence, ...]
    supporting_origins: tuple[str, ...]
    disputing_origins: tuple[str, ...]
    blocked_checks: tuple[Check, ...]
    next_check: Check | None
    stop_reason: str | None


def review_claim(
    claim: str,
    *,
    as_of: datetime,
    evidence: tuple[Evidence, ...] = (),
    checks: tuple[Check, ...] = (),
    remaining_checks: int = 1,
) -> Review:
    """Triage one scoped claim against caller-supplied evidence classifications."""
    _require_aware(as_of)
    if not claim.strip():
        raise ValueError("claim must be present")
    if type(remaining_checks) is not int or remaining_checks < 0:
        raise ValueError("remaining_checks must be a nonnegative integer")

    available = tuple(item for item in evidence if item.available_at <= as_of)
    later = tuple(item for item in evidence if item.available_at > as_of)

    def origins(direction):
        return tuple(sorted({
            item.origin for item in available
            if item.kind == "observation" and item.direction == direction
        }))

    supporting = origins("supports")
    disputing = origins("disputes")
    status: Status
    if supporting and disputing:
        status = "conflict"
    elif supporting:
        status = "supports_only"
    elif disputing:
        status = "disputes_only"
    else:
        status = "unsupported"

    material = tuple(check for check in checks if check.changes_decision)
    blocked = tuple(check for check in material if check.blocked_until is not None)
    feasible = tuple(check for check in material if check.blocked_until is None)
    next_check = None
    if not material:
        stop_reason = "no_decision_changing_check"
    elif not feasible:
        stop_reason = "awaiting_conditions"
    elif remaining_checks == 0:
        stop_reason = "budget_exhausted"
    else:
        next_check = feasible[0]
        stop_reason = None

    return Review(claim, as_of, status, available, later, supporting, disputing,
                  blocked, next_check, stop_reason)


ChangeIntent = Literal["explore", "replace"]
ChangeLabel = Literal["creative_candidate", "revision_candidate",
                      "unverified_replacement", "protected_change"]


def classify_change(
    proposed: str, *, intent: ChangeIntent, protected_change: bool = False,
    evidence_review: Review | None = None,
) -> ChangeLabel:
    """Classify an explicitly scoped change; never promote or apply it."""
    if not proposed.strip():
        raise ValueError("proposed claim must be present")
    if intent not in ("explore", "replace"):
        raise ValueError("unknown change intent")
    if evidence_review is not None and evidence_review.claim != proposed:
        raise ValueError("evidence review must address the proposed claim exactly")
    if protected_change:
        return "protected_change"
    if intent == "explore":
        return "creative_candidate"
    if evidence_review is not None and evidence_review.status == "supports_only":
        return "revision_candidate"
    return "unverified_replacement"
