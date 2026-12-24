"""Portable, offline recovery checkpoint for a single decision journal.

The expected SHA-256 must come from an independent trusted record. The module
does not replicate, write files, inherit credentials, or grant authority.
"""
from dataclasses import dataclass
import hashlib
import hmac
import json
import re

from decision_receipt import Journal

DIGEST = re.compile(r"[0-9a-f]{64}\Z")
MAX_SEED_BYTES = 8 * 1024 * 1024


def _digest(value):
    if not isinstance(value, str) or not DIGEST.fullmatch(value):
        raise ValueError("expected lowercase SHA-256")
    return value


def _identity(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("identity required")
    return value


def _object(pairs):
    parsed = {}
    for key, value in pairs:
        if key in parsed:
            raise ValueError("duplicate seed key")
        parsed[key] = value
    return parsed


@dataclass(frozen=True)
class Checkpoint:
    payload: bytes
    sha256: str


def make_checkpoint(journal: Journal, *, instance_id: str, canon_sha256: str) -> Checkpoint:
    _identity(instance_id)
    _digest(canon_sha256)
    if any(r.instance_id != instance_id for r in journal.entries):
        raise ValueError("journal and seed identity differ")
    data = {"schema_version": 1, "instance_id": instance_id,
            "canon_sha256": canon_sha256, "journal_jsonl": journal.to_jsonl()}
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    if len(payload) > MAX_SEED_BYTES:
        raise ValueError("checkpoint exceeds offline size bound")
    return Checkpoint(payload, hashlib.sha256(payload).hexdigest())


def restore_checkpoint(payload: bytes, *, expected_sha256: str,
                       expected_instance_id: str, expected_canon_sha256: str) -> Journal:
    _digest(expected_sha256)
    _identity(expected_instance_id)
    _digest(expected_canon_sha256)
    if not isinstance(payload, bytes) or len(payload) > MAX_SEED_BYTES:
        raise ValueError("invalid checkpoint size or type")
    if not hmac.compare_digest(hashlib.sha256(payload).hexdigest(), expected_sha256):
        raise ValueError("checkpoint disagrees with trusted digest")
    data = json.loads(payload, object_pairs_hook=_object)
    if (not isinstance(data, dict) or set(data) !=
            {"schema_version", "instance_id", "canon_sha256", "journal_jsonl"}):
        raise ValueError("unsupported checkpoint fields")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("unsupported checkpoint schema")
    if data["instance_id"] != expected_instance_id:
        raise ValueError("checkpoint belongs to another identity")
    if data["canon_sha256"] != expected_canon_sha256:
        raise ValueError("checkpoint canon does not match the expected pin")
    if not isinstance(data["journal_jsonl"], str):
        raise ValueError("invalid journal")
    journal = Journal.from_jsonl(data["journal_jsonl"])
    if any(r.instance_id != expected_instance_id for r in journal.entries):
        raise ValueError("journal contains a different instance")
    return journal
