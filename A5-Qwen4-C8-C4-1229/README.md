# A5 Qwen4-35B-A3B · C8 & C4 5-Case 校准与极限性能仿真（2026-12-30 / Batch `b03` 全量对齐版）

本目录独立存放 **Ascend A5 Qwen4-35B-A3B** 基于 2026-12-29 晚实测 Profiling 的两套版本（**C8 `W4A8C8-PLE-MXFP8`** 与 **C4 `W4A4C4-MXFP4`**）共 **10 组** 校准与极限性能仿真评审报告（**Batch `b03`**：已完成全部 7 项 MFU/MBU 口径、双层 HBM/GM 访存模型与 128K Prefill 分 chunk 耗时校准闭环）。

- **C8 完整评审报告（含 5 组并发/时延/Vector & CV/Top16 MFU·双层 MBU）**：[c8/REVIEW.md](./c8/REVIEW.md)
- **C4 完整评审报告（含 5 组并发/时延/Vector & CV/Top16 MFU·双层 MBU）**：[c4/REVIEW.md](./c4/REVIEW.md)
- **独立终审裁决（`PASS_WITH_NOTES`）**：[教授 b03 终审](./PROF_CARBON_B03_VERDICT.md) · [QA b03 终审](./QA_B03_VERDICT.md) · [b03 本地校准验证](./B03_LOCAL_VALIDATION.md)
- **初始方案与首轮护栏留痕**：[DESIGN_PLAN.md](./DESIGN_PLAN.md) · [PROF_CARBON_PLAN_REVIEW.md](./PROF_CARBON_PLAN_REVIEW.md)
- **结构化数据与校验产物**：[data/](./data/)（含 `summary_f0_f3.csv`、`service.csv`、`errors.csv`、`top16.csv`、`issue17.csv`、`verify.json`、`SHA256SUMS`）

> **口径与档位说明（Batch `b03` 全量 7 项对齐版 · 一眼看懂表头与 F0 / F3 / 双层 MBU）**
> - **硬件与极限目标**：Ascend A5（`ATLAS_950_486T_96G`，32 有效核 @ 1.65 GHz = **`432 / 865 / 1730 TOPS`** BF16/FP8/FP4；IEEE FP32 `HF32=NO` = `27 TOPS`，`HF32=YES` = `216 TOPS`；与历史 28 核 `378/756/1512 TOPS` 换算比为 `32/28 = 1.1429×`；HBM 带宽 $H = 4 \times 1024^4\text{ B/s} = 4.398\text{ TB/s}$）；极限目标 **`MFU = 95%`**、**`MBU = 85%`**、**通信/PD/Host 带宽利用率 `0.80`**、**`Vector = 1.5×`** 提速（零 `min(t0, t_target)` 截断）。
> - **`B0`（实测基线）** → **`Bcal`（分 chunk/形状校准基线）** → **`V1.5`（仅纯 Vector 1.5×）** → **`F0-limit`（固定原并发/发包率的全算子极限，用于同形状单算子苹果对苹果对比）** → **`F3`（满压择优最终极限：在满足 TTFT/TPOT SLO 与显存 KV Bound 下重搜最优 `CC/RR` 的对外最终极限成绩）**。
> - **外存 HBM MBU vs 多核分块 GM(L2+HBM) MBU（严格正交）**：
>   - 主值 `a% → b%` 为 **外部必选 HBM MBU**（`B_est / (H × 耗时)`，用于 `85% HBM` Roofline 物理下界，包含 QLIv2/LIv2 Decode `S1_BASE_SIZE=4` 组内 K 复用与全量 Triton HC 结构字节）；
>   - 括号内 `*(GM分块: c%, L2≈d%)*` 为 **多核 2D 分块 + Workspace 的 `L1←GM(L2+HBM)` 等效带宽占比与隐含 L2 命中率**（用于同 `.12` 历史 Memory PMU 实测直接对账，如 TGR `1,648.5 MB` vs 实测 `1,637 MB`）。
> - **Top16 耗时与算子类别**：按**一次 forward（或 D 整步）累计耗时 = `单次 × 次数`** 排序，满足 `T_stage = Top16 + Tail − O + G`；类别严格取自 Profiler 硬件 `Accelerator Core`（`Cube = AI_CORE`、`CV 融合 = MIX_AIC`、`Vector = AI_VECTOR_CORE / MIX_AIV`、`AI_CPU`）。

## 一、C8（`W4A8C8-PLE-MXFP8`）5-Case 端到端核心成绩总表

| Case | 并发与负载变化 (B0 → F3) | 核心时延变化 (B0 → F0-limit → F3) | 实测 B0 (TPS/卡) | 校准 Bcal (TPS/卡) | 仅 Vector V1.5 (TPS/卡) | 原负载极限 F0-limit (较 B0) | **满压择优最终极限 F3 (较 B0)** | 纯 Vector 单步提速 | 详情 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [`16k-1-pure-p`](./c8/REVIEW.md#case-1-16k-1-pure-p) | CC `111→128`, RR `2.30→2.98/s` | TTFT `609.6 → 335.1 → 338.2 ms` | 37,622.3 | 37,684.3 | 37,687.7 | 37,703.0 (+0.2%) | **48,868.7 (+29.9% / 1.30×)** | 1.15× | [Top16/明细](./c8/calls/16k-1-pure-p.md) |
| [`16k-1k-pure-d`](./c8/REVIEW.md#case-2-16k-1k-pure-d) | CC `128→128` (槽位 `128→128`, KV `61.2%→48.0%`) | TPOT `18.10 → 11.44 → 11.44 ms` | 8,607.1 | 9,626.5 | 9,898.1 | 15,874.2 (+84.4%) | **15,874.2 (+84.4% / 1.84×)** | 1.12× | [Top16/明细](./c8/calls/16k-1k-pure-d.md) |
| [`128k-1-pure-p`](./c8/REVIEW.md#case-3-128k-1-pure-p) | CC `20→20`, RR `0.24→0.34/s` | TTFT `9162.7 → 2908.2 → 2908.2 ms` | 30,803.2 | 31,728.5 | 31,741.7 | 31,835.7 (+3.4%) | **44,853.6 (+45.6% / 1.46×)** | 1.15× | [Top16/明细](./c8/calls/128k-1-pure-p.md) |
| [`128k-1-single-prefix-pure-p`](./c8/REVIEW.md#case-4-128k-1-single-prefix-pure-p) | CC `50→32`, RR `2.07→2.90/s` | TTFT `4384.3 → 344.3 → 346.8 ms` | 252,946.0 | 269,112.8 | 271,704.9 | 272,071.7 (+7.6%) | **379,921.9 (+50.2% / 1.50×)** | 1.14× | [Top16/明细](./c8/calls/128k-1-single-prefix-pure-p.md) |
| [`128k-1k-pure-d`](./c8/REVIEW.md#case-5-128k-1k-pure-d) | CC `46→30` (槽位 `35→30`, KV `99.6%→84.8%`) | TPOT `10.20 → 8.80 → 7.06 ms` | 3,818.8 | 3,544.6 | 3,616.5 | 4,996.9 (+30.9%) | **6,097.1 (+59.7% / 1.60×)** | 1.08× | [Top16/明细](./c8/calls/128k-1k-pure-d.md) |

## 二、C4（`W4A4C4-MXFP4`）5-Case 端到端核心成绩总表

| Case | 并发与负载变化 (B0 → F3) | 核心时延变化 (B0 → F0-limit → F3) | 实测 B0 (TPS/卡) | 校准 Bcal (TPS/卡) | 仅 Vector V1.5 (TPS/卡) | 原负载极限 F0-limit (较 B0) | **满压择优最终极限 F3 (较 B0)** | 纯 Vector 单步提速 | 详情 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [`16k-1-pure-p`](./c4/REVIEW.md#case-1-16k-1-pure-p) | CC `111→111`, RR `2.03→2.59/s` | TTFT `1339.9 → 385.4 → 387.2 ms` | 33,052.2 | 32,519.8 | 33,261.8 | 33,276.3 (+0.7%) | **42,355.0 (+28.1% / 1.28×)** | 1.17× | [Top16/明细](./c4/calls/16k-1-pure-p.md) |
| [`16k-1k-pure-d`](./c4/REVIEW.md#case-2-16k-1k-pure-d) | CC `128→128` (槽位 `128→128`, KV `40.3%→25.8%`) | TPOT `17.20 → 11.18 → 11.18 ms` | 9,460.8 | 10,093.4 | 10,386.8 | 16,293.4 (+72.2%) | **16,293.4 (+72.2% / 1.72×)** | 1.11× | [Top16/明细](./c4/calls/16k-1k-pure-d.md) |
| [`128k-1-pure-p`](./c4/REVIEW.md#case-3-128k-1-pure-p) | CC `20→128`, RR `0.21→0.29/s` | TTFT `7117.5 → 3506.2 → 3506.2 ms` | 26,598.0 | 26,885.9 | 26,898.5 | 26,966.5 (+1.4%) | **37,368.5 (+40.5% / 1.40×)** | 1.14× | [Top16/明细](./c4/calls/128k-1-pure-p.md) |
| [`128k-1-single-prefix-pure-p`](./c4/REVIEW.md#case-4-128k-1-single-prefix-pure-p) | CC `50→96`, RR `1.80→2.35/s` | TTFT `4355.8 → 425.8 → 427.9 ms` | 221,189.9 | 229,946.2 | 235,947.4 | 236,216.6 (+6.8%) | **307,819.6 (+39.2% / 1.39×)** | 1.11× | [Top16/明细](./c4/calls/128k-1-single-prefix-pure-p.md) |
| [`128k-1k-pure-d`](./c4/REVIEW.md#case-5-128k-1k-pure-d) | CC `128→64` (槽位 `63→64`, KV `98.5%→97.3%`) | TPOT `14.00 → 9.12 → 8.70 ms` | 4,256.6 | 5,034.8 | 5,179.2 | 8,241.5 (+93.6%) | **10,585.0 (+148.7% / 2.49×)** | 1.10× | [Top16/明细](./c4/calls/128k-1k-pure-d.md) |

## 三、C8 vs C4 最终极限 `F3` 横向对比与显存 KV Bound 结论

| Case | C8 最终极限 F3 (TPS/卡) | C4 最终极限 F3 (TPS/卡) | C4 相对 C8 | 关键物理原因 |
| --- | ---: | ---: | ---: | --- |
| `16k-1-pure-p` | 48,868.7 | 42,355.0 | **-13.3%** | P 阶段算力/向量开销：C4 含额外动态量化与 FP32 Hadamard 旋转（27 TOPS）及 GBSA 解包向量开销 |
| `16k-1k-pure-d` | 15,874.2 | 16,293.4 | **+2.6%** | C4 权重/KV 访存减半，同 CC=128 下单步更快（注：16K D 含 TGR `l=0` 理想重叠上限，见报告边界提示） |
| `128k-1-pure-p` | 44,853.6 | 37,368.5 | **-16.7%** | C4 纯 P 含动态量化、FP32 旋转算子（27 TOPS）与 GBSA 核内 FP4 解包向量瓶颈 |
| `128k-1-single-prefix-pure-p` | 379,921.9 | 307,819.6 | **-19.0%** | 同上，C4 前缀场景 `Cast` 与 GBSA 向量占比偏高 |
| `128k-1k-pure-d` | 6,097.1 | 10,585.0 | **+73.6%** | **C4 KV 池容量 8.70M（C8 4.68M 的 1.86×）**，显存上限并发 64 vs 30 路 |

### 显存 KV Bound 核验（纯 D 128K）

- **C4**：KV 池容量 **`8,698,578` tokens**，显存硬上限 `slots = 65`（`kv_pct = 98.80%`）；原负载 `CC = 128` 实跑 65 路（63 路排队）；`F3` 重搜最优打在 **`CC = 64`**（`kv_pct = 97.28%`，`waiting = 0`，`TPOT = 8.69 ms`，`Stable TPS = 10,585.0`）。
- **C8**：KV 池容量 **`4,679,417` tokens**，显存硬上限 `slots = 35`（`kv_pct = 98.90%`）；原负载 `CC = 46` 实跑 35 路（11 路排队）；`F3` 重搜最优打在 **`CC = 30`**（`kv_pct = 84.77%`，`waiting = 0`，`TPOT = 7.15 ms`，`Stable TPS = 6,097.1`）。

## 四、Batch `b03` 全量 7 项 MFU/MBU 与耗时校准闭环摘要

| # | 对齐项 | `b02` 原偏差 | `b03` 修正机制与核验结果 |
|---|---|---|---|
| **1** | **QLIv2 & LIv2 Decode K 复用** | MBU 高估 ~3×（C8 128K `draft1 LIv2` 达 `101.94%` 超光速） | 依据 `.37` CANN `9.3.0.P253` `S1_BASE_SIZE=4` 外循环搬 K+Scale，剔除图补齐空槽（`valid`）并计入 Cube `M=16` 对齐；108 条超带宽告警 100% 归零，70,714 条外部 Decode 对齐一致（C8 128K `draft1 LIv2` MBU → `33.02%`，`verify QLIv2` C8 `60.48% → 19.65%`、C4 `25.27% → 8.23%`）。 |
| **2** | **`TextGatedResidual` (TGR)** | 缺 MFU，MBU 与 GM PMU 差 6~7× | 补齐双投影 BF16 FLOPs（`4 × valid × 8192 × 256`，`432 TOPS`，128K P `MFU ≈ 41.6%`）；正交输出外部 HBM `MBU_est`（`~10.3%`）与 `2D 128×128 + workspace` 多核分块 `B_gm_est`（128K P `1,648.5 MB` vs `.12` 实测 `1,637 MB`，隐含 L2 命中率 `89.4%`）。 |
| **3** | **矩阵乘（`QuantBatchMatmulV3`/`MatMulV3`/`GMM`）** | 外部 HBM MBU 与 `.12` GM PMU 差 5~7.6× | Roofline `t_m` 严守必选外部 HBM 流量（防止 `98% MFU` 算力核被 L2 流量误判为带宽受限），同时在表内并列输出多核 2D 分块 `GM 分块 MBU` 与隐含 L2 命中率（`~83%~89%`）。 |
| **4** | **Prefill `Union GBSA` & `QLIv2 C4`** | 跨版本参数差异 | `.37` 双容器源码确认当前 r369 常规路径为 `S1=4`（非历史 Wave31 `S1=32`），`Union8×4` 仅在 Prefill 启用、Decode GBSA 保持 `[1,4]` 逐 query 独立访存。 |
| **5** | **Triton `HC` 缺失 Shape & `GDN` FLOPs** | Decode 7 种 HC 算子 0 字节；GDN 缺 MFU | 按模型结构 `d=8192` 与 `valid/T` 补齐全部 7 种 Triton HC 算子访存字节（0 缺失）；为 `ChunkGatedDeltaRuleFwd` 与 `gdn_recoverssm_verify_chunked_kernel`（`MIX_AIC`）补齐 `432 TOPS` 等效 FLOPs。 |
| **6** | **32 核硬件峰值统一** | 外部旧表曾用 28 核 `378/756/1512` 与 `189` FP32 | 实测 `MatMulV3 BF16` 持续算力达 `429.05 TFLOPS`（32 核 `432.5T` 的 `99.19%`），统一锁定 32 核 `27 (IEEE FP32) / 216 (HF32) / 432 / 865 / 1730 TOPS` 与 `H = 4 TiB/s`。 |
| **7** | **128K Prefill 分 chunk `Bcal` 校准** | 长上下文算子 `Bcal` 低估 `-12.8%~-26.6%` | 在 `train` 集按因果工作量非负线性回归外推 `test` chunk（10,821 条 test 盲测零泄露）：C4 `QLIv2` `-26.63% → -0.47%`、`Cast` `-23.85% → -0.47%`，C8 `LIv2` `-19.45% → +0.88%`、`GBSA` `-12.76% → -2.21%`。 |
