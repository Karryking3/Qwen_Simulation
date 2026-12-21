# Ascend A5 (`ATLAS_950_486T_96G`) 486T 32 核极限性能仿真与 425T / 486T 实测对照（C8 / C4）

本目录记录对 `Qwen4-35B-A3B` 与 `Qwen3.8-Flash-Next` 在 **Ascend A5 `486T 32 核`（`ATLAS_950_486T_96G`）** 下的**极限性能（Limit-Performance）**仿真结果、与早期 engineering 样机 **`425T 28 核`**（按 `×1.30` 折算）及 **Issue #8 回传的 32 核 `486T` 无栈直测摘要** 的对照，以及逐算子硬件 Roofline 下界审计。

> **核心原则与已完成的实测纠偏（回应 [Issue #6](https://github.com/Karryking3/Qwen_Simulation/issues/6) · [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7) · [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8)）**
> 1. 仿真器源码已同步最新上游 `Ascend/msmodeling`（`90b9c902`）及 `08470f82`（`HBM_TB_S = 4 TiB/s` 及 486T 算子校准 helpers）至 [`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120)（`3278eebd`），**零全局 `@register_op_estimator(..., override=True)` 效率补丁**，`test_a5_qwen_calibration.py` 10/10 PASS。
> 2. **已归档并校验全部 7 份 32 核 `486T` 无栈脱敏摘要**（见 [data/486t_nostack/](data/486t_nostack/)）：45 个留出点主干算子 MAPE 由原生 **`36.07%` 降至 `1.64%`**（Prefill `38.99% → 2.10%`，Decode `32.41% → 1.08%`，**仅限 5 组主干设备算子，不等同端到端 TTFT/TPOT 误差**）。`native_P/D.json` 复现最大偏差 `0.000000 µs`。
> 3. **已按 32 核实测纠偏两处过渡假设**：
>    - **`P3 (128K, 90% 命中)`**：实测确认 `1536` 混合块对齐（本地命中 `116,736` / 重算 `14,336` tokens，`89.0625%`）且**外部 KV 传输计数为 `0`**；默认纯设备 `device_limit` 移除 `PREFIX_KV_LOAD`（Qwen4 `C8_std P3` **`365.64 ms / 35847.0 newTPS`**，`C4_std` **`344.99 ms / 37992.8 newTPS`**），可选 `89.6 GB/s` 主机/Connector 加载拆出为独立建模行单列于 [service_aligned_replay.csv](data/service_aligned_replay.csv)（`+17.58 ms` → `383.22 ms`）。
>    - **`Qwen3.8` 多卡 Prefill（`TP2/DP2/EP4`）**：32 核实测确认历史 EP 为 `AllGather / ReduceScatter` 且 **EP/TP 与计算重叠率均为 `0% / 0%`**；已回退默认 `50%` 重叠与量化 EP Dispatch 扣除（恢复 `TENSOR_CAST_PREFILL_COMM_OVERLAP=0.0`）。`Q38_P1_c0` 仿真 **`332.78 ms`** 对照 32 核直测 **`414.35 ms`** 具 **`+24.51%`** 正向空间（此前 vs `×1.30 = 310.54 ms` 的 `-6.68%` 源于整步通信 `~106 ms` 不能随核数按 `1.30×` 缩放）。

## 核心锚点对照总览（425T 28C → `×1.30` → 486T 32C 原生极限 vs 32C 直测）

| 锚点 | 场景说明 | 拓扑 | 425T 实测 (ms) | 425T×1.30 折算 (ms) | 486T 原生极限 (ms) | vs ×1.30 空间 | 32C 直测 (ms) | vs 32C 空间 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 405.0 | 311.54 | 207.54 | +50.11% | 264.22 | +27.31% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 414.0 | 318.46 | 209.73 | +51.84% | 287.99 | +37.31% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 485.0 | 373.08 | 217.08 | +71.86% | - | - |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 47.9 | 36.85 | 25.57 | +44.10% | - | - |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 29.7 | 22.85 | 19.49 | +17.23% | - | - |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 403.7 | 310.54 | 332.78 | -6.68% | 414.35 | +24.51% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 475.0 | 365.38 | 351.77 | +3.87% | - | - |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 47.4 | 36.46 | 30.8 | +18.39% | - | - |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 36.03 | 27.72 | 26.63 | +4.08% | - | - |

## 定点同并发复核（5 点均值 vs 上下文终点）

| 用例 | 全局并发 | 卡数 | eff_acc | 425T step (ms) | ×1.30 step (ms) | ×1.30 TPS/卡 | 486T 中点 (ms) | 486T 5 点均值 (ms) | 偏差 | 极限 TPOT (ms) | 极限 TPS/卡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_C8_D1_b102 | 102 | 1 | 2.561 | 47.9 | 36.85 | 7089.5 | 25.19 | 25.19 | +0.000% | 9.84 | 10370.4 |
| Q4_C8_D2_b34 | 34 | 1 | 2.494 | 29.7 | 22.85 | 3711.6 | 19.56 | 19.56 | +0.000% | 7.84 | 4336.0 |
| Q38_C8_D1_b160_TP2DP2 | 160 | 4 | 2.413 | 47.4 | 36.46 | 2647.2 | 30.8 | 30.8 | +0.000% | 12.76 | 3134.0 |
| Q38_C8_D2_b78_TP2DP2 | 78 | 4 | 2.247 | 36.03 | 27.72 | 1580.9 | 26.63 | 26.63 | +0.000% | 11.85 | 1645.4 |
| Q38_C8_D2_b84_TP2DP2 | 84 | 4 | 2.247 | - | - | - | 26.88 | 26.88 | +0.000% | 11.96 | 1755.5 |

## Qwen4-35B-A3B 486T 32C 极限性能汇总（TP1/DP1/EP1）

### Prefill（分块 `chunk8192`，含 BF16 `_restore_pages`、+1 MTP 层；P3 纯设备本地 HBM 命中，可选 Host 加载单独列于第 8 节）

| 配方 | 场景 | 单卡 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 参考 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson Equiv TPS | Poisson p99 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | P1 | 382.04 | 42886.1 | 42886.1 | 26006.3 | 2.612 | 2.327 | 38126.3 | 38126.3 | 5993.5 |
| C8_std | P2 | 3190.27 | 41084.9 | 41084.9 | 21957.9 | 0.313 | 0.274 | 35922.2 | 35922.2 | 45382.8 |
| C8_std | P3 | 365.64 | 35847.0 | 358475.8 | - | 2.729 | 2.668 | 34972.3 | 349727.9 | 12334.5 |
| C8_prof | P1 | 417.27 | 39264.3 | 39264.3 | 26006.3 | 2.392 | 2.102 | 34446.1 | 34446.1 | 6046.7 |
| C8_prof | P2 | 3472.19 | 37749.1 | 37749.1 | 21957.9 | 0.287 | 0.248 | 32500.7 | 32500.7 | 46227.5 |
| C8_prof | P3 | 396.37 | 33067.3 | 330678.0 | - | 2.518 | 2.445 | 32049.7 | 320501.6 | 12760.0 |
| C4_std | P1 | 358.39 | 45715.7 | 45715.7 | - | 2.785 | 2.5 | 40965.4 | 40965.4 | 5945.5 |
| C4_std | P2 | 2999.64 | 43696.0 | 43696.0 | - | 0.333 | 0.295 | 38604.9 | 38604.9 | 45223.8 |
| C4_std | P3 | 344.99 | 37992.8 | 379933.7 | - | 2.893 | 2.842 | 37254.6 | 372552.0 | 11637.8 |

### Decode（`TPOT < 20 ms`，分 `cap128` / `kv_limit` @0.90·0.95 / `compute_20ms_limit`）

| 配方 | 场景 | 约束档位 | Mem Util | MTP 模式 | eff_acc | 极限并发 b | TPOT (ms) | 极限 TPS/卡 | 425T×1.30 参考 TPS |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 11.04 | 11595.9 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 11.64 | 12118.1 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 19.86 | 16115.1 | - |
| C8_std | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 11.04 | 11595.9 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 12.19 | 12554.7 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 19.86 | 16115.1 | - |
| C8_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 7.75 | 4127.9 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 7.75 | 4127.9 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 19.95 | 10826.3 | - |
| C8_std | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 7.92 | 4417.7 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 7.92 | 4417.7 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 19.95 | 10826.3 | - |
| C8_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 15.94 | 2007.1 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 15.94 | 2007.1 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.9 | 4019.6 | - |
| C8_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 16.19 | 2161.7 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 16.19 | 2161.7 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.9 | 4019.6 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 11.22 | 11410.3 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 11.85 | 11899.7 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 304 | 19.76 | 15383.6 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 11.22 | 11410.3 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 12.43 | 12307.5 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 304 | 19.76 | 15383.6 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 7.7 | 4155.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 7.7 | 4155.3 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 208 | 19.81 | 10501.1 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 7.87 | 4447.0 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 7.87 | 4447.0 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 208 | 19.81 | 10501.1 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 15.84 | 2020.1 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 15.84 | 2020.1 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.79 | 4042.6 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 16.09 | 2175.6 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 16.09 | 2175.6 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.79 | 4042.6 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_real | 2.395 | 128 | 11.68 | 10963.2 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_real | 2.395 | 184 | 14.37 | 12805.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 296 | 19.75 | 14983.6 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_real | 2.395 | 128 | 11.68 | 10963.2 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_real | 2.395 | 200 | 15.14 | 13211.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 296 | 19.75 | 14983.6 | - |
| C4_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 11.49 | 11139.9 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 184 | 14.39 | 12790.2 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 19.76 | 14572.0 | - |
| C4_std | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 11.49 | 11139.9 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 200 | 15.21 | 13146.3 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 19.76 | 14572.0 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 128 | 11.19 | 11443.8 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 184 | 13.77 | 13367.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 312 | 19.66 | 15867.8 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 128 | 11.19 | 11443.8 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 200 | 14.5 | 13790.9 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 312 | 19.66 | 15867.8 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_real | 2.395 | 56 | 9.59 | 5841.8 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_real | 2.395 | 56 | 9.59 | 5841.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 204 | 19.82 | 10294.1 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_real | 2.395 | 61 | 9.92 | 6149.9 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_real | 2.395 | 61 | 9.92 | 6149.9 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 204 | 19.82 | 10294.1 | - |
| C4_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 56 | 17.91 | 3127.3 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 56 | 17.91 | 3127.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.88 | 4024.2 | - |
| C4_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 61 | 18.32 | 3330.1 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 61 | 18.32 | 3330.1 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.88 | 4024.2 | - |
| C4_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 56 | 9.27 | 6041.6 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 56 | 9.27 | 6041.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 19.7 | 9949.7 | - |
| C4_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 61 | 9.63 | 6331.7 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 61 | 9.63 | 6331.7 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 19.7 | 9949.7 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 56 | 9.18 | 6097.9 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 56 | 9.18 | 6097.9 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 216 | 19.79 | 10914.3 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 61 | 9.5 | 6419.6 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 61 | 9.5 | 6419.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 216 | 19.79 | 10914.3 | - |

## Qwen3.8-Flash-Next 4 卡极限性能汇总（`MTP3_ref` 已修正 `eff_acc = 3.1`）

### Prefill（默认 `0%` 串行通信 + BF16 `_restore_pages`）

| 配方 | 拓扑 | 场景 | 设备 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | P1 | 892.43 | 18358.9 | 18358.9 | 73435.8 | - |
| C8_std | TP1/DP4/EP4 | P2 | 7302.05 | 17950.0 | 17950.0 | 71800.1 | - |
| C8_std | TP1/DP4/EP4 | P3 | 818.85 | 16006.5 | 160067.7 | 64026.1 | - |
| C8_std | TP2/DP2/EP4 | P1 | 667.79 | 12267.3 | 12267.3 | 49069.2 | 13190.0 |
| C8_std | TP2/DP2/EP4 | P2 | 5493.28 | 11930.2 | 11930.2 | 47720.8 | 11210.1 |
| C8_std | TP2/DP2/EP4 | P3 | 620.39 | 10563.6 | 105637.2 | 42254.3 | - |
| C8_std | TP4/DP1/EP4 | P1 | 458.18 | 8939.7 | 8939.7 | 35758.6 | - |
| C8_std | TP4/DP1/EP4 | P2 | 3813.2 | 8593.3 | 8593.3 | 34373.3 | - |
| C8_std | TP4/DP1/EP4 | P3 | 436.77 | 7502.2 | 75023.0 | 30008.8 | - |
| C4_std | TP1/DP4/EP4 | P1 | 832.8 | 19673.4 | 19673.4 | 78693.5 | - |
| C4_std | TP1/DP4/EP4 | P2 | 6823.31 | 19209.4 | 19209.4 | 76837.7 | - |
| C4_std | TP1/DP4/EP4 | P3 | 766.22 | 17106.1 | 171063.3 | 68424.3 | - |
| C4_std | TP2/DP2/EP4 | P1 | 638.85 | 12823.0 | 12823.0 | 51292.0 | - |
| C4_std | TP2/DP2/EP4 | P2 | 5260.9 | 12457.2 | 12457.2 | 49828.8 | - |
| C4_std | TP2/DP2/EP4 | P3 | 595.22 | 11010.3 | 110104.4 | 44041.1 | - |
| C4_std | TP4/DP1/EP4 | P1 | 445.13 | 9201.9 | 9201.9 | 36807.6 | - |
| C4_std | TP4/DP1/EP4 | P2 | 3707.87 | 8837.4 | 8837.4 | 35349.7 | - |
| C4_std | TP4/DP1/EP4 | P3 | 425.67 | 7697.9 | 76979.9 | 30791.5 | - |

### Decode（全拓扑最优点，均由 `TP1/DP4/EP4` 夺得）

| 配方 | 场景 | 约束档位 | Mem Util | 最优拓扑 | MTP 模式 | eff_acc | 全局并发 b | TPOT (ms) | TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.8 | 1817.8 | 7271.0 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.413 | 560 | 19.91 | 7032.6 | 28130.5 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 624 | 19.87 | 7850.0 | 31400.2 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.8 | 1817.8 | 7271.0 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.413 | 464 | 17.49 | 6632.8 | 26531.3 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 16.13 | 7192.4 | 28769.5 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.8 | 1817.8 | 7271.0 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.413 | 504 | 18.53 | 6800.0 | 27199.9 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 504 | 16.96 | 7430.1 | 29720.5 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.83 | 1411.9 | 5647.7 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.247 | 384 | 19.98 | 4803.8 | 19215.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 19.7 | 5888.1 | 23552.4 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.83 | 1411.9 | 5647.7 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.247 | 164 | 12.78 | 3209.0 | 12836.2 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 164 | 10.54 | 3889.1 | 15556.3 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.83 | 1411.9 | 5647.7 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.247 | 180 | 13.24 | 3399.6 | 13598.3 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 180 | 10.97 | 4101.5 | 16406.1 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.96 | 1803.9 | 7215.5 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.413 | 544 | 19.55 | 6957.1 | 27828.5 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 608 | 19.57 | 7765.8 | 31063.0 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.96 | 1803.9 | 7215.5 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.413 | 324 | 14.32 | 5657.4 | 22629.6 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 324 | 12.98 | 6238.3 | 24953.3 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.96 | 1803.9 | 7215.5 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.413 | 356 | 15.18 | 5861.3 | 23445.1 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 356 | 13.65 | 6522.0 | 26088.0 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.85 | 1410.4 | 5641.5 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.247 | 368 | 19.6 | 4693.0 | 18772.0 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 19.83 | 5849.7 | 23398.9 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 84 | 18.71 | 1122.6 | 4490.3 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.247 | 84 | 10.53 | 1995.1 | 7980.5 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 84 | 8.26 | 2543.4 | 10173.5 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 92 | 19.0 | 1210.2 | 4840.9 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.247 | 92 | 10.73 | 2143.2 | 8572.6 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 92 | 8.44 | 2725.6 | 10902.5 | - |

## 服务同口径回放对照（Qwen4 TP1 & Qwen3.8 TP2/DP2/EP4，含独立 Host `PREFIX_KV_LOAD` 行）

| 模型 | 卡数 | 拓扑 | 场景 | 评估模式 | 硬件口径 | 并发 (驻留 / 上限 / DP) | 设备与服务时延 (ms) | 单卡吞吐 (tok/s/卡) |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=382.04 (Pois均值=1999.99, p99=5993.47) | new=42885.6 / pois=38125.8 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=819.0 (Pois均值=2000.0, p99=7183.27) | new=20004.9 / pois=14372.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=630.0 (Pois均值=2000.0, p99=6747.2) | new=26006.3 / pois=20924.3 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=3190.27 (Pois均值=14999.93, p99=45382.72) | new=41084.9 / pois=35922.2 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=7760.0 (Pois均值=15000.0, p99=45652.34) | new=16890.7 / pois=10670.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=5969.23 (Pois均值=14999.99, p99=53376.7) | new=21957.9 / pois=16043.7 |
| Qwen4 | 1 | TP1/DP1/EP1 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=365.64 (Pois均值=6999.94, p99=12334.58) | new=35846.7 / pois=34971.9 |
| Qwen4 | 1 | TP1/DP1/EP1 | P3 | device_limit_plus_host_kv_load_89p6gbs | ATLAS_950_486T_96G (32C) + 89.6GB/s Host | 1 (max 1, dp=1) | TTFT=383.22 (Pois均值=6999.88, p99=12600.04) | new=34202.1 / pois=33238.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=667.79 (Pois均值=1999.99, p99=6934.78) | new=12267.3 / pois=9677.0 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=807.4 (Pois均值=2000.0, p99=7153.41) | new=10146.1 / pois=7353.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=621.08 (Pois均值=1999.99, p99=6692.75) | new=13190.0 / pois=10653.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=5493.28 (Pois均值=14999.97, p99=52606.18) | new=11930.2 / pois=9074.6 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=7600.0 (Pois均值=14999.98, p99=46820.17) | new=8623.2 / pois=5509.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=5846.15 (Pois均值=14999.97, p99=53301.71) | new=11210.1 / pois=8278.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=620.39 (Pois均值=6999.95, p99=15903.8) | new=10563.5 / pois=9942.7 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P3 | device_limit_plus_host_kv_load_89p6gbs | ATLAS_950_486T_96G (32C) + 89.6GB/s Host | 2 (max 2, dp=1) | TTFT=632.02 (Pois均值=6999.99, p99=16085.3) | new=10369.1 / pois=9749.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 141 (max 141, dp=141) | step=29.8 / TPOT=11.64 | out=12118.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | same_conc_425t_28c_raw_b102 | A5_425T_28C (measured) | 102 (max 128, dp=102) | step=47.9 / TPOT=18.7 | out=5453.5 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | same_conc_486t_1p3x_b102 | 425T_28C x1.30 -> 486T_ref | 102 (max 128, dp=102) | step=36.85 / TPOT=14.39 | out=7089.5 |
| Qwen4 | 1 | TP1/DP1/EP1 | D1 | same_conc_486t_32c_limit_b102 | ATLAS_950_486T_96G (32C) | 102 (max 128, dp=102) | step=25.19 / TPOT=9.84 | out=10370.4 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 32 (max 32, dp=32) | step=19.33 / TPOT=7.75 | out=4127.9 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | same_conc_425t_28c_raw_b34 | A5_425T_28C (measured) | 34 (max 34, dp=34) | step=29.7 / TPOT=11.91 | out=2855.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | same_conc_486t_1p3x_b34 | 425T_28C x1.30 -> 486T_ref | 34 (max 34, dp=34) | step=22.85 / TPOT=9.16 | out=3711.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | D2 | same_conc_486t_32c_limit_b34 | ATLAS_950_486T_96G (32C) | 34 (max 34, dp=34) | step=19.56 / TPOT=7.84 | out=4336.0 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 308 (max 308, dp=154) | step=43.3 / TPOT=17.94 | out=4291.0 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | same_conc_425t_28c_raw_b160 | A5_425T_28C (measured) | 160 (max 160, dp=80) | step=47.4 / TPOT=19.64 | out=2036.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | same_conc_486t_1p3x_b160 | 425T_28C x1.30 -> 486T_ref | 160 (max 160, dp=80) | step=36.46 / TPOT=15.11 | out=2647.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D1 | same_conc_486t_32c_limit_b160 | ATLAS_950_486T_96G (32C) | 160 (max 160, dp=80) | step=30.8 / TPOT=12.76 | out=3134.0 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | device_limit_486t_32c_kv090 | ATLAS_950_486T_96G (32C) | 84 (max 84, dp=42) | step=26.88 / TPOT=11.96 | out=1755.5 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | same_conc_425t_28c_raw_b78 | A5_425T_28C (measured) | 78 (max 84, dp=39) | step=36.03 / TPOT=16.03 | out=1216.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | same_conc_486t_1p3x_b78 | 425T_28C x1.30 -> 486T_ref | 78 (max 84, dp=39) | step=27.72 / TPOT=12.34 | out=1580.9 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | D2 | same_conc_486t_32c_limit_b78 | ATLAS_950_486T_96G (32C) | 78 (max 84, dp=39) | step=26.63 / TPOT=11.85 | out=1645.4 |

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
