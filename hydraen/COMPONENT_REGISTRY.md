# Alpha component registry and Lens selection — 2026-12-24

The immutable registry represents functional organs, interface versions,
implementation revision labels, operating modes, lifecycle state, explicit
versioned dependencies and estimated structural selection cost. The initial
executive registers only the four wired capabilities: identity, governance,
verification and the reasoning provider. It does not pretend that the remaining
eight organs are implemented or active.

`Registry.select` selects the requested dependency closure in deterministic
dependency-first order, deduplicates shared dependencies, and rejects missing,
incompatible, inactive or wrong-mode components and overspent structural budget.
The one executive requires all four wired contracts and their expected revisions
before calling the provider. A quarantined verification or governance component
blocks a new cognitive session. The registry is not a security sandbox, hardware
kill switch, cryptographic attestation of loaded code, actual running-process
health monitor or authority system.

`Registry.isolate` returns a new snapshot with the chosen component held inactive.
The old snapshot remains unchanged for review. `Registry.stage` permits a standby
replacement descriptor. `replacement_proposal` checks compatible organ, interface
and operating modes and emits a hold-for-authenticated-review descriptor. It does
not activate a candidate, rewire dependencies, delete historical versions,
load a binary, transfer identity, inherit credentials or authorize a rollout.
Rollback of a descriptor snapshot is not proof of restoration of real state.

The Lens accepts explicit operator task flags: complex/contested (all six),
routine (Null), routine plus temporal (Null, Past, Present, Future), or programmatic
contested plus/minus selection. `alpha_console.py --demo --routine --temporal`
exercises this without a real model. This is selection by explicit flags, not
validated autonomous task-risk classification. All three proposal stages remain
mandatory in this release; no perspective is counted as independent evidence.
Selection cost units are estimates for the dependency closure, separate from
output-token reservations or actual expenditure.

Next: bind registry revision identifiers to verified implementation hashes,
add independent review and test-gated authorized promotion, integrate health/stop
controls, measure costs and support private durable state migration and tested
rollback. No independent permission or external execution is enabled.
