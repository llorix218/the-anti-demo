"""Regenerate the current review manifest. Historical manifests remain fixed."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
paths = sorted(
    path for path in ROOT.rglob("*")
    if path.is_file()
    and path.relative_to(ROOT).parts[0] not in (".git", "runs")
    and path != ROOT / "SHA256SUMS.txt"
)
lines = []
for path in paths:
    if path.is_symlink():
        raise ValueError("Symlink in public file set")
    lines.append(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.relative_to(ROOT).as_posix())
(ROOT / "SHA256SUMS.txt").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
print("Updated current manifest for " + str(len(paths)) + " files")
