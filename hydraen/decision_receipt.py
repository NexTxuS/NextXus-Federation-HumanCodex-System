"""Offline decision receipts for one Hydraen instance, not authorization."""

from dataclasses import asdict, dataclass, fields
from datetime import datetime, timezone
import json

from agent_zero_review import Review

STATUSES = {"unsupported", "supports_only", "disputes_only", "conflict"}


def _utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timestamp must include a timezone")
    return value.astimezone(timezone.utc)


def _text(value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected non-empty text")


@dataclass(frozen=True)
class DecisionReceipt:
    instance_id: str
    receipt_id: str
    recorded_at: datetime
    evidence_as_of: datetime
    claim: str
    recommendation: str
    rationale: str
    evidence_status: str
    references: tuple[str, ...]
    assumptions: tuple[str, ...]
    inferences: tuple[str, ...]
    dissent: tuple[str, ...]
    reopen_when: str
    protected_change: bool = False
    supersedes: str | None = None

    def __post_init__(self):
        for value in (self.instance_id, self.receipt_id, self.claim,
                      self.recommendation, self.rationale, self.reopen_when):
            _text(value)
        if self.supersedes is not None:
            _text(self.supersedes)
        if type(self.protected_change) is not bool:
            raise ValueError("protected_change must be a boolean")
        if not isinstance(self.evidence_status, str) or self.evidence_status not in STATUSES:
            raise ValueError("unrecognized evidence status")
        object.__setattr__(self, "recorded_at", _utc(self.recorded_at))
        object.__setattr__(self, "evidence_as_of", _utc(self.evidence_as_of))
        if self.evidence_as_of > self.recorded_at:
            raise ValueError("evidence cutoff cannot be after the receipt")
        for values in (self.references, self.assumptions, self.inferences, self.dissent):
            if not isinstance(values, tuple):
                raise ValueError("expected a tuple of strings")
            for value in values:
                _text(value)

    @property
    def disposition(self) -> str:
        if self.protected_change:
            return "hold_for_authority"
        if self.evidence_status != "supports_only":
            return "hold_for_evidence"
        return "recommendation_only"

    @classmethod
    def from_review(
        cls, review: Review, *, instance_id: str, receipt_id: str,
        recorded_at: datetime, recommendation: str, rationale: str,
        reopen_when: str, dissent: tuple[str, ...] = (),
        protected_change: bool = False, supersedes: str | None = None,
    ):
        references = tuple(dict.fromkeys(item.source for item in review.available))
        assumptions = tuple(item.summary for item in review.available if item.kind == "assumption")
        inferences = tuple(item.summary for item in review.available if item.kind == "inference")
        objections = tuple(item.summary for item in review.available
                           if item.kind == "observation" and item.direction == "disputes")
        return cls(instance_id, receipt_id, recorded_at, review.as_of, review.claim,
                   recommendation, rationale, review.status, references, assumptions, inferences,
                   tuple(dict.fromkeys((*dissent, *objections))), reopen_when,
                   protected_change, supersedes)

    def to_line(self) -> str:
        payload = asdict(self)
        for key in ("recorded_at", "evidence_as_of"):
            payload[key] = payload[key].isoformat()
        payload["schema_version"] = 1
        return json.dumps(payload, sort_keys=True, ensure_ascii=False)

    @classmethod
    def from_line(cls, line: str):
        def exact_keys(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("duplicate JSON field")
                result[key] = value
            return result

        data = json.loads(line, object_pairs_hook=exact_keys)
        expected = {field.name for field in fields(cls)} | {"schema_version"}
        if not isinstance(data, dict) or data.keys() != expected:
            raise ValueError("unexpected receipt fields")
        version = data.pop("schema_version")
        if type(version) is not int or version != 1:
            raise ValueError("unsupported receipt version")
        for key in ("recorded_at", "evidence_as_of"):
            _text(data[key])
            data[key] = datetime.fromisoformat(data[key])
        for key in ("references", "assumptions", "inferences", "dissent"):
            if not isinstance(data[key], list):
                raise ValueError("expected a JSON list")
            data[key] = tuple(data[key])
        return cls(**data)


@dataclass(frozen=True, init=False)
class Journal:
    """An append-only value; storage is caller-owned."""

    _entries: tuple[DecisionReceipt, ...]

    def __init__(self, entries: tuple[DecisionReceipt, ...] = ()):
        items = tuple(entries)
        seen = {}
        superseded = set()
        for i, entry in enumerate(items):
            if i and (entry.instance_id != items[0].instance_id
                      or entry.recorded_at < items[i - 1].recorded_at):
                raise ValueError("journal must be one instance in timestamp order")
            if entry.receipt_id in seen:
                raise ValueError("duplicate receipt ID")
            if entry.supersedes is not None:
                if entry.supersedes not in seen or entry.supersedes in superseded:
                    raise ValueError("supersedes must point to an active prior receipt")
                if seen[entry.supersedes].claim != entry.claim:
                    raise ValueError("superseding receipt must address the same claim")
                if seen[entry.supersedes].protected_change and not entry.protected_change:
                    raise ValueError("a receipt revision cannot remove a protected hold")
                superseded.add(entry.supersedes)
            seen[entry.receipt_id] = entry
        object.__setattr__(self, "_entries", items)

    @property
    def entries(self) -> tuple[DecisionReceipt, ...]:
        return self._entries

    def append(self, entry: DecisionReceipt):
        return Journal((*self._entries, entry))

    def active_as_of(self, cutoff: datetime) -> tuple[DecisionReceipt, ...]:
        cutoff = _utc(cutoff)
        current = {}
        for entry in self._entries:
            if entry.recorded_at > cutoff:
                break
            current.pop(entry.supersedes, None)
            current[entry.receipt_id] = entry
        return tuple(current.values())

    def to_jsonl(self) -> str:
        return "".join(entry.to_line() + "\n" for entry in self._entries)

    @classmethod
    def from_jsonl(cls, data: str):
        return cls(tuple(DecisionReceipt.from_line(line) for line in data.splitlines()))
