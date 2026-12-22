"""Recompute the two Top 10 lists using aggregate data only."""
import csv
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
BANDWIDTH = 4 * 1024**4 / 1e12


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check(value, expected):
    if expected is None:
        assert value == "", value
    else:
        assert math.isclose(float(value), expected, rel_tol=1e-8, abs_tol=1e-7), (value, expected)


def logical(op, t, experts=256, selected=2048):
    """Return logical bytes, effective FLOP and conditional TOPS."""
    if op == "QSA":
        if t == 8192:
            size = 2*t*(2*16*256 + 2*selected*2*256)
        else:
            size = t*(16*(256+8+512) + 2*selected*2*(256+8))
        return size, 4*t*16*selected*256, 432 if t == 8192 else 864
    if op == "HC":
        size = 2*(t*(8192+2048+4)+2*8192*256+8192*4)+4*8192
        return size, 2*t*(2*8192*256+8192*4), 432
    if op in ("GMM1", "GMM2"):
        k, n = (2048, 1024) if op == "GMM1" else (512, 2048)
        size = 8*t*(k+k/32+2*n)+experts*n*(k/2+k/32)+256*8
        return size, 2*8*t*k*n, 864
    if op == "GDN_in":
        return (t+12288)*(2048+64)+2*t*12288, 2*t*2048*12288, 864
    if op == "GDN_out":
        return 2*(t*4096+2048*4096+t*2048), 2*t*4096*2048, 432
    if op == "GDN" and t == 8192:
        size = 2*t*96*128+t*32*14+2*32*128**2*2+8*514+28
        return size, t*(6*32*128**2+10*32**2*128), 432
    if op == "IndexScore":
        return t*(4*128+4*8+512*4)+27*32768*132, 2*t*4*128*32768, 864
    if op == "routing":
        return t*2048*2+t*8*(4+2048+4+64)+256*8, None, None
    assert op == "GDN" and t == 81
    return None, None, None


def main():
    samples = read(HERE.parent / "data/486t_nostack/operators.csv")
    pairs = [x for x in read(HERE.parents[1] / "Calibrated-Limits/review4_11/utilization/data/pairs.csv")
             if (x["hw"], x["model"], x["case"]) == ("A5", "Q4", "P2")]
    ops = ("QSA HC HC GMM1 GDN_in GDN GDN_out HC GMM2 routing "
           "GMM1 QSA HC GDN GMM2 HC routing IndexScore GDN_out HC").split()
    rows = read(HERE / "comparison.csv")
    assert len(rows) == len(ops) == 20
    for i, (row, op) in enumerate(zip(rows, ops)):
        phase = "P" if i < 10 else "D"
        assert row["phase"] == phase and int(row["rank"]) == i % 10 + 1
        t = 8192 if phase == "P" else 81
        check(row["tokens"], t)
        us = float(row["mean_us"])
        size, work, peak = logical(op, t)
        mfu = work/(peak*us*1e4) if work else None
        mbu = size/(4*us*1e4) if size else None
        for field, value in zip(("logical_bytes", "logical_flops", "peak_tops",
                                 "original_mfu_pct", "original_mbu_pct", "bandwidth_only_pct"),
                                (size, work, peak, mfu, mbu, mbu*4/BANDWIDTH if mbu else None)):
            check(row[field], value)
        if op == "routing":
            for field in ("model_gflop","model_mb","model_mfu_pct","model_mbu_pct","delta_mfu_pp","delta_mbu_pp"):
                check(row[field], None)
            continue
        src = [x for x in samples if x["case"] == phase.lower()+"128" and x["op"] == op]
        assert len(src) == 4
        if op != "HC":
            check(us, mean(float(x["mean_us"]) for x in src))
        f, b = "flops", "payload_bytes"
        if i == 0:
            src = [x for x in pairs if x["op"] == "QSA"]
            assert len(src) == 4
            f, b = "measured_cube_flops", "measured_hbm_bytes"
        calc = mean(float(x[f]) for x in src)
        payload = mean(float(x[b]) for x in src)
        tops = 432 if op in ("HC","GDN_out","GDN") or i == 0 else 865
        mf, mb = calc/(tops*us*1e4), payload/(BANDWIDTH*us*1e4)
        for field, value in zip(("model_gflop","model_mb","model_mfu_pct","model_mbu_pct","delta_mfu_pp","delta_mbu_pp"),
                                (calc/1e9,payload/1e6,mf,mb,mf-mfu if mfu else None,mb-mbu if mbu else None)):
            check(row[field], value)
    targets = read(HERE / "targets.csv")
    assert len(targets) == 8
    for row in targets:
        op = ops[int(row['prefill_rank']) - 1]
        candidates = [x for x in pairs if x["op"] == op and
                      (op != "QSA" or x["shape"].endswith("L"+row["context"]))]
        x, = candidates
        for k in ("mfu_pct","mbu_pct"):
            check(row[k],float(x["sim_"+k]))
        check(row["target_us"],float(x["sim_us"]))
        check(row["payload_mb"],float(x["sim_hbm_bytes"])/1e6)
    print("PASS: 20 operator rows and 8 engineering targets")


if __name__ == "__main__":
    main()
