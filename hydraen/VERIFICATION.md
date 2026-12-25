# Hydraen Alpha verification record

## 2026-12-20: baseline and canon pin

- Tested baseline revision: `14a63c3c9cd63e00ef8e2e34959320f5898d0314`.
- Python 3.12.16: all seven original runtime tests passed. After adding the
  offline canon verifier and its four tests, all eleven tests passed.
- The verifier also passed against all four real pinned files, confirming
  DIR-000 + DIR-001–073. It exited 1 against a missing source directory.
- Canon reference: [00-immutable at the pinned commit](https://github.com/Keywebco/nextxus-brain/tree/fe89ad8da3fe297fb08600b967d86b5b08f277d1/00-immutable).
  The [Clean Mind canon record](https://github.com/Keywebco/nextxus-brain/blob/fe89ad8da3fe297fb08600b967d86b5b08f277d1/mind/records/NX-CANON-directives-seal.yaml)
  separately identifies the seal and its expected fingerprint. The three
  source files match the seal; the seal matches the fingerprint in that
  record. This does not independently establish authorship or governance.
- Reproduce from this directory: `python3 -m unittest discover -v`.
  Obtain the four exact files from the pinned `00-immutable/` link (the
  seal, JSON, YAML, and Cathedral text), without saving the HTML or
  normalizing line endings. Run `python3 canon_check.py <local-directory>`.
  The checker uses only local files and never writes to them.

### First behavior checks

| Directive | Current evidence | Still needed |
| --- | --- | --- |
| DIR-000: Truth Gate | Source and position verified | Claim-level evidence and uncertainty output; test unsupported and conflicting claims |
| DIR-004: Verification Before Action | Offline planner leaves execution disabled; external-scope classification cannot execute anything | Verify enforcement at every future action boundary before enabling any |
| DIR-055: Deterministic Verification | Offline verifier checks pinned bytes and ordered IDs; negative cases cover missing, changed, and malformed structure | Keep a dated, independently reviewable receipt for each new pin |
| DIR-072: Ring of Perspectives | The baseline tests Hydraen Alpha’s internal lens selection only; this is not evidence that the distinct Federation Ring ran | Test when the required Federation Six or Twelve is invoked, independent perspective outputs, and dissent-preserving synthesis |

This is an initial engineering mapping, not a certification. The runtime
has no live model calls, approved authority keys, scheduled exchange, or
external execution. No deployment, merge, or KeyWebCo write was performed.

## 2026-12-20: bounded Agent Zero evidence review

- Baseline: `7f2f4114e424c901ebcea67bf4b4ff5d48db2c07`.
- Python 3.12.16: `python3 -m unittest discover -v` passed all 25 tests:
  11 prior tests and 14 new tests for temporal evidence, disputed observations,
  shared origins, stopping conditions, and change classifications.
- Key result: the same unverified idea is a creative candidate when framed
  as exploration and an unverified replacement when framed as an update.
  Supporting evidence can make an ordinary proposal a revision candidate
  but cannot override a protected change or enact either.
- [Contract, example, and limits](AGENT_ZERO_REVIEW.md).
- Offline only. No live execution, automatic approval, deployment, or
  Federation repository edits.

## 2026-12-20: timestamped decision receipts

- Baseline: `a414bd8aec6871bb0aae2e0ed644e15f2c6ee8f0`.
- Python 3.12.16: `python3 -m unittest discover -q` passed all 34 tests
  (25 previous plus nine new). The fixtures exercise the Agent Zero review,
  receipt creation, JSONL round-trip, and historical readback.
- Protected proposals stay on hold, including after a superseding receipt.
  The journal rejects cross-instance records, duplicate IDs, backdated
  additions, malformed imports, and unsupported approval fields.
- [Receipt behavior and limits](DECISION_RECEIPT.md). No live runtime,
  Figma wiring, external exchange, loop, production deployment, or KeyWebCo
  change was performed.

## 2026-12-24: offline cognitive integration, recovery and exchange contracts

- Baseline: `6fe5d63c3c98b538193993266c2d10694b09266d`.
- Python 3.12.16: `python3 -m unittest discover -q` passed all 55 tests
  (34 existing plus 21 new). `python3 alpha_fixture.py` calculated synthetic
  error 50, independently recomputed 50, varied to 2 and recomputed 2.
  Both receipts were reconstructed byte-consistently through a checkpoint.
- Tests include unresolved disagreement, shared/missing sources, late
  evidence, protected holds, interruption, variation budget, corruption,
  wrong identity or canon, no overwrite, and explicit reference exchange.
- [Construction receipt and limitations](CONSTRUCTION_RECEIPT.md).
- No real provider/model calls, credentials, live memory, Federation
  transmission, Figma wiring, deployment, descendant or KeyWebCo change.

## 2026-12-24: offline provider, scope and lineage contracts

- Baseline: `96aa1ea390a9ddcaaca8e462eed63144550ff664`.
- Python 3.12.16: all 66 offline tests passed (55 prior plus 11 new).
- Tested replaceable local adapters, fallback, attempt bounds, overrun and
  contract-version rejection, fail-closed protected and unknown scopes, and
  proposed lineage identity separation.
- No production provider, authenticated authority or descendant created.
  No external actions enabled. All remaining release criteria stay open.

## 2026-12-24: directive acceptance inventory

- Baseline: `498fa515f0c96a8e39117198cccfade80615a08e`.
- `directive_coverage.json` lists DIR-000 and all 73 numbered directives
  from the pinned canon. 28 entries have related partial offline test
  evidence; 46 are unassessed. None are certified compliant.
- Verified IDs and completeness, and verified every mapped test function
  exists. Python 3.12.16: 68 offline tests passed (66 prior plus two).
- The structurally complete inventory is not behavioral certification.

## 2026-12-24: EchoCore64 public-reference interoperability

- Baseline: `97be25e5ecb66f50bfde6cbbe17106684dead640`.
- Reference source: Keywebco/echo-64@`a6e9ff65e17e5308d43fca48083c39d890b9b192` (MIT license).
- Copied reference codec and license without modification. Hydraen's
  wrapper selects only allowlisted public references, timestamped and
  encoded with the pinned codec; private or authority fields are rejected.
- Python 3.12.16: all 73 offline tests passed (68 prior plus five).
  `python3 vendor/ec64/ec64.py test` passed all 12 built-in vectors.
  Upstream pytest suite not run because pytest was not installed.
- No private data transfer, network call, live authentication or KeyWebCo
  change. See `vendor/ec64/PROVENANCE.md`.

## 2026-12-24: single-executive console and local provider adapter

- Baseline: `09688dfb5fe80ee32ff7bd92df9aae065e795700`.
- Reproduced the existing 73 tests and all 12 EchoCore64 built-in vectors.
- Python 3.12.16: 87 offline unit tests passed (73 prior plus 14 new).
  The console demo completed the three proposal stages; the unconfigured
  local model CLI refused to run. The model API was mocked in tests.
- [Operator instructions and boundaries](ALPHA_CONSOLE.md).
- No live model inference, storage provisioning, authenticated authority,
  task scheduling, production deployment, Omega transfer or KeyWebCo write.

## 2026-12-24: typed registry and operator-selected Lens

- Baseline: `a8bdf0cbfd129384d41656231834f5b9b688efbc`.
- Python 3.12.16: all 94 tests passed (87 prior plus seven new).
  Re-ran all 12 EchoCore64 built-in vectors. The routine console demo selected
  Null only, and tests confirm the temporal and complex alternatives.
- Tested dependency order/deduplication, incompatible and cyclic requirements,
  isolation without rewriting the baseline, standby-only candidate staging,
  protected capability holds and no provider calls after isolation.
- [Registry contract and limits](COMPONENT_REGISTRY.md).
- No authenticated promotion, real provider, live process isolation, actual
  state migration, independent review, or external execution was performed.
