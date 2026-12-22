"""Recompute 4.9, both 4.10 comparisons, and 4.11 in a clean CPU workspace."""
import argparse
import csv
import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def compare(reference, result):
    """Check structure first. Allow tiny last-digit differences across libm versions."""
    if reference.read_bytes()==result.read_bytes():
        return True
    with reference.open(encoding="utf-8-sig", newline="") as a, result.open(encoding="utf-8-sig", newline="") as b:
        left, right = csv.reader(a), csv.reader(b)
        header = next(left)
        if header != next(right):
            raise ValueError(f"{result.name}: header mismatch")
        for i,row in enumerate(left,2):
            got = next(right,None)
            if got is None or len(got)!=len(row):
                raise ValueError(f"{result.name}: missing row or field at {i}")
            for k,x,y in zip(header,row,got):
                if x==y:
                    continue
                try:
                    if math.isclose(float(x),float(y),rel_tol=1e-9,abs_tol=1e-6):
                        continue
                except ValueError:
                    pass
                raise ValueError(f"{result.name}:{i}:{k}: expected {x!r}, got {y!r}")
        if next(right,None) is not None:
            raise ValueError(f"{result.name}: extra rows")
    return False


def prepare(work):
    # Copy inputs only. The frozen 4.8 summary is a reference, not a 4.9 result.
    manifest = json.loads((HERE/"rerun4_9/results/manifest.json").read_bytes())
    for name,digest in manifest["inputs"].items():
        path=(REPO/name).resolve()
        if REPO not in path.parents or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Source file missing or changed: {name}")
        target=work.parent/name
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(path,target)
    (work/"review4_11").mkdir()
    for name in ["compare410.py","review4_11/bridge.py","review4_11/report.py",
                 "review4_11/stress.py","review4_11/verify.py"]:
        shutil.copyfile(HERE/name,work/name)


def execute(work, *args):
    print("Running",*args,flush=True)
    subprocess.run([sys.executable,"-B",*args], cwd=work,check=True)


def reproduce(out):
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    out=out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    dirs=["rerun4_9/results","comparison4_10","review4_11/results","review4_11/tables"]
    checks=[]
    with tempfile.TemporaryDirectory(prefix="qwen-replay-") as scratch:
        work=Path(scratch)/"simulation"/"Calibrated-Limits"
        prepare(work)
        execute(work,"rerun4_9/run49.py","--out",dirs[0])
        execute(work,"compare410.py","--input",dirs[0],"--out",dirs[1])
        execute(work,"review4_11/stress.py",dirs[2])
        execute(work,"review4_11/verify.py")
        execute(work,"review4_11/report.py",dirs[3],"review4_11/review.md")
        execute(work,"rerun4_9/report49.py",dirs[0],"rerun4_9/review.md")
        for part in dirs:
            reference = sorted(p.name for p in (HERE/part).glob("*.csv"))
            if not reference or reference!=sorted(p.name for p in (work/part).glob("*.csv")):
                raise ValueError(f"{part}: output set mismatch")
            shutil.copytree(work/part,out/part)
            for name in reference:
                same = compare(HERE/part/name, out/part/name)
                checks.append(dict(table=f"{part}/{name}", identical_bytes=same))
        for name in ["rerun4_9/review.md","review4_11/review.md"]:
            text=(work/name).read_text(encoding="utf-8")
            if "file://" in text or str(work) in text:
                raise ValueError("Unexpected local path in exported report")
            shutil.copyfile(work/name,out/name)
    exact=sum(r["identical_bytes"] for r in checks)
    print(f"PASS: {len(checks)} CSV tables checked, {exact} byte-identical; 20 cases, both MTP policies.")
    (out/"verification.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True,help="new directory")
    opt=parser.parse_args()
    if opt.out.exists():
        parser.error("choose a new directory")
    reproduce(opt.out)
