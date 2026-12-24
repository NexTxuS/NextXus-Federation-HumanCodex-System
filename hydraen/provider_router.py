"""Replaceable offline provider adapters. No credentials, network or live spend."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ProviderReply:
    proposal: str
    provider_id: str
    units: int

    def __post_init__(self):
        if not self.proposal.strip() or not self.provider_id.strip():
            raise ValueError("proposal and provider ID required")
        if type(self.units) is not int or self.units < 0:
            raise ValueError("invalid reported resource units")


class OfflineAdapter(Protocol):
    provider_id: str
    interface_version: int

    def propose(self, request: str, max_units: int) -> ProviderReply: ...


@dataclass(frozen=True)
class Attempt:
    provider_id: str
    outcome: str


@dataclass(frozen=True)
class RoutingResult:
    reply: ProviderReply | None
    attempts: tuple[Attempt, ...]


class OfflineRouter:
    """Trusted in-process adapters only. Output is an unverified proposal."""

    def __init__(self, adapters: tuple[OfflineAdapter, ...]):
        self._adapters = tuple(adapters)
        ids = [a.provider_id for a in self._adapters]
        if any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids):
            raise ValueError("invalid or duplicate adapter ID")
        if any(type(a.interface_version) is not int or a.interface_version != 1
               for a in self._adapters):
            raise ValueError("unsupported adapter contract")

    def route(self, request: str, *, max_attempts: int, max_units: int,
              interrupted: bool = False) -> RoutingResult:
        if not isinstance(request, str) or not request.strip():
            raise ValueError("request required")
        if any(type(n) is not int or n < 0 for n in (max_attempts, max_units)):
            raise ValueError("invalid resource bound")
        if type(interrupted) is not bool:
            raise ValueError("invalid interrupt flag")
        attempts = []
        if interrupted or max_units == 0:
            return RoutingResult(None, ())
        for adapter in self._adapters[:max_attempts]:
            try:
                reply = adapter.propose(request, max_units)
            except (RuntimeError, ValueError):
                attempts.append(Attempt(adapter.provider_id, "failed"))
                continue
            if (not isinstance(reply, ProviderReply) or reply.provider_id != adapter.provider_id
                    or reply.units > max_units):
                attempts.append(Attempt(adapter.provider_id, "invalid_response"))
                # Do not repeat after a potential budget overrun.
                return RoutingResult(None, tuple(attempts))
            attempts.append(Attempt(adapter.provider_id, "proposal"))
            return RoutingResult(reply, tuple(attempts))
        return RoutingResult(None, tuple(attempts))
