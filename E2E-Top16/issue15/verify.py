"""Verify two-case result integrity and key arithmetic."""
import csv
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parent
import sys
data=root/(sys.argv[1] if len(sys.argv)>1 else "data")


def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


m=json.loads((data/"manifest.json").read_text())
assert hashlib.sha256((root/"run.py").read_bytes()).hexdigest()==m["code_sha256"]
for n,d in m["results"].items():
    assert hashlib.sha256((data/n).read_bytes()).hexdigest()==d
ops=read(data/"operators.csv")
assert {r["case"] for r in ops}=={"P1","D1"}
assert max(float(r["corrected_mfu_pct"] or 0) for r in ops)<=100
assert all(float(r["corrected_us"])+1e-8>=float(r["corrected_floor_us"]) for r in ops)
for r in read(data/"routing.csv"):
    hist=json.loads(r["histogram"])
    assert sum(hist)==int(r["tokens"])*int(r["topk"])
    if r["tokens"]=="100" and r["distribution"]=="balanced":
        assert set(hist)=={50}
evidence=read(root/"kernel_evidence.csv")
commit=sum(float(r["accumulated_us"]) for r in evidence if "commit" in r["kernel"] or "compact_conv" in r["kernel"])
assert abs(commit-3142.92)<1e-7
services=read(data/"service.csv")
assert len(services)==15
for r in services:
    if r["comparison"]=="researched_default_dispatch":
        assert r["passed"]=="True"
        assert float(r["peak"])<=float(r["default_cap"])
print("verified service rows",len(services),"operator rows",len(ops),"plan compact and commit accumulated us",commit)
