# A5 Qwen4-35B-A3B · C8 & C4 5-Case 校准与极限性能仿真（2026-12-29 / Batch b02）

本目录独立存放 **Ascend A5 Qwen4-35B-A3B** 基于 2026-12-29 晚最新实测 Profiling 的两套版本（**C8 `W4A8C8-PLE-MXFP8`** 与 **C4 `W4A4C4-MXFP4`**）共 **10 组** 校准与极限性能仿真评审报告。

- **C8 完整评审报告（含 5 组并发/时延/Vector/Top16 MFU·MBU）**：[c8/REVIEW.md](./c8/REVIEW.md)
- **C4 完整评审报告（含 5 组并发/时延/Vector/Top16 MFU·MBU）**：[c4/REVIEW.md](./c4/REVIEW.md)
- **方案与教授 Double Check 护栏**：[DESIGN_PLAN.md](./DESIGN_PLAN.md) · [PROF_CARBON_PLAN_REVIEW.md](./PROF_CARBON_PLAN_REVIEW.md)
- **结构化数据与校验产物**：[data/](./data/)（含 `summary_f0_f3.csv`、`service.csv`、`errors.csv`、`top16.csv`、`issue17.csv`、`verify.json`、`SHA256SUMS`）

> **口径与档位说明（一眼看懂表头与 F0 / F3 区别）**
> - **硬件与极限目标**：Ascend A5（`ATLAS_950_486T_96G`，32 有效核 = `432 / 865 / 1730 TOPS` BF16/FP8/FP4；IEEE FP32 `HF32=NO` 按 `27 TOPS` 裸峰计价；HBM 带宽 $H = 4 \times 1024^4\text{ B/s} = 4.398\text{ TB/s}$）；极限目标 **`MFU = 95%`**、**`MBU = 85%`**、**通信/PD/Host 带宽利用率 `0.80`**、**`Vector = 1.5×`** 提速（受 `85% HBM` 字节物理下界保护，严禁 `min(t0, t_target)` 静默截断）。
> - **`B0`（实测基线）**：`195.161.21.37` 2026-12-29 晚实测成绩（纯 P 取 Total 逻辑输入吞吐与 TTFT；纯 D 取 AISBench Stable 窗口有效输出吞吐与 TPOT）。
> - **`Bcal`（校准基线）**：固定原并发 `CC` 与发包率 `RR`，使用实测算子效率回放服务队列，验证步长与队列模型准度。
> - **`V1.5`（仅 Vector 1.5×）**：原负载下仅开启 Vector 1.5× 提速，用于隔离观测纯 Vector 算子优化收益。
> - **`F0-limit`（原负载极限）**：**固定原并发 `CC` 与发包率 `RR` 不变**，将全部算子拉到 95/85/0.80/1.5× 极限。用于**同形状下苹果对苹果对比单算子加速比与 MFU/MBU 变化**（纯 P 因发包率 `RR` 固定，收益主要体现为 **TTFT 大幅下降**）。
> - **`F3`（满压择优最终极限，对外最终极限成绩）**：在全部算子达 `F0-limit` 效率的基础上，**在不触碰时延红线（16K P TTFT < 2s、128K P < 15s、128K 单前缀 P < 7s；纯 D TPOT < 20 ms）且不超显存 KV Bound 的前提下，重搜最优并发 `CC` 与发包率 `RR`**，打满整卡极限吞吐。
> - **Top16 耗时口径**：全部按**一次 forward（或 D 整步 service step）的累计耗时 = `单次耗时 × 每步调用次数`** 统计与排序，严格满足阶段恒等式 `T_stage = Top16 + Tail − O（跨流重叠） + G（调度空泡）`。
> - **算子类别口径（严格依据 Ascend Profiler 硬件 `Accelerator Core` 字段）**：`Cube` = 纯矩阵核（`AI_CORE`）；`CV 融合` = 矩阵+向量混合核（`MIX_AIC`，如 `GenericBlockSparseAttention`、`TextGatedResidual`、`QuantLightningIndexerV2`、`ChunkGatedDeltaRuleFwd`、`gdn_recoverssm_verify_chunked_kernel`、C8 `GroupedMatmul`）；`Vector` = 纯向量核（`AI_VECTOR_CORE` / `MIX_AIV`）；`AI_CPU` = Host/AI_CPU 元数据或传输核。

## 一、C8（`W4A8C8-PLE-MXFP8`）5-Case 端到端核心成绩总表

| Case | 并发与负载变化 (B0 → F3) | 核心时延变化 (B0 → F0-limit → F3) | 实测 B0 (TPS/卡) | 校准 Bcal (TPS/卡) | 仅 Vector V1.5 (TPS/卡) | 原负载极限 F0-limit (较 B0) | **满压择优最终极限 F3 (较 B0)** | Vector 单步提速 | 详情 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [`16k-1-pure-p`](./c8/REVIEW.md#case-1-16k-1-pure-p) | CC `111→128`, RR `2.30→2.82/s` | TTFT `609.6 → 352.7 → 353.6 ms` | 37,622.3 | 37,684.3 | 37,692.6 | 37,699.6 (+0.2%) | **46,219.7 (+22.9% / 1.23×)** | 1.15× | [Top16/明细](./c8/calls/16k-1-pure-p.md) |
| [`16k-1k-pure-d`](./c8/REVIEW.md#case-2-16k-1k-pure-d) | CC `128→128` (槽位 `128→128`, KV `61.2%→48.0%`) | TPOT `18.10 → 13.23 → 13.23 ms` | 8,607.1 | 9,626.5 | 10,558.2 | 13,760.1 (+59.9%) | **13,760.1 (+59.9% / 1.60×)** | 1.11× | [Top16/明细](./c8/calls/16k-1k-pure-d.md) |
| [`128k-1-pure-p`](./c8/REVIEW.md#case-3-128k-1-pure-p) | CC `20→96`, RR `0.24→0.33/s` | TTFT `9162.7 → 3059.0 → 3059.0 ms` | 30,803.2 | 31,726.4 | 31,758.7 | 31,821.2 (+3.3%) | **42,621.9 (+38.4% / 1.38×)** | 1.15× | [Top16/明细](./c8/calls/128k-1-pure-p.md) |
| [`128k-1-single-prefix-pure-p`](./c8/REVIEW.md#case-4-128k-1-single-prefix-pure-p) | CC `50→32`, RR `2.07→2.79/s` | TTFT `4384.3 → 357.5 → 359.5 ms` | 252,946.0 | 269,112.8 | 271,756.7 | 272,034.4 (+7.5%) | **365,077.3 (+44.3% / 1.44×)** | 1.14× | [Top16/明细](./c8/calls/128k-1-single-prefix-pure-p.md) |
| [`128k-1k-pure-d`](./c8/REVIEW.md#case-5-128k-1k-pure-d) | CC `46→30` (槽位 `35→30`, KV `99.6%→84.8%`) | TPOT `10.20 → 9.35 → 7.54 ms` | 3,818.8 | 3,544.6 | 3,666.5 | 4,748.6 (+24.3%) | **5,778.3 (+51.3% / 1.51×)** | 1.05× | [Top16/明细](./c8/calls/128k-1k-pure-d.md) |

## 二、C4（`W4A4C4-MXFP4`）5-Case 端到端核心成绩总表

| Case | 并发与负载变化 (B0 → F3) | 核心时延变化 (B0 → F0-limit → F3) | 实测 B0 (TPS/卡) | 校准 Bcal (TPS/卡) | 仅 Vector V1.5 (TPS/卡) | 原负载极限 F0-limit (较 B0) | **满压择优最终极限 F3 (较 B0)** | Vector 单步提速 | 详情 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [`16k-1-pure-p`](./c4/REVIEW.md#case-1-16k-1-pure-p) | CC `111→111`, RR `2.03→2.47/s` | TTFT `1339.9 → 403.2 → 405.5 ms` | 33,052.2 | 32,519.8 | 33,265.5 | 33,273.6 (+0.7%) | **40,535.7 (+22.6% / 1.23×)** | 1.17× | [Top16/明细](./c4/calls/16k-1-pure-p.md) |
| [`16k-1k-pure-d`](./c4/REVIEW.md#case-2-16k-1k-pure-d) | CC `128→128` (槽位 `128→128`, KV `40.3%→25.8%`) | TPOT `17.20 → 12.78 → 12.78 ms` | 9,460.8 | 10,093.4 | 11,077.5 | 14,293.2 (+51.1%) | **14,293.2 (+51.1% / 1.51×)** | 1.11× | [Top16/明细](./c4/calls/16k-1k-pure-d.md) |
| [`128k-1-pure-p`](./c4/REVIEW.md#case-3-128k-1-pure-p) | CC `20→64`, RR `0.21→0.27/s` | TTFT `7117.5 → 3651.8 → 3651.8 ms` | 26,598.0 | 26,885.9 | 26,912.1 | 26,956.4 (+1.3%) | **35,689.8 (+34.2% / 1.34×)** | 1.15× | [Top16/明细](./c4/calls/128k-1-pure-p.md) |
| [`128k-1-single-prefix-pure-p`](./c4/REVIEW.md#case-4-128k-1-single-prefix-pure-p) | CC `50→96`, RR `1.80→2.24/s` | TTFT `4355.8 → 445.2 → 446.0 ms` | 221,189.9 | 229,946.2 | 235,988.7 | 236,175.3 (+6.8%) | **293,080.6 (+32.5% / 1.33×)** | 1.11× | [Top16/明细](./c4/calls/128k-1-single-prefix-pure-p.md) |
| [`128k-1k-pure-d`](./c4/REVIEW.md#case-5-128k-1k-pure-d) | CC `128→64` (槽位 `63→64`, KV `98.5%→97.3%`) | TPOT `14.00 → 9.58 → 9.14 ms` | 4,256.6 | 5,034.8 | 5,319.8 | 7,836.6 (+84.1%) | **10,060.2 (+136.3% / 2.36×)** | 1.07× | [Top16/明细](./c4/calls/128k-1k-pure-d.md) |

## 三、C8 vs C4 最终极限 `F3` 横向对比与显存 KV Bound 结论

| Case | C8 最终极限 F3 (TPS/卡) | C4 最终极限 F3 (TPS/卡) | C4 相对 C8 | 关键物理原因 |
| --- | ---: | ---: | ---: | --- |
| `16k-1-pure-p` | 46,219.7 | 40,535.7 | **-12.3%** | P 阶段算力/量化开销：C4 含额外动态量化与 FP32 Hadamard 旋转 |
| `16k-1k-pure-d` | 13,760.1 | 14,293.2 | **+3.9%** | C4 权重/KV 访存减半，同 CC=128 下单步更快（TPOT 12.78 vs 13.06 ms） |
| `128k-1-pure-p` | 42,621.9 | 35,689.8 | **-16.3%** | C4 纯 P 含动态量化与 FP32 旋转算子（27 TOPS 瓶颈） |
| `128k-1-single-prefix-pure-p` | 365,077.3 | 293,080.6 | **-19.7%** | 同上，C4 前缀场景 `Cast` 占比偏高 |
| `128k-1k-pure-d` | 5,778.3 | 10,060.2 | **+74.1%** | **C4 KV 池容量 8.70M（C8 4.68M 的 1.86×）**，显存上限并发 64 vs 30 路 |

### 显存 KV Bound 核验（纯 D 128K）

- **C4**：KV 池容量 **`8,698,578` tokens**，显存硬上限 `slots = 65`（`kv_pct = 98.80%`）；原负载 `CC = 128` 实跑 65 路（63 路排队）；`F3` 重搜最优打在 **`CC = 64`**（`kv_pct = 97.28%`，`waiting = 0`，`TPOT = 9.14 ms`，`Stable TPS = 10,077.7`）。
- **C8**：KV 池容量 **`4,679,417` tokens**，显存硬上限 `slots = 35`（`kv_pct = 98.90%`）；原负载 `CC = 46` 实跑 35 路（11 路排队）；`F3` 重搜最优打在 **`CC = 30`**（`kv_pct = 84.77%`，`waiting = 0`，`TPOT = 7.54 ms`，`Stable TPS = 5,778.3`）。
