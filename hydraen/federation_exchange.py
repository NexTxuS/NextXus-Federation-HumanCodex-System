"""Read-only Federation reference exchange contract; no network or authority."""
from dataclasses import dataclass
import re

REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+\Z")
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
PATH = re.compile(r"[A-Za-z0-9_./-]+\Z")

@dataclass(frozen=True)
class PublicReference:
    repo: str
    commit: str
    path: str
    sha256: str

    def __post_init__(self):
        if not isinstance(self.repo, str) or not REPO.fullmatch(self.repo):
            raise ValueError("invalid repository")
        if not isinstance(self.commit, str) or not COMMIT.fullmatch(self.commit):
            raise ValueError("invalid commit pin")
        if (not isinstance(self.path, str) or not PATH.fullmatch(self.path)
            or any(part in ("", ".", "..") for part in self.path.split("/"))):
            raise ValueError("invalid pinned path")
        if not isinstance(self.sha256, str) or not DIGEST.fullmatch(self.sha256):
            raise ValueError("invalid source digest")

@dataclass(frozen=True)
class ReferenceExchange:
    message_id: str
    references: tuple[PublicReference, ...]

    def __post_init__(self):
        if not isinstance(self.message_id, str) or not re.fullmatch(
                r"[A-Za-z0-9_-]{1,80}", self.message_id):
            raise ValueError("invalid message ID")
        if (not isinstance(self.references, tuple) or not 1 <= len(self.references) <= 16
                or any(not isinstance(r, PublicReference) for r in self.references)
                or len(set(self.references)) != len(self.references)):
            raise ValueError("invalid reference list")

def prepare_exchange(message_id: str, selected: tuple[PublicReference, ...], *,
                     verified_public: frozenset[PublicReference]) -> ReferenceExchange:
    """Only explicit selections from a trusted caller-supplied public allowlist."""
    envelope = ReferenceExchange(message_id, selected)
    if any(r not in verified_public for r in selected):
        raise ValueError("reference is not approved for this public exchange")
    return envelope

def receive_exchange(envelope: ReferenceExchange, *,
                     verified_public: frozenset[PublicReference],
                     seen_ids: frozenset[str]) -> tuple[PublicReference, ...]:
    """Validate an already-received reference. No trust, authority, or fetch implied."""
    if not isinstance(envelope, ReferenceExchange):
        raise ValueError("invalid envelope")
    if envelope.message_id in seen_ids:
        raise ValueError("duplicate exchange ID")
    if any(r not in verified_public for r in envelope.references):
        raise ValueError("unrecognized public reference")
    return envelope.references
