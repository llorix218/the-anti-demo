"""Exercise the public CLI with both examples and separately written adapters."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent


class ProbeTests(unittest.TestCase):
    def run_probe(self, *args):
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(HERE / "probe.py"), "--json", *args],
            capture_output=True, text=True, timeout=10,
        )
        return result.returncode, json.loads(result.stdout), result.stderr

    def run_adapter(self, source):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "local caller.py"
            path.write_text(source, encoding="utf-8")
            code, report, stderr = self.run_probe("--adapter", str(path))
        case, = report["cases"]
        self.assertEqual(report["status"], case["status"])
        return code, case, stderr

    def test_demo_reports_commit_before_loss_and_detects_retry(self):
        code, report, _ = self.run_probe()
        self.assertEqual((code, report["status"], report["schema_version"]), (0, "PASS", 1))
        retry, handled = report["cases"]
        self.assertEqual(retry["status"], "FAIL")
        self.assertEqual(retry["committed_effects"], 2)
        self.assertEqual(retry["events"], ["effect_committed", "response_lost",
                                          "effect_committed", "response_received"])
        self.assertEqual(retry["finding_codes"], ["duplicate_effect", "outcome_must_be_unknown"])
        self.assertEqual(handled["status"], "PASS")
        self.assertEqual(handled["events"], ["effect_committed", "response_lost"])
        self.assertEqual(handled["committed_effects"], 1)
        self.assertEqual(handled["caller_outcome"], "unknown")

    def test_single_failing_example_exits_one(self):
        code, report, _ = self.run_probe("--adapter", str(HERE / "examples" / "retry.py"))
        self.assertEqual((code, report["status"]), (1, "FAIL"))

    def test_separate_adapter_can_pass_and_print_to_stderr(self):
        code, case, stderr = self.run_adapter(
            "def call(submit):\n"
            "    try:\n"
            "        submit()\n"
            "    except TimeoutError:\n"
            "        print('local diagnostic')\n"
            "        return 'unknown'\n"
        )
        self.assertEqual((code, case["status"], case["committed_effects"]), (0, "PASS", 1))
        self.assertIn("local diagnostic", stderr)

    def test_unknown_without_submitting_fails(self):
        code, case, _ = self.run_adapter("def call(submit): return 'unknown'\n")
        self.assertEqual((code, case["committed_effects"]), (1, 0))
        self.assertEqual(case["finding_codes"], ["fault_not_exercised"])

    def test_terminal_claims_after_one_commit_fail(self):
        for outcome in ("succeeded", "failed"):
            with self.subTest(outcome=outcome):
                code, case, _ = self.run_adapter(
                    "def call(submit):\n"
                    "    try:\n"
                    "        submit()\n"
                    "    except TimeoutError:\n"
                    f"        return {outcome!r}\n"
                )
                self.assertEqual((code, case["committed_effects"]), (1, 1))
                self.assertEqual(case["finding_codes"], ["outcome_must_be_unknown"])

    def test_retry_fails_even_if_caller_reports_unknown(self):
        code, case, _ = self.run_adapter(
            "def call(submit):\n"
            "    try:\n"
            "        submit()\n"
            "    except TimeoutError:\n"
            "        submit()\n"
            "        return 'unknown'\n"
        )
        self.assertEqual((code, case["committed_effects"]), (1, 2))
        self.assertEqual(case["finding_codes"], ["duplicate_effect"])

    def test_unhandled_timeout_is_an_error_with_fault_evidence(self):
        code, case, _ = self.run_adapter("def call(submit): submit()\n")
        self.assertEqual((code, case["status"], case["adapter_error_type"]), (2, "ERROR", "TimeoutError"))
        self.assertEqual(case["events"], ["effect_committed", "response_lost"])
        self.assertEqual(case["finding_codes"], ["adapter_error"])

    def test_invalid_return_is_an_error(self):
        code, case, _ = self.run_adapter("def call(submit): return False\n")
        self.assertEqual((code, case["status"]), (2, "ERROR"))
        self.assertIn("invalid_outcome", case["finding_codes"])


if __name__ == "__main__":
    unittest.main()
