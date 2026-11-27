"""Build the complete documented project archive with deterministic ZIP entries and SHA-256 inventory."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from document_tree import included


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "project249_complete.zip")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        raise ValueError("Keep the archive outside the source tree to prevent recursive packaging")
    subprocess.run([sys.executable, str(ROOT / "scripts/document_tree.py")], check=True)
    paths = sorted(p for p in ROOT.rglob("*") if p.is_file() and included(p) and p.name != "CHECKSUMS.sha256")
    checksums = []
    for path in paths:
        checksums.append(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.relative_to(ROOT).as_posix())
    checksum_file = ROOT / "CHECKSUMS.sha256"
    checksum_file.write_text("\n".join(checksums) + "\n")
    paths.append(checksum_file)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(paths):
            info = zipfile.ZipInfo("project249/" + path.relative_to(ROOT).as_posix(), date_time=(2026, 11, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    with zipfile.ZipFile(args.output) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Corrupted ZIP entry: {bad}")
    print(f"Packaged {len(paths)} files; {args.output.stat().st_size:,} bytes: {args.output}")


if __name__ == "__main__":
    main()
