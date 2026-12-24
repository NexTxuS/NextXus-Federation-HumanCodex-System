"""Runnable, synthetic Alpha demonstration. No network, credentials or writes."""
from datetime import datetime, timezone

from cognitive_cycle import Candidate, Measurement, run_cycle
from recovery_checkpoint import make_checkpoint, restore_checkpoint

# Fixture pin only, not the canonical directive digest.
FIXTURE_CANON = "0" * 64


def evaluate(values: tuple[int, ...], estimate: int, *, name: str, as_of: datetime):
    # Two calculation methods share the same synthetic inputs. They are not
    # independent empirical sources; the declared origins name the methods.
    direct = sum((v - estimate) ** 2 for v in values)
    expanded = sum(v * v for v in values) - 2 * estimate * sum(values) + len(values) * estimate ** 2
    return Candidate(
        name, "synthetic estimate", "squared error",
        Measurement(direct, name + ":direct", "direct-formula", as_of, as_of),
        Measurement(expanded, name + ":expanded", "expanded-formula", as_of, as_of),
    )


def demo(as_of: datetime):
    inputs = (3, 4, 5)
    result = run_cycle(evaluate(inputs, 0, name="original", as_of=as_of),
                       (evaluate(inputs, 4, name="variation", as_of=as_of),),
                       instance_id="synthetic-alpha", cycle_id="demo",
                       as_of=as_of, objective="minimize")
    checkpoint = make_checkpoint(result.journal, instance_id="synthetic-alpha",
                                  canon_sha256=FIXTURE_CANON)
    recovered = restore_checkpoint(checkpoint.payload, expected_sha256=checkpoint.sha256,
                                  expected_instance_id="synthetic-alpha",
                                  expected_canon_sha256=FIXTURE_CANON)
    return result, recovered


if __name__ == "__main__":
    result, recovered = demo(datetime.now(timezone.utc))
    print("OFFLINE SYNTHETIC FIXTURE — no live AI or action authority")
    for finding in result.findings:
        print(f"{finding.candidate.name}: {finding.candidate.initial.value} "
              f"(recalculated {finding.candidate.recalculation.value}) — {finding.state}")
    print(f"Result: {result.preferred}; {result.stop_reason}")
    print(f"Recovered {len(recovered.entries)} decision receipts; matches: {recovered == result.journal}")
