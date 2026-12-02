"""Check the retained public release identity and historical manifest against Git."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = "320d5383de4b89fb37162f11bc5684da7b513d33"


def git(*arguments):
    return subprocess.check_output(
        ["git", "-c", "safe.directory=" + ROOT.as_posix(), "-C", str(ROOT), *arguments],
        stderr=subprocess.STDOUT,
    )


try:
    if git("rev-parse", "v0.1.0^{commit}").decode().strip() != EXPECTED:
        raise ValueError("Historical tag identity")
    if git("show", "v0.1.0:SHA256SUMS.txt") != (ROOT / "history/v0.1.0-SHA256SUMS.txt").read_bytes():
        raise ValueError("Historical manifest changed")
    print("PASS - retained v0.1.0 tag and manifest match original release")
except (ValueError, OSError, subprocess.CalledProcessError) as error:
    print("FAIL - historical Git verification: " + str(error), file=sys.stderr)
    sys.exit(1)
