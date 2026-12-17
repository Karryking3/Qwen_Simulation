"""Small-batch index score sensitivity, separate from original cross-trace evaluation."""

from statistics import median

from validate import read, save


def fit_intercept():
    steps = read("calls.csv")
    rows = read("operators.csv")
    points = []
    for i in ("1", "4"):
        data = [r for r in steps if r["source"] == i and r["op"] == "IndexScore"]
        ids = sorted({int(r["step"]) for r in data})
        split = ids[len(ids) // 2]
        train, test = [
            median(float(x["median_us"]) for x in data if (int(x["step"]) < split) == a)
            for a in (True, False)
        ]
        base = next(x for x in rows if x["source"] == i and x["op"] == "IndexScore")
        points.append(
            dict(
                source=i,
                seq=base["seq"],
                roof_us=float(base["roof_us"]),
                train_us=train,
                test_us=test,
            )
        )
    a, b = points
    slope = (b["train_us"] - a["train_us"]) / (b["roof_us"] - a["roof_us"])
    intercept = a["train_us"] - slope * a["roof_us"]
    assert slope >= 1 and intercept >= 0
    for p in points:
        pred = intercept + slope * p["roof_us"]
        p.update(
            offset_us=intercept,
            slope=slope,
            estimated_us=pred,
            error_pct=100 * (pred / p["test_us"] - 1),
        )
    save("index_sensitivity.csv", points)


if __name__ == "__main__":
    fit_intercept()
