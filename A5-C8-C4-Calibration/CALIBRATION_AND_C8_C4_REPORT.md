# Ascend A5 (`ATLAS_950_486T_96G`) 极限性能仿真与 425T / 486T 实测审计报告（C8 / C4）

> 复核 Qwen4 的 486T 实测时，使用[无栈计时](MEASURED_486T_NOSTACK.md)和[校准参数](data/486t_nostack/profile.json)估算算子耗时，使用[带栈采样](MEASURED_486T.md)区分主干与草稿调用。覆盖 P16、P128、P90、D16 和 D128，仅适用于 32 核 W4A8C8。

## 1. 仿真口径与基于 Issue #8 32 核实测的纠偏说明

- 源码同步：[`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120) `3278eebd`（已完整同步上游 `Ascend/msmodeling` `90b9c902`、`08470f82` `HBM_TB_S = 4 TiB/s` 及 `#802` QSA Indexer 无条件 TP 复制）。零全局 `@register_op_estimator(..., override=True)` 效率补丁。
- **已归档 32 核 `486T` 无栈脱敏校准摘要**：全部 7 份摘要（`profile.json`、`validation.csv`、`comparison.csv`、`auxiliary.csv`、`workloads.csv`、`paired_steps.csv`、`paired_operators.csv`）以及 `replay_486t.py P/D --nostack` 生成的 `native_P.json` / `native_D.json` 均已落盘 [data/486t_nostack/](data/486t_nostack/) 并完成逐点校验（详见第 9 节）。
- **两项基于 32 核实测证据的 Prefill 口径修正（回应 [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7) · [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8)）**：
  1. **`P3 (128K, 90% 命中)` 拆离 Host-link 前缀加载**：
     - 实测 200 请求确认 **`1536` 混合块对齐** 100% 吻合（每请求本地命中 `116,736` tokens / `89.0625%`，重算 `14,336` tokens），且测量窗口内**外部 KV 传输计数为 `0`**（全部命中本地 HBM）。
     - 因此默认纯设备 `device_limit` 仅保留 `1536` 对齐 + Prefill BF16 `_restore_pages`（Qwen4 `C8_std P3` **`343.84 ms / 38119.7 newTPS`**，`C4_std P3` **`323.19 ms / 40555.4 newTPS`**）；可选的主机/Connector `PREFIX_KV_LOAD`（`112 GB/s × 0.8 = 89.6 GB/s`，Qwen4 C8 `+17.58 ms` / C4 `+10.24 ms`）拆出为独立建模行单列于 [service_aligned_replay.csv](data/service_aligned_replay.csv)（`device_limit_plus_host_kv_load_89p6gbs`）。
  2. **`Qwen3.8` 多卡 Prefill（`TP2/DP2/EP4`）回退未证实的 `50%` 通信重叠与量化 EP Dispatch**：
     - 32 核历史抓包确认 EP 路径为 `AllGather / ReduceScatter`（无独立量化 Dispatch），且三个窗口中 **EP / TP 与计算重叠率均为 `0% / 0%`**（如 `0/8192` 实测 `span = 414.35 ms`，`COMM_EP = 70.98 ms`、`COMM_TP = 35.44 ms`）。
     - 因此恢复默认 `TENSOR_CAST_PREFILL_COMM_OVERLAP = 0.0` 并移除 `ep_quant_scale` 扣除；同时在 `short_calib.py` 中启用 TensorCast 内置融合 `T.unpermute_tokens(..., probs=topk_weights)` 并在 `EP>1 & moe_tp==1 & shared_expert_tp_size==1` 时将 `shared_experts` 在本地 token 分片上复制执行（消除 48 次冗余全量 `all_reduce`，`COMM_TP` 从 `50.63 ms` 降至 `30.43 ms`、仍低于 32C 实测 `35.44 ms`）。最终 `Q38_P1_c0` 为 **`296.42 ms`**（vs `425T×1.30 = 310.54 ms` **`+4.76%`**，vs 32 核直测 **`414.35 ms`** **`+39.79%`**，**9/9 锚点全部为正**）。
     - **揭开此前 `-6.68%` 反向偏差的真实物理根因**：不能对包含大比例跨卡通信的整步耗时笼统 `÷ 1.30`（`403.70 ÷ 1.30 = 310.54 ms`）——AICore 计算随 `28C → 32C` 提速，但占比超 `25%` 的跨卡通信（`~106 ms`）并不随核数按 `1.30×` 缩放。

---

## 2. 三档/直测关键锚点对照（425T 实测 → ×1.30 折算 → 486T 原生极限 vs 32C 直测）

| 锚点 | 说明 | 拓扑 | q_len | seq_len | 并发 | 425T 实测 (ms) | ×1.30 折算 (ms) | 486T 原生极限 (ms) | vs ×1.30 空间 | 32C 直测 (ms) | vs 32C 空间 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 8192 | 8192 | 1 | 405.0 | 311.54 | 195.11 | +59.67% | 264.22 | +35.42% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 8192 | 16384 | 1 | 414.0 | 318.46 | 197.3 | +61.41% | 287.99 | +45.97% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 8192 | 69632 | 1 | 485.0 | 373.08 | 204.64 | +82.31% | - | - |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 3 | 16896 | 102 | 47.9 | 36.85 | 24.92 | +47.84% | - | - |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 3 | 131584 | 34 | 29.7 | 22.85 | 19.16 | +19.24% | - | - |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 8192 | 8192 | 2 | 403.7 | 310.54 | 296.42 | +4.76% | 414.35 | +39.79% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 8192 | 122880 | 2 | 475.0 | 365.38 | 315.41 | +15.85% | - | - |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 3 | 16896 | 160 | 47.4 | 36.46 | 29.04 | +25.57% | - | - |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 3 | 131584 | 78 | 36.03 | 27.72 | 25.24 | +9.80% | - | - |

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

按 96 GiB HBM、4 TiB/s（约 4.398 TB/s）的配置计算，Q4 D/16384 的 GMM1+GMM2 冷读参考从 112.32 µs 调整到 102.16 µs，实测仍为 104.71 µs。带宽单位修正可以解释原表的超峰值现象，单凭这组时长无法推断 L2 命中率。

历史表按累计时长和平均层数计算。GDN、QSA、IndexScore 和 HC 还包含向量计算、数据重排或融合开销，表中比例只适合比较趋势。

---

## 4. 同并发 5 点梯形积分 vs 中点校准核查

| 用例 | 全局并发 | 卡数 | eff_acc | 425T step (ms) | ×1.30 step (ms) | ×1.30 TPS/卡 | 486T 中点 (ms) | 486T 5 点均值 (ms) | 偏差 | 极限 TPOT (ms) | 极限 TPS/卡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_C8_D1_b102 | 102 | 1 | 2.561 | 47.9 | 36.85 | 7089.5 | 24.54 | 24.54 | +0.000% | 9.58 | 10643.7 |
| Q4_C8_D2_b34 | 34 | 1 | 2.494 | 29.7 | 22.85 | 3711.6 | 19.23 | 19.23 | +0.000% | 7.71 | 4409.9 |
| Q38_C8_D1_b160_TP2DP2 | 160 | 4 | 2.413 | 47.4 | 36.46 | 2647.2 | 29.04 | 29.04 | +0.000% | 12.03 | 3324.0 |
| Q38_C8_D2_b78_TP2DP2 | 78 | 4 | 2.247 | 36.03 | 27.72 | 1580.9 | 25.24 | 25.24 | +0.000% | 11.23 | 1735.9 |
| Q38_C8_D2_b84_TP2DP2 | 84 | 4 | 2.247 | - | - | - | 25.65 | 25.65 | +0.000% | 11.42 | 1839.5 |

---

## 5. Qwen4-35B-A3B 486T 32C 极限性能全表（TP1/DP1/EP1）

### 5.1 Prefill（`chunk=8192`，含 BF16 `_restore_pages`、+1 MTP 层；P3 纯设备本地 HBM 命中，可选 Host 加载见备注与第 8 节）

| 配方 | 场景 | 权重 (GB) | 设备 TTFT (ms) | SLA (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson p99 (ms) | 备注/可选 Host 加载 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| C8_std | P1 | 20.36 | 357.17 | 2000.0 | 45872.0 | 45872.0 | 26006.3 | 2.794 | 2.51 | 41123.1 | 5940.6 | chunks=2 |
| C8_std | P2 | 20.36 | 2991.33 | 15000.0 | 43817.2 | 43817.2 | 21957.9 | 0.334 | 0.295 | 38729.4 | 45219.6 | chunks=16 |
| C8_std | P3 | 20.36 | 343.84 | 7000.0 | 38119.7 | 381202.9 | - | 2.903 | 2.853 | 37390.4 | 11599.1 | chunks=2;aligned_hit=116736;opt_host_kv_load_ms=17.58 |
| C8_prof | P1 | 21.29 | 392.41 | 2000.0 | 41752.6 | 41752.6 | 26006.3 | 2.543 | 2.258 | 36995.4 | 6014.3 | chunks=2 |
| C8_prof | P2 | 21.29 | 3273.25 | 15000.0 | 40043.4 | 40043.4 | 21957.9 | 0.305 | 0.266 | 34852.5 | 45334.6 | chunks=16 |
| C8_prof | P3 | 21.29 | 374.57 | 7000.0 | 34991.7 | 349922.4 | - | 2.664 | 2.599 | 34068.9 | 12558.7 | chunks=2;aligned_hit=116736;opt_host_kv_load_ms=17.58 |
| C4_std | P1 | 20.36 | 333.52 | 2000.0 | 49124.2 | 49124.2 | - | 2.992 | 2.709 | 44389.1 | 5916.7 | chunks=2 |
| C4_std | P2 | 20.36 | 2800.7 | 15000.0 | 46799.8 | 46799.8 | - | 0.356 | 0.318 | 41723.0 | 44843.3 | chunks=16 |
| C4_std | P3 | 20.36 | 323.19 | 7000.0 | 40555.4 | 405560.3 | - | 3.088 | 3.05 | 39970.9 | 10902.5 | chunks=2;aligned_hit=116736;opt_host_kv_load_ms=10.24 |

### 5.2 Decode（`TPOT < 20 ms`）

| 配方 | 场景 | 档位 | Mem Util | 模式 | eff_acc | 并发 b | KV Blocks | Block Size | Step (ms) | TPOT (ms) | 极限 TPS/卡 | ×1.30 TPS/卡 |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 4250 | 1152 | 27.5 | 10.74 | 11920.0 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 4250 | 1152 | 28.97 | 11.31 | 12465.2 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 336 | 4250 | 1152 | 50.99 | 19.91 | 16875.4 | - |
| C8_std | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 4614 | 1152 | 27.5 | 10.74 | 11920.0 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 4614 | 1152 | 30.32 | 11.84 | 12921.6 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 336 | 4614 | 1152 | 50.99 | 19.91 | 16875.4 | - |
| C8_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 4250 | 1152 | 19.98 | 19.98 | 6006.7 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 4250 | 1152 | 19.98 | 19.98 | 6006.7 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4250 | 1152 | 19.98 | 19.98 | 6006.7 | - |
| C8_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 120 | 4614 | 1152 | 19.98 | 19.98 | 6006.7 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 4614 | 1152 | 19.98 | 19.98 | 6006.7 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4614 | 1152 | 19.98 | 19.98 | 6006.7 | - |
| C8_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4250 | 1152 | 31.41 | 11.22 | 11411.3 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 141 | 4250 | 1152 | 33.23 | 11.87 | 11880.8 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 296 | 4250 | 1152 | 54.96 | 19.63 | 15079.3 | - |
| C8_std | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 4614 | 1152 | 31.41 | 11.22 | 11411.3 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 153 | 4614 | 1152 | 34.91 | 12.47 | 12270.6 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 296 | 4614 | 1152 | 54.96 | 19.63 | 15079.3 | - |
| C8_std | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.02 | 7.62 | 4197.0 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.02 | 7.62 | 4197.0 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 220 | 4250 | 1152 | 49.23 | 19.74 | 11144.1 | - |
| C8_std | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.43 | 7.79 | 4493.2 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.43 | 7.79 | 4493.2 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 220 | 4614 | 1152 | 49.23 | 19.74 | 11144.1 | - |
| C8_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.74 | 15.74 | 2033.6 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.74 | 15.74 | 2033.6 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 4250 | 1152 | 19.95 | 19.95 | 4211.2 | - |
| C8_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 15.98 | 15.98 | 2190.4 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 15.98 | 15.98 | 2190.4 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 4614 | 1152 | 19.95 | 19.95 | 4211.2 | - |
| C8_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 20.81 | 7.43 | 4305.1 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 20.81 | 7.43 | 4305.1 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 204 | 4250 | 1152 | 55.74 | 19.91 | 10247.8 | - |
| C8_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.39 | 7.64 | 4581.2 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.39 | 7.64 | 4581.2 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 204 | 4614 | 1152 | 55.74 | 19.91 | 10247.8 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 4250 | 1152 | 27.96 | 10.92 | 11724.0 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 4250 | 1152 | 29.52 | 11.52 | 12234.3 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 4250 | 1152 | 50.93 | 19.89 | 16091.9 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP2_real | 2.561 | 128 | 4614 | 1152 | 27.96 | 10.92 | 11724.0 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 4614 | 1152 | 30.95 | 12.09 | 12659.8 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 4614 | 1152 | 50.93 | 19.89 | 16091.9 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 4250 | 1152 | 19.86 | 19.86 | 6043.7 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 4250 | 1152 | 19.86 | 19.86 | 6043.7 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4250 | 1152 | 19.86 | 19.86 | 6043.7 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP0 | 1.0 | 120 | 4614 | 1152 | 19.86 | 19.86 | 6043.7 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 4614 | 1152 | 19.86 | 19.86 | 6043.7 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4614 | 1152 | 19.86 | 19.86 | 6043.7 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4250 | 1152 | 32.16 | 11.48 | 11145.7 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 141 | 4250 | 1152 | 34.1 | 12.18 | 11579.2 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 280 | 4250 | 1152 | 54.84 | 19.58 | 14297.1 | - |
| C8_prof | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 4614 | 1152 | 32.16 | 11.48 | 11145.7 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 153 | 4614 | 1152 | 35.89 | 12.82 | 11937.8 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 280 | 4614 | 1152 | 54.84 | 19.58 | 14297.1 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 18.89 | 7.57 | 4225.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 18.89 | 7.57 | 4225.3 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 4250 | 1152 | 49.62 | 19.9 | 10855.5 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.3 | 7.74 | 4523.6 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.3 | 7.74 | 4523.6 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 4614 | 1152 | 49.62 | 19.9 | 10855.5 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.63 | 15.63 | 2047.0 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.63 | 15.63 | 2047.0 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 4250 | 1152 | 19.83 | 19.83 | 4235.3 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 15.88 | 15.88 | 2204.7 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 15.88 | 15.88 | 2204.7 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 4614 | 1152 | 19.83 | 19.83 | 4235.3 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 20.7 | 7.39 | 4327.7 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 20.7 | 7.39 | 4327.7 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4250 | 1152 | 55.44 | 19.8 | 9898.8 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.31 | 7.61 | 4599.0 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.31 | 7.61 | 4599.0 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4614 | 1152 | 55.44 | 19.8 | 9898.8 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_real | 2.395 | 128 | 4056 | 2304 | 27.19 | 11.35 | 11273.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_real | 2.395 | 184 | 4056 | 2304 | 33.38 | 13.94 | 13201.4 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 312 | 4056 | 2304 | 47.52 | 19.84 | 15723.6 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_real | 2.395 | 128 | 4403 | 2304 | 27.19 | 11.35 | 11273.1 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_real | 2.395 | 200 | 4403 | 2304 | 35.15 | 14.68 | 13627.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 312 | 4403 | 2304 | 47.52 | 19.84 | 15723.6 | - |
| C4_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 124 | 4056 | 2304 | 19.81 | 19.81 | 6259.5 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 124 | 4056 | 2304 | 19.81 | 19.81 | 6259.5 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 124 | 4056 | 2304 | 19.81 | 19.81 | 6259.5 | - |
| C4_std | D1 | cap128 | 0.95 | MTP0 | 1.0 | 124 | 4403 | 2304 | 19.81 | 19.81 | 6259.5 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 124 | 4403 | 2304 | 19.81 | 19.81 | 6259.5 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 124 | 4403 | 2304 | 19.81 | 19.81 | 6259.5 | - |
| C4_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4056 | 2304 | 31.18 | 11.14 | 11494.4 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 184 | 4056 | 2304 | 38.93 | 13.9 | 13234.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 304 | 4056 | 2304 | 55.54 | 19.83 | 15327.0 | - |
| C4_std | D1 | cap128 | 0.95 | MTP3_ref | 2.8 | 128 | 4403 | 2304 | 31.18 | 11.14 | 11494.4 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 200 | 4403 | 2304 | 41.14 | 14.69 | 13610.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 304 | 4403 | 2304 | 55.54 | 19.83 | 15327.0 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 128 | 4056 | 2304 | 27.19 | 10.88 | 11767.3 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 184 | 4056 | 2304 | 33.38 | 13.35 | 13780.2 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 328 | 4056 | 2304 | 49.29 | 19.72 | 16635.8 | - |
| C4_std | D1 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 128 | 4403 | 2304 | 27.19 | 10.88 | 11767.3 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 200 | 4403 | 2304 | 35.15 | 14.06 | 14225.2 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 328 | 4403 | 2304 | 49.29 | 19.72 | 16635.8 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_real | 2.395 | 56 | 4056 | 2304 | 22.53 | 9.41 | 5953.6 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_real | 2.395 | 56 | 4056 | 2304 | 22.53 | 9.41 | 5953.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 212 | 4056 | 2304 | 47.64 | 19.89 | 10657.5 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_real | 2.395 | 61 | 4403 | 2304 | 23.3 | 9.73 | 6269.8 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_real | 2.395 | 61 | 4403 | 2304 | 23.3 | 9.73 | 6269.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 212 | 4403 | 2304 | 47.64 | 19.89 | 10657.5 | - |
| C4_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 56 | 4056 | 2304 | 17.66 | 17.66 | 3170.4 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 56 | 4056 | 2304 | 17.66 | 17.66 | 3170.4 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 4056 | 2304 | 19.92 | 19.92 | 4216.2 | - |
| C4_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 61 | 4403 | 2304 | 18.07 | 18.07 | 3376.3 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 61 | 4403 | 2304 | 18.07 | 18.07 | 3376.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 84 | 4403 | 2304 | 19.92 | 19.92 | 4216.2 | - |
| C4_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 56 | 4056 | 2304 | 25.42 | 9.08 | 6167.8 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 56 | 4056 | 2304 | 25.42 | 9.08 | 6167.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 204 | 4056 | 2304 | 55.37 | 19.78 | 10315.5 | - |
| C4_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 61 | 4403 | 2304 | 26.41 | 9.43 | 6466.6 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 61 | 4403 | 2304 | 26.41 | 9.43 | 6466.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 204 | 4403 | 2304 | 55.37 | 19.78 | 10315.5 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 56 | 4056 | 2304 | 22.53 | 9.01 | 6214.6 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 56 | 4056 | 2304 | 22.53 | 9.01 | 6214.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 224 | 4056 | 2304 | 49.6 | 19.84 | 11290.4 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 61 | 4403 | 2304 | 23.3 | 9.32 | 6544.7 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 61 | 4403 | 2304 | 23.3 | 9.32 | 6544.7 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 224 | 4403 | 2304 | 49.6 | 19.84 | 11290.4 | - |

---

## 6. Qwen3.8-Flash-Next 4 卡全拓扑极限扫描

### 6.1 Prefill 全拓扑（默认 `0%` 通信重叠 + BF16 `_restore_pages`，对齐 32C 实测特征）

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

### 6.2 Decode 全拓扑对照（`MTP2_real` 与 `MTP3_ref (eff_acc=3.1)`）

| 配方 | 拓扑 | 场景 | 档位 | Mem Util | 模式 | 全局并发 b | Step (ms) | TPOT (ms) | TPS/卡 | 4 卡总 TPS | ×1.30 TPS/卡 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 324 | 33.64 | 13.94 | 5810.0 | 23239.8 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 576 | 47.75 | 19.79 | 7277.4 | 29109.5 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 356 | 35.66 | 14.78 | 6021.9 | 24087.4 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 576 | 47.75 | 19.79 | 7277.4 | 29109.5 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 324 | 39.09 | 12.61 | 6424.4 | 25697.6 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 640 | 61.05 | 19.69 | 8124.9 | 32499.5 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 356 | 41.04 | 13.24 | 6722.4 | 26889.4 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 640 | 61.05 | 19.69 | 8124.9 | 32499.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 84 | 23.27 | 10.36 | 2028.0 | 8112.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 392 | 44.63 | 19.86 | 4934.3 | 19737.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 92 | 23.71 | 10.55 | 2179.4 | 8717.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 392 | 44.63 | 19.86 | 4934.3 | 19737.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 84 | 25.14 | 8.11 | 2589.2 | 10356.9 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 480 | 61.24 | 19.76 | 6074.4 | 24297.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 92 | 25.68 | 8.28 | 2776.2 | 11105.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 480 | 61.24 | 19.76 | 6074.4 | 24297.5 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 308 | 40.53 | 16.8 | 4584.6 | 18338.2 | 2647.2 |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 400 | 47.64 | 19.74 | 5064.7 | 20258.7 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 336 | 42.58 | 17.65 | 4760.3 | 19041.3 | 2647.2 |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 400 | 47.64 | 19.74 | 5064.7 | 20258.7 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 304 | 47.46 | 15.31 | 4964.0 | 19856.0 | - |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 432 | 60.7 | 19.58 | 5515.7 | 22062.9 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 336 | 50.85 | 16.4 | 5120.9 | 20483.6 | - |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 432 | 60.7 | 19.58 | 5515.7 | 22062.9 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 84 | 25.65 | 11.42 | 1839.5 | 7358.0 | 1580.9 |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 264 | 44.16 | 19.65 | 3358.4 | 13433.7 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 92 | 26.4 | 11.75 | 1957.6 | 7830.6 | 1580.9 |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 264 | 44.16 | 19.65 | 3358.4 | 13433.7 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 84 | 28.35 | 9.14 | 2296.5 | 9185.8 | - |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 320 | 60.3 | 19.45 | 4112.5 | 16449.8 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 92 | 29.32 | 9.46 | 2431.8 | 9727.0 | - |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 320 | 60.3 | 19.45 | 4112.5 | 16449.8 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 221 | 39.82 | 16.5 | 3347.8 | 13391.1 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 304 | 48.04 | 19.91 | 3817.1 | 15268.2 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 240 | 41.44 | 17.17 | 3494.1 | 13976.6 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 304 | 48.04 | 19.91 | 3817.1 | 15268.2 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 221 | 46.64 | 15.04 | 3672.7 | 14690.6 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 320 | 59.81 | 19.29 | 4146.3 | 16585.2 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 240 | 48.97 | 15.8 | 3798.3 | 15193.2 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 320 | 59.81 | 19.29 | 4146.3 | 16585.2 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 46 | 23.25 | 10.35 | 1111.2 | 4444.8 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 192 | 44.8 | 19.94 | 2407.4 | 9629.6 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 50 | 23.85 | 10.62 | 1177.5 | 4710.0 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 192 | 44.8 | 19.94 | 2407.4 | 9629.6 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 46 | 25.59 | 8.26 | 1392.9 | 5571.6 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 240 | 61.92 | 19.98 | 3003.7 | 12014.8 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 50 | 26.37 | 8.51 | 1469.7 | 5878.6 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 240 | 61.92 | 19.98 | 3003.7 | 12014.8 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 464 | 40.99 | 16.99 | 6829.1 | 27316.4 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 592 | 48.16 | 19.96 | 7414.6 | 29658.6 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 504 | 43.41 | 17.99 | 7003.6 | 28014.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 592 | 48.16 | 19.96 | 7414.6 | 29658.6 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 464 | 48.42 | 15.62 | 7427.3 | 29709.2 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 640 | 60.51 | 19.52 | 8197.4 | 32789.4 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 504 | 50.87 | 16.41 | 7678.5 | 30713.9 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 640 | 60.51 | 19.52 | 8197.4 | 32789.4 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 164 | 28.15 | 12.53 | 3272.6 | 13090.6 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 400 | 44.93 | 20.0 | 5000.7 | 20003.0 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 180 | 29.15 | 12.97 | 3468.7 | 13874.8 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 400 | 44.93 | 20.0 | 5000.7 | 20003.0 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 164 | 31.99 | 10.32 | 3973.1 | 15892.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 480 | 60.83 | 19.62 | 6115.2 | 24461.0 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 180 | 33.27 | 10.73 | 4192.5 | 16770.1 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 480 | 60.83 | 19.62 | 6115.2 | 24461.0 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 400 | 47.4 | 19.64 | 5090.7 | 20362.9 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 400 | 47.4 | 19.64 | 5090.7 | 20362.9 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 400 | 47.4 | 19.64 | 5090.7 | 20362.9 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 400 | 47.4 | 19.64 | 5090.7 | 20362.9 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 422 | 59.42 | 19.17 | 5503.9 | 22015.7 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 448 | 61.79 | 19.93 | 5618.7 | 22474.6 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 448 | 61.79 | 19.93 | 5618.7 | 22474.6 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 448 | 61.79 | 19.93 | 5618.7 | 22474.6 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 156 | 32.97 | 14.67 | 2658.3 | 10633.4 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 44.85 | 19.96 | 3407.0 | 13628.0 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 172 | 34.51 | 15.36 | 2799.5 | 11198.1 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 44.85 | 19.96 | 3407.0 | 13628.0 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 156 | 38.13 | 12.3 | 3170.8 | 12683.3 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 320 | 60.03 | 19.36 | 4131.3 | 16525.1 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 172 | 40.09 | 12.93 | 3324.8 | 13299.3 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 320 | 60.03 | 19.36 | 4131.3 | 16525.1 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 312 | 48.12 | 19.94 | 3911.2 | 15644.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 312 | 48.12 | 19.94 | 3911.2 | 15644.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP2_real | 312 | 48.12 | 19.94 | 3911.2 | 15644.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 312 | 48.12 | 19.94 | 3911.2 | 15644.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 342 | 61.98 | 19.99 | 4276.5 | 17105.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 342 | 61.98 | 19.99 | 4276.5 | 17105.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.95 | MTP3_ref | 342 | 61.98 | 19.99 | 4276.5 | 17105.9 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 342 | 61.98 | 19.99 | 4276.5 | 17105.9 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 90 | 30.13 | 13.41 | 1678.2 | 6712.7 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 192 | 44.69 | 19.89 | 2413.2 | 9652.7 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 98 | 31.24 | 13.9 | 1762.4 | 7049.7 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 192 | 44.69 | 19.89 | 2413.2 | 9652.7 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 90 | 33.81 | 10.91 | 2062.7 | 8251.0 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 240 | 61.72 | 19.91 | 3013.4 | 12053.5 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 98 | 35.23 | 11.36 | 2156.0 | 8624.0 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 240 | 61.72 | 19.91 | 3013.4 | 12053.5 | - |

---

## 7. P/D 分离配比寻优与极限态算子分桶拆解

### 7.1 P/D 联合配比核心结果（`u=0.90` / `unconstrained` 摘要，全部 153 行见 [data/joint_pd_summary.csv](data/joint_pd_summary.csv)）

| 模型 | 配方 | 负载 | D 档位 | 拓扑模式 | P / D 拓扑 | D 模式 | 1P1D 新算输入/卡 | 1P1D 输出/卡 | 最优整数比 | 最优输出/卡 | 连续上限输出/卡 | 连续上限 QPS/卡 |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Qwen4 | C8_std | 16K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22936.0 | 1433.5 | 4P:1D | 2293.6 | 2311.1 | 2.257 |
| Qwen4 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22936.0 | 1433.5 | 4P:1D | 2293.6 | 2330.9 | 2.2763 |
| Qwen4 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22936.0 | 1433.5 | 6P:1D | 2410.8 | 2450.7 | 2.3932 |
| Qwen4 | C8_std | 128K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21908.6 | 171.2 | 12P:1D | 316.0 | 316.5 | 0.3091 |
| Qwen4 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21908.6 | 171.2 | 12P:1D | 316.0 | 316.5 | 0.3091 |
| Qwen4 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21908.6 | 171.2 | 32P:1D | 331.9 | 332.1 | 0.3243 |
| Qwen4 | C8_std | 128K+1K(hit90%) | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 19059.8 | 1489.1 | 7P:5D | 1737.3 | 1742.0 | 1.7012 |
| Qwen4 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 19059.8 | 1489.1 | 7P:5D | 1737.3 | 1742.0 | 1.7012 |
| Qwen4 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 19059.8 | 1489.1 | 26P:7D | 2346.4 | 2350.1 | 2.295 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9682.6 | 605.2 | 9P:2D | 990.3 | 1001.7 | 0.9782 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9682.6 | 605.2 | 6P:1D | 1037.4 | 1037.7 | 1.0134 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9682.6 | 605.2 | 5P:1D | 1008.6 | 1018.5 | 0.9946 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9682.6 | 605.2 | 6P:1D | 1037.4 | 1053.4 | 1.0287 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9455.4 | 73.9 | 27P:2D | 137.6 | 137.7 | 0.1345 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9455.4 | 73.9 | 33P:1D | 143.4 | 143.4 | 0.1401 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9455.4 | 73.9 | 17P:1D | 139.5 | 139.8 | 0.1365 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9455.4 | 73.9 | 35P:1D | 143.6 | 144.2 | 0.1409 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8421.0 | 657.9 | 20P:13D | 797.5 | 798.0 | 0.7793 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8421.0 | 657.9 | 15P:4D | 1038.8 | 1038.8 | 1.0145 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8421.0 | 657.9 | 23P:12D | 864.7 | 872.4 | 0.852 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8421.0 | 657.9 | 23P:5D | 1080.8 | 1081.5 | 1.0562 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6883.2 | 430.2 | 5P:1D | 717.0 | 724.4 | 0.7075 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6883.2 | 430.2 | 6P:1D | 723.5 | 735.5 | 0.7182 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6883.2 | 430.2 | 5P:1D | 717.0 | 733.3 | 0.7161 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6883.2 | 430.2 | 6P:1D | 737.5 | 744.3 | 0.7269 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6671.6 | 52.1 | 17P:1D | 98.5 | 98.7 | 0.0963 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6671.6 | 52.1 | 32P:1D | 101.1 | 101.1 | 0.0987 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6671.6 | 52.1 | 22P:1D | 99.7 | 99.7 | 0.0974 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6671.6 | 52.1 | 35P:1D | 101.3 | 101.7 | 0.0993 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5887.1 | 459.9 | 2P:1D | 613.2 | 613.2 | 0.5989 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5887.1 | 459.9 | 18P:5D | 719.9 | 722.1 | 0.7052 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5887.1 | 459.9 | 5P:2D | 656.1 | 656.8 | 0.6414 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5887.1 | 459.9 | 22P:5D | 749.5 | 751.7 | 0.7341 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6883.2 | 430.2 | 6P:1D | 737.5 | 749.4 | 0.7319 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6883.2 | 430.2 | 8P:1D | 764.8 | 769.4 | 0.7514 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6883.2 | 430.2 | 7P:1D | 752.9 | 758.8 | 0.741 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6883.2 | 430.2 | 9P:1D | 774.4 | 778.0 | 0.7598 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6671.6 | 52.1 | 19P:1D | 99.0 | 99.1 | 0.0968 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6671.6 | 52.1 | 35P:1D | 101.3 | 102.1 | 0.0997 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6671.6 | 52.1 | 24P:1D | 100.1 | 100.2 | 0.0979 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6671.6 | 52.1 | 35P:1D | 101.3 | 102.5 | 0.1001 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5887.1 | 459.9 | 11P:5D | 632.4 | 632.8 | 0.618 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5887.1 | 459.9 | 16P:3D | 774.6 | 775.3 | 0.7572 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5887.1 | 459.9 | 14P:5D | 677.8 | 678.7 | 0.6628 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5887.1 | 459.9 | 13P:2D | 797.2 | 798.9 | 0.7802 |
| Qwen4 | C4_std | 16K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 24562.1 | 1535.1 | 7P:2D | 2388.0 | 2413.1 | 2.3565 |
| Qwen4 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 24562.1 | 1535.1 | 4P:1D | 2456.2 | 2490.9 | 2.4326 |
| Qwen4 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 24562.1 | 1535.1 | 5P:1D | 2558.6 | 2568.7 | 2.5085 |
| Qwen4 | C4_std | 128K+1K | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 23399.9 | 182.8 | 16P:1D | 344.1 | 344.5 | 0.3364 |
| Qwen4 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 23399.9 | 182.8 | 16P:1D | 344.1 | 344.5 | 0.3364 |
| Qwen4 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 23399.9 | 182.8 | 29P:1D | 353.4 | 353.5 | 0.3452 |
| Qwen4 | C4_std | 128K+1K(hit90%) | cap128 | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20277.7 | 1584.2 | 15P:8D | 2066.4 | 2067.9 | 2.0195 |
| Qwen4 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20277.7 | 1584.2 | 15P:8D | 2066.4 | 2067.9 | 2.0195 |
| Qwen4 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20277.7 | 1584.2 | 10P:3D | 2437.3 | 2442.3 | 2.3851 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10416.8 | 651.0 | 5P:1D | 1085.1 | 1093.6 | 1.068 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10416.8 | 651.0 | 5P:1D | 1085.1 | 1107.6 | 1.0816 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10416.8 | 651.0 | 5P:1D | 1085.1 | 1107.9 | 1.0819 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10416.8 | 651.0 | 6P:1D | 1116.1 | 1123.6 | 1.0973 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10157.0 | 79.4 | 20P:1D | 151.1 | 151.4 | 0.1478 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10157.0 | 79.4 | 31P:1D | 153.7 | 153.8 | 0.1502 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10157.0 | 79.4 | 25P:1D | 152.6 | 152.6 | 0.149 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10157.0 | 79.4 | 35P:1D | 154.3 | 154.7 | 0.1511 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9031.9 | 705.6 | 23P:10D | 983.6 | 986.0 | 0.9629 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9031.9 | 705.6 | 7P:2D | 1097.6 | 1100.6 | 1.0748 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9031.9 | 705.6 | 14P:5D | 1039.9 | 1041.4 | 1.017 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9031.9 | 705.6 | 13P:3D | 1146.6 | 1146.6 | 1.1198 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7236.1 | 452.3 | 5P:1D | 753.8 | 768.0 | 0.75 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7236.1 | 452.3 | 5P:1D | 753.8 | 768.0 | 0.75 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7236.1 | 452.3 | 6P:1D | 775.3 | 776.8 | 0.7586 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7236.1 | 452.3 | 6P:1D | 775.3 | 779.1 | 0.7608 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7003.9 | 54.7 | 24P:1D | 105.1 | 105.1 | 0.1026 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7003.9 | 54.7 | 31P:1D | 106.0 | 106.0 | 0.1035 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7003.9 | 54.7 | 29P:1D | 105.7 | 105.8 | 0.1033 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7003.9 | 54.7 | 35P:1D | 106.4 | 106.6 | 0.1041 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6166.8 | 481.8 | 11P:4D | 706.6 | 707.2 | 0.6906 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6166.8 | 481.8 | 7P:2D | 749.4 | 751.1 | 0.7335 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6166.8 | 481.8 | 23P:7D | 738.7 | 739.0 | 0.7217 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6166.8 | 481.8 | 17P:4D | 780.0 | 781.3 | 0.763 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7236.1 | 452.3 | 7P:1D | 791.4 | 798.7 | 0.78 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7236.1 | 452.3 | 8P:1D | 804.0 | 806.2 | 0.7873 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7236.1 | 452.3 | 8P:1D | 804.0 | 806.3 | 0.7874 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7236.1 | 452.3 | 9P:1D | 814.1 | 814.6 | 0.7955 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7003.9 | 54.7 | 29P:1D | 105.8 | 105.9 | 0.1034 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7003.9 | 54.7 | 35P:1D | 106.4 | 107.1 | 0.1046 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7003.9 | 54.7 | 35P:1D | 106.4 | 106.5 | 0.104 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7003.9 | 54.7 | 35P:1D | 106.4 | 107.5 | 0.105 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6166.8 | 481.8 | 17P:5D | 743.8 | 744.4 | 0.727 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6166.8 | 481.8 | 26P:5D | 806.6 | 807.9 | 0.789 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6166.8 | 481.8 | 29P:7D | 772.5 | 775.5 | 0.7573 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6166.8 | 481.8 | 19P:3D | 832.2 | 832.4 | 0.8129 |

### 7.2 极限态主要算子耗时分桶（Top-5）

| 模型 | 配方 | 场景 | 拓扑/并发 | 总耗时 (ms) | Top-5 算子分桶占比 |
| --- | --- | --- | --- | ---: | --- |
| Qwen4 | C8_std | P1 | TP1/DP1/EP1 | 357.17 | LINEAR=32.91%, HC=14.84%, MOE_GMM=12.23%, OTHER=11.24%, GDN_CHUNK=9.78% |
| Qwen4 | C8_std | P2 | TP1/DP1/EP1 | 2991.33 | LINEAR=31.44%, HC=14.18%, MOE_GMM=11.68%, OTHER=10.74%, GDN_CHUNK=9.35% |
| Qwen4 | C8_std | P3 | TP1/DP1/EP1 | 343.84 | LINEAR=30.17%, HC=13.52%, MOE_GMM=11.14%, OTHER=10.37%, GDN_CHUNK=8.99% |
| Qwen4 | C8_std | D1 | TP1/DP1/EP1 (b=128) (b=128) | 27.5 | LINEAR=28.54%, MOE_GMM=21.07%, GDN_REC=17.58%, OTHER=13.05%, HC=5.94% |
| Qwen4 | C8_std | D2 | TP1/DP1/EP1 (b=35) (b=35) | 19.43 | MOE_GMM=28.82%, LINEAR=27.09%, OTHER=14.27%, GDN_REC=7.37%, QSA_IDX=6.94% |
| Qwen4 | C4_std | P1 | TP1/DP1/EP1 | 333.52 | LINEAR=34.45%, HC=15.90%, OTHER=12.04%, GDN_CHUNK=10.47%, MOE_ROUTE_Q=8.55% |
| Qwen4 | C4_std | P2 | TP1/DP1/EP1 | 2800.7 | LINEAR=32.82%, HC=15.14%, OTHER=11.47%, GDN_CHUNK=9.98%, MOE_ROUTE_Q=8.15% |
| Qwen4 | C4_std | P3 | TP1/DP1/EP1 | 323.19 | LINEAR=31.38%, HC=14.38%, OTHER=11.04%, GDN_CHUNK=9.57%, QSA_IDX=8.18% |
| Qwen4 | C4_std | D1 | TP1/DP1/EP1 (b=128) (b=128) | 27.19 | LINEAR=28.64%, MOE_GMM=21.10%, GDN_REC=17.78%, OTHER=13.20%, HC=6.00% |
| Qwen4 | C4_std | D2 | TP1/DP1/EP1 (b=61) (b=61) | 23.3 | LINEAR=24.92%, MOE_GMM=24.15%, OTHER=12.87%, GDN_REC=10.23%, QSA_IDX=9.75% |
| Qwen3.8 | C8_std | P1 | TP1/DP4/EP4 | 846.05 | LINEAR=27.11%, COMM_EP=23.70%, MOE_GMM=12.04%, HC=9.32%, GDN_CHUNK=7.24% |
| Qwen3.8 | C8_std | P2 | TP1/DP4/EP4 | 6931.05 | LINEAR=26.47%, COMM_EP=23.14%, MOE_GMM=11.75%, HC=9.10%, GDN_CHUNK=7.07% |
| Qwen3.8 | C8_std | P3 | TP1/DP4/EP4 | 778.23 | LINEAR=25.92%, COMM_EP=22.58%, MOE_GMM=11.47%, HC=8.88%, GDN_CHUNK=6.95% |
| Qwen3.8 | C8_std | D1 | TP1/DP4/EP4 (b=324) (b=324) | 33.64 | LINEAR=26.90%, MOE_GMM=16.58%, GDN_REC=16.40%, COMM_EP=12.36%, OTHER=11.27% |
| Qwen3.8 | C8_std | D2 | TP1/DP4/EP4 (b=84) (b=84) | 23.27 | LINEAR=29.36%, MOE_GMM=23.07%, OTHER=13.25%, COMM_EP=9.02%, GDN_REC=6.72% |
| Qwen3.8 | C8_std | P1 | TP2/DP2/EP4 | 595.07 | LINEAR=25.64%, COMM_EP=17.04%, HC=13.25%, COMM_TP=10.23%, OTHER=8.93% |
| Qwen3.8 | C8_std | P2 | TP2/DP2/EP4 | 4911.52 | LINEAR=24.85%, COMM_EP=16.52%, HC=12.84%, COMM_TP=9.91%, OTHER=8.66% |
| Qwen3.8 | C8_std | P3 | TP2/DP2/EP4 | 556.59 | LINEAR=24.17%, COMM_EP=15.99%, HC=12.41%, COMM_TP=9.60%, OTHER=8.47% |
| Qwen3.8 | C8_std | D1 | TP2/DP2/EP4 (b=308) (b=308) | 40.53 | LINEAR=23.79%, MOE_GMM=13.75%, GDN_REC=12.96%, COMM_TP=11.06%, OTHER=10.94% |
| Qwen3.8 | C8_std | D2 | TP2/DP2/EP4 (b=84) (b=84) | 25.65 | LINEAR=23.24%, MOE_GMM=20.92%, OTHER=12.76%, COMM_EP=8.18%, QSA_IDX=7.26% |
| Qwen3.8 | C4_std | P1 | TP1/DP4/EP4 | 786.43 | LINEAR=28.53%, COMM_EP=25.49%, HC=10.02%, GDN_CHUNK=7.79%, OTHER=7.67% |
| Qwen3.8 | C4_std | P2 | TP1/DP4/EP4 | 6452.32 | LINEAR=27.82%, COMM_EP=24.86%, HC=9.77%, GDN_CHUNK=7.60%, OTHER=7.47% |
| Qwen3.8 | C4_std | P3 | TP1/DP4/EP4 | 725.59 | LINEAR=27.21%, COMM_EP=24.22%, HC=9.52%, GDN_CHUNK=7.45%, OTHER=7.36% |
| Qwen3.8 | C4_std | D1 | TP1/DP4/EP4 (b=464) (b=464) | 40.99 | LINEAR=26.31%, GDN_REC=19.09%, MOE_GMM=13.70%, COMM_EP=13.33%, OTHER=10.26% |
| Qwen3.8 | C4_std | D2 | TP1/DP4/EP4 (b=164) (b=164) | 28.15 | LINEAR=25.09%, MOE_GMM=19.18%, OTHER=11.79%, GDN_REC=10.24%, COMM_EP=9.90% |
| Qwen3.8 | C4_std | P1 | TP2/DP2/EP4 | 566.05 | LINEAR=26.51%, COMM_EP=17.92%, HC=13.93%, COMM_TP=10.75%, OTHER=9.39% |
| Qwen3.8 | C4_std | P2 | TP2/DP2/EP4 | 4678.51 | LINEAR=25.66%, COMM_EP=17.34%, HC=13.48%, COMM_TP=10.41%, OTHER=9.09% |
| Qwen3.8 | C4_std | P3 | TP2/DP2/EP4 | 531.35 | LINEAR=24.91%, COMM_EP=16.75%, HC=13.00%, COMM_TP=10.06%, OTHER=8.87% |
| Qwen3.8 | C4_std | D2 | TP2/DP2/EP4 (b=156) (b=156) | 32.97 | LINEAR=21.23%, MOE_GMM=16.37%, OTHER=11.06%, QSA_IDX=10.18%, COMM_EP=8.38% |

---

## 8. 服务同口径回放对照（Qwen4 TP1 & Qwen3.8 TP2/DP2/EP4，含独立 Host `PREFIX_KV_LOAD` 敏感性行）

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
