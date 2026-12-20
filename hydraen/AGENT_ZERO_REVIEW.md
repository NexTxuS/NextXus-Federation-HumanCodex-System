# Agent Zero: bounded evidence review

Status: offline Alpha prototype. It is a library function, not a live service
or an action gate. Federation Agent Zero is the reference for verification;
this module does not modify it.

## Design constraint

Protect verified records without suppressing exploration. A novel idea stays
a creative candidate when offered as a hypothesis. The same idea offered as
a replacement for an existing claim is a different operation: it needs
claim-specific evidence and review. Changes to protected baselines are
identified separately. No label, including revision candidate, grants
authority to apply a change.

## Behavior and limits

1. Review one claim at a named cutoff. Record when an observation occurred
   and separately when it became available; later reports cannot change
   what the review could know at the cutoff.
2. Retain observations, inferences and assumptions separately. Only entries
   supplied as observations can contribute support or dispute. Two reports
   of one declared origin count as one origin. Opposing observations stay
   visible even if one side has many more reports. These are classifications
   supplied by the caller, not authenticity checks or guarantees of independence.
3. Suggest at most one feasible check that could change the decision. If
   none can be run within the stated budget, record why and retain any
   condition that would unblock a material check. A stop is not a verdict.
4. For a proposed change, distinguish exploration, ordinary revision with
   supporting evidence, unsupported replacement, and protected change.
   The caller must identify the scope and match the review to the precise
   proposed claim. No text parser infers intent or detects a protected
   boundary automatically.

Example: a synthetic uptime report says an endpoint responded while a later
chat test reports that no reply came back. The first observation can support
reachability, not completion of a chat. Trying a local fallback is a creative
candidate; claiming the fallback already works would need separate evidence.
Neither the example nor the fixture checks a live service.

The prototype supports initial checks for DIR-002, DIR-004, DIR-017,
DIR-055 and DIR-058 from the [pinned canon](https://github.com/Keywebco/nextxus-brain/tree/fe89ad8da3fe297fb08600b967d86b5b08f277d1/00-immutable).
It does not implement the full DIR-000 score, authenticate origins, resolve
meaning across viewpoints, invoke either Ring, or certify constitutional
compliance. Next: design a narrow Lens-to-Agent Zero contract for evidence
scope and protected boundaries, then review it independently before wiring
it into the runtime. Nothing here enables provider calls, external actions,
automatic promotion, or changes to KeyWebCo.
