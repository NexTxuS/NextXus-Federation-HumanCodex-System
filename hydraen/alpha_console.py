"""Operator-driven local console. No automatic storage, execution or deployment."""
import argparse
import json
from pathlib import Path
from alpha_executive import AlphaExecutive
from canon_check import verify_canon
from local_ollama import LocalOllama
from provider_router import ProviderReply


class DemoProvider:
    provider_id = "synthetic-fixture"
    interface_version = 1

    def propose(self, request, max_units):
        phase = next(line for line in request.splitlines() if line.startswith("Phase: "))
        return ProviderReply("Synthetic response to " + phase + "; not a real model answer.",
                             self.provider_id, 1)


def safe_terminal(value):
    # Do not let model-controlled ANSI or other control codes operate a terminal.
    return "".join(c if c.isprintable() or c in "\n\t" else "\ufffd" for c in value)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--model", help="Explicitly selected installed local Ollama model")
    p.add_argument("--confirm-local-daemon", action="store_true",
                   help="Confirm the daemon is trusted and cloud access is disabled")
    p.add_argument("--canon", type=Path, help="Directory containing the four pinned canon files")
    p.add_argument("--routine", action="store_true", help="Use the minimal internal lens for a routine question")
    p.add_argument("--temporal", action="store_true", help="Include temporal perspectives")
    p.add_argument("--units", type=int, default=256, help="Reserved output units per phase")
    p.add_argument("--json", action="store_true", help="Show in-memory audit receipt; may contain question-related private data")
    args = p.parse_args(argv)
    if not 1 <= args.units <= 2048:
        p.error("--units must be 1–2048")
    if args.model:
        if not args.confirm_local_daemon or args.canon is None:
            p.error("local model mode requires --canon and --confirm-local-daemon")
        problems = verify_canon(args.canon)
        if problems:
            p.error("canon pin verification failed: " + "; ".join(problems))
        provider = LocalOllama(args.model)
    else:
        provider = DemoProvider()
    try:
        question = input("Question (not stored automatically): ")
        result = AlphaExecutive(provider).run(question, per_call_units=args.units,
                                             max_total_units=args.units * 3, complex_task=not args.routine,
                                             contested=not args.routine, temporal=args.temporal)
    except KeyboardInterrupt:
        print("\nStopped by operator. No action authorized.")
        return 130
    except (EOFError, ValueError) as exc:
        print(f"Input rejected: {exc}")
        return 2
    print(f"\nHYDRAEN ALPHA — {'SYNTHETIC DEMO' if args.demo else 'UNVERIFIED LOCAL MODEL PROPOSALS'}")
    print(f"Status: {result.stop_reason}; reserved output units: {result.reserved_units}; execution disabled")
    print("Requested perspectives: " + ", ".join(result.perspectives))
    for phase, receipt in zip(result.phases, result.journal.entries):
        print(f"\n{phase.upper()} — {receipt.evidence_status}\n{safe_terminal(receipt.claim)}")
    if args.json:
        print(json.dumps({"session_id": result.session_id, "stop_reason": result.stop_reason,
                          "receipts": [json.loads(r.to_line()) for r in result.journal.entries]}, ensure_ascii=False))
    return 0 if result.stop_reason == "review_required" else 1


if __name__ == "__main__":
    raise SystemExit(main())
