"""Check the replay against the checked-in raw tables, including gzip content."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "data"


def sha(path):
    digest = hashlib.sha256()
    reader = gzip.open if path.suffix == ".gz" else open
    with reader(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def verify(out):
    manifest = json.loads((out / "manifest.json").read_bytes())
    files = manifest["files"]
    if sha(HERE / "ideal/run.py") != files["run.py"]:
        raise SystemExit("Engine source does not match manifest.json")
    for name in ("service.csv", "candidates.csv", "top16_selection.csv", "graph_audit.csv"):
        actual = sha(out / name)
        reference = REFERENCE / (name + ".gz" if name == "graph_audit.csv" else name)
        if actual != files["data/" + name] or actual != sha(reference):
            raise SystemExit(f"Result mismatch: {name}")
    slots = list(rows(out / "top16_selection.csv"))
    coverage = Counter(row["ranking"] for row in slots)
    print(f"Raw tables match. Selection: {len(slots)} slots, {dict(coverage)}")
    above_peak = Counter()
    for row in rows(out / "graph_audit.csv"):
        if float(row["applied_mfu_pct"] or 0) > 100.000001:
            above_peak[row["case"]] += 1
    if above_peak:
        print(f"WARNING: ideal applied MFU exceeds 100% in {dict(above_peak)} graph rows.")
        print("Numerical reproducibility does not imply a feasible device time.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="Existing replay result directory")
    verify(parser.parse_args().out)
