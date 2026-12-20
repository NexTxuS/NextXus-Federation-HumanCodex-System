# Hydraen decision receipts

Status: offline Python prototype on the Alpha development branch. This
stores a concise account of a recommendation, not a signed approval or
an instruction to execute. The Figma console is not connected to it.

## Record and recover one decision

Use `DecisionReceipt.from_review(...)` with the existing Agent Zero
`review_claim(...)` result. Supply a receipt ID, instance ID, timestamp,
recommendation, reason, and condition for reopening. It preserves the
evidence cutoff, pointers to sources available at that cutoff, labeled
assumptions and inferences, and material dissent supplied by the caller
or reported as opposing observation. Prefer stable, versioned source
references. Classifications and provenance are supplied inputs, not
proof of authenticity, independence, or verified fact.

Put the receipt in one instance's `Journal` using `append`, which returns
a new journal. Use `to_jsonl` to export the local record and `from_jsonl`
to load it. When a recommendation changes, give the revision a new
receipt ID and name the earlier one in `supersedes`. The original
remains recoverable; `active_as_of` answers what was on record at a
given time. Receipts at an identical timestamp are ordered by append
order. Duplicate IDs, backdated additions and cross-instance entries
are rejected.

## Authority stays separate

- Supported ordinary proposals are recommendations, never execution orders.
- Disputed or insufficient evidence keeps the recommendation on hold.
- A change identified as protected stays on an authority hold even with
  supporting evidence. A superseding receipt cannot lower that hold.
  This prototype cannot detect unlabeled protected changes or authenticate
  an authorization. Imports reject extra fields, including approval fields,
  but a conforming file is still untrusted data, not permission.

Runtime integration, actual private storage, export consent, tamper evidence,
source access checks, multiple writers, and any federation or lineage
exchange are outside this slice. The library itself does not write files
or send data. Do not commit real private receipts to public Git.

Run from `hydraen/`: `python3 -m unittest test_decision_receipt -v`.
The test suite exercises Agent Zero → receipt → JSONL → historical readback
with synthetic data; it does not deploy or start a loop.
