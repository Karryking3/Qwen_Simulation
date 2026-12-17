# Ascend A5 (950DT) 实测校准与 Qwen4 / Qwen3.8 C8 vs C4 仿真发布 (2026-12-17)

本目录归档了 **2026-12-17** 基于 Ascend PyTorch Profiler 实测轨迹与线上 vLLM 运行日志完成校准的 TensorCast 仿真补丁、量化/KV 池化脚本、模型配置、9 锚点校准验证结果，以及重新生成的 **`C8 (W4A8C8)` / `C4 (W4A4C4)`** 全量仿真数据集。

- 完整技术评测与全量表格见：[CALIBRATION_AND_C8_C4_REPORT.md](CALIBRATION_AND_C8_C4_REPORT.md)
- 全部校准数据（7 个 CSV）：[data/](data/)
- 源码补丁与物理算子模型：[patches/](patches/)
- 可复现脚本（量化配方、KV Slab 池化、验证与扫描）：[scripts/](scripts/)
- 模型结构配置：[Qwen4-35B-A3B config.json](configs/Qwen4-35B-A3B/config.json) · [Qwen3.8-Flash-Next config.json](configs/Qwen3.8-Flash-Next/config.json)

---

## 一、目录结构

```text
A5-C8-C4-Calibration/
├── README.md                                  # 本说明：校准方法、改动清单、精度验证与复现指南
├── CALIBRATION_AND_C8_C4_REPORT.md            # 完整评测报告（7大根因、9锚点、KV池化、C8 vs C4 对比与算子拆解）
├── data/
│   ├── validation_anchors.csv                 # 9 组实测 Profiling 锚点校准前后误差对比
│   ├── qwen4_c8_c4_summary.csv                # Qwen4-35B-A3B 单卡 P/D (C8_prof / C8_std / C4_std) 汇总 (89 行)
│   ├── qwen4_decode_curves.csv                # Qwen4-35B-A3B Decode 并发扫描曲线 (164 行)
│   ├── qwen38_c8_c4_topologies.csv            # Qwen3.8-Flash-Next 四卡跨拓扑 P/D 对比 (90 行)
│   ├── qwen38_best_c8_c4.csv                  # Qwen3.8-Flash-Next 四卡各场景最优拓扑胜出表 (30 行)
│   ├── joint_pd_summary.csv                   # 联合 P:D 最优配比与单卡有效输出吞吐 (32 行)
│   └── operator_breakdowns.csv                # 核心配置算子桶耗时拆解 (258 行)
├── patches/
│   ├── msmodeling_a5_c8_c4_calibration.patch  # 基于 msModeling 结构性与算子注册的 diff 补丁
│   ├── a5_qwen4_calibration.py                # Ascend A5 (ATLAS_950_486T_96G) 物理校准算子/通信 estimator
│   └── base_commits.txt                       # 上游基线 (04d6f187) 与 cherry-pick 提交说明
├── scripts/
│   ├── cache_slab.py                          # 复刻 vllm-ascend Qwen4KVCacheLayout 的物理 HBM KV 池容量模型
│   ├── calib_quant.py                         # 对齐 ModelSlim 的混合精度量化映射 (c8_prof / c8 / c4)
│   ├── compact_calib.py                       # Meta-lowering 压缩/直接线性层适配
│   ├── short_calib.py                         # A5_950DT 运行时带宽与校准环境安装
│   ├── validate_calibration.py                # 9 锚点校准前后对比验证脚本
│   └── run_calibrated_sweeps.py               # C8 / C4 全量 Prefill、Decode 与算子拆解主扫描脚本
└── configs/
    ├── Qwen4-35B-A3B/config.json              # Qwen4-35B-A3B 模型结构配置
    └── Qwen3.8-Flash-Next/config.json         # Qwen3.8-Flash-Next 模型结构配置
```

---

## 二、这次是怎么校准的（三层闭环校准方法）

历史未校准 TensorCast 模型在 Ascend A5 上相比实测 Profiling 普遍偏低 **`14.61% ~ 54.66%`**（例如 Qwen4 Prefill P2 仅预测 `219.92 ms` vs 实测 `485.00 ms`，Decode D1 仅预测 `25.60 ms` vs 实测 `47.90 ms`）。本次基于 **3 份 Ascend PyTorch Profiler 实测轨迹**（Qwen4-35B-A3B W4A8C8 单卡 + Qwen3.8-Flash-Next 4 卡 `TP2/DP2/EP4` W4A8C8）及线上 vLLM 日志，采用 **“结构修复 -> 物理算子/通信校准 -> 物理 KV 池化与调度对齐”** 三层闭环方法：

1. **第一层：抽取 9 组跨场景锚点与修复图/路由 Bug**
   - 覆盖 Qwen4 单卡 P1/P2/D1/D2 与 Qwen3.8 四卡 P1/P2/D1/D2 共 **9 个实测锚点**（见 [validation_anchors.csv](data/validation_anchors.csv)），保证单步延迟、上下文扩展趋势、算子桶占比同时收敛，而非单一全局乘子拟合。
2. **第二层：算子级与通信级物理模型校准（`TENSOR_CAST_A5_CALIB=1`）**
   - 在 [a5_qwen4_calibration.py](patches/a5_qwen4_calibration.py) 中，针对 `ATLAS_950_486T_96G` 为 8 类核心算子与集合通信注册物理效率/带宽/延迟 estimator（可通过 `TENSOR_CAST_A5_CALIB=0` 一键回退至未校准基线做 A/B 对照）。
3. **第三层：真实服务参数与物理 HBM Slab 容量对齐**
   - 在 [cache_slab.py](scripts/cache_slab.py) 中复刻 `vllm-ascend` 的 `Qwen4KVCacheLayout`，精确计入 `bfloat16` Mamba SSM/Conv 状态预留、`private_qsa_page_bytes` 及 C8/C4 `block_size`，并与真实线上 **MTP2** 接受率（而非理想 MTP3 2.8~3.1）对齐。

---

## 三、校准了哪些（七大失真根因与参数明细）

### 3.1 修复的结构性与配置根因（对应 [msmodeling_a5_c8_c4_calibration.patch](patches/msmodeling_a5_c8_c4_calibration.patch)）

1. **GDN Linear Attention Recurrent 路由缺失 & MTP 状态 3 倍误放大**
   - `tensor_cast/core/input_generator.py`：补充 `"qwen4_exp"`、`"qwen4_exp_text"`、`"qwen4_moe"`、`"qwen4_moe_text"` 至 `kv_cache_excluded_layer_indices` 以及 `generate_inputs` / `generate_inputs_varlen` 的 `cache_position` 注入，修正 Decode 未命中 `linear_attn_recurrent_gated_delta_rule` 而误走 `chunk` 路径的问题。
   - `tensor_cast/transformers/builtin_model/qwen4_exp.py`、`qwen4_moe.py`：MTP Decode 中保留 `(B_seq, q_len)` 批维度，消除将 GDN recurrent 状态读写误放大 `q_len=3` 倍的失真；并兼容 `**kwargs`（`output_hidden_states`）与 `TENSOR_CAST_PLE_DDR_GBPS`。
2. **PLE 主表 DDR 带宽与查找开销建模**
   - `tensor_cast/ops/qwen4_exp.py` 与 `tensor_cast/performance_model/builtin_model/qwen4_exp.py`：新增 `qwen4_ple_ddr_lookup` 算子与解析 estimator（MXFP8 `1.03125 B/elem` + 静态延迟），体现 PLE 常驻 DDR 查表代价。
3. **QSA 稀疏注意力真实字节率（MXFP8 / MXFP4）**
   - `tensor_cast/performance_model/__init__.py`：在 `_estimate_qsa_sparse_attention_breakdown` 中新增 `kv_element_bytes` 与 `TENSOR_CAST_QSA_KV_BYTES` 支持，将 GBSA KV 读取从默认 BF16 `2.0 B` 修正为 MXFP8 **`1.03125 B`**（C8）与 MXFP4 **`0.53125 B`**（C4）。
4. **QSA Indexer 4-Head TP 复制与 MTP Prefill 层开销**
   - `qwen4_exp.py` / `qwen4_moe.py`：启用 `TENSOR_CAST_REPLICATE_QSA_INDEXER=1`，匹配 Ascend 实际 `[T, 4, 128]` 4-head 复制逻辑；Prefill 计入实际运行的 +1 层 MTP QSA+MoE 开销。
5. **ModelSlim 真实混合精度映射**（[calib_quant.py](scripts/calib_quant.py)）
   - 按权重 `quant_model_description.json` 对齐 `shared_expert`、`o_proj`、`in_proj_qkv/z`、`ple` 等真实量化精度（`W8A8_MXFP` / `BF16`）；为 C4 的 `W4A4_MXFP` 显式设置权重与动态激活 `QuantGranularity.PER_GROUP`。
6. **物理 HBM KV Slab 容量与 MTP2 对齐**（[cache_slab.py](scripts/cache_slab.py)）
   - 对齐 `--mamba-ssm-cache-dtype bfloat16` 与真实 MTP2 接受率（Qwen4 `2.561 D1 / 2.494 D2 (C8)`、`2.395 (C4)`；Qwen3.8 `2.413 D1 / 2.247 D2`）。

### 3.2 `a5_qwen4_calibration.py` 算子与通信校准明细

| 算子 / 通信类别 | 注册目标 (`ATLAS_950_486T_96G`) | 校准关键物理参数 |
|---|---|---|
| **PLE DDR 查找** | `qwen4_ple_ddr_lookup` | `1.03125 B/elem` + `12 us` 静态开销 + 实测主机 DDR 带宽 |
| **QSA GBSA 注意力** | `qsa_sparse_attention` | Prefill 计入 union-block gather 扩倍效应与 `meta_s`；Decode `0.73 TB/s` 有效 gather 带宽、`92 TFLOPS` MMA、`48 us` 静态开销 |
| **QSA Indexer** | `qsa_indexer` | 按 `TENSOR_CAST_QSA_KV_BYTES` 缩放访存，Prefill/Decode 分档计算 MMA/GP/HBM 利用率 |
| **GDN 线性注意力** | `linear_attn_recurrent_gated_delta_rule` / `chunk` / aux | Decode paged FP32 state RW `1.54 TB/s` + `11 us`；Prefill chunk `mma_eff=0.34, mem_eff=0.34` |
| **Hyper-Connection** | `grouped_rmsnorm` / `hc_gated_stream_mean` | Prefill `gp_eff=0.62, mem_eff=0.60`；Decode `gp_eff=0.36, mem_eff=0.36, +1.5 us` |
| **MoE GMM & Routing** | `grouped_matmul_*` / `init_routing_v2` / `dynamic_quantize_*` | Prefill 计入 SwiGLU 中间激活额外读写；Decode `mma_eff=0.70, mem_eff=0.78, +8 us` |
| **稠密线性层** | `aten.mm` / `addmm` / `bmm` vs `w*_mxfp_linear` | Prefill BF16 MatMulV3 `mma_eff=0.39` vs MXFP QuantBatchMatmulV3 `mma_eff=0.92` |
| **集合通信 (EP4 / TP)** | `CommAnalyticModel.process_op` | EP4 `all_to_all` 小包 `16 us + 135 GB/s`（大包 `18 us + 680 GB/s`）；TP `all_reduce` 因子 `1.35`（`480~1400 GB/s`） |

---

## 四、校准精度验证与 KV 池化校对

### 4.1 9 组 Profiling 锚点校准前后误差 ([validation_anchors.csv](data/validation_anchors.csv))

| 用例 | 模型 | 拓扑 | 阶段 | 负载 `(q_len, seq_len, b)` | 实测 (ms) | 未校准 (ms) | 未校准误差 | **校准后 (ms)** | **校准后误差** |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| `Q4_P1_c0` | Qwen4-35B-A3B | TP1/DP1/EP1 | Prefill | `(8192, 8192, 1)` | 405.00 | 211.00 | -47.90% | **388.78** | **-4.01%** |
| `Q4_P1_c8K` | Qwen4-35B-A3B | TP1/DP1/EP1 | Prefill | `(8192, 16384, 1)` | 414.00 | 213.09 | -48.53% | **405.80** | **-1.98%** |
| `Q4_P2_avg` | Qwen4-35B-A3B | TP1/DP1/EP1 | Prefill | `(8192, 69632, 1)` | 485.00 | 219.92 | -54.66% | **469.67** | **-3.16%** |
| `Q4_D1_b102` | Qwen4-35B-A3B | TP1/DP1/EP1 | Decode | `(3, 16896, 102)` | 47.90 | 25.60 | -46.55% | **47.98** | **+0.16%** |
| `Q4_D2_b34` | Qwen4-35B-A3B | TP1/DP1/EP1 | Decode | `(3, 131584, 34)` | 29.70 | 19.47 | -34.44% | **28.27** | **-4.82%** |
| `Q38_P1_c0` | Qwen3.8-Flash-Next | TP2/DP2/EP4 | Prefill | `(8192, 8192, 1)` | 403.70 | 344.72 | -14.61% | **422.27** | **+4.60%** |
| `Q38_P2_c115K` | Qwen3.8-Flash-Next | TP2/DP2/EP4 | Prefill | `(8192, 122880, 1)` | 475.00 | 363.02 | -23.57% | **493.15** | **+3.82%** |
| `Q38_D1_b80x2` | Qwen3.8-Flash-Next | TP2/DP2/EP4 | Decode | `(3, 16896, 160)` | 47.40 | 31.15 | -34.29% | **48.03** | **+1.33%** |
| `Q38_D2_b39x2` | Qwen3.8-Flash-Next | TP2/DP2/EP4 | Decode | `(3, 131584, 78)` | 36.03 | 26.80 | -25.62% | **37.48** | **+4.04%** |

### 4.2 KV Cache 物理池化与最大并发 (`96GB HBM`, [cache_slab.py](scripts/cache_slab.py))

| 模型 | 量化 | TP | `mem_util` | `block_size` | KV Blocks | `D1 (16K+1K)` 最大并发 | `D2 (128K+1K)` 最大并发 |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen4-35B-A3B | C8 | 1 | 0.90 / 0.95 | 1152 | 4,250 / 4,614 | 141 / 153 | 32 / 35 |
| Qwen4-35B-A3B | C4 | 1 | 0.90 / 0.95 | 2304 | 4,056 / 4,403 | 184 / 200 | 56 / 61 |
| Qwen3.8-Flash-Next | C8 | 1 | 0.90 | 1664 | 2,039 | 81/DP (324) | 21/DP (84) |
| Qwen3.8-Flash-Next | C8 | 2 | 0.90 | 1792 | 3,714 | 154/DP (308) | 42/DP (84) |
| Qwen3.8-Flash-Next | C4 | 1 | 0.90 | 3200 | 2,325 | 116/DP (464) | 41/DP (164) |
| Qwen3.8-Flash-Next | C4 | 2 | 0.90 | 3584 | 4,023 | 211/DP (422) | 78/DP (156) |

---

## 五、C8 vs C4 核心仿真结果速览 (`TPOT <= 20 ms`, `MTP2_real`)

### 5.1 Qwen4-35B-A3B 单卡 (`TP1/DP1/EP1`)

- **Prefill (`8192 chunk`)**：`C8_std` P1/P2/P3 TTFT 为 `654.21 / 6369.92 / 750.40 ms`（峰值输入吞吐 `25,044.0 / 20,576.7 / 17,466.6 tok/s`）；`C4_std` 降至 `604.64 / 5667.50 / 651.37 ms`（`27,097.1 / 23,127.0 / 20,122.1 tok/s`），P2 泊松可达吞吐 `+57.1%`（`3,822.5 -> 6,007.0 tok/s`）。
- **Decode (`D1 16K+1K`)**：`C8_std` 最优 `b*=112` 达 **`5,643.1 tok/s`**（`TPOT 19.85 ms`）；`C4_std` 在实测接受率 `2.395` 下 `b*=112` 达 **`5,999.8 tok/s`**（`TPOT 18.67 ms`），对齐接受率 `2.50` 可冲至 `b*=128` 达 **`6,556.1 tok/s`**。
- **Decode (`D2 128K+1K`)**：`C8_std` 在 `0.90 / 0.95` 受限于 KV 容量上限（`32 / 35` 路），吞吐仅 **`2,856.2 / 3,016.3 tok/s`**（`C8_prof` 为 `2,886.9 / 3,044.6 tok/s`）；`C4_std` 释放 `1.75x` 并发（`56 / 61` 路），跃升至 **`4,110.9 / 4,290.2 tok/s`**（对齐 `2.50` 达 `4,291.1 / 4,478.3 tok/s`，相对 `C8_std` 提升 **`+43.9% / +42.2%`**）。

### 5.2 Qwen3.8-Flash-Next 四卡 (`ATLAS_950_486T_96G x 4`)

- **首选拓扑**：`TP1/DP4/EP4` 在 Prefill 吞吐与 Decode 全面胜出（若严格要求 P1 TTFT `< 1s`，Prefill 可用 `TP2/DP2/EP4`：`854.55 ms (C8)` / `799.36 ms (C4)`）。
- **Decode (`TP1/DP4/EP4`)**：`D1` 上 `C8_std` 为 **`2,292.0 tok/s/card`**（4 卡 `9,168.1`），`C4_std` 为 **`2,442.7 tok/s/card`**（4 卡 `9,770.8`）；`D2 (0.90/0.95)` 上 `C4_std` 凭借翻倍 KV 容量（`164 / 180` vs `84 / 92` 路）从 `C8_std` 的 `1,357.0 / 1,445.3 tok/s/card` 提升至 **`2,153.8 / 2,266.5 tok/s/card`**（4 卡 `8,615.0 / 9,066.1`，**`+58.7% / +56.8%`**）。

> 完整 258 行算子占比拆解、联合 P:D 最优配比（[joint_pd_summary.csv](data/joint_pd_summary.csv)）及并发曲线（[qwen4_decode_curves.csv](data/qwen4_decode_curves.csv)）请查阅 [CALIBRATION_AND_C8_C4_REPORT.md](CALIBRATION_AND_C8_C4_REPORT.md)。

---

## 六、如何复现

### 1. 纯 Python 验证 KV 池化与最大并发容量（无需 msModeling）

```bash
python3 A5-C8-C4-Calibration/scripts/cache_slab.py
```

### 2. 在 msModeling 上应用校准补丁并运行验证与全量重仿

> 前置基线：按 [patches/base_commits.txt](patches/base_commits.txt) 准备 `Ascend/msmodeling` (`04d6f187`) 并合入 `qwen4_moe` / QSA 相关提交。

```bash
# 1) 打上校准补丁并拷贝 A5 物理校准模块
cd /path/to/msmodeling
git apply /path/to/Qwen_Simulation/A5-C8-C4-Calibration/patches/msmodeling_a5_c8_c4_calibration.patch
cp /path/to/Qwen_Simulation/A5-C8-C4-Calibration/patches/a5_qwen4_calibration.py \
   tensor_cast/performance_model/a5_qwen4_calibration.py

# 2) 运行 9 锚点校准前后对比验证 (CPU)
export MSMODELING_DIR=/path/to/msmodeling
export TORCH_DEVICE_BACKEND_AUTOLOAD=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python /path/to/Qwen_Simulation/A5-C8-C4-Calibration/scripts/validate_calibration.py

# 3) 重跑 C8 & C4 全量校准仿真
python /path/to/Qwen_Simulation/A5-C8-C4-Calibration/scripts/run_calibrated_sweeps.py
```
