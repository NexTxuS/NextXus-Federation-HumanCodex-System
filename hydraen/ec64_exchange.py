"""EC-64 transport for explicitly selected public references, not private memory."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json

from federation_exchange import PublicReference, prepare_exchange, receive_exchange
from vendor.ec64.ec64 import encode, decode

MAX_EXCHANGE = 16384

def _time(value):
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("timezone required")
    return value.astimezone(timezone.utc)

def _object(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("duplicate exchange field")
        data[key] = value
    return data

@dataclass(frozen=True)
class ReceivedReferences:
    message_id: str
    recorded_at: datetime
    references: tuple[PublicReference, ...]

def encode_references(message_id: str, references: tuple[PublicReference, ...], *,
                      recorded_at: datetime, verified_public: frozenset[PublicReference]):
    envelope = prepare_exchange(message_id, references, verified_public=verified_public)
    data = {"schema_version": 1, "message_id": envelope.message_id,
            "recorded_at": _time(recorded_at).isoformat(),
            "references": [asdict(r) for r in envelope.references]}
    raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(raw) > MAX_EXCHANGE:
        raise ValueError("exchange too large")
    return encode(raw)

def decode_references(mode: str, payload: str, *,
                      as_of: datetime, verified_public: frozenset[PublicReference],
                      seen_ids: frozenset[str]) -> ReceivedReferences:
    raw = decode(mode, payload)
    if len(raw) > MAX_EXCHANGE:
        raise ValueError("exchange too large")
    data = json.loads(raw, object_pairs_hook=_object)
    if not isinstance(data, dict) or set(data) != {
        "schema_version", "message_id", "recorded_at", "references"
    }:
        raise ValueError("invalid exchange schema")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported exchange version")
    if not isinstance(data["recorded_at"], str):
        raise ValueError("invalid timestamp")
    recorded_at = _time(datetime.fromisoformat(data["recorded_at"]))
    if recorded_at > _time(as_of):
        raise ValueError("future-dated exchange")
    if not isinstance(data["references"], list) or not 1 <= len(data["references"]) <= 16:
        raise ValueError("invalid reference list")
    references = []
    for item in data["references"]:
        if not isinstance(item, dict) or set(item) != {"repo", "commit", "path", "sha256"}:
            raise ValueError("invalid reference fields")
        references.append(PublicReference(**item))
    envelope = prepare_exchange(data["message_id"], tuple(references), verified_public=verified_public)
    return ReceivedReferences(envelope.message_id, recorded_at,
                              receive_exchange(envelope, verified_public=verified_public,
                                               seen_ids=seen_ids))
