"""One-command CPU validation from an unpacked project without editable installation."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sparse_trust.cli import main

main(["demo", *sys.argv[1:]])
