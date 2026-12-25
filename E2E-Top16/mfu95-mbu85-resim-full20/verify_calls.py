"""Validate all published operator rows and refresh the recursive manifest."""
import hashlib
import re
from collections import Counter
from decimal import Decimal

from generate_calls import CASES, KEY, ROOT, case_of, detail, inputs, load, render

FROZEN = {
    "checks.csv": "d8c85ce1fc9ddb34ad0c93f0afbfc44e0aae56eeaa8f01c8d158d245a84a4956",
    "physical_upper_fixed.csv": "e910eb2c860fc455f5df2a37759c25898c4e67c57ee18fbedc31b197a14a18d1",
    "stage_attribution.csv": "30343e075f615d024616ee4abd3661ccbd4a1b9c3332e5a49bcbe04bfba1142b",
    "summary_f0_f3.csv": "588f50aeaa1b4fa8d519837000c2d40659d0d661fc019cccabb328b22c00163c",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    service, profiles = inputs()
    assert {path.stem for path in (ROOT / "calls").glob("*.md")} == set(CASES)
    review = (ROOT / "REVIEW.md").read_text(encoding="utf-8")
    logs = []
    counts = Counter()
    for case in CASES:
        dataset = load(case, service)
        _, top, average, batches, groups = dataset
        path = ROOT / "calls" / f"{case}.md"
        page = path.read_text(encoding="utf-8")
        assert page == render(case, dataset, profiles[case]), case
        assert review.count(f"[查看明细](calls/{case}.md)") == 2, case
        for destination in re.findall(r"\]\(([^)]+)\)", page):
            filename, _, anchor = destination.partition("#")
            target = path.parent / filename
            assert target.is_file(), (case, destination)
            if anchor:
                assert f"### {case}\n" in target.read_text(encoding="utf-8")
                assert anchor == case.lower()

        records = {}
        expected_rows = Counter()
        for group in groups.values():
            for row in group:
                key = (case, *(row[k] for k in KEY))
                assert case_of(row) == case and key not in records, key
                records[key] = row
                error = abs(Decimal(row["corrected_step_us"]) -
                            Decimal(row["corrected_us"]) * int(row["calls"]))
                assert error <= Decimal("0.000001"), (key, error)
                expected_rows[detail(row)] += 1
        actual_rows = Counter(re.findall(r"^\| \d+ \| — \| .+$", page, re.M))
        assert actual_rows == expected_rows, case
        assert len(re.findall(r"^### ", page, re.M)) == len(groups), case
        assert {int(r["rank"]) for r in top} == set(range(1, 17))
        charged = set()
        if batches:
            assert len(batches) == 3 and len(groups) == 9, case
            for batch in batches:
                samples = sorted(k for k in groups if k[2] == batch)
                assert len({k[4] for k in samples}) == 3, case
                for sample, numerator in zip(samples, (1, 4, 1)):
                    assert all(abs(float(r["weight"]) - numerator / 6) < 1e-8
                               for r in groups[sample]), sample
        for row in top:
            if not row["part_index"]:
                counts["unmapped"] += 1
                assert row["restriction"] == "no graph identity on original layout", case
                continue
            key = (case, *(row[k] for k in KEY))
            source = records[key]
            assert all(row[k] == source[k] for k in
                       ("node", "calls", "baseline_us", "corrected_us", "corrected_step_us")), key
            if average is not None:
                assert row["rep_B"] == row["b"], key
            assert (row["charge_once"] == "True") == (key not in charged), key
            assert int(row["charge_calls"]) == (int(row["calls"]) if key not in charged else 0)
            charged.add(key)
            counts["mapped"] += 1
        counts["charged"] += len(charged)
        counts["groups"] += len(groups)
        counts["D" if batches else "P"] += len(records)
        logs.append(f"PASS {case} · {len(groups)} 分组 · {len(records)} 行")
    assert counts == dict(P=7898, D=7128, groups=232, mapped=314, charged=306, unmapped=6), counts
    for name, expected in FROZEN.items():
        assert digest(ROOT / name) == expected, name
    logs.append("PASS 20 Case · 232 分组 · 15,026 行 · Top16 314 映射 / 306 独立计费 / 6 缺失")
    logs.append("PASS 4 份原始 CSV SHA256 与交付前一致")
    report = "\n".join(logs) + "\n"
    (ROOT / "verify_calls.log").write_text(report, encoding="utf-8")
    manifest = ROOT / "SHA256SUMS"
    manifest.write_text("".join(
        f"{digest(path)}  {path.relative_to(ROOT)}\n"
        for path in sorted(ROOT.rglob("*")) if path.is_file() and path != manifest
    ), encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    main()
