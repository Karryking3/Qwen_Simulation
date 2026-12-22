# Ascend A5 (`ATLAS_950_486T_96G`) 486T 32 核极限性能仿真与 425T / 486T 实测对照（C8 / C4）

> 复核 Qwen4 的 486T 实测时，使用[无栈计时](MEASURED_486T_NOSTACK.md)和[校准参数](data/486t_nostack/profile.json)估算算子耗时，使用[带栈采样](MEASURED_486T.md)区分主干与草稿调用。覆盖 P16、P128、P90、D16 和 D128，仅适用于 32 核 W4A8C8。

本目录记录对 `Qwen4-35B-A3B` 与 `Qwen3.8-Flash-Next` 在 **Ascend A5 `486T 32 核`（`ATLAS_950_486T_96G`）** 下的**极限性能（Limit-Performance）**仿真结果、与早期 engineering 样机 **`425T 28 核`**（按 `×1.30` 折算）及 **Issue #8 回传的 32 核 `486T` 无栈直测摘要** 的对照，以及逐算子硬件 Roofline 下界审计。

> **核心原则与已完成的实测纠偏（回应 [Issue #6](https://github.com/Karryking3/Qwen_Simulation/issues/6) · [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7) · [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8)）**
> 1. 仿真器源码已同步最新上游 `Ascend/msmodeling`（`90b9c902`）及 `08470f82`（`HBM_TB_S = 4 TiB/s` 及 486T 算子校准 helpers）至 [`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120)（`3278eebd`），**零全局 `@register_op_estimator(..., override=True)` 效率补丁**，`test_a5_qwen_calibration.py` 10/10 PASS。
> 2. **已归档并校验全部 7 份 32 核 `486T` 无栈脱敏摘要**（见 [data/486t_nostack/](data/486t_nostack/)）：45 个留出点主干算子 MAPE 由原生 **`36.07%` 降至 `1.64%`**（Prefill `38.99% → 2.10%`，Decode `32.41% → 1.08%`，**仅限 5 组主干设备算子，不等同端到端 TTFT/TPOT 误差**）。`native_P/D.json` 复现最大偏差 `0.000000 µs`。
> 3. **已按 32 核实测纠偏两处过渡假设**：
>    - **`P3 (128K, 90% 命中)`**：实测确认 `1536` 混合块对齐（本地命中 `116,736` / 重算 `14,336` tokens，`89.0625%`）且**外部 KV 传输计数为 `0`**；默认纯设备 `device_limit` 移除 `PREFIX_KV_LOAD`（Qwen4 `C8_std P3` **`343.84 ms / 38119.7 newTPS`**，`C4_std` **`323.19 ms / 40555.4 newTPS`**），可选 `89.6 GB/s` 主机/Connector 加载拆出为独立建模行单列于 [service_aligned_replay.csv](data/service_aligned_replay.csv)（`+17.58 ms` → `361.42 ms`）。
>    - **`Qwen3.8` 多卡 Prefill（`TP2/DP2/EP4`）**：32 核实测确认历史 EP 为 `AllGather / ReduceScatter` 且 **EP/TP 与计算重叠率均为 `0% / 0%`**；已回退默认 `50%` 重叠与量化 EP Dispatch 扣除（恢复 `TENSOR_CAST_PREFILL_COMM_OVERLAP=0.0`）。`Q38_P1_c0` 经 `short_calib.py` 启用 TensorCast 原生融合 `T.unpermute_tokens(..., probs=topk_weights)` 并在 `EP>1 & moe_tp==1` 下本地分片复制 `shared_experts`（消除 48 次冗余 `all_reduce`，`COMM_TP` 由 `50.63 ms` 降至 `30.43 ms`、保持 **`0%`** 通信重叠）后，仿真降至 **`296.42 ms`**，对照 `425T×1.30 = 310.54 ms` 具 **`+4.76%`**、对照 32 核直测 **`414.35 ms`** 具 **`+39.79%`** 正向空间（**9/9 锚点全部为正**）。

## 核心锚点对照总览（425T 28C → `×1.30` → 486T 32C 原生极限 vs 32C 直测）

| 锚点 | 场景说明 | 拓扑 | 425T 实测 (ms) | 425T×1.30 折算 (ms) | 486T 原生极限 (ms) | vs ×1.30 空间 | 32C 直测 (ms) | vs 32C 空间 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 405.0 | 311.54 | 195.11 | +59.67% | 264.22 | +35.42% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 414.0 | 318.46 | 197.3 | +61.41% | 287.99 | +45.97% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 485.0 | 373.08 | 204.64 | +82.31% | - | - |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 47.9 | 36.85 | 24.92 | +47.84% | - | - |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 29.7 | 22.85 | 19.16 | +19.24% | - | - |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 403.7 | 310.54 | 296.42 | +4.76% | 414.35 | +39.79% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 475.0 | 365.38 | 315.41 | +15.85% | - | - |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 47.4 | 36.46 | 29.04 | +25.57% | - | - |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 36.03 | 27.72 | 25.24 | +9.80% | - | - |

## 定点同并发复核（5 点均值 vs 上下文终点）

| 用例 | 全局并发 | 卡数 | eff_acc | 425T step (ms) | ×1.30 step (ms) | ×1.30 TPS/卡 | 486T 中点 (ms) | 486T 5 点均值 (ms) | 偏差 | 极限 TPOT (ms) | 极限 TPS/卡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_C8_D1_b102 | 102 | 1 | 2.561 | 47.9 | 36.85 | 7089.5 | 24.54 | 24.54 | +0.000% | 9.58 | 10643.7 |
| Q4_C8_D2_b34 | 34 | 1 | 2.494 | 29.7 | 22.85 | 3711.6 | 19.23 | 19.23 | +0.000% | 7.71 | 4409.9 |
| Q38_C8_D1_b160_TP2DP2 | 160 | 4 | 2.413 | 47.4 | 36.46 | 2647.2 | 29.04 | 29.04 | +0.000% | 12.03 | 3324.0 |
| Q38_C8_D2_b78_TP2DP2 | 78 | 4 | 2.247 | 36.03 | 27.72 | 1580.9 | 25.24 | 25.24 | +0.000% | 11.23 | 1735.9 |
| Q38_C8_D2_b84_TP2DP2 | 84 | 4 | 2.247 | - | - | - | 25.65 | 25.65 | +0.000% | 11.42 | 1839.5 |

## Qwen4-35B-A3B 486T 32C 极限性能汇总（TP1/DP1/EP1）

### Prefill（分块 `chunk8192`，含 BF16 `_restore_pages`、+1 MTP 层；P3 纯设备本地 HBM 命中，可选 Host 加载单独列于第 8 节）

| 配方 | 场景 | 单卡 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 参考 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson Equiv TPS | Poisson p99 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | P1 | 357.17 | 45872.0 | 45872.0 | 26006.3 | 2.794 | 2.51 | 41123.1 | 41123.1 | 5940.6 |
| C8_std | P2 | 2991.33 | 43817.2 | 43817.2 | 21957.9 | 0.334 | 0.295 | 38729.4 | 38729.4 | 45219.6 |
| C8_std | P3 | 343.84 | 38119.7 | 381202.9 | - | 2.903 | 2.853 | 37390.4 | 373909.2 | 11599.1 |
| C8_prof | P1 | 392.41 | 41752.6 | 41752.6 | 26006.3 | 2.543 | 2.258 | 36995.4 | 36995.4 | 6014.3 |
| C8_prof | P2 | 3273.25 | 40043.4 | 40043.4 | 21957.9 | 0.305 | 0.266 | 34852.5 | 34852.5 | 45334.6 |
| C8_prof | P3 | 374.57 | 34991.7 | 349922.4 | - | 2.664 | 2.599 | 34068.9 | 340694.2 | 12558.7 |
| C4_std | P1 | 333.52 | 49124.2 | 49124.2 | - | 2.992 | 2.709 | 44389.1 | 44389.1 | 5916.7 |
| C4_std | P2 | 2800.7 | 46799.8 | 46799.8 | - | 0.356 | 0.318 | 41723.0 | 41723.0 | 44843.3 |
| C4_std | P3 | 323.19 | 40555.4 | 405560.3 | - | 3.088 | 3.05 | 39970.9 | 399714.6 | 10902.5 |

### Decode（`TPOT < 20 ms`，分 `cap128` / `kv_limit` @0.90·0.95 / `compute_20ms_limit`）

| 配方 | 场景 | 约束档位 | Mem Util | MTP 模式 | eff_acc | 极限并发 b | TPOT (ms) | 极限 TPS/卡 | 425T×1.30 参考 TPS |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 10.74 | 11920.0 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 11.31 | 12465.2 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 336 | 19.91 | 16875.4 | - |
| C8_std | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 10.74 | 11920.0 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 11.84 | 12921.6 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 336 | 19.91 | 16875.4 | - |
| C8_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 19.98 | 6006.7 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 19.98 | 6006.7 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.98 | 6006.7 | - |
| C8_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 120 | 19.98 | 6006.7 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 19.98 | 6006.7 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.98 | 6006.7 | - |
| C8_std | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 7.62 | 4197.0 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 7.62 | 4197.0 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 220 | 19.74 | 11144.1 | - |
| C8_std | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 7.79 | 4493.2 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 7.79 | 4493.2 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 220 | 19.74 | 11144.1 | - |
| C8_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 15.74 | 2033.6 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 15.74 | 2033.6 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 19.95 | 4211.2 | - |
| C8_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 15.98 | 2190.4 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 15.98 | 2190.4 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 19.95 | 4211.2 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 10.92 | 11724.0 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 11.52 | 12234.3 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 19.89 | 16091.9 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 10.92 | 11724.0 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 12.09 | 12659.8 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 19.89 | 16091.9 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 19.86 | 6043.7 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 19.86 | 6043.7 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.86 | 6043.7 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP0 | 1.0 | 120 | 19.86 | 6043.7 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 19.86 | 6043.7 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.86 | 6043.7 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 7.57 | 4225.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 7.57 | 4225.3 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 19.9 | 10855.5 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 7.74 | 4523.6 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 7.74 | 4523.6 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 19.9 | 10855.5 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 15.63 | 2047.0 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 15.63 | 2047.0 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 19.83 | 4235.3 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 15.88 | 2204.7 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 15.88 | 2204.7 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 19.83 | 4235.3 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_real | 2.395 | 128 | 11.35 | 11273.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_real | 2.395 | 184 | 13.94 | 13201.4 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 312 | 19.84 | 15723.6 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_real | 2.395 | 128 | 11.35 | 11273.1 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_real | 2.395 | 200 | 14.68 | 13627.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 312 | 19.84 | 15723.6 | - |
| C4_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 124 | 19.81 | 6259.5 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 124 | 19.81 | 6259.5 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 124 | 19.81 | 6259.5 | - |
| C4_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 124 | 19.81 | 6259.5 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 124 | 19.81 | 6259.5 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 124 | 19.81 | 6259.5 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_real | 2.395 | 56 | 9.41 | 5953.6 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_real | 2.395 | 56 | 9.41 | 5953.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 212 | 19.89 | 10657.5 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_real | 2.395 | 61 | 9.73 | 6269.8 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_real | 2.395 | 61 | 9.73 | 6269.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 212 | 19.89 | 10657.5 | - |
| C4_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 56 | 17.66 | 3170.4 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 56 | 17.66 | 3170.4 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 19.92 | 4216.2 | - |
| C4_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 61 | 18.07 | 3376.3 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 61 | 18.07 | 3376.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 19.92 | 4216.2 | - |

## Qwen3.8-Flash-Next 4 卡极限性能汇总（`MTP3_ref` 已修正 `eff_acc = 3.1`）

### Prefill（默认 `0%` 串行通信 + BF16 `_restore_pages`）

| 配方 | 拓扑 | 场景 | 设备 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | P1 | 846.05 | 19365.3 | 19365.3 | 77461.1 | - |
| C8_std | TP1/DP4/EP4 | P2 | 6931.05 | 18910.8 | 18910.8 | 75643.4 | - |
| C8_std | TP1/DP4/EP4 | P3 | 778.23 | 16842.1 | 168423.7 | 67368.5 | - |
| C8_std | TP2/DP2/EP4 | P1 | 595.07 | 13766.4 | 13766.4 | 55065.7 | 13190.0 |
| C8_std | TP2/DP2/EP4 | P2 | 4911.52 | 13343.3 | 13343.3 | 53373.3 | 11210.1 |
| C8_std | TP2/DP2/EP4 | P3 | 556.59 | 11774.3 | 117744.8 | 47097.2 | - |
| C8_std | TP4/DP1/EP4 | P1 | 410.98 | 9966.4 | 9966.4 | 39865.6 | - |
| C8_std | TP4/DP1/EP4 | P2 | 3435.58 | 9537.8 | 9537.8 | 38151.4 | - |
| C8_std | TP4/DP1/EP4 | P3 | 395.2 | 8291.5 | 82915.8 | 33165.8 | - |
| C4_std | TP1/DP4/EP4 | P1 | 786.43 | 20833.5 | 20833.5 | 83334.0 | - |
| C4_std | TP1/DP4/EP4 | P2 | 6452.32 | 20313.9 | 20313.9 | 81255.8 | - |
| C4_std | TP1/DP4/EP4 | P3 | 725.59 | 18063.8 | 180641.2 | 72255.4 | - |
| C4_std | TP2/DP2/EP4 | P1 | 566.05 | 14472.1 | 14472.1 | 57888.5 | - |
| C4_std | TP2/DP2/EP4 | P2 | 4678.51 | 14007.9 | 14007.9 | 56031.5 | - |
| C4_std | TP2/DP2/EP4 | P3 | 531.35 | 12333.6 | 123337.8 | 49334.4 | - |
| C4_std | TP4/DP1/EP4 | P1 | 397.96 | 10292.4 | 10292.4 | 41169.7 | - |
| C4_std | TP4/DP1/EP4 | P2 | 3330.57 | 9838.6 | 9838.6 | 39354.3 | - |
| C4_std | TP4/DP1/EP4 | P3 | 384.13 | 8530.4 | 85305.0 | 34121.5 | - |

### Decode（全拓扑最优点，均由 `TP1/DP4/EP4` 夺得）

| 配方 | 场景 | 约束档位 | Mem Util | 最优拓扑 | MTP 模式 | eff_acc | 全局并发 b | TPOT (ms) | TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 160 | 19.99 | 2001.2 | 8004.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.413 | 592 | 19.96 | 7414.6 | 29658.6 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 640 | 19.52 | 8197.4 | 32789.4 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 160 | 19.99 | 2001.2 | 8004.7 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.413 | 464 | 16.99 | 6829.1 | 27316.4 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 15.62 | 7427.3 | 29709.2 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 160 | 19.99 | 2001.2 | 8004.7 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.413 | 504 | 17.99 | 7003.6 | 28014.5 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 504 | 16.41 | 7678.5 | 30713.9 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.56 | 1431.4 | 5725.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.247 | 400 | 20.0 | 5000.7 | 20003.0 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 480 | 19.62 | 6115.2 | 24461.0 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.56 | 1431.4 | 5725.8 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.247 | 164 | 12.53 | 3272.6 | 13090.6 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 164 | 10.32 | 3973.1 | 15892.3 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.56 | 1431.4 | 5725.8 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.247 | 180 | 12.97 | 3468.7 | 13874.8 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 180 | 10.73 | 4192.5 | 16770.1 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.66 | 1830.7 | 7322.9 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.413 | 576 | 19.79 | 7277.4 | 29109.5 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 640 | 19.69 | 8124.9 | 32499.5 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.66 | 1830.7 | 7322.9 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.413 | 324 | 13.94 | 5810.0 | 23239.8 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 324 | 12.61 | 6424.4 | 25697.6 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.66 | 1830.7 | 7322.9 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.413 | 356 | 14.78 | 6021.9 | 24087.4 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 356 | 13.24 | 6722.4 | 26889.4 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.58 | 1429.8 | 5719.4 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.247 | 392 | 19.86 | 4934.3 | 19737.0 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 480 | 19.76 | 6074.4 | 24297.5 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 84 | 18.46 | 1137.8 | 4551.3 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.247 | 84 | 10.36 | 2028.0 | 8112.0 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 84 | 8.11 | 2589.2 | 10356.9 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 92 | 18.75 | 1226.8 | 4907.1 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.247 | 92 | 10.55 | 2179.4 | 8717.5 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 92 | 8.28 | 2776.2 | 11105.0 | - |

## 服务同口径回放对照（Qwen4 TP1 & Qwen3.8 TP2/DP2/EP4，含独立 Host `PREFIX_KV_LOAD` 行）

| 模型 | 卡数 | 拓扑 | 场景 | 评估模式 | 硬件口径 | 并发 (驻留 / 上限 / DP) | 设备与服务时延 (ms) | 单卡吞吐 (tok/s/卡) |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=357.17 (Pois均值=1999.99, p99=5940.60) | new=45871.7 / pois=41122.8 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=819.0 (Pois均值=2000.0, p99=7183.27) | new=20004.9 / pois=14372.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=630.0 (Pois均值=2000.0, p99=6747.2) | new=26006.3 / pois=20924.3 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=2991.33 (Pois均值=14999.96, p99=45219.55) | new=43817.3 / pois=38729.5 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=7760.0 (Pois均值=15000.0, p99=45652.34) | new=16890.7 / pois=10670.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=5969.23 (Pois均值=14999.99, p99=53376.7) | new=21957.9 / pois=16043.7 |
| Qwen4 | 1 | TP1/DP1/EP1 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=343.84 (Pois均值=6999.93, p99=11599.17) | new=38119.5 / pois=37390.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | P3 | device_limit_plus_host_kv_load_89p6gbs | ATLAS_950_486T_96G (32C) + 89.6GB/s Host | 1 (max 1, dp=1) | TTFT=361.42 (Pois均值=6999.90, p99=12192.22) | new=36265.3 / pois=35415.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=595.07 (Pois均值=2000.00, p99=6773.19) | new=13766.4 / pois=11244.7 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=807.4 (Pois均值=2000.0, p99=7153.41) | new=10146.1 / pois=7353.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=621.08 (Pois均值=1999.99, p99=6692.75) | new=13190.0 / pois=10653.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=4911.52 (Pois均值=14999.96, p99=51555.81) | new=13343.3 / pois=10597.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=7600.0 (Pois均值=14999.98, p99=46820.17) | new=8623.2 / pois=5509.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=5846.15 (Pois均值=14999.97, p99=53301.71) | new=11210.1 / pois=8278.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=556.59 (Pois均值=6999.97, p99=14863.12) | new=11774.4 / pois=11153.8 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P3 | device_limit_plus_host_kv_load_89p6gbs | ATLAS_950_486T_96G (32C) + 89.6GB/s Host | 2 (max 2, dp=1) | TTFT=568.22 (Pois均值=6999.95, p99=15045.70) | new=11533.4 / pois=10911.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 141 (max 141, dp=141) | step=28.97 / TPOT=11.31 | out=12465.2 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | same_conc_425t_28c_raw_b102 | A5_425T_28C (measured) | 102 (max 128, dp=102) | step=47.9 / TPOT=18.7 | out=5453.5 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | same_conc_486t_1p3x_b102 | 425T_28C x1.30 -> 486T_ref | 102 (max 128, dp=102) | step=36.85 / TPOT=14.39 | out=7089.5 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | same_conc_486t_32c_limit_b102 | ATLAS_950_486T_96G (32C) | 102 (max 128, dp=102) | step=24.54 / TPOT=9.58 | out=10643.7 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 32 (max 32, dp=32) | step=19.02 / TPOT=7.62 | out=4197.0 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | same_conc_425t_28c_raw_b34 | A5_425T_28C (measured) | 34 (max 34, dp=34) | step=29.7 / TPOT=11.91 | out=2855.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | same_conc_486t_1p3x_b34 | 425T_28C x1.30 -> 486T_ref | 34 (max 34, dp=34) | step=22.85 / TPOT=9.16 | out=3711.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | same_conc_486t_32c_limit_b34 | ATLAS_950_486T_96G (32C) | 34 (max 34, dp=34) | step=19.23 / TPOT=7.71 | out=4409.9 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 308 (max 308, dp=154) | step=40.53 / TPOT=16.8 | out=4584.6 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | same_conc_425t_28c_raw_b160 | A5_425T_28C (measured) | 160 (max 160, dp=80) | step=47.4 / TPOT=19.64 | out=2036.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | same_conc_486t_1p3x_b160 | 425T_28C x1.30 -> 486T_ref | 160 (max 160, dp=80) | step=36.46 / TPOT=15.11 | out=2647.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | same_conc_486t_32c_limit_b160 | ATLAS_950_486T_96G (32C) | 160 (max 160, dp=80) | step=29.04 / TPOT=12.03 | out=3324.0 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 84 (max 84, dp=42) | step=25.65 / TPOT=11.42 | out=1839.5 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | same_conc_425t_28c_raw_b78 | A5_425T_28C (measured) | 78 (max 84, dp=39) | step=36.03 / TPOT=16.03 | out=1216.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | same_conc_486t_1p3x_b78 | 425T_28C x1.30 -> 486T_ref | 78 (max 84, dp=39) | step=27.72 / TPOT=12.34 | out=1580.9 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | same_conc_486t_32c_limit_b78 | ATLAS_950_486T_96G (32C) | 78 (max 84, dp=39) | step=25.24 / TPOT=11.23 | out=1735.9 |

## 目录结构与文件导航

| 路径 | 说明 |
|---|---|
| [CALIBRATION_AND_C8_C4_REPORT.md](CALIBRATION_AND_C8_C4_REPORT.md) | 完整方法论、30 行逐算子 Roofline 审计、全拓扑对照表、P/D 联合配比及第 9 节 32 核 `486T` 实测对标审计 |
| [data/486t_nostack/](data/486t_nostack/) | Issue #8 归档的 7 份 32 核 `486T` 无栈脱敏摘要 + `native_P.json` / `native_D.json` |
| [data/anchor_3tier_comparison.csv](data/anchor_3tier_comparison.csv) | 9 组关键锚点对照（新增 `measured_486t_32c_ms` 与 `headroom_vs_486t_meas_pct`） |
| [data/operator_roofline_audit.csv](data/operator_roofline_audit.csv) | 30 行算子级 Roofline 下界（已同步 `HBM_TB_S = 4 TiB/s`，全部达成率 `< 100%`） |
| [data/same_concurrency_check.csv](data/same_concurrency_check.csv) | 5 组同并发 5 点积分 vs 中点校准检验 |
| [data/service_aligned_replay.csv](data/service_aligned_replay.csv) | Qwen4 TP1 与 Qwen3.8 TP2/DP2 服务同口径回放（含独立 `device_limit_plus_host_kv_load_89p6gbs` 行） |
| [data/qwen4_c8_c4_summary.csv](data/qwen4_c8_c4_summary.csv) · [qwen4_decode_curves.csv](data/qwen4_decode_curves.csv) | Qwen4 `C8_std / C8_prof / C4_std` 全场景汇总与 `b` 扫描曲线 |
| [data/qwen38_best_c8_c4.csv](data/qwen38_best_c8_c4.csv) · [qwen38_c8_c4_topologies.csv](data/qwen38_c8_c4_topologies.csv) | Qwen3.8 全拓扑结果与最优拓扑汇总 |
| [data/joint_pd_summary.csv](data/joint_pd_summary.csv) · [operator_breakdowns.csv](data/operator_breakdowns.csv) | 153 组 P/D 分离配比寻优（含 `P3+D2` 90% 命中与同拓扑/混合拓扑）与算子分桶拆解 |
| [patches/a5_qwen_calibration.py](patches/a5_qwen_calibration.py) · [msmodeling_a5_c8_c4_calibration.patch](patches/msmodeling_a5_c8_c4_calibration.patch) | 独立纯算子 Work/Roofline 模块与补丁 |
| [scripts/validate_limit_and_roofline.py](scripts/validate_limit_and_roofline.py) · [scripts/run_limit_sweeps.py](scripts/run_limit_sweeps.py) | 锚点审计脚本与 9 进程并行全量极限扫描脚本（默认 `TENSOR_CAST_PREFILL_COMM_OVERLAP=0.0`，支持 `--prefill-only` 与 `TENSOR_CAST_INCLUDE_HOST_PREFIX_LOAD=1`） |
| [scripts/replay_486t.py](scripts/replay_486t.py) · [scripts/audit_486t.py](scripts/audit_486t.py) | 32 核 `486T` 离线抓包回放与校准审计脚本 |

## 复现方式

```bash
git clone https://gitcode.com/Erkong/MindStudio-Modeling_1120.git
cd MindStudio-Modeling_1120 && git checkout 3278eebd

python3 A5-C8-C4-Calibration/scripts/validate_limit_and_roofline.py
python3 A5-C8-C4-Calibration/scripts/run_limit_sweeps.py
# 仅修改 Prefill 参数时可加 --prefill-only 约 1 分钟重跑
# 若需评估可选的 89.6 GB/s Host/Connector 前缀加载，设置 TENSOR_CAST_INCLUDE_HOST_PREFIX_LOAD=1
```
