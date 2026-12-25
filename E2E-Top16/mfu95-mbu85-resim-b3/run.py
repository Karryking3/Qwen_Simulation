"""Replay Batch 2 in isolation as the input to Batch 3."""
import runpy
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "mfu95-mbu85-resim-full20"

if __name__ == "__main__":
    baseline = runpy.run_path(str(BASE / "run.py"))
    baseline["run"].__globals__["HERE"] = ROOT / "replay"
    (ROOT / "replay").mkdir(exist_ok=True)
    print(sys.version, flush=True)
    print("python3 run.py", flush=True)
    with tempfile.TemporaryDirectory() as temporary:
        baseline["run"](baseline["legacy"](Path(temporary)))
