"""Offline proposed lineage descriptor; it creates no instance or permissions."""
from dataclasses import dataclass, asdict
import json
import re

_ID = re.compile(r"[a-zA-Z0-9_-]{1,80}\Z")
_SHA = re.compile(r"[0-9a-f]{64}\Z")

@dataclass(frozen=True)
class LineageProposal:
    parent_id: str
    proposed_id: str
    constitution_sha256: str
    audit_checkpoint_sha256: str
    purpose: str = "reviewed_descendant"

    def __post_init__(self):
        for value in (self.parent_id, self.proposed_id):
            if not isinstance(value, str) or not _ID.fullmatch(value):
                raise ValueError("invalid lineage identity")
        if self.parent_id == self.proposed_id:
            raise ValueError("descendant needs a separate identity")
        for value in (self.constitution_sha256, self.audit_checkpoint_sha256):
            if not isinstance(value, str) or not _SHA.fullmatch(value):
                raise ValueError("lineage requires pinned constitution and audit checkpoint")
        if self.purpose != "reviewed_descendant":
            raise ValueError("unsupported lineage scope")

    @property
    def status(self):
        return "proposed_not_authorized"

    def public_descriptor(self) -> str:
        """References only; the caller must review disclosure of even these IDs and hashes."""
        return json.dumps({**asdict(self), "schema_version": 1, "status": self.status},
                          sort_keys=True)
