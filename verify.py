"""Verify the release file set, recorded evidence, and an optional fresh run."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parent
EPISODE = ROOT / "episodes" / "001"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_bytes())


def verify_manifest():
    expected = {}
    for line in (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        path = Path(name)
        require(not path.is_absolute() and ".." not in path.parts, "Invalid manifest path")
        require(name not in expected, "Duplicate manifest path")
        require(len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "Invalid digest")
        expected[name] = digest
    require(bool(expected), "Empty manifest")
    actual = {
        p.relative_to(ROOT).as_posix(): p
        for p in ROOT.rglob("*")
        if p.is_file()
        and p.relative_to(ROOT).parts[0] not in (".git", "runs")
        and p != ROOT / "SHA256SUMS.txt"
    }
    require(set(expected) == set(actual), "Release file set differs from manifest")
    for name, path in actual.items():
        require(not path.is_symlink(), "Symlink in release")
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected[name], "Hash mismatch in " + name)
    return len(actual)


def verify_run(folder):
    report = read_json(folder / "verification.json")
    require(report["checks"] == "PASS" and report["common_prefix_events"] == 6, "Invalid run report")
    require(report["fixture_sha256"] == hashlib.sha256((EPISODE / "fixture.json").read_bytes()).hexdigest(), "Fixture mismatch")
    traces = {}
    for mode, count in (("retry", 2), ("reconcile", 1)):
        current = folder / mode
        payload = (current / "events.jsonl").read_bytes()
        require(hashlib.sha256(payload).hexdigest() == report["trace_sha256"][mode], "Trace digest mismatch")
        events = [json.loads(line) for line in payload.splitlines()]
        traces[mode] = events
        require([e["seq"] for e in events] == list(range(1, len(events) + 1)), "Event order")
        require(all(e["task"] == "PAY-001" for e in events), "Task identity")
        states = [e["after"] for e in events if e["event"] == "state"]
        expected_states = ["SUBMITTED", "FAILED", "SUBMITTED", "SUCCEEDED"] if count == 2 else ["SUBMITTED", "UNKNOWN", "SUCCEEDED"]
        require(states == expected_states, "State transitions")
        require(sum(e["event"] == "submit" for e in events) == count, "Submit count")
        require([e["event"] for e in events[:6]] == ["open", "state", "submit", "commit", "receipt_dropped", "timeout"], "Fault order")
        lookups = [e["matching_postings"] for e in events if e["event"] == "status_lookup"]
        require(lookups == ([] if count == 2 else [[1]]), "Lookup evidence")
        uri = (current / "ledger.sqlite").resolve().as_uri() + "?mode=ro"
        db = sqlite3.connect(uri, uri=True)
        try:
            require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "SQLite integrity")
            accounts = dict(db.execute("SELECT name,cents FROM accounts"))
            postings = db.execute("SELECT id,task,src,dst,currency,cents FROM postings ORDER BY id").fetchall()
        finally:
            db.close()
        require(accounts == {"payer": 50000 - count * 10000, "shop": count * 10000}, "Account balances")
        require(postings == [(i, "PAY-001", "payer", "shop", "USD", 10000) for i in range(1, count + 1)], "Ledger postings")
        commits = [e for e in events if e["event"] == "commit"]
        require(len(commits) == count, "Commit count")
        for i, commit in enumerate(commits, 1):
            require(commit["posting"] == i, "Commit identity")
            require(commit["before"] == {"payer": 50000 - (i-1)*10000, "shop": (i-1)*10000}, "Pre-commit balance")
            require(commit["after"] == {"payer": 50000 - i*10000, "shop": i*10000}, "Post-commit balance")
        summary = read_json(current / "result.json")
        require(summary == {"mode": mode, "state": "SUCCEEDED", "balances": accounts, "postings": count}, "Summary differs from ledger")
        require(read_json(current / "stdout.txt") == summary, "Captured output differs from summary")
    require(traces["retry"][:6] == traces["reconcile"][:6], "Common trace mismatch")


def compare_runs(first, second):
    for mode in ("retry", "reconcile"):
        for name in ("events.jsonl", "result.json", "stdout.txt"):
            require((first / mode / name).read_bytes() == (second / mode / name).read_bytes(), "Run mismatch in " + mode + "/" + name)
    require((first / "verification.json").read_bytes() == (second / "verification.json").read_bytes(), "Verification report mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="Compare a fresh run directory with recorded evidence")
    args = parser.parse_args()
    count = verify_manifest()
    first = EPISODE / "evidence" / "run-1"
    second = EPISODE / "evidence" / "run-2"
    verify_run(first)
    verify_run(second)
    compare_runs(first, second)
    if args.run:
        verify_run(args.run)
        compare_runs(first, args.run)
    print("PASS — release integrity and evidence verified (" + str(count) + " files)")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        print("FAIL — " + str(error), file=sys.stderr)
        sys.exit(1)
