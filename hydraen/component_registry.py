"""Immutable, versioned capability inventory and fail-closed dependency selection.

Descriptors are not permissions, actual process state or a sandbox. A proposed
replacement does not load software or transfer credentials, memory or authority.
"""
from dataclasses import dataclass, field, replace
from typing import Literal

State = Literal["active", "standby", "dormant", "isolated", "quarantined", "archived"]
STATES = {"active", "standby", "dormant", "isolated", "quarantined", "archived"}
MODES = {"standalone", "individual", "collective"}
ORGANS = {"identity", "reasoning", "adaptation", "memory", "knowledge", "verification",
          "perception", "production", "regeneration", "economics", "governance", "exchange"}


def _name(s):
    if not isinstance(s, str) or not s.strip() or len(s) > 160:
        raise ValueError("invalid component identifier")


@dataclass(frozen=True)
class Requirement:
    component_id: str
    interface: int

    def __post_init__(self):
        _name(self.component_id)
        if type(self.interface) is not int or self.interface < 1:
            raise ValueError("invalid required interface")


@dataclass(frozen=True)
class Component:
    component_id: str
    organ: str
    revision: str
    interface: int = 1
    state: State = "standby"
    dependencies: tuple[Requirement, ...] = ()
    modes: frozenset[str] = frozenset({"individual"})
    selection_cost: int = 1

    def __post_init__(self):
        _name(self.component_id)
        _name(self.revision)
        if self.organ not in ORGANS or self.state not in STATES:
            raise ValueError("invalid organ or lifecycle state")
        if (type(self.interface) is not int or self.interface < 1 or not isinstance(self.modes, frozenset)
                or not self.modes or not self.modes <= MODES or type(self.selection_cost) is not int
                or self.selection_cost < 0):
            raise ValueError("invalid interface, mode or selection cost")
        if not isinstance(self.dependencies, tuple) or any(not isinstance(x, Requirement) for x in self.dependencies):
            raise ValueError("dependencies must be typed requirements")
        ids = [x.component_id for x in self.dependencies]
        if len(set(ids)) != len(ids) or self.component_id in ids:
            raise ValueError("duplicate or self dependency")


@dataclass(frozen=True)
class Selection:
    components: tuple[Component, ...]
    selection_cost: int


class SelectionBlocked(ValueError):
    pass


@dataclass(frozen=True)
class Registry:
    components: tuple[Component, ...]

    def __post_init__(self):
        if not isinstance(self.components, tuple) or any(not isinstance(x, Component) for x in self.components):
            raise ValueError("registry requires typed component descriptors")
        if len(self.components) > 256:
            raise ValueError("registry limit exceeded")
        index = {c.component_id: c for c in self.components}
        if len(index) != len(self.components):
            raise ValueError("duplicate component ID")
        # Validate every stored dependency and reject cycles, including dormant ones.
        completed, visiting = set(), set()
        def visit(key):
            if key in visiting:
                raise ValueError("dependency cycle")
            if key in completed:
                return
            visiting.add(key)
            for req in index[key].dependencies:
                if req.component_id not in index or index[req.component_id].interface != req.interface:
                    raise ValueError("missing or incompatible dependency")
                visit(req.component_id)
            visiting.remove(key)
            completed.add(key)
        for key in index:
            visit(key)

    def get(self, key):
        for item in self.components:
            if item.component_id == key:
                return item
        raise SelectionBlocked("unknown component")

    def select(self, roots: tuple[str, ...], *, mode="individual", max_cost=16) -> Selection:
        if mode not in MODES or type(max_cost) is not int or max_cost < 0:
            raise ValueError("invalid capability selection constraints")
        if not isinstance(roots, tuple) or not roots:
            raise ValueError("explicit roots required")
        ordered, seen = [], set()
        total = 0
        def visit(key):
            nonlocal total
            if key in seen:
                return
            item = self.get(key)
            if item.state != "active" or mode not in item.modes:
                raise SelectionBlocked(f"unavailable component: {key}")
            for req in item.dependencies:
                visit(req.component_id)
            total += item.selection_cost
            if total > max_cost:
                raise SelectionBlocked("capability selection budget exhausted")
            ordered.append(item)
            seen.add(key)
        for root in roots:
            _name(root)
            visit(root)
        return Selection(tuple(ordered), total)

    def isolate(self, component_id: str, *, quarantine=False):
        """New non-active registry snapshot; original is preserved for review."""
        self.get(component_id)
        if type(quarantine) is not bool:
            raise ValueError("invalid quarantine flag")
        state = "quarantined" if quarantine else "isolated"
        return Registry(tuple(replace(c, state=state) if c.component_id == component_id else c
                              for c in self.components))

    def stage(self, candidate: Component):
        if not isinstance(candidate, Component) or candidate.state != "standby":
            raise ValueError("only standby descriptors may be staged")
        return Registry((*self.components, candidate))

    def replacement_proposal(self, current_id: str, candidate_id: str):
        current, candidate = self.get(current_id), self.get(candidate_id)
        if (current == candidate or current.state != "active" or candidate.state != "standby"
                or current.organ != candidate.organ or current.interface != candidate.interface
                or not current.modes <= candidate.modes):
            raise ValueError("incompatible or unavailable replacement candidate")
        return ReplacementProposal(current, candidate)


@dataclass(frozen=True)
class ReplacementProposal:
    baseline: Component
    candidate: Component
    disposition: str = field(default="hold_for_authenticated_review", init=False)
    execution_allowed: bool = field(default=False, init=False)


def executive_registry(provider_id: str) -> Registry:
    """Default registry of capabilities wired into this release, not all organs."""
    return Registry((
        Component("identity", "identity", "receipt-schema-1", state="active"),
        Component("governance", "governance", "scope-boundary-1", state="active",
                  dependencies=(Requirement("identity", 1),)),
        Component("verification", "verification", "evidence-review-1", state="active",
                  dependencies=(Requirement("governance", 1),)),
        Component("reasoning-provider", "reasoning", provider_id, state="active",
                  dependencies=(Requirement("verification", 1),)),
    ))
