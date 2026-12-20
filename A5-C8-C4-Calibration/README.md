# Ascend A5 (`ATLAS_950_486T_96G`) 486T 32 核极限性能仿真与 425T 28 核 (`×1.30`) 对照（C8 / C4）

本目录记录对 `Qwen4-35B-A3B` 与 `Qwen3.8-Flash-Next` 在 **Ascend A5 `486T 32 核`（`ATLAS_950_486T_96G`）** 下的原生**极限性能（Limit-Performance）**仿真重跑结果、与早期工程样机 **`425T 28 核`（`Aicore Count=28, 1650 MHz`）** 实测轨迹（及按算力密度/核数提升 `+30%` 折算至 `486T`）的**三档对照**，以及逐算子硬件 Roofline 下界审计。

> **核心原则纠正（回应 [Issue #6](https://github.com/Karryking3/Qwen_Simulation/issues/6)）**
> 1. 仿真的目标是**摸清 `486T 32C` 硬件与算法下可达到的极限性能上界**，**不应**用早期 `425T 28C` 工程样机 trace 中的软件低效率去全局拟合/压低 `ATLAS_950_486T_96G` 的仿真估算器。
> 2. 本次代码已全面同步上游 `Ascend/msmodeling`（`95a2563e`，含 `#802` QSA Indexer 无条件 TP 复制与 `#1347`）、`yuyinkai1/MindStudio-Modeling_1120` 与 `codex/hopper-qwen-calibration` 到 [`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120)（`08470f82`，含 `HBM_TB_S = 4 TiB/s` 单位修正与 486T 算子校准 helpers）。
> 3. 已**彻底移除所有全局 `@register_op_estimator(..., override=True)` 效率补丁**，仅保留真实结构性/载荷修复，并新增独立纯算子 Roofline 下界分析模块 [a5_qwen_calibration.py](patches/a5_qwen_calibration.py) 对标早期 `425T 28C` Profiling。

## 核心三档对照总览（425T 28C 实测 → `×1.30` 折算 → 486T 32C 原生极限）

| 指标层 | 含义 | 硬件假定 | 用途 |
|---|---|---|---|
| **Tier 1：实测基线** | Ascend PyTorch Profiler / vLLM 实测轨迹 | `425T 28C` 工程样机 | 暴露当前软件栈（`QSA / GDN / IndexScore / HC`）真实瓶颈 |
| **Tier 2：486T 折算参考（`×1.30`）** | `时延 ÷ 1.30` / `吞吐 × 1.30` | 由 `425T 28C` 按 `+30%` 折算 | 衡量仅换芯片硬件、`软件不动`时的预期性能 |
| **Tier 3：486T 32C 原生极限** | 移除全部全局效率 override 后的原生 `ATLAS_950_486T_96G` | `486T 32C`（96 GB / 4.0 TB/s HBM / POD_1K） | 衡量**软件栈经 Roofline 级优化后**能摸到的物理/算法极限 |

| 锚点 | 场景说明 | 拓扑 | 425T 实测 (ms) | 425T×1.30 折算 (ms) | 486T 原生极限 (ms) | 软件优化空间 (Headroom) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 405.0 | 311.54 | 207.54 | +50.11% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 414.0 | 318.46 | 209.63 | +51.92% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 485.0 | 373.08 | 216.46 | +72.35% |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 47.9 | 36.85 | 25.57 | +44.10% |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 29.7 | 22.85 | 19.49 | +17.23% |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 403.7 | 310.54 | 332.78 | -6.68% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 475.0 | 365.38 | 351.08 | +4.07% |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 47.4 | 36.46 | 30.8 | +18.39% |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 36.03 | 27.72 | 26.63 | +4.08% |

> 注：`Q38_P1_c0` 出现 `-6.68%` 并非软件已超越物理极限，而是 `P/16384` 中单 chunk `ALL_TO_ALL / ALL_REDUCE` 静态延迟加上结构中 `HC/OTHER` 开销在原生通信建模下偏保守所致；在含长历史 KV 读写主导的 `Q38_P2_c115K`（`+4.07%`）与 `D1/D2` Decode（`+18.39% / +4.08%`）均体现正向软件空间。

## 定点同并发复核（5 点均值 vs 上下文终点，验证 `vllm-ascend` KV 计算精度）

| 用例 | 并发 b | eff_acc | 425T 实测 step (ms) | 486T×1.30 step (ms) | ×1.30 TPS/卡 | 486T 中点 step (ms) | 5 点梯形均值 (ms) | 中点 vs 5 点偏差 | 486T 极限 TPOT (ms) | 486T 极限 TPS/卡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_C8_D1_b102 | 102 | 2.561 | 47.9 | 36.85 | 7089.5 | 25.19 | 25.19 | +0.000% | 9.84 | 10370.4 |
| Q4_C8_D2_b34 | 34 | 2.494 | 29.7 | 22.85 | 3711.6 | 19.56 | 19.56 | +0.000% | 7.84 | 4336.0 |
| Q38_C8_D1_b160_TP2DP2 | 160 | 2.413 | 47.4 | 36.46 | 2647.2 | 30.8 | 30.8 | +0.000% | 12.76 | 3134.0 |
| Q38_C8_D2_b78_TP2DP2 | 78 | 2.247 | 36.03 | 27.72 | 1580.9 | 26.63 | 26.63 | +0.000% | 11.85 | 1645.4 |
| Q38_C8_D2_b84_TP2DP2 | 84 | 2.247 | - | - | - | 26.88 | 26.88 | +0.000% | 11.96 | 1755.5 |

- `Q4_C8_D1_b102`：同在 `b=102` 下，425T `×1.30` 为 `7,089.5 tok/s`，486T 极限下 `TPOT = 9.84 ms`、可达 **`10,370.4 tok/s`**（尚有 `+44.1%` 算子融合/Tiling 空间，而非被人工压制）。
- `Q38_C8_D2_b84_TP2DP2`：5 点积分均值与中点完全一致（`+0.000%`），`TPOT = 11.96 ms`，远低于 `20 ms` SLA，`kv_limit` 与算力均未耗尽。

## Qwen4-35B-A3B 486T 32C 极限性能汇总（TP1/DP1/EP1）

### Prefill（分块 `chunk8192`，含 +1 MTP 额外层开销及均匀/泊松到达队列）

| 配方 | 场景 | 单卡 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 参考 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson Equiv TPS | Poisson p99 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | P1 | 381.93 | 42897.5 | 42897.5 | 26006.3 | 2.613 | 2.328 | 38137.6 | 38137.6 | 5993.3 |
| C8_std | P2 | 3180.41 | 41212.4 | 41212.4 | 21957.9 | 0.314 | 0.275 | 36053.5 | 36053.5 | 45394.2 |
| C8_std | P3 | 333.78 | 39268.4 | 392689.8 | - | 2.99 | 2.947 | 38621.1 | 386216.5 | 11259.8 |
| C8_prof | P1 | 417.17 | 39273.9 | 39273.9 | 26006.3 | 2.392 | 2.103 | 34455.9 | 34455.9 | 6046.6 |
| C8_prof | P2 | 3462.32 | 37856.7 | 37856.7 | 21957.9 | 0.288 | 0.249 | 32610.9 | 32610.9 | 46169.7 |
| C8_prof | P3 | 361.81 | 36225.7 | 362262.7 | - | 2.758 | 2.699 | 35373.4 | 353739.0 | 12205.5 |
| C4_std | P1 | 358.3 | 45726.9 | 45726.9 | - | 2.785 | 2.501 | 40976.8 | 40976.8 | 5945.1 |
| C4_std | P2 | 2991.34 | 43817.2 | 43817.2 | - | 0.334 | 0.295 | 38729.4 | 38729.4 | 45219.7 |
| C4_std | P3 | 315.54 | 41538.5 | 415391.5 | - | 3.163 | 3.129 | 41005.7 | 410063.1 | 10777.6 |

### Decode（`TPOT < 20 ms`，分 `cap128` / `kv_limit` @0.90·0.95 / `compute_20ms_limit`）

| 配方 | 场景 | 约束档位 | Mem Util | MTP 模式 | eff_acc | 极限并发 b | TPOT (ms) | 极限 TPS/卡 | 425T×1.30 参考 TPS |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 11.04 | 11595.9 | - |
| C8_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 11.64 | 12118.1 | 7089.4 |
| C8_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 12.19 | 12554.7 | 7089.4 |
| C8_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 19.86 | 16115.1 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 112 | 19.84 | 5645.0 | - |
| C8_std | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 7.75 | 4127.9 | - |
| C8_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 15.94 | 2007.1 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 7.75 | 4127.9 | 3711.6 |
| C8_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 15.94 | 2007.1 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 7.92 | 4417.7 | 3711.6 |
| C8_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 16.19 | 2161.7 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 19.95 | 10826.3 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.9 | 4019.6 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 11.22 | 11410.3 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 11.85 | 11899.7 | 7089.4 |
| C8_prof | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 12.43 | 12307.5 | 7089.4 |
| C8_prof | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 304 | 19.76 | 15383.6 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 116 | 19.95 | 5814.4 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 7.7 | 4155.3 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 15.84 | 2020.1 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 7.7 | 4155.3 | 3711.6 |
| C8_prof | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 15.84 | 2020.1 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 7.87 | 4447.0 | 3711.6 |
| C8_prof | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 16.09 | 2175.6 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 208 | 19.81 | 10501.1 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.79 | 4042.6 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_real | 2.395 | 128 | 11.68 | 10963.2 | - |
| C4_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_real | 2.395 | 184 | 14.37 | 12805.7 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 184 | 13.77 | 13367.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 184 | 14.39 | 12790.2 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_real | 2.395 | 200 | 15.14 | 13211.7 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 200 | 14.5 | 13790.9 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 200 | 15.21 | 13146.3 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 296 | 19.75 | 14983.6 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 312 | 19.66 | 15867.8 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 19.92 | 6024.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 19.76 | 14572.0 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_real | 2.395 | 56 | 9.59 | 5841.8 | - |
| C4_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 56 | 17.91 | 3127.3 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_real | 2.395 | 56 | 9.59 | 5841.8 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 56 | 9.18 | 6097.9 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 56 | 17.91 | 3127.3 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 56 | 9.27 | 6041.6 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_real | 2.395 | 61 | 9.92 | 6149.9 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 61 | 9.5 | 6419.6 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 61 | 18.32 | 3330.1 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 61 | 9.63 | 6331.7 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 204 | 19.82 | 10294.1 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 216 | 19.79 | 10914.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 19.88 | 4024.2 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 19.7 | 9949.7 | - |

- **D1 (`16K+1K`)**：在 `MTP2_real`（C8 `acc=2.561`，C4 `acc=2.395`）下，受限于 KV Pool 时 `C8_std` 为 `b=141 / 12,118.1 tok/s`（`u=0.95` 为 `153 / 12,554.7`），`C4_std` 将并发释放到 **`b=184`、达 `12,805.7 tok/s`**（`u=0.95` 为 `b=200 / 13,211.7 tok/s`，对齐 `acc=2.50` 下 `u=0.90/0.95` 分别为 `13,367.1 / 13,790.9`）。放开显存看纯 20ms 算力上限时，`C8_std` 可达 `b=320 / 16,115.1 tok/s`，`C4_std` 对齐 `acc=2.50` 达 `b=312 / 15,867.8 tok/s`（`Decode` 阶段专家权重均已为 W4，动态 A4 量化开销量级略高于 A8，故核心收益来自 KV 容量翻倍）。
- **D2 (`128K+1K`)**：**KV 容量仍是绝对主导**：`C8_std` 受限于 `b=32 / 35`，极限吞吐 **`4,127.9 / 4,417.7 tok/s`**（TPOT 仅 `7.75 / 7.92 ms`）；**`C4_std` 将 KV 容量翻倍至 `b=56 / 61`，吞吐跃升至 `5,841.8 / 6,149.9 tok/s`（`+41.5% / +39.2%`），对齐 `acc=2.50` 达 `6,097.9 / 6,419.6 tok/s`**；若未来结合卸载/扩容消除 KV 上限，20ms 纯算力极限为 `10,826.3 tok/s`（C8）与 `10,914.3 tok/s`（C4 对齐 `2.50`）。

## Qwen3.8-Flash-Next 4 卡极限性能汇总（`MTP3_ref` 已修正 `eff_acc = 3.1`）

### Prefill（4 卡各拓扑 `TP1/DP4/EP4`, `TP2/DP2/EP4`, `TP4/DP1/EP4`）

| 配方 | 拓扑 | 场景 | 设备 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | P1 | 892.31 | 18361.4 | 18361.4 | 73445.7 | - |
| C8_std | TP1/DP4/EP4 | P2 | 7290.39 | 17978.7 | 17978.7 | 71915.0 | - |
| C8_std | TP1/DP4/EP4 | P3 | 748.32 | 17515.1 | 175154.0 | 70060.5 | - |
| C8_std | TP2/DP2/EP4 | P1 | 667.72 | 12268.6 | 12268.6 | 49074.5 | 13190.0 |
| C8_std | TP2/DP2/EP4 | P2 | 5487.26 | 11943.3 | 11943.3 | 47773.2 | 11210.1 |
| C8_std | TP2/DP2/EP4 | P3 | 569.57 | 11506.1 | 115062.4 | 46024.3 | - |
| C8_std | TP4/DP1/EP4 | P1 | 458.11 | 8941.1 | 8941.1 | 35764.3 | - |
| C8_std | TP4/DP1/EP4 | P2 | 3807.17 | 8606.9 | 8606.9 | 34427.7 | - |
| C8_std | TP4/DP1/EP4 | P3 | 401.93 | 8152.6 | 81527.3 | 32610.4 | - |
| C4_std | TP1/DP4/EP4 | P1 | 832.7 | 19675.8 | 19675.8 | 78703.3 | - |
| C4_std | TP1/DP4/EP4 | P2 | 6813.51 | 19237.1 | 19237.1 | 76948.3 | - |
| C4_std | TP1/DP4/EP4 | P3 | 700.82 | 18702.5 | 187027.4 | 74809.8 | - |
| C4_std | TP2/DP2/EP4 | P1 | 638.79 | 12824.3 | 12824.3 | 51297.3 | - |
| C4_std | TP2/DP2/EP4 | P2 | 5255.8 | 12469.3 | 12469.3 | 49877.1 | - |
| C4_std | TP2/DP2/EP4 | P3 | 546.97 | 11981.5 | 119816.7 | 47925.9 | - |
| C4_std | TP4/DP1/EP4 | P1 | 445.06 | 9203.2 | 9203.2 | 36812.9 | - |
| C4_std | TP4/DP1/EP4 | P2 | 3702.77 | 8849.6 | 8849.6 | 35398.3 | - |
| C4_std | TP4/DP1/EP4 | P3 | 392.73 | 8343.5 | 83436.7 | 33374.2 | - |

### Decode（全拓扑最优点，均由 `TP1/DP4/EP4` 夺得）

| 配方 | 场景 | 约束档位 | Mem Util | 最优拓扑 | MTP 模式 | eff_acc | 全局并发 b | TPOT (ms) | TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.413 | 324 | 14.32 | 5657.4 | 22629.6 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 324 | 12.98 | 6238.3 | 24953.3 | - |
| C8_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.96 | 1803.9 | 7215.5 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.413 | 356 | 15.18 | 5861.3 | 23445.1 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 356 | 13.65 | 6522.0 | 26088.0 | - |
| C8_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.96 | 1803.9 | 7215.5 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.413 | 544 | 19.55 | 6957.1 | 27828.5 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 608 | 19.57 | 7765.8 | 31063.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.96 | 1803.9 | 7215.5 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.247 | 84 | 10.53 | 1995.1 | 7980.5 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 84 | 8.26 | 2543.4 | 10173.5 | - |
| C8_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 84 | 18.71 | 1122.6 | 4490.3 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.247 | 92 | 10.73 | 2143.2 | 8572.6 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 92 | 8.44 | 2725.6 | 10902.5 | - |
| C8_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 92 | 19.0 | 1210.2 | 4840.9 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.247 | 368 | 19.6 | 4693.0 | 18772.0 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 19.83 | 5849.7 | 23398.9 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.85 | 1410.4 | 5641.5 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.413 | 464 | 17.49 | 6632.8 | 26531.3 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 16.13 | 7192.4 | 28769.5 | - |
| C4_std | D1 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.8 | 1817.8 | 7271.0 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.413 | 504 | 18.53 | 6800.0 | 27199.9 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 504 | 16.96 | 7430.1 | 29720.5 | - |
| C4_std | D1 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.8 | 1817.8 | 7271.0 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.413 | 560 | 19.91 | 7032.6 | 28130.5 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 624 | 19.87 | 7850.0 | 31400.2 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 144 | 19.8 | 1817.8 | 7271.0 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP2_real | 2.247 | 164 | 12.78 | 3209.0 | 12836.2 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 164 | 10.54 | 3889.1 | 15556.3 | - |
| C4_std | D2 | kv_limit | 0.90 | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.83 | 1411.9 | 5647.7 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP2_real | 2.247 | 180 | 13.24 | 3399.6 | 13598.3 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP3_ref | 3.1 | 180 | 10.97 | 4101.5 | 16406.1 | - |
| C4_std | D2 | kv_limit | 0.95 | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.83 | 1411.9 | 5647.7 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP2_real | 2.247 | 384 | 19.98 | 4803.8 | 19215.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP3_ref | 3.1 | 464 | 19.7 | 5888.1 | 23552.4 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | TP1/DP4/EP4 | MTP0 | 1.0 | 112 | 19.83 | 1411.9 | 5647.7 | - |

- **`MTP3_ref` 口径修正**：此前脚本误按 `2.1` 计算；现已按 `1 + 2.1 = 3.1` 修正并重新仿真：D1 `C8_std kv_limit` (`b=324`) 为 `6,238.3/card`（纯算力极限 `b=608` 达 **`7,765.8/card`**）；D2 `C4_std` 将并发从 `84/92` 扩至 **`164/180`**，`MTP2_real` 下单卡吞吐由 `1,995.1 / 2,143.2` 跃升至 **`3,209.0 / 3,399.6 tok/s/card`（`+60.8% / +58.6%`，4 卡达 `12,836.2 / 13,598.3`）**，`MTP3_ref` 下可达 **`3,889.1 / 4,101.5 tok/s/card`**。

## 服务同口径回放与实测差距交叉验证（回应 [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7)）

为避免将“纯设备上限（`ATLAS_950_486T_96G`）”与“工程压测服务表现（`425T 28C`）”混淆，新增 [data/service_aligned_replay.csv](data/service_aligned_replay.csv) 对 **Qwen4 单卡 (`TP1/DP1/EP1`)** 与 **Qwen3.8 四卡同拓扑 (`TP2/DP2/EP4`)** 的 `P1/P2/P3/D1/D2` 同口径分列三种视角（含 M/D/1 泊松服务排队均值与 `p99`、真实驻留并发 `resident_conc` 与单 DP 批量 `b_per_dp`）：

| 模型 | 卡数 | 拓扑 | 场景 | 评估模式 | 硬件口径 | 并发 (驻留 / 上限 / DP) | 设备与服务时延 (ms) | 单卡吞吐 (tok/s/卡) |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=381.93 (Pois均值=2000.0, p99=5993.27) | new=42897.5 / pois=38138.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=819.0 (Pois均值=2000.0, p99=7183.27) | new=20004.9 / pois=14372.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=630.0 (Pois均值=2000.0, p99=6747.2) | new=26006.3 / pois=20924.3 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=3180.41 (Pois均值=14999.95, p99=45394.24) | new=41212.4 / pois=36053.4 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=7760.0 (Pois均值=15000.0, p99=45652.34) | new=16890.7 / pois=10670.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=5969.23 (Pois均值=14999.99, p99=53376.7) | new=21957.9 / pois=16043.7 |
| Qwen4 | 1 | TP1/DP1/EP1 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=333.78 (Pois均值=6999.91, p99=11259.81) | new=39268.4 / pois=38621.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=667.72 (Pois均值=2000.0, p99=6934.46) | new=12268.6 / pois=9678.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=807.4 (Pois均值=2000.0, p99=7153.41) | new=10146.1 / pois=7353.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=621.08 (Pois均值=1999.99, p99=6692.75) | new=13190.0 / pois=10653.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=5487.26 (Pois均值=14999.96, p99=52597.03) | new=11943.3 / pois=9089.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=7600.0 (Pois均值=14999.98, p99=46820.17) | new=8623.2 / pois=5509.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=5846.15 (Pois均值=14999.97, p99=53301.71) | new=11210.1 / pois=8278.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=569.57 (Pois均值=6999.94, p99=15066.84) | new=11506.1 / pois=10884.2 |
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

### 为什么两个模型各场景差距不同（Qwen4 P3 最大 vs Qwen3.8 P1 反向）？
1. **Qwen4 `P3 (128K, 90% 前缀命中)` 差距最大（设备极限 `TTFT = 333.78 ms / newTPS = 39,268.4`）**：
   - 仿真器仅计算命中后新增 `13,107` token（`2` 个 `8K` chunk）的纯 NPU 前向执行时间，未包含在线服务中必须串行触发的前缀哈希查找、KV 连接器跨层拉取校验（`AscendStoreConnector` / `MooncakeConnectorV2`），以及早期 `425T` 算子下 `128K QSA + IndexScore` 在 `117,965` 历史 KV 读取上的未融合额外开销；这些固定与历史读取耗时**全部摊销在仅 `13.1K` 个新 token 上**，导致相对吞吐分母缩水最显著。
   - 同时加入 M/D/1 泊松排队（`SLA = 7,000 ms`）后，即使单卡零额外主机开销，服务侧 **`p99 TTFT` 也会拉长到 `11,259.8 ms`**（对比单机执行 `333.78 ms`）。
2. **`Qwen3.8 P1 (16K, TP2/DP2/EP4, ctx=0)` 反向偏差 (`-6.68%`) 的交叉验证**：
   - 在 [anchor_3tier_comparison.csv](data/anchor_3tier_comparison.csv) 中，`Q38_P1_c0` 的 `425T×1.30 = 310.54 ms (13,190.0 tok/s/卡)` **快于** `486T` 原生仿真的 `332.78 ms (12,268.6 tok/s/卡)`；拆分算子桶可见 `TP2/DP2/EP4` 下 `COMM_EP (50.71 ms) + COMM_TP (50.63 ms) = 101.34 ms (30.5%)` 在 TensorCast 中按串行非重叠计费，对 `8K` 短上下文 chunk 的片间通信估算略偏保守。
   - 当上下文拉长至 `128K`（`Q38_P2_c115K`）后，未融合的 `QSA/IndexScore` 计算/访存耗时占主导，`486T` 极限重新拉开 `+4.07%` 正向优化空间，从正反两面交叉验证了通信模型与计算 Roofline 的边界。

## 目录结构与文件导航

| 路径 | 说明 |
|---|---|
| [CALIBRATION_AND_C8_C4_REPORT.md](CALIBRATION_AND_C8_C4_REPORT.md) | 完整方法论、30 行逐算子 Roofline 审计、全拓扑对照表与 P/D 联合配比分析 |
| [data/anchor_3tier_comparison.csv](data/anchor_3tier_comparison.csv) | 9 组关键锚点的 `425T 实测` vs `425T×1.30` vs `486T 原生极限` 三档对比 |
| [data/operator_roofline_audit.csv](data/operator_roofline_audit.csv) | 30 行算子级物理量/Roofline 下界 vs 28 核实测效率与 32 核 Roofline |
| [data/same_concurrency_check.csv](data/same_concurrency_check.csv) | 5 组同并发 5 点积分 vs 中点校准检验 |
| [data/qwen4_c8_c4_summary.csv](data/qwen4_c8_c4_summary.csv) · [qwen4_decode_curves.csv](data/qwen4_decode_curves.csv) | Qwen4 `C8_std / C8_prof / C4_std` 全场景汇总与 `b` 扫描曲线 |
| [data/qwen38_best_c8_c4.csv](data/qwen38_best_c8_c4.csv) · [qwen38_c8_c4_topologies.csv](data/qwen38_c8_c4_topologies.csv) | Qwen3.8 全拓扑结果与最优拓扑汇总 |
| [data/joint_pd_summary.csv](data/joint_pd_summary.csv) · [operator_breakdowns.csv](data/operator_breakdowns.csv) | P/D 分离配比寻优与极限态算子分桶耗时拆解 |
| [patches/a5_qwen_calibration.py](patches/a5_qwen_calibration.py) · [msmodeling_a5_c8_c4_calibration.patch](patches/msmodeling_a5_c8_c4_calibration.patch) | 独立纯算子 Work/Roofline 模块与去除了全局效率 override 的完整补丁 |
| [scripts/validate_limit_and_roofline.py](scripts/validate_limit_and_roofline.py) · [scripts/run_limit_sweeps.py](scripts/run_limit_sweeps.py) | 3 档审计脚本与 9 进程并行全量极限扫描脚本 |

## 复现方式

1. 克隆已同步完整源码的分支（零全局 `@register_op_estimator` 效率覆盖）：
```bash
git clone https://gitcode.com/Erkong/MindStudio-Modeling_1120.git
cd MindStudio-Modeling_1120 && git checkout 08470f82
```
2. 执行 3 档审计与全量极限扫描（可通过环境变量指定 `MSMODELING_DIR` / `QWEN4_MODEL_DIR` / `Q38_MODEL_DIR`）：
```bash
python3 A5-C8-C4-Calibration/scripts/validate_limit_and_roofline.py
python3 A5-C8-C4-Calibration/scripts/run_limit_sweeps.py
```
