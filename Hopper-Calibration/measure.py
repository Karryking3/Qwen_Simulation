"""Build the per-rank step ledger. Read only local caches created by extract.py."""

import csv
import pickle
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = "P2 D1 P1 P2 D2 P1 D2 D1 P2 P3 D2 D1 P2 P1 P3".split()
BATCH = {1: 1, 4: 1, 6: 9, 7: 29, 10: 17, 11: 80}
GROUPS = "MoE Route QSA Index GDN HC PLE Comm Linear Other".split()


@lru_cache(None)
def bucket(name):
    s = name.lower()
    if "nccl" in s or "allreduce" in s or "all_reduce" in s:
        return "Comm"
    if "fused_moe_kernel" in s:
        return "MoE"
    if any(
        t in s for t in ("moe::", "per_token_group_quant", "act_and_mul", "moe_sum")
    ):
        return "Route"
    if "sparse_paged" in s or "qsa_merge" in s:
        return "QSA"
    if "qsa" in s or "filteredtopk" in s or "filtered_topk" in s:
        return "Index"
    if any(
        t in s
        for t in ("gdn", "delta_rule", "causal_conv", "post_conv", "layer_norm_fwd")
    ):
        return "GDN"
    if "_hc_" in s or "grouped_gemma" in s:
        return "HC"
    if "_ple_" in s:
        return "PLE"
    if any(
        t in s
        for t in (
            "nvjet",
            "gemm",
            "gemv",
            "cutlass_kernel_vllmmodel_executorkernelslin",
            "matmul",
            "cublas",
        )
    ):
        return "Linear"
    return "Other"


def measure(path, i, rank):
    with path.open("rb") as f:
        device, steps, kernels = pickle.load(f)
    gpu = device.split()[-1]
    assert gpu == ("H20" if i == 0 or 5 <= i <= 9 else "H200")
    model, case = ("Q38" if i < 5 else "Q4"), CASES[i]
    shapes = [tuple(map(int, re.findall(r"\d+", s[2]))) for s in steps]
    shapes = [x for x in shapes if any(x)]
    starts = [
        j for j, k in enumerate(kernels) if k[2] == "_prepare_pos_seq_lens_kernel"
    ]
    assert len(starts) == len(shapes)
    starts.append(len(kernels))
    rows = []
    for j, (np, q, b, tok) in enumerate(shapes):
        if i in BATCH:
            if np or not b or tok != 4 * b or b not in (BATCH[i], BATCH[i] - 1):
                continue
            seq = 16896 if case == "D1" else 131584
            q = 4
        else:
            assert (np, b, tok) == (1, 0, 0)
            b = 1
            if case == "P3":
                assert q == (6528, 7062)[j % 2]
                seq = (124032, 131094)[j % 2]
            else:
                # Only complete prompt sequences including the short tail.
                size = 2 if case == "P1" else 16
                tail = 22 if model == "Q4" else 52
                end = next(
                    (l for l in range(j, len(shapes)) if shapes[l][1] == tail), None
                )
                if (
                    end is None
                    or end < size
                    or [v[1] for v in shapes[end - size : end]] != [8192] * size
                ):
                    continue
                seq = (j - end + size) * 8192 + q
        part = kernels[starts[j] : starts[j + 1]]
        if i in BATCH or i < 5:
            last = "_update_draft_inputs_kernel"
        elif case == "P3":
            last = "_hc_up_gate_mix_triton_kernel"
        else:
            last = "_scatter_num_accepted_kernel"
        end = max(l for l, k in enumerate(part) if k[2] == last)
        part = part[: end + 1]
        nmoe = sum(k[2] == "fused_moe_kernel" for k in part)
        assert nmoe == (
            102 if i < 5 else 86 if i in BATCH else 82 if case == "P3" else 80
        ), (i, j, nmoe)
        finish = part[0][0]
        costs = Counter()
        raw = 0
        for ts, dur, name, *_ in part:
            assert dur >= 0
            raw += dur
            costs[bucket(name)] += max(0, ts + dur - max(ts, finish))
            finish = max(finish, ts + dur)
        active = sum(costs.values())
        rows.append(
            dict(
                source=i,
                model=model,
                gpu=gpu,
                case=case,
                rank=rank,
                step=j,
                q=q,
                seq=seq,
                b=b,
                moe_calls=nmoe,
                active=active / 1000,
                span=(finish - part[0][0]) / 1000,
                overlap=(raw - active) / 1000,
                **{g: costs[g] / 1000 for g in GROUPS},
            )
        )
    return rows


def save(name, rows):
    with (ROOT / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(
            [
                {k: round(v, 7) if isinstance(v, float) else v for k, v in r.items()}
                for r in rows
            ]
        )


if __name__ == "__main__":
    rows = []
    for i in range(len(CASES)):
        for rank in range(4 if i < 5 else 1):
            (path,) = (Path(sys.argv[1]) / str(i)).glob(f"*rank{rank}.*.pkl")
            result = measure(path, i, rank)
            assert result
            print(i, rank, len(result), flush=True)
            rows.extend(result)
    save("steps.csv", rows)
