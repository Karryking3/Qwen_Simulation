# `c8/16k-1-pure-p` · 16K 纯 P（无前缀缓存，输出 1 token）（Batch `b03`）

[返回 C8 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `6`）；KV 池容量 **`4,679,417` tokens**；采样峰值 KV 占用 `0.47%`；评分窗口 `total`（计入 `444` 条）。全量逐事件归档保留在本地 `b03/results/`。

- **纯 Vector 算子变化**：占 `Bcal` 核耗时 **32.77%**；`67362.99 µs` (`Bcal`) → `58688.71 µs` (`V1.5`, **1.15×**) → `58688.71 µs` (`F0-limit`, **1.15×**) → **`58641.67 µs` (`F3`, 占 37.40%)**。
- **CV 融合算子变化**：占 `Bcal` 核耗时 **48.45%**；`99606.29 µs` (`Bcal`) → `99606.29 µs` (`V1.5`, **1.00×**) → `61402.84 µs` (`F0-limit`, **1.62×**) → **`61019.15 µs` (`F3`, 占 38.92%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 2.300 | 111 | 1 / 0 | 0.47% (4.68M) | 609.60 | — | 37,622.26 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 2.300 | 111 | 1.0 / 1 | 0.35% (4.68M) | 430.45 | — | 37,684.32 | +0.16% | 满足 SLO 与 KV 约束 |
| `V1.5` | 原负载仅开纯 Vector 1.5× | 2.300 | 111 | 0.9 / 0 | 0.35% (4.68M) | 412.74 | — | 37,687.71 | +0.17% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 2.300 | 111 | 0.8 / 0 | 0.35% (4.68M) | 335.14 | — | 37,703.02 | +0.21% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **2.983** | **128** | **1.0 / 1** | **0.35% (4.68M)** | **338.23** | **—** | **48,868.67** | **+29.89%** | **满足 SLO 与 KV 约束** |

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / 双层 MBU 与瓶颈明细（P 单次 forward（调度 chunk 含 MTP））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | 外存 HBM MBU% (Bcal → F0/F3) 及 GM 分块对照 | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#1) | `prefill/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 31036.31 | 31036.31 | 16982.69 (1.83×) | **16982.69** | 41.52% → 75.87% | 10.46% → 19.12%<br>*(GM分块: 97.8%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=209.66µs |
| **2** (#4) | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 14691.35 | 14691.35 | 14691.35 (1.00×) | **14691.35** | 97.34% → 97.34% | 11.36% → 11.36%<br>*(GM分块: 86.5%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **3** (#3) | `prefill/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 40.0 | 16364.09 | 16364.09 | 13380.12 (1.22×) | **13380.12** | 77.68% → 95.00% | 31.00% → 37.92%<br>*(GM分块: 84.9%, L2≈63%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=334.50µs |
| **4** (#2) | `prefill/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 20946.01 | 20946.01 | 12429.88 (1.69×) | **12126.31** | 30.82% → 51.96% | 50.44% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1242.99µs |
| **5** (#6) | `prefill/GDN.projection` | `MatMulV3` | Cube | 60.0 | 10600.85 | 10600.85 | 10077.15 (1.05×) | **10077.15** | 91.44% → 96.19% | 9.80% → 10.31%<br>*(GM分块: 74.0%, L2≈87%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.37µs |
| **6** (#7) | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9809.18 | 8895.78 | 8895.78 (1.10×) | **8895.78** | — | 56.01% → 61.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.25µs/次 |
| **7** (#9) | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 7747.20 | 7270.09 | 7270.09 (1.07×) | **7270.09** | — | 36.01% → 38.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=35.78µs/次 |
| **8** (#5) | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | CV 融合 | 30.0 | 13767.72 | 13767.72 | 7183.39 (1.92×) | **7183.39** | 13.00% → 24.91% | 10.26% → 19.67% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=239.45µs |
| **9** (#8) | `prefill/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 40.0 | 8829.72 | 8829.72 | 6690.06 (1.32×) | **6690.06** | 71.98% → 95.00% | 45.90% → 60.58%<br>*(GM分块: 99.4%, L2≈54%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| **10** (#10) | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 7009.68 | 5895.92 | 5895.92 (1.19×) | **5895.92** | — | 26.14% → 31.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=111.38µs/次 |
| **11** (#12) | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube | 20.0 | 5573.79 | 5573.79 | 5573.79 (1.00×) | **5573.79** | 97.10% → 97.10% | 11.28% → 11.28%<br>*(GM分块: 85.2%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **12** (#11) | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5634.56 | 4694.81 | 4694.81 (1.20×) | **4694.81** | — | 48.81% → 58.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.48µs/次 |
| **13** (#14) | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4108.21 | 3352.26 | 3352.26 (1.23×) | **3352.26** | — | 33.60% → 41.18% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=75.59µs/次 |
| **14** (#16) | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 3438.85 | 3327.64 | 3327.64 (1.03×) | **3327.64** | — | 80.08% → 82.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=11.12µs/次 |
| **15** (#15) | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3758.84 | 2720.71 | 2720.71 (1.38×) | **2712.22** | — | 4.82% → 6.66% (F3: 6.43%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=311.44µs/次 |
| **16** (#17) | `prefill/Routed.activation` | `SwigluGroupQuant` | Vector | 40.0 | 3388.27 | 2524.45 | 2524.45 (1.34×) | **2524.45** | — | 63.33% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=63.11µs |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 167564.54 | 38025.31 | 774.65 | 10754.53 | 215569.73 | 1.00× |
| `V1.5` | 162215.24 | 34700.32 | 774.65 | 10754.53 | 206895.44 | 1.04× |
| `F0-limit` | 125690.10 | 31522.45 | 268.41 | 10754.53 | 167698.67 | 1.29× |
| **`F3`** | **125378.04** | **31403.78** | **268.41** | **11057.76** | **167571.17** | **1.29×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | 外存 HBM MBU% 及 GM 分块对照 | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `prefill/Router` | `MoeGatingTopK` | Vector | 40.0 | 3029.63 | 2079.18 | 2079.18 | — | 5.19% → 7.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.28µs/次 |
| 18 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 4248.18 | 2049.04 | 2016.30 | 4.68% → 9.70% (F3: 9.15%) | 30.78% → 63.81% (F3: 60.39%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=181.94µs |
| 19 | `prefill/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 1818.47 | 1672.52 | 1672.52 | 87.37% → 95.00% | 18.13% → 19.71%<br>*(GM分块: 77.6%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 20 | `prefill/PLE` | `_ple_conv_kernel` | Vector | 1.0 | 1851.27 | 1624.38 | 1624.38 | — | 6.59% → 7.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=680.67µs/次 |
| 21 | `prefill/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 1735.59 | 1445.00 | 1445.00 | — | 52.76% → 63.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.79µs/次 |
| 22 | `prefill/PLE` | `_lookup_quantized` | Vector | 1.0 | 1350.93 | 1303.26 | 1303.26 | — | 0.85% → 0.88% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=142.99µs/次 |
| 23 | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 2261.02 | 1242.99 | 1212.63 | 28.56% → 51.96% | 46.73% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1242.99µs |
| 24 | `prefill/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 10.0 | 1167.34 | 1167.34 | 1167.34 | — | 3.32% → 3.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 25 | `prefill/QSA` | `_qsa_main_q_gate_kernel` | Vector | 10.0 | 1433.79 | 1060.36 | 1060.36 | — | 53.24% → 71.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=112.03µs/次 |
| 26 | `prefill/Router` | `MatMulV3` | Cube | 40.0 | 1285.13 | 837.23 | 837.23 | 61.89% → 95.00% | 30.43% → 46.70%<br>*(GM分块: 53.4%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 27 | `prefill/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 1012.55 | 836.26 | 836.26 | 78.46% → 95.00% | 35.00% → 42.37%<br>*(GM分块: 92.3%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 28 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 818.80 | 817.38 | 817.38 | 97.14% → 97.31% | 9.78% → 9.80%<br>*(GM分块: 79.2%, L2≈88%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=418.61µs |
| 29 | `prefill/PLE` | `MatMulV3` | Cube | 1.0 | 801.31 | 801.31 | 801.31 | 99.26% → 99.26% | 6.90% → 6.90%<br>*(GM分块: 80.9%, L2≈91%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 30 | `prefill/QSA` | `_qsa_main_kv_c8_kernel` | Vector | 10.0 | 438.63 | 741.03 | 741.03 | — | 143.60% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=74.10µs |
| 31 | `prefill/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 10.0 | 851.17 | 718.06 | 718.06 | — | 71.71% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=71.81µs |
| 32 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 1148.55 | 624.67 | 624.67 | 41.55% → 76.40% | 10.47% → 19.25%<br>*(GM分块: 97.9%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=208.22µs |
| 33 | `prefill/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 728.35 | 600.89 | 600.89 | — | 63.50% → 76.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.56µs/次 |
| 34 | `prefill/QSA` | `_qsa_qli_query_kernel` | Vector | 10.0 | 709.01 | 590.18 | 590.18 | — | 47.14% → 56.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=35.65µs/次 |
| 35 | `prefill/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 672.46 | 574.91 | 574.91 | — | 51.59% → 60.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.76µs/次 |
| 36 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 563.46 | 558.95 | 558.95 | 96.05% → 96.83% | 11.85% → 11.95%<br>*(GM分块: 84.3%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 37 | `prefill/Aux` | `_broadcast_union_inputs_kernel` | Vector | 10.0 | 568.57 | 568.56 | 529.60 | — | 35.23% → 35.23% (F3: 36.02%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 38 | `prefill/Aux` | `DynamicMxQuant` | Vector | 20.0 | 591.80 | 523.46 | 523.46 | — | 43.96% → 49.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.25µs/次 |
| 39 | `prefill/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 618.22 | 475.91 | 475.91 | — | 43.39% → 56.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.67µs/次 |
| 40 | `prefill/QSA.projection.quant` | `DynamicMxQuant` | Vector | 20.0 | 484.66 | 455.49 | 455.49 | — | 71.58% → 76.16% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=14.00µs/次 |
| 41 | `prefill/Aux` | `Transpose` | Vector | 91.0 | 421.31 | 403.90 | 403.90 | — | 8.50% → 8.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 42 | `prefill/QSA` | `_qsa_idx_k_compress_kernel` | Vector | 10.0 | 341.22 | 386.09 | 386.09 | — | 96.18% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=38.61µs |
| 43 | `prefill/GDN` | `fused_gdn_gating_kernel` | Vector | 30.0 | 422.92 | 384.74 | 384.74 | — | 4.23% → 4.65% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.82µs/次 |
| 44 | `prefill/Shared.gate` | `MatMulV3` | Cube | 40.0 | 522.67 | 359.25 | 359.25 | 9.51% → 13.84% | 58.42% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 45 | `draft1/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 1.0 | 401.15 | 334.50 | 334.50 | 79.22% → 95.00% | 31.62% → 37.92%<br>*(GM分块: 86.5%, L2≈63%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=334.50µs |
| 46 | `prefill/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 415.35 | 302.96 | 302.96 | — | 16.53% → 22.67% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=337.16µs/次 |
| 47 | `draft1/QSA.Indexer` | `LightningIndexerV2` | CV 融合 | 1.0 | 380.75 | 318.25 | 301.22 | 10.45% → 12.50% (F3: 12.26%) | 65.65% → 78.54% (F3: 77.20%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=198.82µs |
| 48 | `prefill/Logits` | `MatMulV3` | Cube | 1.0 | 285.27 | 272.21 | 272.21 | 13.21% → 13.84% | 81.11% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=272.21µs |
| 49 | `draft1/Aux` | `UnionSparseGen` | Vector | 1.0 | 359.73 | 257.07 | 256.12 | — | 5.04% → 7.05% (F3: 6.81%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=307.97µs/次 |
| 50 | `prefill/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 11.0 | 33.03 | 230.15 | 230.15 | — | 592.22% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.92µs |
| 51 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 246.88 | 224.11 | 224.11 | — | 55.64% → 61.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.15µs/次 |
| 52 | `draft1/QSA` | `press_qsa_groups_norm_mrope_store_segments_kernel` | Vector | 1.0 | 221.55 | 204.07 | 204.07 | — | 1.11% → 1.21% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=52.46µs/次 |
| 53 | `draft1/Aux` | `TensorMove` | Vector | 4.0 | 177.32 | 185.50 | 185.50 | — | 70.99% → 67.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 54 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 191.80 | 179.40 | 179.40 | — | 36.36% → 38.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=37.20µs/次 |
| 55 | `prefill/Router.cast` | `Cast` | Vector | 40.0 | 184.00 | 176.84 | 176.84 | — | 1.94% → 2.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.54µs/次 |
| 56 | `prefill/GDN` | `_gather_ssm_states_kernel` | Vector | 30.0 | 175.17 | 170.46 | 170.46 | — | 8.17% → 8.39% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 57 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 170.16 | 170.16 | 170.16 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 58 | `draft1/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 1.0 | 222.78 | 167.25 | 167.25 | 71.32% → 95.00% | 45.48% → 60.58%<br>*(GM分块: 98.5%, L2≈54%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| 59 | `prefill/QSA.Indexer` | `LightningIndexerV2Metadata` | AI_CPU | 1.0 | 159.49 | 159.49 | 159.49 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 60 | `prefill/GDN` | `_scatter_ssm_states_kernel` | Vector | 30.0 | 157.28 | 157.28 | 157.28 | — | 9.10% → 9.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 61 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 157.88 | 133.31 | 133.31 | — | 70.17% → 83.10% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=32.58µs |
| 62 | `draft1/Aux` | `Slice` | Vector | 5.0 | 122.35 | 122.35 | 122.35 | — | 62.36% → 62.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 63 | `prefill/Aux` | `_zero_kv_blocks_kernel` | Vector | 3.0 | 128.35 | 119.89 | 120.94 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.46µs/次 |
| 64 | `draft1/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 1.0 | 116.92 | 116.92 | 116.92 | — | 3.31% → 3.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 65 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 139.66 | 116.27 | 116.27 | — | 49.23% → 59.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.16µs/次 |
| 66 | `draft1/Aux` | `Add` | Vector | 8.0 | 145.06 | 116.16 | 116.16 | — | 51.78% → 64.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.97µs/次 |
| 67 | `prefill/Aux` | `SearchSorted` | AI_CPU | 2.0 | 107.80 | 107.80 | 107.80 | — | 0.01% → 0.01% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 68 | `prefill/PLE` | `_ple_conv_writeback_kernel` | Vector | 1.0 | 9.20 | 107.71 | 107.71 | — | 995.34% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=107.71µs |
| 69 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 1.0 | 119.61 | 107.02 | 107.02 | — | 28.72% → 32.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=37.77µs/次 |
| 70 | `draft1/Aux` | `Mul` | Vector | 8.0 | 82.20 | 104.64 | 104.64 | — | 96.29% → 75.65% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.64µs |
| 71 | `prefill/Aux` | `TensorMove` | Vector | 2.0 | 92.04 | 95.83 | 95.83 | — | 82.89% → 79.62% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 72 | `prefill/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 93.53 | 93.53 | 93.53 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 73 | `prefill/Aux` | `GatherV2` | Vector | 17.0 | 78.29 | 76.23 | 76.23 | — | 21.77% → 22.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 74 | `draft1/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 1.0 | 85.44 | 71.81 | 71.81 | — | 71.43% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=71.81µs |
| 75 | `prefill/Aux` | `AscendQuantV2` | Vector | 10.0 | 74.93 | 68.01 | 68.01 | — | 38.18% → 42.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.08µs/次 |
| 76 | `prefill/Aux` | `Cast` | Vector | 42.0 | 69.41 | 66.99 | 66.99 | — | 1.00% → 1.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 77 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 71.58 | 64.77 | 64.77 | — | 64.62% → 71.41% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.63µs/次 |
| 78 | `draft1/Routed.activation` | `SwigluGroupQuant` | Vector | 1.0 | 84.41 | 63.11 | 63.11 | — | 63.55% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=63.11µs |
| 79 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 58.42 | 62.80 | 62.80 | — | 80.80% → 75.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 80 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 85.49 | 58.04 | 58.04 | — | 8.98% → 13.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=82.36µs/次 |
| 81 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 62.08 | 54.54 | 54.54 | — | 73.74% → 83.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=22.63µs/次 |
| 82 | `draft1/Aux` | `DynamicMxQuant` | Vector | 2.0 | 60.36 | 53.50 | 53.50 | — | 43.10% → 48.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.29µs/次 |
| 83 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 54.93 | 52.52 | 52.52 | — | 1.95% → 2.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.23µs/次 |
| 84 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 76.13 | 52.31 | 52.31 | — | 5.17% → 7.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.47µs/次 |
| 85 | `draft1/Aux` | `_broadcast_union_inputs_kernel` | Vector | 1.0 | 54.16 | 54.16 | 49.95 | — | 36.98% → 36.98% (F3: 38.19%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 86 | `prefill/Aux` | `ClipByValueV2` | Vector | 20.0 | 50.56 | 48.50 | 48.50 | — | 0.97% → 1.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.31µs/次 |
| 87 | `prefill/Aux` | `Tile` | Vector | 1.0 | 44.21 | 44.88 | 44.88 | — | 86.29% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 88 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 45.13 | 41.81 | 41.81 | 88.02% → 95.00% | 18.26% → 19.71%<br>*(GM分块: 78.2%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 89 | `prefill/Aux` | `Sub` | Vector | 26.0 | 42.73 | 41.64 | 41.64 | — | 0.68% → 0.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 90 | `prefill/Aux` | `Add` | Vector | 16.0 | 39.29 | 37.85 | 37.85 | — | 1.21% → 1.26% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.27µs/次 |
| 91 | `prefill/Aux` | `Fill` | Vector | 24.6 | 38.27 | 37.14 | 37.24 | — | 0.12% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 92 | `prefill/Aux` | `_apply_write_kernel` | Vector | 3.3 | 8.54 | 32.87 | 37.11 | — | 276.64% → 71.90% (F3: 72.76%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 93 | `prefill/Aux` | `FloorDiv` | Vector | 15.0 | 41.44 | 36.59 | 36.59 | — | 0.61% → 0.69% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.97µs/次 |
| 94 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 43.37 | 36.17 | 36.17 | — | 52.78% → 63.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.59µs/次 |
| 95 | `prefill/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 23.77 | 35.96 | 35.96 | — | 128.60% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.96µs |
| 96 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 35.69 | 35.90 | 35.90 | — | 85.51% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 97 | `prefill/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 52.08 | 35.68 | 35.68 | — | 0.01% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=49.18µs/次 |
| 98 | `prefill/Aux` | `Index` | Vector | 9.0 | 36.99 | 35.43 | 35.43 | — | 0.34% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 99 | `prefill/Sampling` | `_post_update_kernel` | Vector | 1.0 | 3.39 | 34.01 | 34.01 | — | 853.09% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=34.01µs |
| 100 | `prefill/Aux` | `SelectV2` | Vector | 13.0 | 26.26 | 24.78 | 24.78 | — | 0.84% → 0.89% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.34µs/次 |
| 101 | `prefill/Aux` | `LogicalAnd` | Vector | 15.0 | 24.33 | 23.85 | 23.85 | — | 0.34% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.09µs/次 |
| 102 | `prefill/Aux` | `Range` | Vector | 8.0 | 24.37 | 23.11 | 23.11 | — | 0.28% → 0.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 103 | `prefill/Aux` | `GreaterEqual` | Vector | 13.0 | 23.61 | 21.76 | 21.76 | — | 0.92% → 0.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 104 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 32.70 | 20.93 | 20.93 | 60.81% → 95.00% | 29.89% → 46.70%<br>*(GM分块: 52.5%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 105 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 25.15 | 20.91 | 20.91 | 78.98% → 95.00% | 35.23% → 42.37%<br>*(GM分块: 92.9%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 106 | `prefill/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 5.73 | 19.64 | 19.64 | — | 291.39% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.64µs |
| 107 | `prefill/Aux` | `Less` | Vector | 10.0 | 20.39 | 18.91 | 18.91 | — | 0.63% → 0.67% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.45µs/次 |
| 108 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 17.94 | 17.97 | 17.97 | — | 85.14% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=17.97µs |
| 109 | `prefill/Aux` | `FloorMod` | Vector | 6.0 | 17.97 | 15.58 | 15.58 | — | 0.83% → 0.96% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.19µs/次 |
| 110 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 18.68 | 15.46 | 15.46 | — | 61.90% → 74.81% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.66µs/次 |
| 111 | `prefill/Aux` | `Mul` | Vector | 5.0 | 13.39 | 12.72 | 12.73 | — | 0.67% → 0.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.40µs/次 |
| 112 | `prefill/Aux` | `Greater` | Vector | 7.0 | 12.74 | 12.13 | 12.13 | — | 0.13% → 0.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 113 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 15.52 | 11.98 | 11.98 | — | 43.22% → 55.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.61µs/次 |
| 114 | `draft1/Aux` | `Index` | Vector | 3.0 | 13.15 | 11.91 | 11.91 | — | 3.74% → 4.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.24µs/次 |
| 115 | `prefill/Aux` | `ViewCopy` | Vector | 4.0 | 11.95 | 11.29 | 11.29 | — | 0.32% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 116 | `draft1/Aux` | `Sub` | Vector | 2.0 | 11.91 | 10.31 | 10.31 | — | 54.05% → 62.46% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=3.79µs |
| 117 | `prefill/Aux` | `AxpyV2` | Vector | 3.0 | 9.27 | 9.22 | 9.22 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 118 | `prefill/Aux` | `_token_request_mapping_kernel` | Vector | 3.0 | 10.34 | 9.03 | 9.03 | — | 0.22% → 0.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.32µs/次 |
| 119 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 12.97 | 8.98 | 8.98 | 9.59% → 13.84% | 58.88% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 120 | `draft1/Aux` | `Fill` | Vector | 5.0 | 8.74 | 8.34 | 8.34 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 121 | `prefill/Aux` | `Minimum` | Vector | 3.0 | 8.17 | 7.97 | 7.97 | — | 1.64% → 1.68% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 122 | `prefill/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 8.96 | 7.52 | 7.52 | — | 0.17% → 0.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.31µs/次 |
| 123 | `prefill/Aux` | `_categorical_prepare_mass_kernel` | Vector | 1.0 | 7.90 | 7.40 | 7.40 | — | 1.43% → 1.53% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.51µs/次 |
| 124 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 7.36 | 7.31 | 7.31 | — | 0.31% → 0.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 125 | `prefill/Sampling` | `_categorical_sample_kernel` | Vector | 1.0 | 7.82 | 6.75 | 6.75 | — | 0.00% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.21µs/次 |
| 126 | `prefill/Aux` | `MaskedFill` | Vector | 2.0 | 6.62 | 6.40 | 6.40 | — | 0.96% → 0.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 127 | `draft1/Aux` | `Cast` | Vector | 3.0 | 6.66 | 6.26 | 6.26 | — | 0.48% → 0.51% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.40µs/次 |
| 128 | `draft1/Aux` | `AscendQuantV2` | Vector | 1.0 | 6.94 | 6.24 | 6.24 | — | 41.20% → 45.84% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.11µs/次 |
| 129 | `draft1/Aux` | `BroadcastTo` | Vector | 3.0 | 5.48 | 5.37 | 5.37 | — | 0.14% → 0.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.11µs/次 |
| 130 | `draft1/QSA` | `_prepare_qsa_lightning_v2_inputs_kernel` | Vector | 1.0 | 5.26 | 4.87 | 4.87 | — | 0.57% → 0.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.19µs/次 |
| 131 | `prefill/Aux` | `Cumsum` | Vector | 2.0 | 4.65 | 4.45 | 4.45 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.30µs/次 |
| 132 | `prefill/Aux` | `Equal` | Vector | 2.0 | 4.73 | 4.39 | 4.39 | — | 0.71% → 0.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 133 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 4.27 | 4.17 | 4.17 | — | 2.09% → 2.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.30µs/次 |
| 134 | `prefill/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 4.27 | 4.01 | 4.01 | — | 0.35% → 0.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.79µs/次 |
| 135 | `prefill/Aux` | `Slice` | Vector | 1.0 | 3.76 | 3.76 | 3.76 | — | 2.38% → 2.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 136 | `prefill/Aux` | `ZerosLike` | Vector | 1.6 | 3.50 | 3.44 | 3.61 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 137 | `draft1/Aux` | `IndexPutV2` | Vector | 1.0 | 3.57 | 3.23 | 3.23 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.03µs/次 |
| 138 | `prefill/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 3.01 | 2.96 | 2.96 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 139 | `prefill/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 2.44 | 2.34 | 2.34 | — | 0.32% → 0.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.30µs/次 |
| 140 | `prefill/Aux` | `BroadcastTo` | Vector | 1.0 | 2.30 | 2.25 | 2.25 | — | 0.32% → 0.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 141 | `prefill/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 2.18 | 2.18 | 2.18 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 142 | `prefill/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.22 | 2.05 | 2.05 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 143 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 1.62 | 1.62 | 1.62 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8192 | 8192 | 1 | 10 | 100.00% | 0 |

<details><summary>代表步 0（实测 observed · T=8192 / T2=8192 / 活跃=1）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/HC/TextGatedResidual` | 81 | 383.01 | 31024.19 |
| 2 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 410.95 | 16437.88 |
| 3 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 1596.73 | 15967.26 |
| 4 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 487.45 | 14623.60 |
| 5 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 456.53 | 13695.79 |
| 6 | `prefill/GDN.projection/MatMulV3` | 60 | 175.73 | 10543.67 |
| 7 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 122.29 | 9783.47 |
| 8 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 221.03 | 8841.30 |
| 9 | `prefill/Router/MoeInitRoutingV3` | 40 | 194.12 | 7764.86 |
| 10 | `prefill/GDN/CausalConv1d` | 30 | 231.82 | 6954.53 |
| 11 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 140.88 | 5635.21 |
| 12 | `prefill/QSA.projection/QuantBatchMatmulV3` | 20 | 276.78 | 5535.62 |
| 13 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 136.83 | 4104.82 |
| 14 | `prefill/Aux/UnionSparseGen` | 10 | 367.86 | 3678.59 |
| 15 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 114.60 | 3437.99 |
| 16 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 339.82 | 3398.25 |
| 17 | `prefill/Routed.activation/SwigluGroupQuant` | 40 | 84.78 | 3391.29 |
| 18 | `prefill/Router/MoeGatingTopK` | 40 | 75.73 | 3029.26 |
| 19 | `prefill/PLE/_ple_conv_kernel` | 1 | 1852.14 | 1852.14 |
| 20 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 45.37 | 1814.68 |
| 21 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 43.57 | 1742.66 |
| 22 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 1700.11 | 1700.11 |
| 23 | `prefill/QSA/_qsa_main_q_gate_kernel` | 10 | 143.36 | 1433.56 |
| 24 | `prefill/PLE/_lookup_quantized` | 1 | 1350.65 | 1350.65 |
| 25 | `prefill/Router/MatMulV3` | 40 | 32.32 | 1292.92 |
| 26 | `prefill/QSA/_store_qsa_mxfp8_kv_kernel` | 10 | 116.36 | 1163.59 |
| 27 | `draft1/HC/TextGatedResidual` | 3 | 383.71 | 1151.12 |
| 28 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 25.25 | 1010.11 |
| 29 | `prefill/QSA/_qsa_sigmoid_mul_kernel` | 10 | 85.83 | 858.27 |
| 30 | `draft1/QSA.projection/MatMulV3` | 2 | 403.52 | 807.04 |
| 31 | `prefill/PLE/MatMulV3` | 1 | 801.39 | 801.39 |
| 32 | `prefill/Shared.quant/DynamicMxQuant` | 40 | 18.22 | 728.63 |
| 33 | `prefill/QSA/_qsa_qli_query_kernel` | 10 | 70.34 | 703.41 |
| 34 | `prefill/GDN.projection.quant/DynamicMxQuant` | 30 | 22.34 | 670.18 |
| 35 | `prefill/Aux/DynamicMxQuant` | 20 | 30.77 | 615.41 |
| 36 | `prefill/Shared.activation/SwigluGroupQuant` | 40 | 15.36 | 614.32 |
| 37 | `draft1/QSA.projection/QuantBatchMatmulV3` | 3 | 186.15 | 558.45 |
| 38 | `prefill/Shared.gate/MatMulV3` | 40 | 13.05 | 521.88 |
| 39 | `prefill/QSA.projection.quant/DynamicMxQuant` | 20 | 24.38 | 487.50 |
| 40 | `prefill/QSA/_qsa_main_kv_c8_kernel` | 10 | 43.48 | 434.82 |

</details>
