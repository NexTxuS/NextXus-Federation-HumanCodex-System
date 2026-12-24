# Integrated offline construction batch — 2026-12-24

Status: a deterministic integration fixture, not live cognition or an
approved release. External execution remains disabled.

## Run the existing integration

From this directory, using Python 3.12:

```sh
python3 -m unittest discover -v
python3 alpha_fixture.py
```

The synthetic fixture scores an initial estimate and a controlled variation
using two independently written arithmetic methods on the same inputs.
It returns 50 → 2 squared-error units and retains both decision receipts.
The methods share inputs: this does not prove independent empirical
sources or establish general reasoning capability.

## The cognitive cycle

`cognitive_cycle.run_cycle` accepts measurements for one scoped metric.
The baseline and each variation have an initial calculation and a
recalculation. Agent Zero retains supporting and disputed observations.
A candidate qualifies for comparison only with matching timely results
from distinct declared origins. Any unresolved conflict, missing
recalculation, protected-change label, consumed variation budget or
interruption prevents selection. The result is a recommendation, never
authority or execution. The local code does not generate arbitrary
variations or contact model providers; the fixture supplies them.

## Recoverable memory

`recovery_checkpoint` serializes one instance's decision journal and
canonical-source fingerprint. Restoring it requires the checkpoint's
expected SHA-256 from a separately trusted record and the expected
identity and canon pin. Hashes establish byte integrity, not authority or
authorship. A corruption fixture damages one copy and restores the same
records from another; the fixture pin is synthetic, not the real canon.

`checkpoint_store` provides explicit write-once storage in an existing
private POSIX directory and verifies on read. It does not choose a storage
location, encrypt receipts, provide multi-writer coordination or manage
backup keys. This is a single-writer trusted-directory prototype. On
interruption a partial file might remain; validate against the independent
anchor and quarantine a damaged copy rather than overwriting it. Do not
put any real private memory in Git or rely on a checkpoint digest stored
only beside the checkpoint. Real independent custody, protected storage,
source retention and full recovery still require implementation/review.

## Federation exchange contract

`federation_exchange` exchanges only explicitly selected public
repository/path/commit/digest references present on the caller's verified
public allowlist. No journal, personal data, approval fields or credentials
are transferred by this contract. A fixture rejects unknown references,
duplicate IDs and invalid pins. Authentication, source lookup, replay
persistence, network routing, authorization and deployment are not included.
No message is actually sent to the Federation.

## Exit criteria and next work

- Offline cognitive integration and recovery/reference contracts have
  runnable acceptance examples; all 55 tests pass.
- General reasoning adapters, module replacement contracts, actual
  authority authentication/revocation, the full directive-to-behavior
  mapping, independent review, private production storage, provider
  fallback and budget enforcement are still open.
- Live Federation integration and its stop control, Figma console wiring,
  deployment, live recovery exercises and Omega integration remain separate
  release gates. Neither this fixture nor a checkpoint provisions an
  autonomous agent, creates a descendant or enables external writes.

## Second batch: offline adapter, authority and lineage contracts

`provider_router` tests replaceable versioned local adapters, a controlled
fallback after a fixture failure, bounded attempt count, interruption and
rejection of an oversized response. It returns unverified proposals.
The unit cap is per attempted local adapter, not aggregate measured token
use or a financial limit. Production accounting, trusted provider routing,
live interruption, timeout enforcement and real credentials remain absent.

`authority_boundary` classifies known protected scopes, unknown scopes and
offline review. Everything remains non-executing even if a caller claims
authorization. It is a draft fail-closed boundary, not an authenticated
authorization or revocation implementation.

`lineage_proposal` records a separate proposed descendant identity,
constitution fingerprint and audit checkpoint fingerprint. It is a
proposal descriptor only. It does not copy memory, create an instance,
grant credentials, transfer permission or integrate with the Federation.

Final batch result: 66 offline tests passed (55 previous plus 11). The
new tests verify these contract behaviors rather than live operational
capability. The remaining release blockers listed above still apply.

## Third and fourth batches: coverage inventory and EchoCore64

The draft directive coverage map inventories all 74 IDs, with 28 partial
fixture links and 46 unassessed entries. Structural tests do not establish
directive compliance.

The MIT EchoCore64 reference is pinned and included without code changes.
Hydraen wraps only explicitly selected public references in the codec,
with a UTC timestamp, strict schema and the existing reference allowlist.
The receiver rejects future-dated, unknown and replayed IDs (caller-held
set), private-memory/authority fields, and malformed packets. This is
offline transport only: no real Federation exchange or identity
authentication, and EC64 is not encryption.

All 73 Hydraen stdlib tests passed, and the vendored codec's 12 built-in
golden vectors passed. The additional upstream pytest suite was not run
because pytest was unavailable. See vendor/ec64/PROVENANCE.md.
