"""The subset of issue12_standard used by the unchanged ideal runner."""
import csv
import hashlib
import json
from pathlib import Path
import sys

E2E = Path(__file__).resolve().parents[2]
REPO = E2E.parent
SOURCE = E2E / "archive"
ROOT = SOURCE / "Calibrated-Limits/rerun4_12"


def check_inputs():
    index = E2E / "data/archive-dependencies.json"
    for name, expected in json.loads(index.read_bytes()).items():
        path = SOURCE / name
        if (path.resolve() != path or not path.is_file()
                or hashlib.sha256(path.read_bytes()).hexdigest() != expected):
            raise SystemExit(f"Missing or changed archive file: {name}. "
                             "Run python3 -B E2E-Top16/archive/rebuild.py first.")


check_inputs()
sys.path.insert(0, str(ROOT))
import run412 as a
import paired

ds = a.ds
HW = a.roof.PEAK


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def utilization(flops, traffic, peak, bw, us):
    return (100*flops/(peak*1e6*us) if flops and peak and us else None,
            100*traffic/(bw*2**40*us/1e6) if traffic and bw and us else None)
