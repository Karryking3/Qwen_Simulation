# Ascend A5 (`ATLAS_950_486T_96G`) 极限性能仿真与 425T / 486T 实测审计报告（C8 / C4）

## 1. 仿真口径与基于 Issue #8 32 核实测的纠偏说明

- 源码同步：[`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120) `3278eebd`（已完整同步上游 `Ascend/msmodeling` `90b9c902`、`08470f82` `HBM_TB_S = 4 TiB/s` 及 `#802` QSA Indexer 无条件 TP 复制）。零全局 `@register_op_estimator(..., override=True)` 效率补丁。
- **已归档 32 核 `486T` 无栈脱敏校准摘要**：全部 7 份摘要（`profile.json`、`validation.csv`、`comparison.csv`、`auxiliary.csv`、`workloads.csv`、`paired_steps.csv`、`paired_operators.csv`）以及 `replay_486t.py P/D --nostack` 生成的 `native_P.json` / `native_D.json` 均已落盘 [data/486t_nostack/](data/486t_nostack/) 并完成逐点校验（详见第 9 节）。
- **两项基于 32 核实测证据的 Prefill 口径修正（回应 [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7) · [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8)）**：
  1. **`P3 (128K, 90% 命中)` 拆离 Host-link 前缀加载**：
     - 实测 200 请求确认 **`1536` 混合块对齐** 100% 吻合（每请求本地命中 `116,736` tokens / `89.0625%`，重算 `14,336` tokens），且测量窗口内**外部 KV 传输计数为 `0`**（全部命中本地 HBM）。
     - 因此默认纯设备 `device_limit` 仅保留 `1536` 对齐 + Prefill BF16 `_restore_pages`（Qwen4 `C8_std P3` **`365.64 ms / 35847.0 newTPS`**，`C4_std P3` **`344.99 ms / 37992.8 newTPS`**）；可选的主机/Connector `PREFIX_KV_LOAD`（`112 GB/s × 0.8 = 89.6 GB/s`，Qwen4 C8 `+17.58 ms` / C4 `+10.24 ms`）拆出为独立建模行单列于 [service_aligned_replay.csv](data/service_aligned_replay.csv)（`device_limit_plus_host_kv_load_89p6gbs`）。
  2. **`Qwen3.8` 多卡 Prefill（`TP2/DP2/EP4`）回退未证实的 `50%` 通信重叠与量化 EP Dispatch**：
     - 32 核历史抓包确认 EP 路径为 `AllGather / ReduceScatter`（无独立量化 Dispatch），且三个窗口中 **EP / TP 与计算重叠率均为 `0% / 0%`**（如 `0/8192` 实测 `span = 414.35 ms`，`COMM_EP = 70.98 ms`、`COMM_TP = 35.44 ms`）。
     - 因此恢复默认 `TENSOR_CAST_PREFILL_COMM_OVERLAP = 0.0` 并移除 `ep_quant_scale` 扣除（`Q38_P1_c0` 恢复为原生串行通信 `332.78 ms`；对比 32 核直测 **`414.35 ms`** 仍有 **`+24.51%`** 正向空间）。
     - **揭开此前 `-6.68%` 反向偏差的真实物理根因**：不能对包含大比例跨卡通信的整步耗时笼统 `÷ 1.30`（`403.70 ÷ 1.30 = 310.54 ms`）——AICore 计算随 `28C → 32C` 提速，但占比超 `25%` 的跨卡通信（`~106 ms`）并不随核数按 `1.30×` 缩放。

---

## 2. 三档/直测关键锚点对照（425T 实测 → ×1.30 折算 → 486T 原生极限 vs 32C 直测）

| 锚点 | 说明 | 拓扑 | q_len | seq_len | 并发 | 425T 实测 (ms) | ×1.30 折算 (ms) | 486T 原生极限 (ms) | vs ×1.30 空间 | 32C 直测 (ms) | vs 32C 空间 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 8192 | 8192 | 1 | 405.0 | 311.54 | 207.54 | +50.11% | 264.22 | +27.31% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 8192 | 16384 | 1 | 414.0 | 318.46 | 209.73 | +51.84% | 287.99 | +37.31% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 8192 | 69632 | 1 | 485.0 | 373.08 | 217.08 | +71.86% | - | - |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 3 | 16896 | 102 | 47.9 | 36.85 | 25.57 | +44.10% | - | - |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 3 | 131584 | 34 | 29.7 | 22.85 | 19.49 | +17.23% | - | - |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 8192 | 8192 | 2 | 403.7 | 310.54 | 332.78 | -6.68% | 414.35 | +24.51% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 8192 | 122880 | 2 | 475.0 | 365.38 | 351.77 | +3.87% | - | - |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 3 | 16896 | 160 | 47.4 | 36.46 | 30.8 | +18.39% | - | - |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 3 | 131584 | 78 | 36.03 | 27.72 | 26.63 | +4.08% | - | - |

> 说明：`Q4_P1_c0` 32C 直测取 `p16,2` 无栈重复步 `span_ms = 264.22 ms`（`busy_ms = 258.62 ms`）；`Q4_P1_c8K` 取 `p16,1` (`282.31 ms`) 与 `p128,0` (`293.68 ms`) 均值 `287.99 ms`（`busy_ms = 277.47 ms`）；`Q38_P1_c0` 取 32C 推断 `0/8192` 单块 `span_ms = 414.35 ms`（含 `COMM_EP=70.98 ms + COMM_TP=35.44 ms`，不含采样与 MTP）。

---

## 3. 逐算子 Roofline 下界审计（30 组，已同步 `HBM_TB_S = 4 TiB/s`）

| 模型 | 工况 | 算子 | 精度 | 单层 GFLOP | 单层 Payload (MB) | 425T 实测 (us) | 425T Roof (us) | 425T Roof 达成率 | ×1.30 折算 (us) | 486T Roof (us) |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4 | P/16384 | GMM1+GMM2 | FP8 | 412.317 | 1003.487 | 839.2 | 545.39 | 65.0% | 645.53 | 476.67 |
| Q4 | P/16384 | DenseLinear | FP8 | 577.136 | 452.349 | 1096.41 | 763.41 | 69.6% | 843.4 | 667.21 |
| Q4 | P/16384 | GDN | BF16 | 25.77 | 205.521 | 895.07 | 68.17 | 7.6% | 688.51 | 59.65 |
| Q4 | P/16384 | QSA | BF16 | 275.079 | 136.384 | 3224.45 | 727.72 | 22.6% | 2480.35 | 636.76 |
| Q4 | P/16384 | IndexScore | FP8 | 25.768 | 105.521 | 422.6 | 34.08 | 8.1% | 325.08 | 29.79 |
| Q4 | P/16384 | HC | BF16_GP | 0.537 | 268.435 | 1349.78 | 61.04 | 4.5% | 1038.29 | 61.04 |
| Q4 | D/16384 | GMM1+GMM2 | FP8 | 15.401 | 449.296 | 104.71 | 102.16 | 97.6% | 80.54 | 102.16 |
| Q4 | D/16384 | DenseLinear | FP8 | 21.558 | 51.866 | 134.34 | 28.52 | 21.2% | 103.34 | 24.92 |
| Q4 | D/16384 | GDN | FP32 | 0.963 | 221.43 | 287.67 | 50.35 | 17.5% | 221.28 | 50.35 |
| Q4 | D/16384 | QSA | BF16 | 10.276 | 225.931 | 986.58 | 51.37 | 5.2% | 758.91 | 51.37 |
| Q4 | D/16384 | IndexScore | FP8 | 1.323 | 62.203 | 80.8 | 14.14 | 17.5% | 62.15 | 14.14 |
| Q4 | D/16384 | HC | BF16_GP | 0.02 | 10.027 | 150.39 | 2.28 | 1.5% | 115.68 | 2.28 |
| Q4 | D/131072 | GMM1+GMM2 | FP8 | 5.134 | 418.204 | 110.98 | 95.09 | 85.7% | 85.37 | 95.09 |
| Q4 | D/131072 | DenseLinear | FP8 | 7.186 | 41.506 | 93.76 | 9.51 | 10.1% | 72.12 | 9.44 |
| Q4 | D/131072 | GDN | FP32 | 0.321 | 73.81 | 101.07 | 16.78 | 16.6% | 77.74 | 16.78 |
| Q4 | D/131072 | QSA | BF16 | 3.425 | 75.31 | 396.25 | 17.12 | 4.3% | 304.81 | 17.12 |
| Q4 | D/131072 | IndexScore | FP8 | 3.436 | 161.112 | 196.3 | 36.63 | 18.7% | 151.0 | 36.63 |
| Q4 | D/131072 | HC | BF16_GP | 0.007 | 3.342 | 79.27 | 0.76 | 1.0% | 60.98 | 0.76 |
| Q38 | P/16384 | GMM1+GMM2 | FP8 | 201.327 | 559.104 | 716.43 | 266.31 | 37.2% | 551.1 | 232.75 |
| Q38 | P/16384 | DenseLinear | FP8 | 538.381 | 411.964 | 963.65 | 712.14 | 73.9% | 741.27 | 622.41 |
| Q38 | P/16384 | GDN | BF16 | 19.327 | 137.363 | 455.42 | 51.13 | 11.2% | 350.32 | 44.74 |
| Q38 | P/16384 | QSA | BF16 | 206.309 | 101.746 | 1962.23 | 545.79 | 27.8% | 1509.41 | 477.57 |
| Q38 | P/16384 | IndexScore | FP8 | 25.768 | 105.521 | 371.08 | 34.08 | 9.2% | 285.45 | 29.79 |
| Q38 | P/16384 | HC | BF16_GP | 0.671 | 335.544 | 1187.78 | 76.29 | 6.4% | 913.67 | 76.29 |
| Q38 | D/16384 | GMM1+GMM2 | FP8 | 5.898 | 337.883 | 99.1 | 76.83 | 77.5% | 76.23 | 76.83 |
| Q38 | D/16384 | DenseLinear | FP8 | 15.773 | 44.964 | 99.14 | 20.86 | 21.0% | 76.26 | 18.23 |
| Q38 | D/16384 | GDN | FP32 | 0.566 | 129.761 | 173.75 | 29.5 | 17.0% | 133.65 | 29.5 |
| Q38 | D/16384 | QSA | BF16 | 6.045 | 89.583 | 403.93 | 20.37 | 5.0% | 310.71 | 20.37 |
| Q38 | D/16384 | IndexScore | FP8 | 1.038 | 48.787 | 61.0 | 11.09 | 18.2% | 46.92 | 11.09 |
| Q38 | D/16384 | HC | BF16_GP | 0.02 | 9.83 | 88.61 | 2.24 | 2.5% | 68.16 | 2.24 |

### 核心审计结论
- 修正 `HBM_TB_S = 4 * 1024**4 / 1e12` 后，全部 30 组算子达成率严格位于 `100%` 以内：`Q4 D/16384 GMM1+GMM2` 由 `107.3%` 回落至 **`97.6%`**，`Q4 D/131072` 为 **`85.7%`**，`Q38 D/16384` 为 **`77.5%`**。
- 核心软件优化空间集中在 `GDN`（`7.6%–17.5%`）、`IndexScore`（`8.1%–18.7%`）、`QSA`（`4.3%–27.8%`）与 `HC`（`1.0%–6.4%`）。

---

## 4. 同并发 5 点梯形积分 vs 中点校准核查

| 用例 | 全局并发 | 卡数 | eff_acc | 425T step (ms) | ×1.30 step (ms) | ×1.30 TPS/卡 | 486T 中点 (ms) | 486T 5 点均值 (ms) | 偏差 | 极限 TPOT (ms) | 极限 TPS/卡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_C8_D1_b102 | 102 | 1 | 2.561 | 47.9 | 36.85 | 7089.5 | 25.19 | 25.19 | +0.000% | 9.84 | 10370.4 |
| Q4_C8_D2_b34 | 34 | 1 | 2.494 | 29.7 | 22.85 | 3711.6 | 19.56 | 19.56 | +0.000% | 7.84 | 4336.0 |
| Q38_C8_D1_b160_TP2DP2 | 160 | 4 | 2.413 | 47.4 | 36.46 | 2647.2 | 30.8 | 30.8 | +0.000% | 12.76 | 3134.0 |
| Q38_C8_D2_b78_TP2DP2 | 78 | 4 | 2.247 | 36.03 | 27.72 | 1580.9 | 26.63 | 26.63 | +0.000% | 11.85 | 1645.4 |
| Q38_C8_D2_b84_TP2DP2 | 84 | 4 | 2.247 | - | - | - | 26.88 | 26.88 | +0.000% | 11.96 | 1755.5 |

---

## 5. Qwen4-35B-A3B 486T 32C 极限性能全表（TP1/DP1/EP1）

### 5.1 Prefill（`chunk=8192`，含 BF16 `_restore_pages`、+1 MTP 层；P3 纯设备本地 HBM 命中，可选 Host 加载见备注与第 8 节）

| 配方 | 场景 | 权重 (GB) | 设备 TTFT (ms) | SLA (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson p99 (ms) | 备注/可选 Host 加载 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| C8_std | P1 | 20.36 | 382.04 | 2000.0 | 42886.1 | 42886.1 | 26006.3 | 2.612 | 2.327 | 38126.3 | 5993.5 | chunks=2 |
| C8_std | P2 | 20.36 | 3190.27 | 15000.0 | 41084.9 | 41084.9 | 21957.9 | 0.313 | 0.274 | 35922.2 | 45382.8 | chunks=16 |
| C8_std | P3 | 20.36 | 365.64 | 7000.0 | 35847.0 | 358475.8 | - | 2.729 | 2.668 | 34972.3 | 12334.5 | chunks=2;aligned_hit=116736;opt_host_kv_load_ms=17.58 |
| C8_prof | P1 | 21.29 | 417.27 | 2000.0 | 39264.3 | 39264.3 | 26006.3 | 2.392 | 2.102 | 34446.1 | 6046.7 | chunks=2 |
| C8_prof | P2 | 21.29 | 3472.19 | 15000.0 | 37749.1 | 37749.1 | 21957.9 | 0.287 | 0.248 | 32500.7 | 46227.5 | chunks=16 |
| C8_prof | P3 | 21.29 | 396.37 | 7000.0 | 33067.3 | 330678.0 | - | 2.518 | 2.445 | 32049.7 | 12760.0 | chunks=2;aligned_hit=116736;opt_host_kv_load_ms=17.58 |
| C4_std | P1 | 20.36 | 358.39 | 2000.0 | 45715.7 | 45715.7 | - | 2.785 | 2.5 | 40965.4 | 5945.5 | chunks=2 |
| C4_std | P2 | 20.36 | 2999.64 | 15000.0 | 43696.0 | 43696.0 | - | 0.333 | 0.295 | 38604.9 | 45223.8 | chunks=16 |
| C4_std | P3 | 20.36 | 344.99 | 7000.0 | 37992.8 | 379933.7 | - | 2.893 | 2.842 | 37254.6 | 11637.8 | chunks=2;aligned_hit=116736;opt_host_kv_load_ms=10.24 |

### 5.2 Decode（`TPOT < 20 ms`）

| 配方 | 场景 | 档位 | Mem Util | 模式 | eff_acc | 并发 b | KV Blocks | Block Size | Step (ms) | TPOT (ms) | 极限 TPS/卡 | ×1.30 TPS/卡 |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 4250 | 1152 | 28.27 | 11.04 | 11595.9 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 4250 | 1152 | 29.8 | 11.64 | 12118.1 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 4250 | 1152 | 50.85 | 19.86 | 16115.1 | - |
| C8_std | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 4614 | 1152 | 28.27 | 11.04 | 11595.9 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 4614 | 1152 | 31.21 | 12.19 | 12554.7 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 4614 | 1152 | 50.85 | 19.86 | 16115.1 | - |
| C8_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 112 | 4250 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 112 | 4250 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 112 | 4250 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 112 | 4614 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 112 | 4614 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 112 | 4614 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4250 | 1152 | 32.4 | 11.57 | 11061.9 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 141 | 4250 | 1152 | 34.31 | 12.25 | 11508.3 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 4250 | 1152 | 55.86 | 19.95 | 14436.5 | - |
| C8_std | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 4614 | 1152 | 32.4 | 11.57 | 11061.9 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 153 | 4614 | 1152 | 36.07 | 12.88 | 11878.5 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 4614 | 1152 | 55.86 | 19.95 | 14436.5 | - |
| C8_std | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.33 | 7.75 | 4127.9 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.33 | 7.75 | 4127.9 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 4250 | 1152 | 49.76 | 19.95 | 10826.3 | - |
| C8_std | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.76 | 7.92 | 4417.7 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.76 | 7.92 | 4417.7 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 4614 | 1152 | 49.76 | 19.95 | 10826.3 | - |
| C8_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.94 | 15.94 | 2007.1 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.94 | 15.94 | 2007.1 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4250 | 1152 | 19.9 | 19.9 | 4019.6 | - |
| C8_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.19 | 16.19 | 2161.7 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.19 | 16.19 | 2161.7 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4614 | 1152 | 19.9 | 19.9 | 4019.6 | - |
| C8_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.19 | 7.57 | 4228.5 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.19 | 7.57 | 4228.5 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4250 | 1152 | 55.51 | 19.82 | 9886.8 | - |
| C8_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.79 | 7.78 | 4497.9 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.79 | 7.78 | 4497.9 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4614 | 1152 | 55.51 | 19.82 | 9886.8 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 4250 | 1152 | 28.73 | 11.22 | 11410.3 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 4250 | 1152 | 30.35 | 11.85 | 11899.7 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 304 | 4250 | 1152 | 50.61 | 19.76 | 15383.6 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 4614 | 1152 | 28.73 | 11.22 | 11410.3 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 4614 | 1152 | 31.84 | 12.43 | 12307.5 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 304 | 4614 | 1152 | 50.61 | 19.76 | 15383.6 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP0 | 1.0 | 116 | 4250 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 116 | 4250 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 116 | 4250 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP0 | 1.0 | 116 | 4614 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 116 | 4614 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 116 | 4614 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4250 | 1152 | 33.15 | 11.84 | 10812.1 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 141 | 4250 | 1152 | 35.17 | 12.56 | 11225.1 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 272 | 4250 | 1152 | 55.56 | 19.84 | 13708.4 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 4614 | 1152 | 33.15 | 11.84 | 10812.1 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 153 | 4614 | 1152 | 37.04 | 13.23 | 11566.3 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 272 | 4614 | 1152 | 55.56 | 19.84 | 13708.4 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.21 | 7.7 | 4155.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.21 | 7.7 | 4155.3 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 208 | 4250 | 1152 | 49.4 | 19.81 | 10501.1 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.63 | 7.87 | 4447.0 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.63 | 7.87 | 4447.0 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 208 | 4614 | 1152 | 49.4 | 19.81 | 10501.1 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.84 | 15.84 | 2020.1 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.84 | 15.84 | 2020.1 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4250 | 1152 | 19.79 | 19.79 | 4042.6 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.09 | 16.09 | 2175.6 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.09 | 16.09 | 2175.6 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4614 | 1152 | 19.79 | 19.79 | 4042.6 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.08 | 7.53 | 4250.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.08 | 7.53 | 4250.3 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 192 | 4250 | 1152 | 55.98 | 19.99 | 9603.7 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.71 | 7.75 | 4515.1 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.71 | 7.75 | 4515.1 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 192 | 4614 | 1152 | 55.98 | 19.99 | 9603.7 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_real | 2.395 | 128 | 4056 | 2304 | 27.96 | 11.68 | 10963.2 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_real | 2.395 | 184 | 4056 | 2304 | 34.41 | 14.37 | 12805.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 296 | 4056 | 2304 | 47.31 | 19.75 | 14983.6 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_real | 2.395 | 128 | 4403 | 2304 | 27.96 | 11.68 | 10963.2 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_real | 2.395 | 200 | 4403 | 2304 | 36.26 | 15.14 | 13211.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 296 | 4403 | 2304 | 47.31 | 19.75 | 14983.6 | - |
| C4_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 4056 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 4056 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4056 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 120 | 4403 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 4403 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4403 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4056 | 2304 | 32.17 | 11.49 | 11139.9 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 184 | 4056 | 2304 | 40.28 | 14.39 | 12790.2 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 4056 | 2304 | 55.34 | 19.76 | 14572.0 | - |
| C4_std | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 4403 | 2304 | 32.17 | 11.49 | 11139.9 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 200 | 4403 | 2304 | 42.6 | 15.21 | 13146.3 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 4403 | 2304 | 55.34 | 19.76 | 14572.0 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 128 | 4056 | 2304 | 27.96 | 11.19 | 11443.8 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 184 | 4056 | 2304 | 34.41 | 13.77 | 13367.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 312 | 4056 | 2304 | 49.16 | 19.66 | 15867.8 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 128 | 4403 | 2304 | 27.96 | 11.19 | 11443.8 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 200 | 4403 | 2304 | 36.26 | 14.5 | 13790.9 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 312 | 4403 | 2304 | 49.16 | 19.66 | 15867.8 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_real | 2.395 | 56 | 4056 | 2304 | 22.96 | 9.59 | 5841.8 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_real | 2.395 | 56 | 4056 | 2304 | 22.96 | 9.59 | 5841.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 204 | 4056 | 2304 | 47.46 | 19.82 | 10294.1 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_real | 2.395 | 61 | 4403 | 2304 | 23.76 | 9.92 | 6149.9 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_real | 2.395 | 61 | 4403 | 2304 | 23.76 | 9.92 | 6149.9 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 204 | 4403 | 2304 | 47.46 | 19.82 | 10294.1 | - |
| C4_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 56 | 4056 | 2304 | 17.91 | 17.91 | 3127.3 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 56 | 4056 | 2304 | 17.91 | 17.91 | 3127.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4056 | 2304 | 19.88 | 19.88 | 4024.2 | - |
| C4_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 61 | 4403 | 2304 | 18.32 | 18.32 | 3330.1 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 61 | 4403 | 2304 | 18.32 | 18.32 | 3330.1 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4403 | 2304 | 19.88 | 19.88 | 4024.2 | - |
| C4_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 56 | 4056 | 2304 | 25.95 | 9.27 | 6041.6 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 56 | 4056 | 2304 | 25.95 | 9.27 | 6041.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4056 | 2304 | 55.16 | 19.7 | 9949.7 | - |
| C4_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 61 | 4403 | 2304 | 26.98 | 9.63 | 6331.7 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 61 | 4403 | 2304 | 26.98 | 9.63 | 6331.7 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4403 | 2304 | 55.16 | 19.7 | 9949.7 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 56 | 4056 | 2304 | 22.96 | 9.18 | 6097.9 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 56 | 4056 | 2304 | 22.96 | 9.18 | 6097.9 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 216 | 4056 | 2304 | 49.48 | 19.79 | 10914.3 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 61 | 4403 | 2304 | 23.76 | 9.5 | 6419.6 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 61 | 4403 | 2304 | 23.76 | 9.5 | 6419.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 216 | 4403 | 2304 | 49.48 | 19.79 | 10914.3 | - |

---

## 6. Qwen3.8-Flash-Next 4 卡全拓扑极限扫描

### 6.1 Prefill 全拓扑（默认 `0%` 通信重叠 + BF16 `_restore_pages`，对齐 32C 实测特征）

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

### 6.2 Decode 全拓扑对照（`MTP2_real` 与 `MTP3_ref (eff_acc=3.1)`）

| 配方 | 拓扑 | 场景 | 档位 | Mem Util | 模式 | 全局并发 b | Step (ms) | TPOT (ms) | TPS/卡 | 4 卡总 TPS | ×1.30 TPS/卡 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 324 | 34.55 | 14.32 | 5657.4 | 22629.6 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 544 | 47.17 | 19.55 | 6957.1 | 27828.5 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 356 | 36.64 | 15.18 | 5861.3 | 23445.1 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 544 | 47.17 | 19.55 | 6957.1 | 27828.5 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 324 | 40.25 | 12.98 | 6238.3 | 24953.3 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 608 | 60.68 | 19.57 | 7765.8 | 31063.0 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 356 | 42.3 | 13.65 | 6522.0 | 26088.0 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 608 | 60.68 | 19.57 | 7765.8 | 31063.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 84 | 23.65 | 10.53 | 1995.1 | 7980.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 368 | 44.05 | 19.6 | 4693.0 | 18772.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 92 | 24.11 | 10.73 | 2143.2 | 8572.6 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 368 | 44.05 | 19.6 | 4693.0 | 18772.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 84 | 25.6 | 8.26 | 2543.4 | 10173.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 464 | 61.47 | 19.83 | 5849.7 | 23398.9 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 92 | 26.16 | 8.44 | 2725.6 | 10902.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 464 | 61.47 | 19.83 | 5849.7 | 23398.9 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 308 | 43.3 | 17.94 | 4291.0 | 17163.9 | 2647.2 |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 352 | 47.26 | 19.58 | 4493.6 | 17974.3 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 336 | 45.54 | 18.87 | 4450.6 | 17802.4 | 2647.2 |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 352 | 47.26 | 19.58 | 4493.6 | 17974.3 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 304 | 50.96 | 16.44 | 4622.8 | 18491.3 | - |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 400 | 61.65 | 19.89 | 5028.3 | 20113.0 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 336 | 54.65 | 17.63 | 4765.0 | 19059.9 | - |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 400 | 61.65 | 19.89 | 5028.3 | 20113.0 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 84 | 26.88 | 11.96 | 1755.5 | 7021.8 | 1580.9 |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 248 | 44.92 | 19.99 | 3101.3 | 12405.2 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 92 | 27.68 | 12.32 | 1866.9 | 7467.6 | 1580.9 |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 248 | 44.92 | 19.99 | 3101.3 | 12405.2 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 84 | 29.8 | 9.61 | 2184.5 | 8737.9 | - |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.34 | 19.79 | 3840.6 | 15362.5 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 92 | 30.85 | 9.95 | 2311.2 | 9244.7 | - |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.34 | 19.79 | 3840.6 | 15362.5 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 221 | 43.06 | 17.84 | 3096.2 | 12384.7 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 48.03 | 19.91 | 3416.2 | 13664.9 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 240 | 44.63 | 18.5 | 3243.9 | 12975.5 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 48.03 | 19.91 | 3416.2 | 13664.9 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 221 | 50.37 | 16.25 | 3400.1 | 13600.5 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 296 | 60.96 | 19.66 | 3763.2 | 15052.7 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 240 | 52.93 | 17.07 | 3514.2 | 14056.8 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 296 | 60.96 | 19.66 | 3763.2 | 15052.7 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 46 | 24.78 | 11.03 | 1043.0 | 4171.9 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 168 | 44.0 | 19.58 | 2144.8 | 8579.3 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 50 | 25.41 | 11.31 | 1105.2 | 4421.0 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 168 | 44.0 | 19.58 | 2144.8 | 8579.3 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 46 | 27.1 | 8.74 | 1315.6 | 5262.4 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 216 | 61.36 | 19.79 | 2728.1 | 10912.2 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 50 | 27.93 | 9.01 | 1387.6 | 5550.3 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 216 | 61.36 | 19.79 | 2728.1 | 10912.2 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 464 | 42.2 | 17.49 | 6632.8 | 26531.3 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 560 | 48.04 | 19.91 | 7032.6 | 28130.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 504 | 44.71 | 18.53 | 6800.0 | 27199.9 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 560 | 48.04 | 19.91 | 7032.6 | 28130.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 464 | 50.0 | 16.13 | 7192.4 | 28769.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 624 | 61.6 | 19.87 | 7850.0 | 31400.2 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 504 | 52.57 | 16.96 | 7430.1 | 29720.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 624 | 61.6 | 19.87 | 7850.0 | 31400.2 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 164 | 28.71 | 12.78 | 3209.0 | 12836.2 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 384 | 44.9 | 19.98 | 4803.8 | 19215.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 180 | 29.74 | 13.24 | 3399.6 | 13598.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 384 | 44.9 | 19.98 | 4803.8 | 19215.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 164 | 32.68 | 10.54 | 3889.1 | 15556.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 464 | 61.07 | 19.7 | 5888.1 | 23552.4 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 180 | 34.01 | 10.97 | 4101.5 | 16406.1 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 464 | 61.07 | 19.7 | 5888.1 | 23552.4 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 352 | 47.03 | 19.49 | 4514.6 | 18058.5 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 352 | 47.03 | 19.49 | 4514.6 | 18058.5 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 352 | 47.03 | 19.49 | 4514.6 | 18058.5 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 352 | 47.03 | 19.49 | 4514.6 | 18058.5 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 400 | 61.33 | 19.78 | 5055.0 | 20220.1 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 400 | 61.33 | 19.78 | 5055.0 | 20220.1 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 400 | 61.33 | 19.78 | 5055.0 | 20220.1 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 400 | 61.33 | 19.78 | 5055.0 | 20220.1 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 156 | 34.69 | 15.44 | 2526.4 | 10105.4 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 248 | 44.77 | 19.92 | 3111.7 | 12446.8 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 172 | 36.35 | 16.18 | 2658.2 | 10632.8 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 248 | 44.77 | 19.92 | 3111.7 | 12446.8 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 156 | 40.26 | 12.99 | 3003.0 | 12012.0 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.1 | 19.71 | 3856.2 | 15424.7 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 172 | 42.37 | 13.67 | 3145.8 | 12583.2 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.1 | 19.71 | 3856.2 | 15424.7 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 272 | 47.43 | 19.66 | 3459.3 | 13837.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 47.43 | 19.66 | 3459.3 | 13837.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 272 | 47.43 | 19.66 | 3459.3 | 13837.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 47.43 | 19.66 | 3459.3 | 13837.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 304 | 61.63 | 19.88 | 3822.8 | 15291.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.63 | 19.88 | 3822.8 | 15291.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 304 | 61.63 | 19.88 | 3822.8 | 15291.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.63 | 19.88 | 3822.8 | 15291.2 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 90 | 32.08 | 14.28 | 1575.9 | 6303.5 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 168 | 43.89 | 19.53 | 2150.1 | 8600.6 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 98 | 33.27 | 14.81 | 1654.6 | 6618.2 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 168 | 43.89 | 19.53 | 2150.1 | 8600.6 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 90 | 35.91 | 11.58 | 1942.2 | 7768.9 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 216 | 61.17 | 19.73 | 2736.6 | 10946.5 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 98 | 37.44 | 12.08 | 2028.8 | 8115.4 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 216 | 61.17 | 19.73 | 2736.6 | 10946.5 | - |

---

## 7. P/D 分离配比寻优与极限态算子分桶拆解

### 7.1 P/D 联合配比核心结果（`u=0.90` / `unconstrained` 摘要，全部 153 行见 [data/joint_pd_summary.csv](data/joint_pd_summary.csv)）

| 模型 | 配方 | 负载 | D 档位 | 拓扑模式 | P / D 拓扑 | D 模式 | 1P1D 新算输入/卡 | 1P1D 输出/卡 | 最优整数比 | 最优输出/卡 | 连续上限输出/卡 | 连续上限 QPS/卡 |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Qwen4 | C8_std | 16K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21443.0 | 1340.2 | 4P:1D | 2144.3 | 2177.1 | 2.1261 |
| Qwen4 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21443.0 | 1340.2 | 9P:2D | 2193.0 | 2194.9 | 2.1435 |
| Qwen4 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21443.0 | 1340.2 | 6P:1D | 2297.5 | 2298.1 | 2.2443 |
| Qwen4 | C8_std | 128K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20542.5 | 160.5 | 25P:2D | 297.2 | 297.8 | 0.2908 |
| Qwen4 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20542.5 | 160.5 | 25P:2D | 297.2 | 297.8 | 0.2908 |
| Qwen4 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20542.5 | 160.5 | 33P:1D | 311.5 | 311.7 | 0.3044 |
| Qwen4 | C8_std | 128K+1K(hit90%) | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 17923.5 | 1400.3 | 19P:13D | 1662.9 | 1668.6 | 1.6294 |
| Qwen4 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 17923.5 | 1400.3 | 19P:13D | 1662.9 | 1668.6 | 1.6294 |
| Qwen4 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 17923.5 | 1400.3 | 27P:7D | 2224.0 | 2225.0 | 2.1729 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9179.5 | 573.7 | 5P:1D | 942.9 | 954.0 | 0.9316 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9179.5 | 573.7 | 6P:1D | 983.5 | 985.0 | 0.9619 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9179.5 | 573.7 | 5P:1D | 956.2 | 969.2 | 0.9465 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9179.5 | 573.7 | 6P:1D | 983.5 | 999.7 | 0.9763 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8975.0 | 70.1 | 14P:1D | 130.9 | 131.0 | 0.128 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8975.0 | 70.1 | 33P:1D | 136.1 | 136.2 | 0.133 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8975.0 | 70.1 | 18P:1D | 132.9 | 132.9 | 0.1298 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8975.0 | 70.1 | 35P:1D | 136.3 | 137.0 | 0.1337 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8003.3 | 625.3 | 8P:5D | 767.3 | 768.7 | 0.7507 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8003.3 | 625.3 | 15P:4D | 987.3 | 987.4 | 0.9643 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8003.3 | 625.3 | 2P:1D | 833.7 | 838.3 | 0.8187 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8003.3 | 625.3 | 14P:3D | 1029.8 | 1030.3 | 1.0061 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6133.6 | 383.4 | 5P:1D | 638.9 | 650.5 | 0.6352 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6133.6 | 383.4 | 6P:1D | 641.9 | 655.0 | 0.6396 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6133.6 | 383.4 | 6P:1D | 657.2 | 657.6 | 0.6422 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6133.6 | 383.4 | 6P:1D | 657.2 | 665.3 | 0.6497 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5965.1 | 46.6 | 18P:1D | 88.3 | 88.5 | 0.0864 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5965.1 | 46.6 | 33P:1D | 90.5 | 90.5 | 0.0884 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5965.1 | 46.6 | 23P:1D | 89.3 | 89.4 | 0.0873 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5965.1 | 46.6 | 35P:1D | 90.6 | 91.0 | 0.0889 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5281.8 | 412.6 | 17P:8D | 561.2 | 561.4 | 0.5482 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5281.8 | 412.6 | 15P:4D | 651.5 | 651.8 | 0.6366 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5281.8 | 412.6 | 21P:8D | 597.6 | 599.0 | 0.585 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5281.8 | 412.6 | 23P:5D | 677.9 | 679.3 | 0.6634 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6133.6 | 383.4 | 7P:1D | 670.9 | 675.2 | 0.6594 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6133.6 | 383.4 | 9P:1D | 690.0 | 690.6 | 0.6744 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6133.6 | 383.4 | 8P:1D | 681.5 | 682.8 | 0.6668 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6133.6 | 383.4 | 10P:1D | 697.0 | 697.8 | 0.6815 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5965.1 | 46.6 | 21P:1D | 89.0 | 89.0 | 0.087 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5965.1 | 46.6 | 35P:1D | 90.6 | 91.4 | 0.0892 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5965.1 | 46.6 | 27P:1D | 89.9 | 89.9 | 0.0878 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5965.1 | 46.6 | 35P:1D | 90.6 | 91.7 | 0.0896 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5281.8 | 412.6 | 12P:5D | 582.6 | 583.8 | 0.5701 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5281.8 | 412.6 | 17P:3D | 701.5 | 701.9 | 0.6854 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5281.8 | 412.6 | 3P:1D | 619.0 | 623.1 | 0.6085 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5281.8 | 412.6 | 7P:1D | 722.1 | 723.3 | 0.7063 |
| Qwen4 | C4_std | 16K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22857.8 | 1428.6 | 7P:2D | 2222.3 | 2266.5 | 2.2134 |
| Qwen4 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22857.8 | 1428.6 | 9P:2D | 2328.3 | 2336.0 | 2.2813 |
| Qwen4 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22857.8 | 1428.6 | 5P:1D | 2381.0 | 2399.6 | 2.3434 |
| Qwen4 | C4_std | 128K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21848.0 | 170.7 | 17P:1D | 322.4 | 322.5 | 0.315 |
| Qwen4 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21848.0 | 170.7 | 17P:1D | 322.4 | 322.5 | 0.315 |
| Qwen4 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21848.0 | 170.7 | 30P:1D | 330.4 | 330.4 | 0.3227 |
| Qwen4 | C4_std | 128K+1K(hit90%) | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 18996.4 | 1484.1 | 23P:12D | 1950.6 | 1968.2 | 1.9221 |
| Qwen4 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 18996.4 | 1484.1 | 23P:12D | 1950.6 | 1968.2 | 1.9221 |
| Qwen4 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 18996.4 | 1484.1 | 24P:7D | 2298.0 | 2303.9 | 2.2499 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9836.7 | 614.8 | 5P:1D | 1024.7 | 1037.3 | 1.013 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9836.7 | 614.8 | 5P:1D | 1024.7 | 1046.6 | 1.0221 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9836.7 | 614.8 | 6P:1D | 1027.5 | 1050.1 | 1.0255 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9836.7 | 614.8 | 6P:1D | 1053.9 | 1063.1 | 1.0382 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9604.7 | 75.0 | 21P:1D | 143.3 | 143.4 | 0.14 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9604.7 | 75.0 | 32P:1D | 145.5 | 145.5 | 0.1421 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9604.7 | 75.0 | 25P:1D | 144.3 | 144.5 | 0.1411 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9604.7 | 75.0 | 35P:1D | 145.9 | 146.3 | 0.1429 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8553.0 | 668.2 | 12P:5D | 943.4 | 943.5 | 0.9214 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8553.0 | 668.2 | 18P:5D | 1044.3 | 1045.6 | 1.0211 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8553.0 | 668.2 | 26P:9D | 992.8 | 994.6 | 0.9713 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8553.0 | 668.2 | 22P:5D | 1088.9 | 1089.2 | 1.0637 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6411.5 | 400.7 | 5P:1D | 667.9 | 680.6 | 0.6647 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6411.5 | 400.7 | 5P:1D | 667.9 | 680.6 | 0.6647 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6411.5 | 400.7 | 6P:1D | 686.9 | 691.8 | 0.6755 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6411.5 | 400.7 | 6P:1D | 686.9 | 691.8 | 0.6755 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6228.6 | 48.7 | 25P:1D | 93.6 | 93.7 | 0.0915 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6228.6 | 48.7 | 32P:1D | 94.3 | 94.4 | 0.0922 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6228.6 | 48.7 | 30P:1D | 94.2 | 94.3 | 0.0921 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6228.6 | 48.7 | 35P:1D | 94.6 | 94.9 | 0.0927 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5505.1 | 430.1 | 26P:9D | 639.0 | 641.7 | 0.6267 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5505.1 | 430.1 | 18P:5D | 673.2 | 673.9 | 0.6581 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5505.1 | 430.1 | 7P:2D | 667.3 | 668.7 | 0.653 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5505.1 | 430.1 | 9P:2D | 701.1 | 703.3 | 0.6868 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6411.5 | 400.7 | 8P:1D | 712.4 | 715.0 | 0.6983 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6411.5 | 400.7 | 8P:1D | 712.4 | 719.4 | 0.7026 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6411.5 | 400.7 | 9P:1D | 719.2 | 721.1 | 0.7042 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6411.5 | 400.7 | 9P:1D | 721.3 | 727.2 | 0.7102 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6228.6 | 48.7 | 33P:1D | 94.4 | 94.5 | 0.0922 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6228.6 | 48.7 | 35P:1D | 94.6 | 95.4 | 0.0932 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6228.6 | 48.7 | 35P:1D | 94.6 | 94.9 | 0.0927 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6228.6 | 48.7 | 35P:1D | 94.6 | 95.7 | 0.0935 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5505.1 | 430.1 | 26P:7D | 677.7 | 678.4 | 0.6625 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5505.1 | 430.1 | 11P:2D | 727.9 | 729.6 | 0.7125 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5505.1 | 430.1 | 9P:2D | 703.8 | 704.4 | 0.6879 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5505.1 | 430.1 | 27P:4D | 749.2 | 750.5 | 0.733 |

### 7.2 极限态主要算子耗时分桶（Top-5）

| 模型 | 配方 | 场景 | 拓扑/并发 | 总耗时 (ms) | Top-5 算子分桶占比 |
| --- | --- | --- | --- | ---: | --- |
| Qwen4 | C8_std | P1 | TP1/DP1/EP1 | 382.04 | LINEAR=30.77%, OTHER=15.59%, HC=13.88%, MOE_GMM=11.43%, MOE_ROUTE_Q=9.38% |
| Qwen4 | C8_std | P2 | TP1/DP1/EP1 | 3190.27 | LINEAR=29.48%, OTHER=14.93%, HC=13.29%, MOE_GMM=10.95%, MOE_ROUTE_Q=8.98% |
| Qwen4 | C8_std | P3 | TP1/DP1/EP1 | 365.64 | LINEAR=28.37%, OTHER=14.41%, HC=12.71%, MOE_GMM=10.48%, MOE_ROUTE_Q=8.62% |
| Qwen4 | C4_std | P1 | TP1/DP1/EP1 | 358.39 | LINEAR=32.06%, OTHER=16.62%, HC=14.79%, GDN_CHUNK=9.75%, MOE_ROUTE_Q=9.45% |
| Qwen4 | C4_std | P2 | TP1/DP1/EP1 | 2999.64 | LINEAR=30.64%, OTHER=15.88%, HC=14.14%, GDN_CHUNK=9.32%, MOE_ROUTE_Q=9.03% |
| Qwen4 | C4_std | P3 | TP1/DP1/EP1 | 344.99 | LINEAR=29.4%, OTHER=15.27%, HC=13.47%, GDN_CHUNK=8.96%, MOE_ROUTE_Q=8.64% |
| Qwen3.8 | C8_std | P1 | TP1/DP4/EP4 | 892.43 | LINEAR=25.7%, COMM_EP=22.47%, MOE_GMM=11.41%, OTHER=10.77%, HC=8.83% |
| Qwen3.8 | C8_std | P2 | TP1/DP4/EP4 | 7302.05 | LINEAR=25.13%, COMM_EP=21.96%, MOE_GMM=11.16%, OTHER=10.53%, HC=8.64% |
| Qwen3.8 | C8_std | P3 | TP1/DP4/EP4 | 818.85 | LINEAR=24.64%, COMM_EP=21.46%, MOE_GMM=10.9%, OTHER=10.36%, HC=8.43% |
| Qwen3.8 | C8_std | P1 | TP2/DP2/EP4 | 667.79 | LINEAR=23.33%, COMM_EP=15.19%, COMM_TP=15.16%, HC=11.8%, OTHER=11.26% |
| Qwen3.8 | C8_std | P2 | TP2/DP2/EP4 | 5493.28 | LINEAR=22.69%, COMM_EP=14.77%, COMM_TP=14.75%, HC=11.48%, OTHER=10.95% |
| Qwen3.8 | C8_std | P3 | TP2/DP2/EP4 | 620.39 | LINEAR=22.14%, COMM_EP=14.35%, COMM_TP=14.33%, HC=11.13%, OTHER=10.72% |
| Qwen3.8 | C4_std | P1 | TP1/DP4/EP4 | 832.8 | LINEAR=26.94%, COMM_EP=24.07%, OTHER=11.55%, HC=9.46%, GDN_CHUNK=7.36% |
| Qwen3.8 | C4_std | P2 | TP1/DP4/EP4 | 6823.31 | LINEAR=26.31%, COMM_EP=23.51%, OTHER=11.27%, HC=9.24%, GDN_CHUNK=7.19% |
| Qwen3.8 | C4_std | P3 | TP1/DP4/EP4 | 766.22 | LINEAR=25.76%, COMM_EP=22.93%, OTHER=11.07%, HC=9.01%, GDN_CHUNK=7.05% |
| Qwen3.8 | C4_std | P1 | TP2/DP2/EP4 | 638.85 | LINEAR=24.05%, COMM_EP=15.88%, COMM_TP=15.85%, HC=12.34%, OTHER=11.77% |
| Qwen3.8 | C4_std | P2 | TP2/DP2/EP4 | 5260.9 | LINEAR=23.37%, COMM_EP=15.42%, COMM_TP=15.4%, HC=11.99%, OTHER=11.44% |
| Qwen3.8 | C4_std | P3 | TP2/DP2/EP4 | 595.22 | LINEAR=22.76%, COMM_EP=14.96%, COMM_TP=14.94%, HC=11.6%, OTHER=11.17% |
| Qwen4 | C8_std | D1 | TP1/DP1/EP1 (b=128) | 28.27 | LINEAR=27.76%, MOE_GMM=20.49%, GDN_REC=17.11%, OTHER=14.95%, HC=5.77% |
| Qwen4 | C8_std | D2 | TP1/DP1/EP1 (b=35) | 19.76 | MOE_GMM=28.34%, LINEAR=26.63%, OTHER=15.53%, GDN_REC=7.24%, QSA_IDX=6.82% |
| Qwen4 | C4_std | D1 | TP1/DP1/EP1 (b=128) | 27.96 | LINEAR=27.85%, MOE_GMM=20.52%, GDN_REC=17.29%, OTHER=15.11%, HC=5.84% |
| Qwen4 | C4_std | D2 | TP1/DP1/EP1 (b=61) | 23.76 | LINEAR=24.44%, MOE_GMM=23.69%, OTHER=14.28%, GDN_REC=10.03%, QSA_IDX=9.56% |
| Qwen3.8 | C8_std | D1 | TP1/DP4/EP4 (b=324) | 34.55 | LINEAR=26.2%, MOE_GMM=16.15%, GDN_REC=15.97%, OTHER=13.14%, COMM_EP=12.03% |
| Qwen3.8 | C8_std | D2 | TP1/DP4/EP4 (b=84) | 23.65 | LINEAR=28.89%, MOE_GMM=22.69%, OTHER=14.49%, COMM_EP=8.88%, GDN_REC=6.61% |
| Qwen3.8 | C8_std | D1 | TP2/DP2/EP4 (b=308) | 43.3 | LINEAR=22.49%, COMM_TP=14.13%, MOE_GMM=12.87%, OTHER=12.18%, GDN_REC=12.13% |
| Qwen3.8 | C8_std | D2 | TP2/DP2/EP4 (b=84) | 26.88 | LINEAR=22.19%, MOE_GMM=19.97%, OTHER=13.56%, COMM_TP=9.85%, COMM_EP=7.81% |
| Qwen3.8 | C4_std | D1 | TP1/DP4/EP4 (b=464) | 42.2 | LINEAR=25.56%, GDN_REC=18.54%, MOE_GMM=13.31%, COMM_EP=12.94%, OTHER=12.3% |
| Qwen3.8 | C4_std | D2 | TP1/DP4/EP4 (b=164) | 28.71 | LINEAR=24.61%, MOE_GMM=18.8%, OTHER=13.23%, GDN_REC=10.04%, COMM_EP=9.71% |
| Qwen3.8 | C4_std | D2 | TP2/DP2/EP4 (b=156) | 34.69 | LINEAR=20.28%, MOE_GMM=15.56%, OTHER=12.02%, COMM_TP=10.85%, QSA_IDX=9.68% |

---

## 8. 服务同口径回放对照（Qwen4 TP1 & Qwen3.8 TP2/DP2/EP4，含独立 Host `PREFIX_KV_LOAD` 敏感性行）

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

---

## 9. 32 核 `486T` 无栈实测校准与对标审计（[data/486t_nostack/](data/486t_nostack/)）

### 9.1 5 组主干设备算子校准精度（45 个留出点，排除 `train` 与 `startup`）

采用 `Qwen4-35B-A3B`、`W4A8C8-MXFP`、`TP1`、`MTP2`、关闭 `with_stack`/`with_modules` 的 5 份 32 核无栈采样（共 19 个设备步）。`native_P.json` / `native_D.json` 经 `replay_486t.py --nostack` 在 `3278eebd` 上复现，与 `comparison.csv` 95 行最大偏差为 **`0.000000 µs`**；`predict_486t_us` 与 `calibrated_us` 最大偏差为 **`0.000001 µs`**。

| 阶段 | 算子组 | 留出点数 | 原生 MAPE | 校准 MAPE | Max APE |
| --- | --- | ---: | ---: | ---: | ---: |
| P | all | 25 | 38.99% | 2.10% | 19.03% |
| P | GDN | 5 | 26.74% | 0.02% | 0.06% |
| P | GMM1+SwiGLU | 5 | 24.48% | 1.59% | 3.17% |
| P | GMM2 | 5 | 14.40% | 2.12% | 3.99% |
| P | IndexScore | 5 | 48.82% | 1.25% | 4.62% |
| P | QSA | 5 | 80.52% | 5.50% | 19.03% |
| D | all | 20 | 32.41% | 1.08% | 3.14% |
| D | GDN+commit/10 | 4 | 56.74% | 0.50% | 0.68% |
| D | GMM1+SwiGLU | 4 | 12.24% | 1.65% | 3.14% |
| D | GMM2 | 4 | 4.58% | 1.67% | 2.20% |
| D | IndexScore | 4 | 5.99% | 0.45% | 0.73% |
| D | QSA | 4 | 82.52% | 1.10% | 2.42% |
| all | all | 45 | 36.07% | 1.64% | 19.03% |
| all | GDN | 5 | 26.74% | 0.02% | 0.06% |
| all | GDN+commit/10 | 4 | 56.74% | 0.50% | 0.68% |
| all | GMM1+SwiGLU | 9 | 19.04% | 1.62% | 3.17% |
| all | GMM2 | 9 | 10.03% | 1.92% | 3.99% |
| all | IndexScore | 9 | 29.78% | 0.90% | 4.62% |
| all | QSA | 9 | 81.41% | 3.55% | 19.03% |

> **适用边界声明：1.64% 仅描述这批样本中的 5 组主干设备算子（含 30 个重复形状点），不能用作端到端 TTFT / TPOT 的误差。** 最大剩余偏差位于 `p90/step=3` 的 `QSA`（实测 `5474.24 µs` vs 预测 `6516.17 µs`，误差 **`+19.03%`**）。

### 9.2 带栈 vs 无栈配对对比（`paired_steps.csv`，排除 D 首步）

| 用例 | 带栈 span 中位数 (ms) | 无栈 span 中位数 (ms) | 带栈核区间并集 (ms) | 无栈核区间并集 (ms) | 说明 |
| --- | ---: | ---: | ---: | ---: | --- |
| D16 (`steps 1–3`) | 215.76 | 49.59 | 49.74 | 49.46 | 带栈开销几乎全部来自核间 host 空档 |
| D128 (`steps 1–3`) | 178.26 | 27.82 | 25.65 | 25.57 | 无栈核执行区间与带栈相差 `< 0.3%` |

### 9.3 `Qwen4 P3` 200 请求前缀对齐与 4 步设备辅助核账本（`auxiliary.csv`）

- 每请求 `131,072` 输入 token：本地命中 **`116,736`（`912` 页，实际命中 `89.0625%`）**，重算 **`14,336` tokens**，与 `1536` 块对齐 100% 一致；统计窗口内**外部 KV 传输计数为 `0`**。
- 4 个采样步（每步 10 次主干 + 1 次草稿 = 11 次调用，共 44 次）设备侧辅助核均值：

| 辅助核 | 主干 40 次合计 | 含草稿 44 次合计 | 含草稿平均每步 |
| --- | ---: | ---: | ---: |
| `_restore_pages` | 9.990 ms | 10.997 ms | 2.749 ms |
| `UnionSparseGen` | 13.543 ms | 14.885 ms | 3.721 ms |
| `_scatter_current` | 4.114 ms | 4.525 ms | 1.131 ms |

> 上述辅助核属于设备侧历史页恢复与稀疏索引合并（恢复 `972 / 1020 / 972 / 1032` 页，含已算分块），**不能用于推断主机/Connector KV 加载时延**。

### 9.4 `Qwen3.8-Flash-Next` 32 核 `TP2/DP2/EP4` 历史抓包通信重叠核查

| 样本 | ctx / query | span (ms) | kernel_sum (ms) | COMM_EP (ms) | COMM_TP (ms) | EP / TP 与计算重叠率 |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| P1（8K 首块，32C 执行特征推断） | 0 / 8192 | 414.35 | 432.68 | 70.98 | 35.44 | 0% / 0% |
| P1（设备信息确认 32C） | 0 / 4096 | 298.54 | 201.49 | 23.16 | 10.38 | 0% / 0% |
| P2（设备信息确认 32C） | 118144 / 3328 | 343.32 | 347.81 | 65.86 | 78.93 | 0% / 0% |

历史样本 EP 路径为 `AllGather / ReduceScatter`，未识别独立量化 Dispatch，且三个窗口的 EP/TP 通信重叠率均为 `0% / 0%`。因此本轮将默认 `TENSOR_CAST_PREFILL_COMM_OVERLAP` 恢复为 `0.0`，不再扣减 `50%` 通信时间或量化 EP Dispatch 字节率。
