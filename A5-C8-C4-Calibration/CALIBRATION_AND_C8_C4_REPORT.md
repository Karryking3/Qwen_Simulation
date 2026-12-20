# Ascend A5 (`ATLAS_950_486T_96G`) 极限性能仿真与 425T 实测 Roofline 审计报告（C8 / C4）

## 1. 仿真口径与物理修复说明

- 源码同步：[`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120) `4930b138`（已完整同步上游 `Ascend/msmodeling` `fc4a8e40`、`08470f82` `HBM_TB_S = 4 TiB/s` 及 `#802` QSA Indexer 无条件 TP 复制）。零全局 `@register_op_estimator(..., override=True)` 效率补丁。
- **两项物理建模修复（消除 `Q38 P1` 反向偏差与 `P3` 零成本前缀命中）**：
  1. **Prefill BF16 `_restore_pages` + `P3` 1536 混合块对齐与 Host-link 前缀加载**：
     - 对齐 `08470f82` / `audit_486t.py`：Prefill `GenericBlockSparseAttention` 消费恢复后的 `2.0 B` BF16 页（Decode 仍直接读 MXFP8/MXFP4），且历史 `history = seq_len - q_len > 0` 时增加 `eff_qsa_layers` 层 `_restore_pages` HBM 读写开销。
     - `P3 (128K, 90% 命中)` 对齐 `1536` 混合块边界（命中 `116,736`，物理新算 `14,336` tokens = `8192 + 6144`），并按 `device.py` 官方 `ATLAS_950_486T_96G` 主机链路（`112 GB/s × 0.8 = 89.6 GB/s`）计入 `QSA KV + Indexer + GDN state` 加载开销（`PREFIX_KV_LOAD` 桶）。吞吐分母仍按 `13,107 / 131,072` 核算保证请求率恒等。
  2. **多卡 Prefill 量化 EP Dispatch 与 `50%` HCCS-AICore 通信-计算重叠**：
     - 对 `num_dev > 1` Prefill 按 `(act_b + 2.0) / 4.0` 修正量化 Dispatch 字节率（C8 `1.03125 B` / C4 `0.53125 B` + BF16 Combine），并计入 `50%` 双流通信-计算重叠（`TENSOR_CAST_PREFILL_COMM_OVERLAP` 可配置）。
     - `Q38_P1_c0` 由 `332.78 ms (-6.68%)` 修正至 **`275.97 ms (+12.53%)`**，全部 9/9 锚点均体现正向优化空间。
- 32 核抓包离线脱敏摘要待回传（见 [Issue #8](https://github.com/Karryking3/Qwen_Simulation/issues/8)）；`replay_486t.py P/D --nostack` 已验证可执行。

---

## 2. 三档关键锚点对照（425T 实测 → ×1.30 折算 → 486T 原生极限）

| 锚点 | 说明 | 拓扑 | q_len | seq_len | 并发 | 425T 实测 (ms) | ×1.30 折算 (ms) | 486T 原生极限 (ms) | 软件优化空间 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 8192 | 8192 | 1 | 405.0 | 311.54 | 207.54 | +50.11% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 8192 | 16384 | 1 | 414.0 | 318.46 | 209.73 | +51.84% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 8192 | 69632 | 1 | 485.0 | 373.08 | 217.08 | +71.86% |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 3 | 16896 | 102 | 47.9 | 36.85 | 25.57 | +44.10% |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 3 | 131584 | 34 | 29.7 | 22.85 | 19.49 | +17.23% |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 8192 | 8192 | 2 | 403.7 | 310.54 | 275.97 | +12.53% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 8192 | 122880 | 2 | 475.0 | 365.38 | 294.96 | +23.88% |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 3 | 16896 | 160 | 47.4 | 36.46 | 30.8 | +18.39% |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 3 | 131584 | 78 | 36.03 | 27.72 | 26.63 | +4.08% |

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

### 5.1 Prefill（`chunk=8192`，含 BF16 `_restore_pages`、+1 MTP 层；P3 含 `1536` 块对齐与 Host-link 加载）

| 配方 | 场景 | 权重 (GB) | 设备 TTFT (ms) | SLA (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson p99 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | P1 | 20.36 | 382.04 | 2000.0 | 42886.1 | 42886.1 | 26006.3 | 2.612 | 2.327 | 38126.3 | 5993.5 |
| C8_std | P2 | 20.36 | 3190.27 | 15000.0 | 41084.9 | 41084.9 | 21957.9 | 0.313 | 0.274 | 35922.2 | 45382.8 |
| C8_std | P3 | 20.36 | 383.22 | 7000.0 | 34202.4 | 342029.2 | - | 2.604 | 2.536 | 33238.5 | 12600.0 |
| C8_prof | P1 | 21.29 | 417.27 | 2000.0 | 39264.3 | 39264.3 | 26006.3 | 2.392 | 2.102 | 34446.1 | 6046.7 |
| C8_prof | P2 | 21.29 | 3472.19 | 15000.0 | 37749.1 | 37749.1 | 21957.9 | 0.287 | 0.248 | 32500.7 | 46227.5 |
| C8_prof | P3 | 21.29 | 413.96 | 7000.0 | 31662.8 | 316633.2 | - | 2.411 | 2.334 | 30587.3 | 13071.2 |
| C4_std | P1 | 20.36 | 358.39 | 2000.0 | 45715.7 | 45715.7 | - | 2.785 | 2.5 | 40965.4 | 5945.5 |
| C4_std | P2 | 20.36 | 2999.64 | 15000.0 | 43696.0 | 43696.0 | - | 0.333 | 0.295 | 38604.9 | 45223.8 |
| C4_std | P3 | 20.36 | 355.23 | 7000.0 | 36897.2 | 368977.2 | - | 2.809 | 2.753 | 36086.3 | 11983.4 |

### 5.2 Decode（`TPOT < 20 ms`）

| 配方 | 场景 | 档位 | Mem Util | 模式 | eff_acc | 并发 b | KV Blocks | Block Size | Step (ms) | TPOT (ms) | 极限 TPS/卡 | ×1.30 TPS/卡 |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 4250 | 1152 | 28.27 | 11.04 | 11595.9 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 4250 | 1152 | 29.8 | 11.64 | 12118.1 | 7089.4 |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 320 | 4250 | 1152 | 50.85 | 19.86 | 16115.1 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 4614 | 1152 | 31.21 | 12.19 | 12554.7 | 7089.4 |
| C8_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 112 | 4250 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 112 | 4250 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 112 | 4250 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 112 | 4614 | 1152 | 19.84 | 19.84 | 5645.0 | - |
| C8_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4250 | 1152 | 32.4 | 11.57 | 11061.9 | - |
| C8_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 141 | 4250 | 1152 | 34.31 | 12.25 | 11508.3 | - |
| C8_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 4250 | 1152 | 55.86 | 19.95 | 14436.5 | - |
| C8_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 153 | 4614 | 1152 | 36.07 | 12.88 | 11878.5 | - |
| C8_std | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.33 | 7.75 | 4127.9 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.33 | 7.75 | 4127.9 | 3711.6 |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 216 | 4250 | 1152 | 49.76 | 19.95 | 10826.3 | - |
| C8_std | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.76 | 7.92 | 4417.7 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.76 | 7.92 | 4417.7 | 3711.6 |
| C8_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.94 | 15.94 | 2007.1 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.94 | 15.94 | 2007.1 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4250 | 1152 | 19.9 | 19.9 | 4019.6 | - |
| C8_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.19 | 16.19 | 2161.7 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.19 | 16.19 | 2161.7 | - |
| C8_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.19 | 7.57 | 4228.5 | - |
| C8_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.19 | 7.57 | 4228.5 | - |
| C8_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4250 | 1152 | 55.51 | 19.82 | 9886.8 | - |
| C8_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.79 | 7.78 | 4497.9 | - |
| C8_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.79 | 7.78 | 4497.9 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP2_real | 2.561 | 128 | 4250 | 1152 | 28.73 | 11.22 | 11410.3 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP2_real | 2.561 | 141 | 4250 | 1152 | 30.35 | 11.85 | 11899.7 | 7089.4 |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.561 | 304 | 4250 | 1152 | 50.61 | 19.76 | 15383.6 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP2_real | 2.561 | 153 | 4614 | 1152 | 31.84 | 12.43 | 12307.5 | 7089.4 |
| C8_prof | D1 | cap128 | 0.90 | MTP0 | 1.0 | 116 | 4250 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 116 | 4250 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 116 | 4250 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 116 | 4614 | 1152 | 19.95 | 19.95 | 5814.4 | - |
| C8_prof | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4250 | 1152 | 33.15 | 11.84 | 10812.1 | - |
| C8_prof | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 141 | 4250 | 1152 | 35.17 | 12.56 | 11225.1 | - |
| C8_prof | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 272 | 4250 | 1152 | 55.56 | 19.84 | 13708.4 | - |
| C8_prof | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 153 | 4614 | 1152 | 37.04 | 13.23 | 11566.3 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.21 | 7.7 | 4155.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP2_real | 2.494 | 32 | 4250 | 1152 | 19.21 | 7.7 | 4155.3 | 3711.6 |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.494 | 208 | 4250 | 1152 | 49.4 | 19.81 | 10501.1 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.63 | 7.87 | 4447.0 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP2_real | 2.494 | 35 | 4614 | 1152 | 19.63 | 7.87 | 4447.0 | 3711.6 |
| C8_prof | D2 | cap128 | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.84 | 15.84 | 2020.1 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 32 | 4250 | 1152 | 15.84 | 15.84 | 2020.1 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4250 | 1152 | 19.79 | 19.79 | 4042.6 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.09 | 16.09 | 2175.6 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 35 | 4614 | 1152 | 16.09 | 16.09 | 2175.6 | - |
| C8_prof | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.08 | 7.53 | 4250.3 | - |
| C8_prof | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 32 | 4250 | 1152 | 21.08 | 7.53 | 4250.3 | - |
| C8_prof | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 192 | 4250 | 1152 | 55.98 | 19.99 | 9603.7 | - |
| C8_prof | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.71 | 7.75 | 4515.1 | - |
| C8_prof | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 35 | 4614 | 1152 | 21.71 | 7.75 | 4515.1 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_real | 2.395 | 128 | 4056 | 2304 | 27.96 | 11.68 | 10963.2 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_real | 2.395 | 184 | 4056 | 2304 | 34.41 | 14.37 | 12805.7 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 296 | 4056 | 2304 | 47.31 | 19.75 | 14983.6 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_real | 2.395 | 200 | 4403 | 2304 | 36.26 | 15.14 | 13211.7 | - |
| C4_std | D1 | cap128 | 0.90 | MTP0 | 1.0 | 120 | 4056 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP0 | 1.0 | 120 | 4056 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 120 | 4056 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP0 | 1.0 | 120 | 4403 | 2304 | 19.92 | 19.92 | 6024.1 | - |
| C4_std | D1 | cap128 | 0.90 | MTP3_ref | 2.8 | 128 | 4056 | 2304 | 32.17 | 11.49 | 11139.9 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP3_ref | 2.8 | 184 | 4056 | 2304 | 40.28 | 14.39 | 12790.2 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 288 | 4056 | 2304 | 55.34 | 19.76 | 14572.0 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP3_ref | 2.8 | 200 | 4403 | 2304 | 42.6 | 15.21 | 13146.3 | - |
| C4_std | D1 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 128 | 4056 | 2304 | 27.96 | 11.19 | 11443.8 | - |
| C4_std | D1 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 184 | 4056 | 2304 | 34.41 | 13.77 | 13367.1 | - |
| C4_std | D1 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 312 | 4056 | 2304 | 49.16 | 19.66 | 15867.8 | - |
| C4_std | D1 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 200 | 4403 | 2304 | 36.26 | 14.5 | 13790.9 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_real | 2.395 | 56 | 4056 | 2304 | 22.96 | 9.59 | 5841.8 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_real | 2.395 | 56 | 4056 | 2304 | 22.96 | 9.59 | 5841.8 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_real | 2.395 | 204 | 4056 | 2304 | 47.46 | 19.82 | 10294.1 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_real | 2.395 | 61 | 4403 | 2304 | 23.76 | 9.92 | 6149.9 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_real | 2.395 | 61 | 4403 | 2304 | 23.76 | 9.92 | 6149.9 | - |
| C4_std | D2 | cap128 | 0.90 | MTP0 | 1.0 | 56 | 4056 | 2304 | 17.91 | 17.91 | 3127.3 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP0 | 1.0 | 56 | 4056 | 2304 | 17.91 | 17.91 | 3127.3 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP0 | 1.0 | 80 | 4056 | 2304 | 19.88 | 19.88 | 4024.2 | - |
| C4_std | D2 | cap128 | 0.95 | MTP0 | 1.0 | 61 | 4403 | 2304 | 18.32 | 18.32 | 3330.1 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP0 | 1.0 | 61 | 4403 | 2304 | 18.32 | 18.32 | 3330.1 | - |
| C4_std | D2 | cap128 | 0.90 | MTP3_ref | 2.8 | 56 | 4056 | 2304 | 25.95 | 9.27 | 6041.6 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP3_ref | 2.8 | 56 | 4056 | 2304 | 25.95 | 9.27 | 6041.6 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 2.8 | 196 | 4056 | 2304 | 55.16 | 19.7 | 9949.7 | - |
| C4_std | D2 | cap128 | 0.95 | MTP3_ref | 2.8 | 61 | 4403 | 2304 | 26.98 | 9.63 | 6331.7 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP3_ref | 2.8 | 61 | 4403 | 2304 | 26.98 | 9.63 | 6331.7 | - |
| C4_std | D2 | cap128 | 0.90 | MTP2_aligned250 | 2.5 | 56 | 4056 | 2304 | 22.96 | 9.18 | 6097.9 | - |
| C4_std | D2 | kv_limit | 0.90 | MTP2_aligned250 | 2.5 | 56 | 4056 | 2304 | 22.96 | 9.18 | 6097.9 | - |
| C4_std | D2 | compute_20ms_limit | unconstrained | MTP2_aligned250 | 2.5 | 216 | 4056 | 2304 | 49.48 | 19.79 | 10914.3 | - |
| C4_std | D2 | cap128 | 0.95 | MTP2_aligned250 | 2.5 | 61 | 4403 | 2304 | 23.76 | 9.5 | 6419.6 | - |
| C4_std | D2 | kv_limit | 0.95 | MTP2_aligned250 | 2.5 | 61 | 4403 | 2304 | 23.76 | 9.5 | 6419.6 | - |

---

## 6. Qwen3.8-Flash-Next 4 卡全拓扑极限扫描

### 6.1 Prefill 全拓扑（含量化 EP Dispatch + `50%` 通信-计算重叠 + BF16 `_restore_pages`）

| 配方 | 拓扑 | 场景 | 设备 TTFT (ms) | New TPS/卡 | Equiv TPS/卡 | 4 卡总 TPS | 425T×1.30 参考/卡 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | P1 | 767.91 | 21335.9 | 21335.9 | 85343.8 | - |
| C8_std | TP1/DP4/EP4 | P2 | 6305.89 | 20785.6 | 20785.6 | 83142.6 | - |
| C8_std | TP1/DP4/EP4 | P3 | 730.5 | 17942.5 | 179428.0 | 71770.1 | - |
| C8_std | TP2/DP2/EP4 | P1 | 554.17 | 14782.4 | 14782.4 | 59129.4 | 13190.0 |
| C8_std | TP2/DP2/EP4 | P2 | 4584.34 | 14295.6 | 14295.6 | 57182.4 | 11210.1 |
| C8_std | TP2/DP2/EP4 | P3 | 532.27 | 12312.4 | 123125.5 | 49249.4 | - |
| C8_std | TP4/DP1/EP4 | P1 | 399.05 | 10264.5 | 10264.5 | 41057.9 | - |
| C8_std | TP4/DP1/EP4 | P2 | 3340.1 | 9810.5 | 9810.5 | 39241.9 | - |
| C8_std | TP4/DP1/EP4 | P3 | 396.11 | 8272.4 | 82725.1 | 33089.5 | - |
| C4_std | TP1/DP4/EP4 | P1 | 695.75 | 23548.7 | 23548.7 | 94194.6 | - |
| C4_std | TP1/DP4/EP4 | P2 | 5726.91 | 22887.0 | 22887.0 | 91548.1 | - |
| C4_std | TP1/DP4/EP4 | P3 | 658.21 | 19913.1 | 199134.0 | 79652.4 | - |
| C4_std | TP2/DP2/EP4 | P1 | 518.9 | 15787.4 | 15787.4 | 63149.5 | - |
| C4_std | TP2/DP2/EP4 | P2 | 4301.25 | 15236.5 | 15236.5 | 60946.1 | - |
| C4_std | TP2/DP2/EP4 | P3 | 497.2 | 13180.8 | 131810.3 | 52723.3 | - |
| C4_std | TP4/DP1/EP4 | P1 | 382.75 | 10701.5 | 10701.5 | 42805.9 | - |
| C4_std | TP4/DP1/EP4 | P2 | 3208.87 | 10211.7 | 10211.7 | 40846.8 | - |
| C4_std | TP4/DP1/EP4 | P3 | 377.82 | 8672.8 | 86729.7 | 34691.4 | - |

### 6.2 Decode 全拓扑对照（`MTP2_real` 与 `MTP3_ref (eff_acc=3.1)`）

| 配方 | 拓扑 | 场景 | 档位 | Mem Util | 模式 | 全局并发 b | Step (ms) | TPOT (ms) | TPS/卡 | 4 卡总 TPS | ×1.30 TPS/卡 |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 324 | 34.55 | 14.32 | 5657.4 | 22629.6 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 544 | 47.17 | 19.55 | 6957.1 | 27828.5 | - |
| C8_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 324 | 40.25 | 12.98 | 6238.3 | 24953.3 | - |
| C8_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 608 | 60.68 | 19.57 | 7765.8 | 31063.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 84 | 23.65 | 10.53 | 1995.1 | 7980.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 368 | 44.05 | 19.6 | 4693.0 | 18772.0 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 92 | 24.11 | 10.73 | 2143.2 | 8572.6 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 84 | 25.6 | 8.26 | 2543.4 | 10173.5 | - |
| C8_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 464 | 61.47 | 19.83 | 5849.7 | 23398.9 | - |
| C8_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 92 | 26.16 | 8.44 | 2725.6 | 10902.5 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 308 | 43.3 | 17.94 | 4291.0 | 17163.9 | 2647.2 |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 352 | 47.26 | 19.58 | 4493.6 | 17974.3 | - |
| C8_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 304 | 50.96 | 16.44 | 4622.8 | 18491.3 | - |
| C8_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 400 | 61.65 | 19.89 | 5028.3 | 20113.0 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 84 | 26.88 | 11.96 | 1755.5 | 7021.8 | 1580.9 |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 248 | 44.92 | 19.99 | 3101.3 | 12405.2 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 92 | 27.68 | 12.32 | 1866.9 | 7467.6 | 1580.9 |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 84 | 29.8 | 9.61 | 2184.5 | 8737.9 | - |
| C8_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.34 | 19.79 | 3840.6 | 15362.5 | - |
| C8_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 92 | 30.85 | 9.95 | 2311.2 | 9244.7 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 221 | 43.06 | 17.84 | 3096.2 | 12384.7 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 48.03 | 19.91 | 3416.2 | 13664.9 | - |
| C8_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 221 | 50.37 | 16.25 | 3400.1 | 13600.5 | - |
| C8_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 296 | 60.96 | 19.66 | 3763.2 | 15052.7 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 46 | 24.78 | 11.03 | 1043.0 | 4171.9 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 168 | 44.0 | 19.58 | 2144.8 | 8579.3 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 50 | 25.41 | 11.31 | 1105.2 | 4421.0 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 46 | 27.1 | 8.74 | 1315.6 | 5262.4 | - |
| C8_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 216 | 61.36 | 19.79 | 2728.1 | 10912.2 | - |
| C8_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 50 | 27.93 | 9.01 | 1387.6 | 5550.3 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 464 | 42.2 | 17.49 | 6632.8 | 26531.3 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 560 | 48.04 | 19.91 | 7032.6 | 28130.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 464 | 50.0 | 16.13 | 7192.4 | 28769.5 | - |
| C4_std | TP1/DP4/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 624 | 61.6 | 19.87 | 7850.0 | 31400.2 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 164 | 28.71 | 12.78 | 3209.0 | 12836.2 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 384 | 44.9 | 19.98 | 4803.8 | 19215.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 180 | 29.74 | 13.24 | 3399.6 | 13598.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 164 | 32.68 | 10.54 | 3889.1 | 15556.3 | - |
| C4_std | TP1/DP4/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 464 | 61.07 | 19.7 | 5888.1 | 23552.4 | - |
| C4_std | TP1/DP4/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 180 | 34.01 | 10.97 | 4101.5 | 16406.1 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 352 | 47.03 | 19.49 | 4514.6 | 18058.5 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 352 | 47.03 | 19.49 | 4514.6 | 18058.5 | - |
| C4_std | TP2/DP2/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 400 | 61.33 | 19.78 | 5055.0 | 20220.1 | - |
| C4_std | TP2/DP2/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 400 | 61.33 | 19.78 | 5055.0 | 20220.1 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 156 | 34.69 | 15.44 | 2526.4 | 10105.4 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 248 | 44.77 | 19.92 | 3111.7 | 12446.8 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 172 | 36.35 | 16.18 | 2658.2 | 10632.8 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 156 | 40.26 | 12.99 | 3003.0 | 12012.0 | - |
| C4_std | TP2/DP2/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.1 | 19.71 | 3856.2 | 15424.7 | - |
| C4_std | TP2/DP2/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 172 | 42.37 | 13.67 | 3145.8 | 12583.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP2_real | 272 | 47.43 | 19.66 | 3459.3 | 13837.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP2_real | 272 | 47.43 | 19.66 | 3459.3 | 13837.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | kv_limit | 0.90 | MTP3_ref | 304 | 61.63 | 19.88 | 3822.8 | 15291.2 | - |
| C4_std | TP4/DP1/EP4 | D1 | compute_20ms_limit | unconstrained | MTP3_ref | 304 | 61.63 | 19.88 | 3822.8 | 15291.2 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP2_real | 90 | 32.08 | 14.28 | 1575.9 | 6303.5 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP2_real | 168 | 43.89 | 19.53 | 2150.1 | 8600.6 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP2_real | 98 | 33.27 | 14.81 | 1654.6 | 6618.2 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.90 | MTP3_ref | 90 | 35.91 | 11.58 | 1942.2 | 7768.9 | - |
| C4_std | TP4/DP1/EP4 | D2 | compute_20ms_limit | unconstrained | MTP3_ref | 216 | 61.17 | 19.73 | 2736.6 | 10946.5 | - |
| C4_std | TP4/DP1/EP4 | D2 | kv_limit | 0.95 | MTP3_ref | 98 | 37.44 | 12.08 | 2028.8 | 8115.4 | - |

---

## 7. P/D 分离配比寻优与极限态算子分桶拆解

### 7.1 P/D 联合配比核心结果（全部 153 行见 [data/joint_pd_summary.csv](data/joint_pd_summary.csv)）

| 模型 | 配方 | 负载 | D 档位 | 拓扑模式 | P / D 拓扑 | D 模式 | 1P1D 新算输入/卡 | 1P1D 输出/卡 | 最优整数比 | 最优输出/卡 | 连续上限输出/卡 | 连续上限 QPS/卡 |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Qwen4 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21443.0 | 1340.2 | 9P:2D | 2193.0 | 2194.9 | 2.1435 |
| Qwen4 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21443.0 | 1340.2 | 6P:1D | 2297.5 | 2298.1 | 2.2443 |
| Qwen4 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20542.5 | 160.5 | 25P:2D | 297.2 | 297.8 | 0.2908 |
| Qwen4 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20542.5 | 160.5 | 33P:1D | 311.5 | 311.7 | 0.3044 |
| Qwen4 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 17101.2 | 1336.1 | 17P:11D | 1621.7 | 1622.1 | 1.5841 |
| Qwen4 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 17101.2 | 1336.1 | 4P:1D | 2137.7 | 2143.1 | 2.0929 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10668.0 | 666.7 | 4P:1D | 1066.8 | 1079.1 | 1.0538 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10668.0 | 666.7 | 5P:1D | 1111.2 | 1119.0 | 1.0928 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10668.0 | 666.7 | 9P:2D | 1091.0 | 1098.6 | 1.0729 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10668.0 | 666.7 | 5P:1D | 1111.2 | 1138.1 | 1.1114 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10392.8 | 81.2 | 12P:1D | 149.9 | 150.2 | 0.1466 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 10392.8 | 81.2 | 28P:1D | 156.8 | 157.0 | 0.1533 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10392.8 | 81.2 | 31P:2D | 152.5 | 152.6 | 0.1491 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 10392.8 | 81.2 | 35P:1D | 157.9 | 158.0 | 0.1543 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8971.2 | 700.9 | 17P:12D | 821.7 | 823.3 | 0.804 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8971.2 | 700.9 | 10P:3D | 1078.3 | 1079.4 | 1.0541 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8971.2 | 700.9 | 20P:11D | 902.5 | 903.7 | 0.8825 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8971.2 | 700.9 | 25P:6D | 1130.5 | 1130.8 | 1.1043 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7391.2 | 461.9 | 9P:2D | 755.9 | 760.2 | 0.7424 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7391.2 | 461.9 | 9P:2D | 755.9 | 766.3 | 0.7484 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7391.2 | 461.9 | 5P:1D | 769.9 | 770.0 | 0.752 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7391.2 | 461.9 | 5P:1D | 769.9 | 780.5 | 0.7622 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7147.8 | 55.8 | 31P:2D | 104.9 | 105.0 | 0.1025 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7147.8 | 55.8 | 27P:1D | 107.7 | 107.8 | 0.1053 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7147.8 | 55.8 | 19P:1D | 106.1 | 106.3 | 0.1038 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7147.8 | 55.8 | 34P:1D | 108.5 | 108.5 | 0.106 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6156.2 | 481.0 | 20P:11D | 620.6 | 621.4 | 0.6069 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6156.2 | 481.0 | 16P:5D | 732.9 | 734.2 | 0.717 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6156.2 | 481.0 | 25P:11D | 667.5 | 667.8 | 0.6522 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6156.2 | 481.0 | 4P:1D | 768.1 | 769.3 | 0.7512 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7391.2 | 461.9 | 6P:1D | 791.9 | 794.2 | 0.7756 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7391.2 | 461.9 | 7P:1D | 808.4 | 815.6 | 0.7965 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7391.2 | 461.9 | 6P:1D | 791.9 | 804.7 | 0.7859 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7391.2 | 461.9 | 8P:1D | 821.2 | 825.7 | 0.8063 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7147.8 | 55.8 | 17P:1D | 105.5 | 105.8 | 0.1033 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7147.8 | 55.8 | 35P:1D | 108.6 | 109.1 | 0.1065 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7147.8 | 55.8 | 22P:1D | 106.8 | 107.0 | 0.1045 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7147.8 | 55.8 | 35P:1D | 108.6 | 109.6 | 0.107 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6156.2 | 481.0 | 23P:11D | 645.5 | 649.0 | 0.6338 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6156.2 | 481.0 | 29P:6D | 797.0 | 798.3 | 0.7796 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6156.2 | 481.0 | 21P:8D | 696.6 | 698.0 | 0.6816 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6156.2 | 481.0 | 6P:1D | 824.5 | 826.1 | 0.8067 |
| Qwen4 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22857.8 | 1428.6 | 9P:2D | 2328.3 | 2336.0 | 2.2813 |
| Qwen4 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22857.8 | 1428.6 | 5P:1D | 2381.0 | 2399.6 | 2.3434 |
| Qwen4 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21848.0 | 170.7 | 17P:1D | 322.4 | 322.5 | 0.315 |
| Qwen4 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21848.0 | 170.7 | 30P:1D | 330.4 | 330.4 | 0.3227 |
| Qwen4 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 18448.6 | 1441.3 | 2P:1D | 1921.8 | 1930.2 | 1.8849 |
| Qwen4 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 18448.6 | 1441.3 | 25P:7D | 2251.8 | 2252.0 | 2.1992 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 11774.4 | 735.9 | 9P:2D | 1204.2 | 1204.5 | 1.1763 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 11774.4 | 735.9 | 9P:2D | 1204.2 | 1217.1 | 1.1886 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 11774.4 | 735.9 | 9P:2D | 1204.2 | 1221.8 | 1.1931 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 11774.4 | 735.9 | 5P:1D | 1226.5 | 1239.4 | 1.2104 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 11443.5 | 89.4 | 18P:1D | 168.9 | 169.4 | 0.1654 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 11443.5 | 89.4 | 26P:1D | 172.2 | 172.4 | 0.1683 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 11443.5 | 89.4 | 21P:1D | 170.7 | 170.9 | 0.1669 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 11443.5 | 89.4 | 32P:1D | 173.4 | 173.5 | 0.1695 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9956.5 | 777.9 | 23P:11D | 1038.2 | 1047.8 | 1.0232 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9956.5 | 777.9 | 3P:1D | 1166.8 | 1175.2 | 1.1476 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9956.5 | 777.9 | 5P:2D | 1111.2 | 1111.2 | 1.0852 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9956.5 | 777.9 | 15P:4D | 1228.2 | 1230.6 | 1.2017 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7893.7 | 493.4 | 9P:2D | 807.3 | 809.7 | 0.7908 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7893.7 | 493.4 | 9P:2D | 807.3 | 809.7 | 0.7908 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7893.7 | 493.4 | 5P:1D | 822.3 | 825.6 | 0.8062 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7893.7 | 493.4 | 5P:1D | 822.3 | 825.6 | 0.8062 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7618.2 | 59.5 | 21P:1D | 113.6 | 113.7 | 0.111 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 7618.2 | 59.5 | 26P:1D | 114.6 | 114.6 | 0.112 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7618.2 | 59.5 | 25P:1D | 114.5 | 114.5 | 0.1118 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 7618.2 | 59.5 | 32P:1D | 115.4 | 115.5 | 0.1128 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6590.4 | 514.9 | 22P:9D | 730.8 | 731.6 | 0.7144 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6590.4 | 514.9 | 3P:1D | 772.3 | 773.7 | 0.7556 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6590.4 | 514.9 | 26P:9D | 765.0 | 766.8 | 0.7488 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6590.4 | 514.9 | 15P:4D | 811.8 | 812.7 | 0.7937 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7893.7 | 493.4 | 6P:1D | 845.8 | 858.9 | 0.8388 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7893.7 | 493.4 | 7P:1D | 863.4 | 865.3 | 0.845 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7893.7 | 493.4 | 7P:1D | 863.4 | 867.7 | 0.8473 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7893.7 | 493.4 | 8P:1D | 872.2 | 876.5 | 0.856 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7618.2 | 59.5 | 26P:1D | 114.6 | 114.8 | 0.1121 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 7618.2 | 59.5 | 35P:1D | 115.7 | 116.2 | 0.1134 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7618.2 | 59.5 | 32P:1D | 115.4 | 115.5 | 0.1128 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 7618.2 | 59.5 | 35P:1D | 115.7 | 116.7 | 0.1139 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6590.4 | 514.9 | 25P:8D | 777.9 | 779.6 | 0.7613 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6590.4 | 514.9 | 14P:3D | 847.7 | 848.0 | 0.8281 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6590.4 | 514.9 | 15P:4D | 813.0 | 814.2 | 0.7951 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6590.4 | 514.9 | 17P:3D | 875.3 | 876.5 | 0.8559 |

### 7.2 极限态主要算子耗时分桶（Top-5）

| 模型 | 配方 | 场景 | 拓扑/并发 | 总耗时 (ms) | Top-5 算子分桶占比 |
| --- | --- | --- | --- | ---: | --- |
| Qwen4 | C8_std | P1 | TP1/DP1/EP1 | 382.04 | LINEAR=30.77%, OTHER=15.59%, HC=13.88%, MOE_GMM=11.43%, MOE_ROUTE_Q=9.38% |
| Qwen4 | C8_std | P2 | TP1/DP1/EP1 | 3190.27 | LINEAR=29.48%, OTHER=14.93%, HC=13.29%, MOE_GMM=10.95%, MOE_ROUTE_Q=8.98% |
| Qwen4 | C8_std | P3 | TP1/DP1/EP1 | 383.22 | LINEAR=27.07%, OTHER=13.75%, HC=12.13%, MOE_GMM=10.0%, MOE_ROUTE_Q=8.22% |
| Qwen4 | C4_std | P1 | TP1/DP1/EP1 | 358.39 | LINEAR=32.06%, OTHER=16.62%, HC=14.79%, GDN_CHUNK=9.75%, MOE_ROUTE_Q=9.45% |
| Qwen4 | C4_std | P2 | TP1/DP1/EP1 | 2999.64 | LINEAR=30.64%, OTHER=15.88%, HC=14.14%, GDN_CHUNK=9.32%, MOE_ROUTE_Q=9.03% |
| Qwen4 | C4_std | P3 | TP1/DP1/EP1 | 355.23 | LINEAR=28.55%, OTHER=14.83%, HC=13.08%, GDN_CHUNK=8.71%, MOE_ROUTE_Q=8.39% |
| Qwen3.8 | C8_std | P1 | TP1/DP4/EP4 | 767.91 | LINEAR=29.87%, MOE_GMM=13.26%, OTHER=12.52%, HC=10.26%, COMM_EP=9.89% |
| Qwen3.8 | C8_std | P2 | TP1/DP4/EP4 | 6305.89 | LINEAR=29.1%, MOE_GMM=12.92%, OTHER=12.2%, HC=10.0%, COMM_EP=9.64% |
| Qwen3.8 | C8_std | P3 | TP1/DP4/EP4 | 730.5 | LINEAR=27.62%, MOE_GMM=12.22%, OTHER=11.61%, HC=9.46%, COMM_EP=9.11% |
| Qwen3.8 | C8_std | P1 | TP2/DP2/EP4 | 554.17 | LINEAR=28.11%, HC=14.22%, OTHER=13.57%, MOE_GMM=9.3%, COMM_TP=9.14% |
| Qwen3.8 | C8_std | P2 | TP2/DP2/EP4 | 4584.34 | LINEAR=27.19%, HC=13.76%, OTHER=13.12%, MOE_GMM=8.99%, COMM_TP=8.83% |
| Qwen3.8 | C8_std | P3 | TP2/DP2/EP4 | 532.27 | LINEAR=25.8%, HC=12.98%, OTHER=12.49%, MOE_GMM=8.5%, COMM_TP=8.35% |
| Qwen3.8 | C4_std | P1 | TP1/DP4/EP4 | 695.75 | LINEAR=32.25%, OTHER=13.82%, HC=11.33%, COMM_EP=9.12%, GDN_CHUNK=8.8% |
| Qwen3.8 | C4_std | P2 | TP1/DP4/EP4 | 5726.91 | LINEAR=31.35%, OTHER=13.43%, HC=11.01%, COMM_EP=8.86%, GDN_CHUNK=8.56% |
| Qwen3.8 | C4_std | P3 | TP1/DP4/EP4 | 658.21 | LINEAR=29.99%, OTHER=12.89%, HC=10.49%, COMM_EP=8.45%, GDN_CHUNK=8.21% |
| Qwen3.8 | C4_std | P1 | TP2/DP2/EP4 | 518.9 | LINEAR=29.62%, HC=15.19%, OTHER=14.49%, COMM_TP=9.76%, MOE_ROUTE_Q=6.68% |
| Qwen3.8 | C4_std | P2 | TP2/DP2/EP4 | 4301.25 | LINEAR=28.58%, HC=14.66%, OTHER=13.99%, COMM_TP=9.42%, MOE_ROUTE_Q=6.45% |
| Qwen3.8 | C4_std | P3 | TP2/DP2/EP4 | 497.2 | LINEAR=27.25%, HC=13.89%, OTHER=13.37%, COMM_TP=8.94%, QSA_IDX=6.38% |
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

## 8. 服务同口径回放对照（Qwen4 TP1 & Qwen3.8 TP2/DP2/EP4）

| 模型 | 卡数 | 拓扑 | 场景 | 评估模式 | 硬件口径 | 并发 (驻留 / 上限 / DP) | 设备与服务时延 (ms) | 单卡吞吐 (tok/s/卡) |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=382.04 (Pois均值=1999.99, p99=5993.47) | new=42886.1 / pois=38125.8 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=819.0 (Pois均值=2000.0, p99=7183.27) | new=20004.9 / pois=14372.1 |
| Qwen4 | 1 | TP1/DP1/EP1 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=630.0 (Pois均值=2000.0, p99=6747.2) | new=26006.3 / pois=20924.3 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=3190.27 (Pois均值=14999.93, p99=45382.72) | new=41084.9 / pois=35922.2 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 1 (max 1, dp=1) | TTFT=7760.0 (Pois均值=15000.0, p99=45652.34) | new=16890.7 / pois=10670.6 |
| Qwen4 | 1 | TP1/DP1/EP1 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 1 (max 1, dp=1) | TTFT=5969.23 (Pois均值=14999.99, p99=53376.7) | new=21957.9 / pois=16043.7 |
| Qwen4 | 1 | TP1/DP1/EP1 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 1 (max 1, dp=1) | TTFT=383.22 (Pois均值=6999.98, p99=12600.07) | new=34202.4 / pois=33238.4 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=554.17 (Pois均值=1999.99, p99=6677.31) | new=14782.4 / pois=12292.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=807.4 (Pois均值=2000.0, p99=7153.41) | new=10146.1 / pois=7353.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P1 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=621.08 (Pois均值=1999.99, p99=6692.75) | new=13190.0 / pois=10653.3 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=4584.34 (Pois均值=14999.98, p99=50236.56) | new=14295.6 / pois=11596.9 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_425t_28c_raw | A5_425T_28C (measured) | 2 (max 2, dp=1) | TTFT=7600.0 (Pois均值=14999.98, p99=46820.17) | new=8623.2 / pois=5509.2 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P2 | same_workload_486t_1p3x_scaled | 425T_28C x1.30 -> 486T_ref | 2 (max 2, dp=1) | TTFT=5846.15 (Pois均值=14999.97, p99=53301.71) | new=11210.1 / pois=8278.1 |
| Qwen3.8 | 4 | TP2/DP2/EP4 | P3 | device_limit_486t_32c | ATLAS_950_486T_96G (32C) | 2 (max 2, dp=1) | TTFT=532.27 (Pois均值=6999.99, p99=14604.03) | new=12312.4 / pois=11696.3 |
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
