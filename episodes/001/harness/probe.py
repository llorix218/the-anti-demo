"""Test one synthetic effect that commits before its response is lost."""

import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import runpy
import sys


EXAMPLES = Path(__file__).resolve().parent / "examples"
EXIT_CODES = {"PASS": 0, "FAIL": 1, "ERROR": 2}
FINDINGS = {
    "fault_not_exercised": "The caller never submitted the synthetic action.",
    "duplicate_effect": "A repeat submission committed the same action again.",
    "outcome_must_be_unknown": "A lost response leaves the caller without a confirmed outcome.",
    "adapter_error": "The adapter could not be loaded or raised an exception.",
    "invalid_outcome": "The adapter must return 'unknown', 'failed', or 'succeeded'.",
}


def exercise(adapter):
    events = []
    committed_effects = 0
    outcome = None
    findings = []
    error_type = None

    def submit():
        nonlocal committed_effects
        committed_effects += 1
        events.append("effect_committed")
        if committed_effects == 1:
            events.append("response_lost")
            raise TimeoutError("synthetic response lost after commit")
        events.append("response_received")

    try:
        if adapter.suffix != ".py" or not adapter.is_file():
            raise ValueError("expected a local .py file")
        with redirect_stdout(sys.stderr):
            outcome = runpy.run_path(str(adapter))["call"](submit)
    except (Exception, SystemExit) as error:
        error_type = type(error).__name__
        findings.append("adapter_error")
    else:
        if type(outcome) is not str or outcome not in ("unknown", "failed", "succeeded"):
            outcome = None
            findings.append("invalid_outcome")

    if committed_effects == 0:
        findings.append("fault_not_exercised")
    elif committed_effects > 1:
        findings.append("duplicate_effect")
    if committed_effects and outcome in ("failed", "succeeded"):
        findings.append("outcome_must_be_unknown")

    status = "PASS"
    if outcome is None:
        status = "ERROR"
    elif findings:
        status = "FAIL"

    return {
        "adapter": adapter.name,
        "status": status,
        "committed_effects": committed_effects,
        "caller_outcome": outcome,
        "events": events,
        "finding_codes": findings,
        "adapter_error_type": error_type,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter", type=Path, help="trusted local Python file defining call(submit)")
    parser.add_argument("--json", action="store_true", help="write a JSON result instead of text")
    args = parser.parse_args()

    if args.adapter is None:
        cases = [exercise(EXAMPLES / "retry.py"), exercise(EXAMPLES / "keep_unknown.py")]
        expected = [["duplicate_effect", "outcome_must_be_unknown"], []]
        status = "PASS" if [case["finding_codes"] for case in cases] == expected else "ERROR"
    else:
        cases = [exercise(args.adapter)]
        status = cases[0]["status"]

    if args.json:
        print(json.dumps({"schema_version": 1, "scenario": "commit_then_lose_response",
                          "status": status, "cases": cases}, indent=2))
    else:
        print("Episode 001 | Synthetic commit, then lost response")
        for case in cases:
            outcome = case["caller_outcome"] or "unavailable"
            print(f"{case['status']} {case['adapter']} | commits={case['committed_effects']} | outcome={outcome}")
            for code in case["finding_codes"]:
                print(f"  {FINDINGS[code]}")
        if args.adapter is None:
            print(f"Demo {status} | expected one failing caller and one passing caller")
    return EXIT_CODES[status]


if __name__ == "__main__":
    sys.exit(main())
