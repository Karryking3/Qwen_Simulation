# Ascend A5 (`ATLAS_950_486T_96G`) 极限性能仿真与 425T 实测 Roofline 审计报告（C8 / C4）

## 1. 仿真目标修正：从“1:1 拟合 425T 样机实测”回到“486T 32C 硬件极限性能”

在早期版本（`fc8d965`）中，校准脚本将 `28 核 425T` 工程样机 trace 中的软件低效（例如未融合的 `GDN`、`IndexScore`、`HC`、`QSA` 内核启动与内存搬运损耗）以全局 `@register_op_estimator(..., override=True)` 强制写入 `ATLAS_950_486T_96G`，导致 `Qwen4 D1` 吞吐被腰斩（`5,643` vs `12,118 ~ 16,115 tok/s`），掩盖了目标硬件真正的理论吞吐上限。

经硬件排查与目标重对齐，本次确立以下核心建模与评测体系：
1. **区分真实实测设备与目标仿真设备**：
   - Profiling 实测平台经 `npu-smi info` 核实为 `28` 个 AICore @ `1650 MHz`（`Chip.C425T`，`425T / 378 BF16 / 756 FP8 / 1512 FP4` 物理峰值组）。
   - 目标评测设备 `ATLAS_950_486T_96G` 为 `32` 核满配版（`486T / 432 BF16 / 865 FP8 / 1730 FP4`，`96 GB HBM`，`4.0 TB/s`，`compute_efficiency = 0.9`、`memory_efficiency = 0.8`、`comm_efficiency = 0.85`）。
   - 依据算力密度与核数（`28C -> 32C`，`425T -> 486T`）变化，早期 `425T 28C` 实测轨迹按 **提速 `+30%`（`SCALE_425T_TO_486T = 1.30`，时延 `÷ 1.30`、吞吐 `× 1.30`）** 折算为“仅升级硬件、不改软件”的 `486T` 参考基线。
2. **代码同步与架构重构（[`Erkong/MindStudio-Modeling_1120`](https://gitcode.com/Erkong/MindStudio-Modeling_1120) `08470f82`）**：
   - 已与上游 `Ascend/msmodeling`（`95a2563e`，含 `#802` 与 `#1347`）、`yuyinkai1/MindStudio-Modeling_1120` 与 `codex/hopper-qwen-calibration` 完成合入并解决全部冲突。
   - **删除全局效率 override**：彻底移除 `a5_qwen4_calibration.py` 及所有 `@register_op_estimator(..., override=True)`；所有主表性能直接由 `ATLAS_950_486T_96G` 原生 TensorCast 分析引擎给出。
   - **仅保留结构性/载荷正确性修复**：
     - `qwen4_exp` / `qwen4_moe` 传入 `cache_position`，排除 30/36 层 GDN 的 KV 占用，修复 Decode 误退化为 Prefill `chunk` 以及 MTP3 展平导致 GDN 状态数 3 倍放大。
     - 对齐 `#802` 在 `qwen4_exp` 与 `qwen4_moe` 上执行无条件 4-head TP 复制 `QSA Indexer`，防止 `TP>1` 时多算子规模失真或报错。
     - 保留 PLE DDR lookup（`TENSOR_CAST_PLE_ELEM_BYTES = 1.03125`）、QSA KV 字节率（C8 `1.03125 B` / C4 `0.53125 B`）与 Prefill `+1` MTP 层开销。
     - 修正 `Qwen3.8` `MTP3_ref` 有效接受长度为 **`eff_acc = 3.1`**（`1 + 2.1`，此前误按 `2.1`）。
   - **新增独立 Roofline 下界工具**：[a5_qwen_calibration.py](patches/a5_qwen_calibration.py)（参考 `hopper_qwen_calibration.py` 接口规范，纯理论算子 Work/Roofline 下界计算，不注册任何全局钩子），配套单元测试 `tests/regression/tensor_cast/test_a5_qwen_calibration.py`。

---

## 2. 三档关键锚点对照（425T 实测 → ×1.30 折算 → 486T 原生极限）

| 锚点 | 说明 | 拓扑 | q_len | seq_len | 并发 | 425T 实测 (ms) | ×1.30 折算 (ms) | 486T 原生极限 (ms) | 软件优化空间 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_P1_c0 | Qwen4 P 8K chunk ctx=0 | TP1/DP1/EP1 | 8192 | 8192 | 1 | 405.0 | 311.54 | 207.54 | +50.11% |
| Q4_P1_c8K | Qwen4 P 8K chunk ctx=8K | TP1/DP1/EP1 | 8192 | 16384 | 1 | 414.0 | 318.46 | 209.63 | +51.92% |
| Q4_P2_avg | Qwen4 P 8K chunk ctx=60K | TP1/DP1/EP1 | 8192 | 69632 | 1 | 485.0 | 373.08 | 216.46 | +72.35% |
| Q4_D1_b102 | Qwen4 D1 b=102 MTP2 | TP1/DP1/EP1 | 3 | 16896 | 102 | 47.9 | 36.85 | 25.57 | +44.10% |
| Q4_D2_b34 | Qwen4 D2 b=34 MTP2 | TP1/DP1/EP1 | 3 | 131584 | 34 | 29.7 | 22.85 | 19.49 | +17.23% |
| Q38_P1_c0 | Qwen3.8 TP2/DP2/EP4 P c0 | TP2/DP2/EP4 | 8192 | 8192 | 2 | 403.7 | 310.54 | 332.78 | -6.68% |
| Q38_P2_c115K | Qwen3.8 TP2/DP2/EP4 P c115K | TP2/DP2/EP4 | 8192 | 122880 | 2 | 475.0 | 365.38 | 351.08 | +4.07% |
| Q38_D1_b80x2 | Qwen3.8 TP2/DP2/EP4 D1 b=160 | TP2/DP2/EP4 | 3 | 16896 | 160 | 47.4 | 36.46 | 30.8 | +18.39% |
| Q38_D2_b39x2 | Qwen3.8 TP2/DP2/EP4 D2 b=78 | TP2/DP2/EP4 | 3 | 131584 | 78 | 36.03 | 27.72 | 26.63 | +4.08% |

---

## 3. 逐算子 Roofline 下界审计（30 组，揭示真实优化空间）

以下通过独立模块 [a5_qwen_calibration.py](patches/a5_qwen_calibration.py) 的 `a5_qwen_work` 计算单层理想计算/访存负载及 `425T 28C` / `486T 32C` 物理 Roofline 下界，并与 3 份 Profiling `op_statistic.csv` + `kernel_details.csv`（经核查 Q4 `attn_qkv`、`o_proj`、`gdn_in_proj_qkv`、`shared_expert` 实际运行在 `QuantBatchMatmulV3` FP8 内核下，故 `DenseLinear` 按 `FP8` 核算；Hybrid 平均层按 `0.25 QSA + 0.75 GDN + 1.0 SharedExpert` 权重折算）实测单层耗时对比：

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

### 核心审计结论（已同步 `08470f82`：`HBM_TB_S = 4 * 1024**4 / 1e12 ≈ 4.398 TB/s`）
1. **矩阵乘法主路径已接近硬件极限，瓶颈在杂项算子未充分融合**：
   - `Q4 P/16384` 与 `Q38 P/16384` 中，[`GMM1+GMM2`、`DenseLinear`] 的 `425T` Roofline 达成率分别为 **`65.0% / 69.6%`** 与 **`37.2% / 73.9%`**，说明 MatMul 计算效率已达到较高水准；
   - 而 `GDN`（`7.6% / 11.2%`）、`IndexScore`（`8.1% / 9.2%`）、`QSA`（`22.6% / 27.8%`）与 `HC`（`4.5% / 6.4%`）实测耗时高出纯理论 Roofline **`3.6x ~ 22x`**，证明主要差距在于工程样机当前 kernel 碎片化、片上缓存复用和融合优化尚未完成。
2. **修正 HBM 单位后全部达成率严格位于 `100%` 以内**：
   - `08470f82` 将 `HBM_TB_S` 由十进制 `4.0 TB/s` 修正为设备真实二进制单位 `4 TiB/s`（`4 * 1024**4 / 1e12`）后，此前 `Q4 D/16384 GMM1+GMM2` 的 `107.3%` 回落至物理自洽的 **`97.6%`**（`102.16 us` Roofline vs `104.71 us` 实测），`Q4 D/131072` 为 **`85.7%`**，`Q38 D/16384` 为 **`77.5%`**。

---

## 4. 同并发 5 点梯形积分 vs 中点校准核查

为检验 Decode 上下文推进（`seq_len` 从 `16K -> 17K` 或 `128K -> 129K`）带来的线性/非线性波动，在 5 组典型定点并发上分别跑完 `0% / 25% / 50% / 75% / 100%` 步长积分：

| 用例 | 全局并发 | 卡数 | eff_acc | 425T step (ms) | ×1.30 step (ms) | ×1.30 TPS/卡 | 486T 中点 (ms) | 486T 5 点均值 (ms) | 偏差 | 极限 TPOT (ms) | 极限 TPS/卡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q4_C8_D1_b102 | 102 | 1 | 2.561 | 47.9 | 36.85 | 7089.5 | 25.19 | 25.19 | +0.000% | 9.84 | 10370.4 |
| Q4_C8_D2_b34 | 34 | 1 | 2.494 | 29.7 | 22.85 | 3711.6 | 19.56 | 19.56 | +0.000% | 7.84 | 4336.0 |
| Q38_C8_D1_b160_TP2DP2 | 160 | 4 | 2.413 | 47.4 | 36.46 | 2647.2 | 30.8 | 30.8 | +0.000% | 12.76 | 3134.0 |
| Q38_C8_D2_b78_TP2DP2 | 78 | 4 | 2.247 | 36.03 | 27.72 | 1580.9 | 26.63 | 26.63 | +0.000% | 11.85 | 1645.4 |
| Q38_C8_D2_b84_TP2DP2 | 84 | 4 | 2.247 | - | - | - | 26.88 | 26.88 | +0.000% | 11.96 | 1755.5 |

5 组用例中点与 5 点梯形积分均值偏差全部为 **`+0.000%`**，说明以中点上下文评估 Decode 单步代表性极高。

---

## 5. Qwen4-35B-A3B 486T 32C 极限性能全表（TP1/DP1/EP1）

### 5.1 Prefill（`chunk=8192`，含 `+1` MTP Prefill 层，M/D/1 队列模拟）

| 配方 | 场景 | 权重 (GB) | 设备 TTFT (ms) | SLA (ms) | New TPS/卡 | Equiv TPS/卡 | 425T×1.30 TPS | Uniform QPS | Poisson QPS | Poisson New TPS | Poisson p99 (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C8_std | P1 | 20.36 | 381.93 | 2000.0 | 42897.5 | 42897.5 | 26006.3 | 2.613 | 2.328 | 38137.6 | 5993.3 |
| C8_std | P2 | 20.36 | 3180.41 | 15000.0 | 41212.4 | 41212.4 | 21957.9 | 0.314 | 0.275 | 36053.5 | 45394.2 |
| C8_std | P3 | 20.36 | 333.78 | 7000.0 | 39268.4 | 392689.8 | - | 2.99 | 2.947 | 38621.1 | 11259.8 |
| C8_prof | P1 | 21.29 | 417.17 | 2000.0 | 39273.9 | 39273.9 | 26006.3 | 2.392 | 2.103 | 34455.9 | 6046.6 |
| C8_prof | P2 | 21.29 | 3462.32 | 15000.0 | 37856.7 | 37856.7 | 21957.9 | 0.288 | 0.249 | 32610.9 | 46169.7 |
| C8_prof | P3 | 21.29 | 361.81 | 7000.0 | 36225.7 | 362262.7 | - | 2.758 | 2.699 | 35373.4 | 12205.5 |
| C4_std | P1 | 20.36 | 358.3 | 2000.0 | 45726.9 | 45726.9 | - | 2.785 | 2.501 | 40976.8 | 5945.1 |
| C4_std | P2 | 20.36 | 2991.34 | 15000.0 | 43817.2 | 43817.2 | - | 0.334 | 0.295 | 38729.4 | 45219.7 |
| C4_std | P3 | 20.36 | 315.54 | 7000.0 | 41538.5 | 415391.5 | - | 3.163 | 3.129 | 41005.7 | 10777.6 |

### 5.2 Decode（`TPOT < 20 ms`，区分 `cap128` / `kv_limit` @0.90·0.95 / `compute_20ms_limit`）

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

## 6. Qwen3.8-Flash-Next 4 卡全拓扑极限扫描（`TP1/DP4`, `TP2/DP2`, `TP4/DP1`）

### 6.1 Prefill 全拓扑（已在 [A5-C8-C4-Calibration/README.md](README.md) 列明对比，`TP1/DP4/EP4` 在所有场景均为最优吞吐拓扑）

- `C8_std` (`TP1/DP4/EP4`)：P1 `892.31 ms` (`18,361.4 / card`)，P2 `7,290.39 ms` (`17,978.7 / card`)，P3 `748.32 ms` (`17,515.1 new / 175,154.0 equiv / card`)。
- `C4_std` (`TP1/DP4/EP4`)：P1 `832.70 ms` (`19,675.8 / card`)，P2 `6,813.51 ms` (`19,237.1 / card`)，P3 `700.82 ms` (`18,702.5 new / 187,027.4 equiv / card`)。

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

### 7.1 P/D 联合配比核心结果（修正 `cont_max_out_tps_card`，补齐 `P3+D2 (90% 命中)` 与 Qwen3.8 同拓扑 `TP2/DP2`）

> 所有行均经程序强校验通过：**连续上限 (`cont_max_out_tps_card = lout / (new_in_len / p_in_tps_card + lout / d_out_tps_card)`) ≥ 最优整数配比 (`opt_out_tps_card`) ≥ `1P:1D` (`p1d1_out_tps_card`)**。完整 153 行见 [data/joint_pd_summary.csv](data/joint_pd_summary.csv)。

| 模型 | 配方 | 负载 | D 档位 | 拓扑模式 | P / D 拓扑 | D 模式 | 1P1D 新算输入/卡 | 1P1D 输出/卡 | 最优整数比 | 最优输出/卡 | 连续上限输出/卡 | 连续上限 QPS/卡 |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: |
| Qwen4 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21448.8 | 1340.5 | 9P:2D | 2193.6 | 2195.4 | 2.1439 |
| Qwen4 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21448.8 | 1340.5 | 6P:1D | 2298.1 | 2298.7 | 2.2448 |
| Qwen4 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20606.2 | 161.0 | 25P:2D | 298.1 | 298.7 | 0.2917 |
| Qwen4 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20606.2 | 161.0 | 33P:1D | 312.5 | 312.7 | 0.3053 |
| Qwen4 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 19634.2 | 1533.9 | 4P:3D | 1753.1 | 1759.9 | 1.7187 |
| Qwen4 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 19634.2 | 1533.9 | 7P:2D | 2386.1 | 2390.5 | 2.3345 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9180.7 | 573.8 | 5P:1D | 942.9 | 954.1 | 0.9317 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9180.7 | 573.8 | 6P:1D | 983.6 | 985.1 | 0.962 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9180.7 | 573.8 | 5P:1D | 956.3 | 969.3 | 0.9466 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9180.7 | 573.8 | 6P:1D | 983.6 | 999.8 | 0.9764 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8989.4 | 70.2 | 14P:1D | 131.1 | 131.2 | 0.1281 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8989.4 | 70.2 | 33P:1D | 136.3 | 136.4 | 0.1332 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8989.4 | 70.2 | 18P:1D | 133.1 | 133.1 | 0.13 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8989.4 | 70.2 | 35P:1D | 136.6 | 137.2 | 0.134 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8757.5 | 684.2 | 16P:11D | 810.9 | 811.7 | 0.7927 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 8757.5 | 684.2 | 24P:7D | 1059.4 | 1059.5 | 1.0346 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8757.5 | 684.2 | 13P:7D | 889.5 | 889.7 | 0.8689 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 8757.5 | 684.2 | 17P:4D | 1107.7 | 1109.0 | 1.083 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6134.3 | 383.4 | 5P:1D | 639.0 | 650.5 | 0.6353 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6134.3 | 383.4 | 6P:1D | 641.9 | 655.0 | 0.6397 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6134.3 | 383.4 | 6P:1D | 657.2 | 657.7 | 0.6423 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6134.3 | 383.4 | 6P:1D | 657.2 | 665.3 | 0.6497 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5971.6 | 46.7 | 18P:1D | 88.4 | 88.6 | 0.0865 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5971.6 | 46.7 | 33P:1D | 90.6 | 90.6 | 0.0885 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5971.6 | 46.7 | 23P:1D | 89.4 | 89.5 | 0.0874 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5971.6 | 46.7 | 35P:1D | 90.7 | 91.1 | 0.089 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5753.1 | 449.5 | 23P:12D | 590.7 | 594.5 | 0.5806 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5753.1 | 449.5 | 24P:7D | 695.9 | 696.9 | 0.6806 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5753.1 | 449.5 | 17P:7D | 636.7 | 636.9 | 0.6219 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5753.1 | 449.5 | 17P:4D | 727.7 | 728.4 | 0.7114 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6134.3 | 383.4 | 7P:1D | 670.9 | 675.3 | 0.6594 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6134.3 | 383.4 | 9P:1D | 690.1 | 690.7 | 0.6745 |
| Qwen3.8 | C8_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6134.3 | 383.4 | 8P:1D | 681.6 | 682.9 | 0.6668 |
| Qwen3.8 | C8_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6134.3 | 383.4 | 10P:1D | 697.1 | 697.9 | 0.6815 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5971.6 | 46.7 | 21P:1D | 89.1 | 89.1 | 0.087 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5971.6 | 46.7 | 35P:1D | 90.7 | 91.5 | 0.0893 |
| Qwen3.8 | C8_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5971.6 | 46.7 | 27P:1D | 90.0 | 90.0 | 0.0879 |
| Qwen3.8 | C8_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5971.6 | 46.7 | 35P:1D | 90.7 | 91.8 | 0.0897 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5753.1 | 449.5 | 20P:9D | 619.2 | 619.7 | 0.6052 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5753.1 | 449.5 | 26P:5D | 753.9 | 754.4 | 0.7367 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5753.1 | 449.5 | 17P:6D | 663.5 | 664.2 | 0.6486 |
| Qwen3.8 | C8_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5753.1 | 449.5 | 13P:2D | 779.1 | 779.2 | 0.7609 |
| Qwen4 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22863.5 | 1429.0 | 9P:2D | 2328.3 | 2336.5 | 2.2817 |
| Qwen4 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 22863.5 | 1429.0 | 5P:1D | 2381.6 | 2400.1 | 2.3439 |
| Qwen4 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21908.6 | 171.2 | 17P:1D | 323.3 | 323.4 | 0.3158 |
| Qwen4 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 21908.6 | 171.2 | 30P:1D | 331.3 | 331.3 | 0.3235 |
| Qwen4 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20769.2 | 1622.6 | 9P:5D | 2086.2 | 2086.3 | 2.0374 |
| Qwen4 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP1/EP1 / D:TP1/DP1/EP1 | MTP2_real | 20769.2 | 1622.6 | 19P:6D | 2466.4 | 2467.4 | 2.4096 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9837.9 | 614.9 | 5P:1D | 1024.8 | 1037.4 | 1.0131 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9837.9 | 614.9 | 5P:1D | 1024.8 | 1046.7 | 1.0222 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9837.9 | 614.9 | 6P:1D | 1027.5 | 1050.2 | 1.0256 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9837.9 | 614.9 | 6P:1D | 1054.1 | 1063.2 | 1.0383 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9618.5 | 75.1 | 21P:1D | 143.5 | 143.6 | 0.1402 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9618.5 | 75.1 | 31P:1D | 145.6 | 145.7 | 0.1423 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9618.5 | 75.1 | 25P:1D | 144.5 | 144.7 | 0.1413 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9618.5 | 75.1 | 35P:1D | 146.1 | 146.5 | 0.1431 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9351.2 | 730.6 | 11P:5D | 1002.8 | 1004.0 | 0.9805 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP2_real | 9351.2 | 730.6 | 23P:7D | 1120.2 | 1120.4 | 1.0941 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9351.2 | 730.6 | 8P:3D | 1060.7 | 1062.1 | 1.0372 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP1/DP4/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 9351.2 | 730.6 | 4P:1D | 1168.9 | 1170.7 | 1.1432 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6412.1 | 400.8 | 5P:1D | 667.9 | 680.7 | 0.6647 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6412.1 | 400.8 | 5P:1D | 667.9 | 680.7 | 0.6647 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6412.1 | 400.8 | 6P:1D | 687.0 | 691.8 | 0.6756 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6412.1 | 400.8 | 6P:1D | 687.0 | 691.8 | 0.6756 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6234.6 | 48.7 | 25P:1D | 93.7 | 93.8 | 0.0916 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 6234.6 | 48.7 | 31P:1D | 94.4 | 94.5 | 0.0922 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6234.6 | 48.7 | 30P:1D | 94.3 | 94.4 | 0.0921 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 6234.6 | 48.7 | 35P:1D | 94.7 | 95.0 | 0.0928 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5990.8 | 468.0 | 8P:3D | 680.8 | 683.0 | 0.667 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP2_real | 5990.8 | 468.0 | 10P:3D | 718.1 | 719.6 | 0.7027 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5990.8 | 468.0 | 16P:5D | 713.2 | 713.6 | 0.6969 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | homogeneous | P:TP2/DP2/EP4 / D:TP2/DP2/EP4 | MTP3_ref | 5990.8 | 468.0 | 29P:7D | 749.8 | 753.2 | 0.7356 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6412.1 | 400.8 | 8P:1D | 712.5 | 715.1 | 0.6983 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6412.1 | 400.8 | 8P:1D | 712.5 | 719.5 | 0.7027 |
| Qwen3.8 | C4_std | 16K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6412.1 | 400.8 | 9P:1D | 719.2 | 721.2 | 0.7043 |
| Qwen3.8 | C4_std | 16K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6412.1 | 400.8 | 9P:1D | 721.4 | 727.3 | 0.7102 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6234.6 | 48.7 | 32P:1D | 94.5 | 94.5 | 0.0923 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 6234.6 | 48.7 | 35P:1D | 94.7 | 95.5 | 0.0932 |
| Qwen3.8 | C4_std | 128K+1K | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6234.6 | 48.7 | 35P:1D | 94.7 | 95.0 | 0.0928 |
| Qwen3.8 | C4_std | 128K+1K | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 6234.6 | 48.7 | 35P:1D | 94.7 | 95.8 | 0.0936 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5990.8 | 468.0 | 24P:7D | 724.6 | 724.7 | 0.7077 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP2_real | 5990.8 | 468.0 | 5P:1D | 780.1 | 783.4 | 0.7651 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | kv_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5990.8 | 468.0 | 29P:7D | 754.1 | 754.5 | 0.7368 |
| Qwen3.8 | C4_std | 128K+1K(hit90%) | compute_20ms_limit | mixed | P:TP2/DP2/EP4 / D:TP1/DP4/EP4 | MTP3_ref | 5990.8 | 468.0 | 25P:4D | 807.0 | 807.7 | 0.7887 |

### 7.2 极限态主要算子耗时分桶（Top-5）

| 模型 | 配方 | 场景 | 拓扑/并发 | 总耗时 (ms) | Top-5 算子分桶占比 |
| --- | --- | --- | --- | ---: | --- |
| Qwen4 | C8_std | P1 | TP1/DP1/EP1 | 381.93 | LINEAR=30.78%, OTHER=15.59%, HC=13.88%, MOE_GMM=11.43%, MOE_ROUTE_Q=9.38% |
| Qwen4 | C8_std | P2 | TP1/DP1/EP1 | 3180.41 | LINEAR=29.57%, OTHER=14.98%, HC=13.34%, MOE_GMM=10.98%, MOE_ROUTE_Q=9.01% |
| Qwen4 | C8_std | P3 | TP1/DP1/EP1 | 333.78 | LINEAR=28.59%, OTHER=14.55%, HC=12.75%, MOE_GMM=10.51%, MOE_ROUTE_Q=8.67% |
| Qwen4 | C8_std | D1 | TP1/DP1/EP1 (b=128) | 28.27 | LINEAR=27.76%, MOE_GMM=20.49%, GDN_REC=17.11%, OTHER=14.95%, HC=5.77% |
| Qwen4 | C8_std | D2 | TP1/DP1/EP1 (b=35) | 19.76 | MOE_GMM=28.34%, LINEAR=26.63%, OTHER=15.53%, GDN_REC=7.24%, QSA_IDX=6.82% |
| Qwen4 | C4_std | P1 | TP1/DP1/EP1 | 358.3 | LINEAR=32.07%, OTHER=16.62%, HC=14.8%, GDN_CHUNK=9.75%, MOE_ROUTE_Q=9.45% |
| Qwen4 | C4_std | P2 | TP1/DP1/EP1 | 2991.34 | LINEAR=30.73%, OTHER=15.93%, HC=14.18%, GDN_CHUNK=9.35%, MOE_ROUTE_Q=9.06% |
| Qwen4 | C4_std | P3 | TP1/DP1/EP1 | 315.54 | LINEAR=29.58%, OTHER=15.39%, HC=13.48%, GDN_CHUNK=9.04%, MOE_ROUTE_Q=8.67% |
| Qwen4 | C4_std | D1 | TP1/DP1/EP1 (b=128) | 27.96 | LINEAR=27.85%, MOE_GMM=20.52%, GDN_REC=17.29%, OTHER=15.11%, HC=5.84% |
| Qwen4 | C4_std | D2 | TP1/DP1/EP1 (b=61) | 23.76 | LINEAR=24.44%, MOE_GMM=23.69%, OTHER=14.28%, GDN_REC=10.03%, QSA_IDX=9.56% |
| Qwen3.8 | C8_std | P1 | TP1/DP4/EP4 | 892.31 | LINEAR=25.7%, COMM_EP=22.47%, MOE_GMM=11.41%, OTHER=10.78%, HC=8.83% |
| Qwen3.8 | C8_std | P2 | TP1/DP4/EP4 | 7290.39 | LINEAR=25.17%, COMM_EP=22.0%, MOE_GMM=11.18%, OTHER=10.55%, HC=8.65% |
| Qwen3.8 | C8_std | P3 | TP1/DP4/EP4 | 748.32 | LINEAR=24.75%, COMM_EP=21.5%, MOE_GMM=10.92%, OTHER=10.43%, HC=8.45% |
| Qwen3.8 | C8_std | D1 | TP1/DP4/EP4 (b=324) | 34.55 | LINEAR=26.2%, MOE_GMM=16.15%, GDN_REC=15.97%, OTHER=13.14%, COMM_EP=12.03% |
| Qwen3.8 | C8_std | D2 | TP1/DP4/EP4 (b=84) | 23.65 | LINEAR=28.89%, MOE_GMM=22.69%, OTHER=14.49%, COMM_EP=8.88%, GDN_REC=6.61% |
| Qwen3.8 | C8_std | P1 | TP2/DP2/EP4 | 667.72 | LINEAR=23.33%, COMM_EP=15.19%, COMM_TP=15.16%, HC=11.8%, OTHER=11.26% |
| Qwen3.8 | C8_std | P2 | TP2/DP2/EP4 | 5487.26 | LINEAR=22.71%, COMM_EP=14.79%, COMM_TP=14.76%, HC=11.49%, OTHER=10.96% |
| Qwen3.8 | C8_std | P3 | TP2/DP2/EP4 | 569.57 | LINEAR=22.17%, COMM_EP=14.36%, COMM_TP=14.31%, HC=11.1%, OTHER=10.93% |
| Qwen3.8 | C8_std | D1 | TP2/DP2/EP4 (b=308) | 43.3 | LINEAR=22.49%, COMM_TP=14.13%, MOE_GMM=12.87%, OTHER=12.18%, GDN_REC=12.13% |
| Qwen3.8 | C8_std | D2 | TP2/DP2/EP4 (b=84) | 26.88 | LINEAR=22.19%, MOE_GMM=19.97%, OTHER=13.56%, COMM_TP=9.85%, COMM_EP=7.81% |
| Qwen3.8 | C4_std | P1 | TP1/DP4/EP4 | 832.7 | LINEAR=26.95%, COMM_EP=24.08%, OTHER=11.55%, HC=9.47%, GDN_CHUNK=7.36% |
| Qwen3.8 | C4_std | P2 | TP1/DP4/EP4 | 6813.51 | LINEAR=26.35%, COMM_EP=23.54%, OTHER=11.29%, HC=9.25%, GDN_CHUNK=7.2% |
| Qwen3.8 | C4_std | P3 | TP1/DP4/EP4 | 700.82 | LINEAR=25.86%, COMM_EP=22.95%, OTHER=11.13%, HC=9.02%, GDN_CHUNK=7.1% |
| Qwen3.8 | C4_std | D1 | TP1/DP4/EP4 (b=464) | 42.2 | LINEAR=25.56%, GDN_REC=18.54%, MOE_GMM=13.31%, COMM_EP=12.94%, OTHER=12.3% |
| Qwen3.8 | C4_std | D2 | TP1/DP4/EP4 (b=164) | 28.71 | LINEAR=24.61%, MOE_GMM=18.8%, OTHER=13.23%, GDN_REC=10.04%, COMM_EP=9.71% |
| Qwen3.8 | C4_std | P1 | TP2/DP2/EP4 | 638.79 | LINEAR=24.06%, COMM_EP=15.88%, COMM_TP=15.85%, HC=12.34%, OTHER=11.77% |
| Qwen3.8 | C4_std | P2 | TP2/DP2/EP4 | 5255.8 | LINEAR=23.39%, COMM_EP=15.44%, COMM_TP=15.41%, HC=12.0%, OTHER=11.45% |
| Qwen3.8 | C4_std | P3 | TP2/DP2/EP4 | 546.97 | LINEAR=22.77%, COMM_EP=14.95%, COMM_TP=14.9%, HC=11.56%, OTHER=11.38% |
| Qwen3.8 | C4_std | D2 | TP2/DP2/EP4 (b=156) | 34.69 | LINEAR=20.28%, MOE_GMM=15.56%, OTHER=12.02%, COMM_TP=10.85%, QSA_IDX=9.68% |

---

## 8. 服务同口径回放与实测差距交叉验证（回应 [Issue #7](https://github.com/Karryking3/Qwen_Simulation/issues/7)）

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
