"""Recover main-layer kernel invocations from GPU markers, without host/collective time."""

import csv
import pickle
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

from measure import BATCH, ROOT, save


def invocations(part, model, dec):
    layers = 40 if model == "Q4" else 48
    ns = layers // 4
    ng = 3 * ns
    result = defaultdict(list)
    gmm = [x for x in part if x[2] == "fused_moe_kernel"]
    assert len(gmm) >= layers * 2
    for n in range(layers):
        a, b = gmm[2 * n : 2 * n + 2]
        assert a[-1][0] * 2 == b[-1][0], (a, b)
        result["GMM1"].append(a[1])
        result["GMM2"].append(b[1])
    gdn = [x for x in part if "gdn_decode_post_conv_mtp" in x[2]]
    executed = 1
    if dec:
        assert len(gdn) == ng
        executed = gdn[0][-1][0]
        assert all(x[-1][:2] == (executed, 32 if model == "Q4" else 12) for x in gdn)
        result["GDN"] = [x[1] for x in gdn]
    else:
        cp = [
            (j, x)
            for j, x in enumerate(part)
            if "flashinfergdn_kernelsdelta_rule" in x[2]
        ]
        assert len(cp) == 4 * ng, len(cp)
        for n in range(ng):
            group = cp[n * 4 : n * 4 + 4]
            assert "CPDeltaRulePrefill" in group[-1][1][2]
            result["GDN"].append(sum(x[1] for _, x in group))
            before = [
                x
                for x in part[group[0][0] - 24 : group[0][0]]
                if x[2].startswith("nvjet")
            ]
            after = [
                x
                for x in part[group[-1][0] + 1 : group[-1][0] + 14]
                if x[2].startswith("nvjet")
            ]
            if len(before) >= 2 and after:
                result["GDN_in"].append(before[-2][1])
                result["GDN_out"].append(after[0][1])
    idx = 0
    for j, x in enumerate(part):
        name = x[2]
        if "_qsa_mqa_paged" in name:
            idx += x[1]
        elif (
            "SparsePagedAttentionKernel" in name
            or "_qsa_sparse_paged_gqa_splitk" in name
        ):
            merge = part[j + 1]
            has_merge = (
                "qsa_merge_splitk" in merge[2]
                or "qsa_sparse_paged::MergeKernel" in merge[2]
            )
            result["QSA"].append(x[1] + (merge[1] if has_merge else 0))
            result["IndexScore"].append(idx)
            idx = 0
            if len(result["QSA"]) == ns:
                break
    assert len(result["QSA"]) == ns
    for k in ("GDN_in", "GDN_out"):
        if len(result.get(k, [])) != ng:
            result.pop(k, None)
    return executed, result


def main(root):
    selected = defaultdict(dict)
    with (ROOT / "steps.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            i = int(r["source"])
            if int(r["q"]) in (22, 52) or int(r["b"]) != BATCH.get(i, 1):
                continue
            selected[i, int(r["rank"])][int(r["step"])] = r
    records = []
    for (i, rank), group in selected.items():
        (path,) = (root / str(i)).glob(f"*rank{rank}.*.pkl")
        with path.open("rb") as f:
            _, _, ks = pickle.load(f)
        starts = [
            j for j, x in enumerate(ks) if x[2] == "_prepare_pos_seq_lens_kernel"
        ] + [len(ks)]
        for j, r in group.items():
            executed, data = invocations(
                ks[starts[j] : starts[j + 1]], r["model"], i in BATCH
            )
            assert executed >= int(r["b"])
            for op, us in data.items():
                if min(us) <= 0:
                    continue
                records.append(
                    dict(
                        source=i,
                        rank=rank,
                        step=j,
                        executed=executed,
                        op=op,
                        calls=len(us),
                        median_us=median(us),
                        sum_us=sum(us),
                    )
                )
        del ks
        print(i, rank, len(group), flush=True)
    save("calls.csv", records)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
