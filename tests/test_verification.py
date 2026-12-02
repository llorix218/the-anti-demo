"""Rejection tests in disposable copies. Run with python -I -B tests/test_verification.py."""
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RejectionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="anti-demo-")
        self.addCleanup(self.temporary.cleanup)
        self.copy = Path(self.temporary.name) / "repo"
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns(".git", "runs", "__pycache__"))

    def reject(self, expected, run=None):
        args = [sys.executable, "-I", "-B", str(self.copy / "verify.py")]
        if run:
            args += ["--run", str(run)]
        process = subprocess.run(args, capture_output=True)
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        self.assertIn(expected.encode(), process.stderr)

    def mutable_run(self):
        run = self.copy / "runs" / "mutant"
        shutil.copytree(self.copy / "episodes/001/evidence/run-1", run)
        return run

    def test_missing_file(self):
        (self.copy / "episodes/001/evidence/run-1/retry/events.jsonl").unlink()
        self.reject("Release file set differs")

    def test_changed_content(self):
        with (self.copy / "README.md").open("ab") as stream:
            stream.write(b"\nUnreviewed change\n")
        self.reject("Hash mismatch in README.md")

    def test_additional_file(self):
        (self.copy / "unexpected.txt").write_bytes(b"unreviewed")
        self.reject("Release file set differs")

    def test_event_ledger_disagreement_with_updated_digest(self):
        run = self.mutable_run()
        path = run / "reconcile/events.jsonl"
        events = [json.loads(line) for line in path.read_bytes().splitlines()]
        events[3]["after"]["payer"] = 39999
        path.write_bytes(("".join(json.dumps(event) + "\n" for event in events)).encode())
        report_path = run / "verification.json"
        report = json.loads(report_path.read_bytes())
        report["trace_sha256"]["reconcile"] = hashlib.sha256(path.read_bytes()).hexdigest()
        report_path.write_bytes((json.dumps(report, indent=2) + "\n").encode())
        self.reject("Post-commit balance", run)

    def test_incorrect_verification_report(self):
        run = self.mutable_run()
        path = run / "verification.json"
        report = json.loads(path.read_bytes())
        report["common_prefix_events"] = 5
        path.write_bytes(json.dumps(report).encode())
        self.reject("Invalid run report", run)

    def test_ledger_corruption(self):
        run = self.mutable_run()
        db = sqlite3.connect(run / "retry/ledger.sqlite")
        try:
            with db:
                db.execute("UPDATE accounts SET cents=1 WHERE name='payer'")
        finally:
            db.close()
        self.reject("Account balances", run)


if __name__ == "__main__":
    unittest.main(verbosity=2)
