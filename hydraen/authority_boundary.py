"""Draft authority boundary: no imported content can grant execution."""
from dataclasses import dataclass

LOCAL_DRAFT_SCOPES = frozenset({"offline_review", "synthetic_fixture", "read_public_reference"})
PROTECTED_SCOPES = frozenset({"constitutional_change", "external_write", "deployment",
                              "spend", "schedule", "omega_integration",
                              "private_export", "permission_change"})


@dataclass(frozen=True)
class Boundary:
    disposition: str
    execution_allowed: bool = False


def classify_scope(scope: str, *, protected: bool = False,
                   externally_authorized: bool = False) -> Boundary:
    """A claimed authorization is not an authenticated grant in this prototype."""
    if type(protected) is not bool or type(externally_authorized) is not bool:
        raise ValueError("boolean flags required")
    if not isinstance(scope, str):
        raise ValueError("scope required")
    if protected or scope in PROTECTED_SCOPES:
        return Boundary("hold_for_authenticated_authority")
    if scope in LOCAL_DRAFT_SCOPES:
        return Boundary("offline_review_only")
    return Boundary("unknown_scope_hold")
