import csv
import hashlib
import math
import re
from pathlib import Path

from render import BASE, ROOT, cells, mapping


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check_baseline():
    lines = (BASE / "SHA256SUMS").read_text().splitlines()
    for line in lines:
        digest, path = line.split(maxsplit=1)
        assert hashlib.sha256((BASE / path).read_bytes()).hexdigest() == digest, path
    print(f"Batch 2 SHA-256: {len(lines)} verified")


def check_mapping():
    rows = read(ROOT / "kernel_mapping.csv")
    assert len(rows) == 15026
    assert len({r["charge_group"] for r in rows}) == len(rows)
    for row in rows:
        branch, name, grade, source = mapping(row["case"], row["node"], row["dtype"])
        assert (branch, name, grade, source) == tuple(row[k] for k in
            ("branch", "profiling_name", "evidence_grade", "source"))
        assert name or source
        assert not (row["phase"].startswith("P") and "RecurrentGatedDeltaRule" in name)
    for path in sorted((ROOT / "calls").glob("*.md")):
        def numeric_rows(file):
            return [cells(line) for line in file.read_text().splitlines()
                    if line.startswith("| ") and cells(line)[0].isdigit()]
        old = numeric_rows(BASE / "calls" / path.name)
        new = numeric_rows(path)
        assert len(old) == len(new)
        for a, b in zip(old, new):
            assert a[:2] == b[:2]
            assert [x for x in a[3:] if x != "—"] == [x for x in b[3:] if x != "—"]
    assert len(list((ROOT / "calls").glob("*.md"))) == 20
    print("15,026 mapping rows checked. Existing pricing retained. EP charge duplication unverified.")


def check_service():
    def e4(path):
        return {(r["case"], r["mode"], r["scope"]): r for r in read(path) if r["tag"] == "E4"}

    baseline = e4(BASE / "summary_f0_f3.csv")
    replay_path = ROOT / "replay" / "summary_f0_f3.csv"
    if not replay_path.exists():
        print("R0 replay output pending")
        return False
    replay = e4(replay_path)
    assert baseline.keys() == replay.keys() and len(replay) == 112
    for key, row in replay.items():
        assert row["layout"] == baseline[key]["layout"]
        for field in ("tps_per_card", "ms"):
            expected = baseline[key][field]
            assert math.isclose(float(row[field]), float(expected), rel_tol=.0001) if expected else not row[field]
    checks = [r for r in read(replay_path.with_name("checks.csv")) if r["tag"] == "E4"]
    assert len(checks) == 28
    assert all(float(r["physical_violation"]) == 0 and abs(float(r["closure"])) <= .001 for r in checks)
    reasons = {"R2": "GDN holdout", "R3": "Attention raw buckets and holdout", "R4": "Host/Device timeline",
               "R5": "All calibration inputs frozen", "S1": "PP2 to PP4 transfer unverified",
               "S2": "ACL service sensitivity unexecuted"}
    rows = []
    for tag in ("R0", "R1", "R2", "R3", "R4", "R5", "S1", "S2"):
        for row in replay.values():
            result = dict(row, tag=tag, calibration_status="replayed" if tag == "R0" else "mapping_only",
                          calibration_reason=reasons.get(tag, ""))
            if tag in reasons:
                result["calibration_status"] = "pending" if tag.startswith("S") else "frozen"
            if tag.startswith("S"):
                for field in ("layout", "tps_per_card", "ms", "load"):
                    result[field] = ""
            rows.append(result)
    assert len({tuple(r[k] for k in ("case", "mode", "tag", "scope")) for r in rows}) == 896
    with (ROOT / "summary_f0_f3.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    stages = read(replay_path.with_name("stage_attribution.csv"))
    assert len(stages) == 28
    with (ROOT / "stage_attribution.csv").open("w", newline="") as stream:
        fields = ["case", "mode", "r0_ms", "r1_ms", "r2_delta_ms", "r3_delta_ms",
                  "r4_delta_ms", "r5_ms", "closure_relative"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for stage in stages:
            base = float(stage["E4"])
            closure = abs(float(stage["B2"]) + sum(float(stage[k]) for k in
                ("delta_cube", "delta_hbm", "delta_interaction", "delta_comm")) - base) / base
            assert closure <= .001
            writer.writerow(dict(case=stage["case"], mode=stage["mode"], r0_ms=base, r1_ms=base,
                                 r2_delta_ms=0, r3_delta_ms=0, r4_delta_ms=0, r5_ms=base,
                                 closure_relative=closure))
    print("R0 replay verified. R1 inherits identical numerical payload. 224 sensitivity rows pending.")
    return True


if __name__ == "__main__":
    check_baseline()
    check_mapping()
    review = (ROOT / "REVIEW.md").read_text()
    assert len(re.findall(r"^### Q(?:4|38)-", review, re.M)) == 20
    assert len(re.findall(r"^\| 16 \|", review, re.M)) == 20
    assert all(line == "$$" for line in review.splitlines() if "$$" in line)
    for argument in re.findall(r"\\text\{([^{}]*)\}", review):
        assert not re.search(r"(?<!\\)_", argument)
    check_service()
    print("Full Batch 3 acceptance remains open.")
