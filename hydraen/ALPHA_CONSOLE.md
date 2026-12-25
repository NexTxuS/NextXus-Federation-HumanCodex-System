# Alpha operator console — engineering batch, 2026-12-24

This adds an operator-driven, proposal-only path from one question through
one executive, a replaceable provider contract, the calculate/recalculate/
variation sequence and Agent Zero's existing evidence triage and receipts.
It does not deploy an agent or change the constitutional execution flags.

## Run without a model or network

From `hydraen/`, with Python 3.12, run:

```sh
python3 -m unittest discover -q
python3 alpha_console.py --demo
```

Enter a question at the prompt. This is a synthetic fixture, not AI output.
All three phases are visible, each with an unsupported evidence status.
The default budget reserves 256 output units per phase (768 total), including
failed/ambiguous calls. There are no retries or alternative providers in this
session path. A failed, interrupted, over-budget, unknown-scope or protected-
scope session does not have a final proposal. The executive keeps the receipts
from completed phases. No tool actions are exposed.

## Operator-selected model trial (not tested against a live model)

Prerequisites: a trusted Ollama daemon on the same machine with cloud access
**disabled**, an already installed local model, Python 3.12, and the four
canonical files downloaded from the exact pin in [VERIFICATION.md](VERIFICATION.md).
Use the exact installed model name including its tag; do not use a cloud model.
Confirm the device's configuration and network restrictions before supplying
private text. A loopback destination alone cannot prove what the daemon does.

```sh
python3 canon_check.py /path/to/pinned-canon
python3 alpha_console.py --model YOUR_LOCAL_MODEL:YOUR_TAG --canon /path/to/pinned-canon --confirm-local-daemon
```

The adapter uses `POST /api/generate` on `127.0.0.1:11434`, without proxy,
credentials, redirects, downloading models or making any hosted API calls.
The exact response model, completed stop reason, reported token count and
response size are checked. HTTP failures, incomplete/truncated responses and
invalid replies stop safely. The socket timeout is not a hard whole-call
wall-clock limit; stop is checked between calls and before accepting a reply.
The reservation is a generation-output bound, not a verified total token,
energy, cost, or duration budget. The daemon and local model remain trusted
operator dependencies. API reference: https://docs.ollama.com/api/generate .

The three passes use the same selected provider. They are **not** three
independent empirical sources. All six internal lens names are requested for
this complex task; this is not evidence that six independent agents ran.
The proposal is never promoted to verified based on model agreement. Agent
Zero writes one in-memory receipt per accepted phase with UTC time, provider
ID, unsupported status and the requirement for independent evidence. The
console emits no files unless the operator independently redirects output;
`--json` prints those receipts and can expose question-related private text.
Keep such material out of Git. The pinned canon check establishes bytes, not
behavioral constitutional compliance; it does not substitute for a full
implementation of all directives or authenticated human authority.

## Verification and remaining gates

The adapter is tested with a mocked HTTP transport, and the three-stage
executive is tested using deterministic synthetic providers. There is no
Ollama executable in the current test environment and no real model was
contacted. Do not call this an operational production intelligence. Next:
install/test a real local model under operator control, construct the typed
capability registry and adaptive Lens, add independent claim/evidence retrieval,
harden resource interruption/accounting, integrate private persistent storage,
and implement authenticated Federation exchange. No external action or Omega
transfer is authorized by a proposal or its receipt.

## Registry and task lens update

The next batch added the wired capability registry and explicit routine/temporal
lens selection; see [COMPONENT_REGISTRY.md](COMPONENT_REGISTRY.md). A missing,
inactive, incompatible or over-budget required capability prevents provider calls.
Use `--routine` for a simple task and optionally `--temporal` for time-dependent
reasoning; the default remains complex/contested. This is not dynamic risk
classification or a reduction in the three provider calls.
