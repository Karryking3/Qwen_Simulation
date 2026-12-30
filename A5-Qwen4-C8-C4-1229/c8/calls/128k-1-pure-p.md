# `c8/128k-1-pure-p` · 128K 纯 P（无前缀缓存，输出 1 token）（Batch `b03`）

[返回 C8 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `7`）；KV 池容量 **`4,679,417` tokens**；采样峰值 KV 占用 `2.83%`；评分窗口 `total`（计入 `80` 条）。全量逐事件归档保留在本地 `b03/results/`。

- **纯 Vector 算子变化**：占 `Bcal` 核耗时 **26.55%**；`67475.32 µs` (`Bcal`) → `58888.36 µs` (`V1.5`, **1.15×**) → `58888.36 µs` (`F0-limit`, **1.15×**) → **`58888.36 µs` (`F3`, 占 34.18%)**。
- **CV 融合算子变化**：占 `Bcal` 核耗时 **58.29%**；`148130.54 µs` (`Bcal`) → `148130.54 µs` (`V1.5`, **1.00×**) → `82359.43 µs` (`F0-limit`, **1.80×**) → **`76398.22 µs` (`F3`, 占 44.34%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 0.242 | 20 | 1 / 0 | 0.47% (4.68M) | 9,162.70 | — | 30,803.15 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 0.242 | 20 | 1.0 / 0 | 2.80% (4.68M) | 4,021.78 | — | 31,728.46 | +3.00% | 满足 SLO 与 KV 约束 |
| `V1.5` | 原负载仅开纯 Vector 1.5× | 0.242 | 20 | 0.9 / 0 | 2.80% (4.68M) | 3,884.38 | — | 31,741.66 | +3.05% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 0.242 | 20 | 0.7 / 0 | 2.80% (4.68M) | 2,908.19 | — | 31,835.74 | +3.35% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **0.342** | **20** | **1.0 / 0** | **2.80% (4.68M)** | **2,908.19** | **—** | **44,853.59** | **+45.61%** | **满足 SLO 与 KV 约束** |

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / 双层 MBU 与瓶颈明细（P 单次 forward（调度 chunk 含 MTP））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | 外存 HBM MBU% (Bcal → F0/F3) 及 GM 分块对照 | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#1) | `prefill/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 49573.18 | 49573.18 | 21811.79 (2.27×) | **18963.90** | 18.16% → 41.28% (F3: 43.63%) | 29.67% → 67.42% (F3: 71.43%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=2181.18µs |
| **2** (#2) | `prefill/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 30958.38 | 30958.38 | 16984.05 (1.82×) | **16984.05** | 41.62% → 75.86% | 10.49% → 19.12%<br>*(GM分块: 98.1%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=209.68µs |
| **3** (#5) | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 14618.88 | 14618.88 | 14618.88 (1.00×) | **14618.88** | 97.82% → 97.82% | 11.41% → 11.41%<br>*(GM分块: 86.9%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **4** (#4) | `prefill/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 40.0 | 16234.16 | 16234.16 | 13380.12 (1.21×) | **13380.12** | 78.30% → 95.00% | 31.25% → 37.92%<br>*(GM分块: 85.5%, L2≈63%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=334.50µs |
| **5** (#7) | `prefill/GDN.projection` | `MatMulV3` | Cube | 60.0 | 10555.34 | 10555.34 | 10032.33 (1.05×) | **10032.33** | 91.84% → 96.62% | 9.84% → 10.36%<br>*(GM分块: 74.3%, L2≈87%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.37µs |
| **6** (#3) | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 19903.20 | 19903.20 | 11790.16 (1.69×) | **9416.74** | 4.49% → 7.58% (F3: 6.32%) | 28.71% → 48.46% (F3: 40.58%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=1179.02µs |
| **7** (#8) | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9779.18 | 8868.75 | 8868.75 (1.10×) | **8868.75** | — | 56.18% → 61.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.14µs/次 |
| **8** (#10) | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 7694.61 | 7215.60 | 7215.60 (1.07×) | **7215.60** | — | 36.25% → 38.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=35.93µs/次 |
| **9** (#6) | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | CV 融合 | 30.0 | 13678.95 | 13678.95 | 7134.33 (1.92×) | **7134.33** | 13.08% → 25.08% | 10.33% → 19.80% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=237.81µs |
| **10** (#9) | `prefill/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 40.0 | 8728.97 | 8728.97 | 6690.06 (1.30×) | **6690.06** | 72.81% → 95.00% | 46.43% → 60.58%<br>*(GM分块: 100.5%, L2≈54%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| **11** (#11) | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 7006.80 | 5898.84 | 5898.84 (1.19×) | **5898.84** | — | 26.15% → 31.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=110.80µs/次 |
| **12** (#13) | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube | 20.0 | 5539.71 | 5539.71 | 5539.71 (1.00×) | **5539.71** | 97.70% → 97.70% | 11.34% → 11.34%<br>*(GM分块: 85.8%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **13** (#12) | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5593.37 | 4658.71 | 4658.71 (1.20×) | **4658.71** | — | 49.17% → 59.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.10µs/次 |
| **14** (#15) | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4122.20 | 3366.74 | 3366.74 (1.22×) | **3366.74** | — | 33.49% → 41.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=75.55µs/次 |
| **15** (#17) | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 3457.21 | 3346.68 | 3346.68 (1.03×) | **3346.68** | — | 79.65% → 82.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=11.05µs/次 |
| **16** (#16) | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3862.26 | 2806.93 | 2806.93 (1.38×) | **2806.93** | — | 5.94% → 8.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=316.60µs/次 |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 212806.67 | 41301.73 | 773.98 | 9497.04 | 262831.45 | 1.00× |
| `V1.5` | 208103.56 | 37417.87 | 773.98 | 9497.04 | 254244.49 | 1.03× |
| `F0-limit` | 144143.68 | 34100.51 | 268.41 | 9497.04 | 187472.82 | 1.40× |
| **`F3`** | **138922.38** | **33360.61** | **268.41** | **9747.08** | **181761.67** | **1.45×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | 外存 HBM MBU% 及 GM 分块对照 | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `prefill/Routed.activation` | `SwigluGroupQuant` | Vector | 40.0 | 3383.95 | 2524.45 | 2524.45 | — | 63.41% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=63.11µs |
| 18 | `prefill/Router` | `MoeGatingTopK` | Vector | 40.0 | 3034.69 | 2083.06 | 2083.06 | — | 5.19% → 7.55% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.37µs/次 |
| 19 | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 4957.48 | 2106.58 | 1779.91 | 18.16% → 42.74% (F3: 46.48%) | 29.66% → 69.81% (F3: 76.10%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=2106.38µs |
| 20 | `prefill/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 1813.36 | 1672.52 | 1672.52 | 87.62% → 95.00% | 18.18% → 19.71%<br>*(GM分块: 77.8%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 21 | `prefill/PLE` | `_ple_conv_kernel` | Vector | 1.0 | 1859.29 | 1633.74 | 1633.74 | — | 6.57% → 7.47% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=676.64µs/次 |
| 22 | `prefill/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 1751.55 | 1461.41 | 1461.41 | — | 52.28% → 62.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.76µs/次 |
| 23 | `prefill/PLE` | `_lookup_quantized` | Vector | 1.0 | 1239.57 | 1191.87 | 1191.87 | — | 0.93% → 0.96% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=143.09µs/次 |
| 24 | `prefill/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 10.0 | 1167.68 | 1167.68 | 1167.68 | — | 3.32% → 3.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 25 | `prefill/QSA` | `_qsa_main_q_gate_kernel` | Vector | 10.0 | 1429.40 | 1058.63 | 1058.63 | — | 53.41% → 72.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=111.23µs/次 |
| 26 | `draft1/QSA.Indexer` | `LightningIndexerV2` | CV 融合 | 1.0 | 2338.56 | 1336.00 | 922.76 | 7.65% → 13.40% (F3: 12.92%) | 47.23% → 82.67% (F3: 79.92%) | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1299.35µs |
| 27 | `prefill/Aux` | `_broadcast_union_inputs_kernel` | Vector | 10.0 | 853.05 | 853.05 | 853.05 | — | 31.37% → 31.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 28 | `prefill/Router` | `MatMulV3` | Cube | 40.0 | 1305.32 | 837.23 | 837.23 | 60.93% → 95.00% | 29.95% → 46.70%<br>*(GM分块: 52.6%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 29 | `prefill/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 1012.15 | 836.26 | 836.26 | 78.49% → 95.00% | 35.01% → 42.37%<br>*(GM分块: 92.3%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 30 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 815.67 | 815.31 | 815.31 | 97.51% → 97.55% | 9.82% → 9.83%<br>*(GM分块: 79.5%, L2≈88%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=418.61µs |
| 31 | `prefill/PLE` | `MatMulV3` | Cube | 1.0 | 801.08 | 801.08 | 801.08 | 99.29% → 99.29% | 6.90% → 6.90%<br>*(GM分块: 81.0%, L2≈91%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 32 | `prefill/QSA` | `_qsa_main_kv_c8_kernel` | Vector | 10.0 | 435.59 | 741.03 | 741.03 | — | 144.60% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=74.10µs |
| 33 | `prefill/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 10.0 | 765.28 | 718.06 | 718.06 | — | 79.76% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=71.81µs |
| 34 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 1143.25 | 624.59 | 624.59 | 41.74% → 76.41% | 10.52% → 19.25%<br>*(GM分块: 98.4%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=208.20µs |
| 35 | `prefill/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 732.08 | 604.93 | 604.93 | — | 63.18% → 76.46% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.54µs/次 |
| 36 | `prefill/QSA` | `_qsa_qli_query_kernel` | Vector | 10.0 | 704.27 | 586.47 | 586.47 | — | 47.46% → 56.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=35.34µs/次 |
| 37 | `prefill/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 670.20 | 573.01 | 573.01 | — | 51.76% → 60.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.72µs/次 |
| 38 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 563.14 | 558.64 | 558.64 | 96.11% → 96.88% | 11.86% → 11.95%<br>*(GM分块: 84.4%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 39 | `prefill/Aux` | `DynamicMxQuant` | Vector | 20.0 | 553.96 | 485.83 | 485.83 | — | 46.97% → 53.55% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.22µs/次 |
| 40 | `prefill/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 620.56 | 478.18 | 478.18 | — | 43.22% → 56.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.68µs/次 |
| 41 | `prefill/QSA.projection.quant` | `DynamicMxQuant` | Vector | 20.0 | 484.22 | 459.51 | 459.51 | — | 71.64% → 75.49% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=14.01µs/次 |
| 42 | `prefill/Aux` | `Transpose` | Vector | 91.0 | 425.51 | 408.18 | 408.18 | — | 8.41% → 8.77% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 43 | `prefill/QSA` | `_qsa_idx_k_compress_kernel` | Vector | 10.0 | 339.74 | 386.09 | 386.09 | — | 96.60% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=38.61µs |
| 44 | `prefill/GDN` | `fused_gdn_gating_kernel` | Vector | 30.0 | 419.84 | 381.42 | 381.42 | — | 4.26% → 4.69% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.84µs/次 |
| 45 | `prefill/Shared.gate` | `MatMulV3` | Cube | 40.0 | 516.69 | 359.25 | 359.25 | 9.62% → 13.84% | 59.10% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 46 | `draft1/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 1.0 | 395.12 | 334.50 | 334.50 | 80.43% → 95.00% | 32.10% → 37.92%<br>*(GM分块: 87.9%, L2≈63%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=334.50µs |
| 47 | `prefill/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 416.55 | 304.34 | 304.34 | — | 16.49% → 22.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=336.63µs/次 |
| 48 | `prefill/Logits` | `MatMulV3` | Cube | 1.0 | 285.15 | 272.21 | 272.21 | 13.21% → 13.84% | 81.14% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=272.21µs |
| 49 | `draft1/Aux` | `UnionSparseGen` | Vector | 1.0 | 373.86 | 267.99 | 267.99 | — | 6.13% → 8.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=317.61µs/次 |
| 50 | `prefill/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 11.0 | 33.18 | 230.15 | 230.15 | — | 589.54% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.92µs |
| 51 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 245.29 | 222.61 | 222.61 | — | 56.00% → 61.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.03µs/次 |
| 52 | `draft1/QSA` | `press_qsa_groups_norm_mrope_store_segments_kernel` | Vector | 1.0 | 220.41 | 203.12 | 203.12 | — | 1.12% → 1.21% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=51.87µs/次 |
| 53 | `prefill/GDN` | `_gather_ssm_states_kernel` | Vector | 30.0 | 189.44 | 189.44 | 189.44 | — | 7.55% → 7.55% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 54 | `draft1/Aux` | `TensorMove` | Vector | 4.0 | 175.57 | 185.34 | 185.34 | — | 71.70% → 67.92% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 55 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 193.34 | 180.94 | 180.94 | — | 36.07% → 38.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=37.18µs/次 |
| 56 | `prefill/Router.cast` | `Cast` | Vector | 40.0 | 183.82 | 176.67 | 176.67 | — | 1.95% → 2.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.54µs/次 |
| 57 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 170.59 | 170.59 | 170.59 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 58 | `draft1/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 1.0 | 219.29 | 167.25 | 167.25 | 72.46% → 95.00% | 46.21% → 60.58%<br>*(GM分块: 100.0%, L2≈54%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| 59 | `prefill/QSA.Indexer` | `LightningIndexerV2Metadata` | AI_CPU | 1.0 | 165.53 | 165.53 | 165.53 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 60 | `prefill/GDN` | `_scatter_ssm_states_kernel` | Vector | 30.0 | 157.73 | 157.73 | 157.73 | — | 9.07% → 9.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 61 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 162.37 | 134.78 | 134.78 | — | 68.23% → 82.19% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=32.58µs |
| 62 | `draft1/Aux` | `Slice` | Vector | 5.0 | 122.63 | 122.63 | 122.63 | — | 62.22% → 62.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 63 | `prefill/Aux` | `SearchSorted` | AI_CPU | 2.0 | 119.12 | 119.12 | 119.12 | — | 0.01% → 0.01% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 64 | `prefill/Aux` | `_zero_kv_blocks_kernel` | Vector | 3.0 | 124.93 | 116.66 | 116.66 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.27µs/次 |
| 65 | `draft1/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 1.0 | 116.56 | 116.56 | 116.56 | — | 3.32% → 3.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 66 | `draft1/Aux` | `Add` | Vector | 8.0 | 144.28 | 115.39 | 115.39 | — | 52.06% → 65.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.96µs/次 |
| 67 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 138.49 | 115.17 | 115.17 | — | 49.65% → 59.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=69.94µs/次 |
| 68 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 1.0 | 121.13 | 108.51 | 108.51 | — | 28.36% → 31.65% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=37.86µs/次 |
| 69 | `prefill/PLE` | `_ple_conv_writeback_kernel` | Vector | 1.0 | 8.99 | 107.71 | 107.71 | — | 1018.72% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=107.71µs |
| 70 | `prefill/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 105.12 | 105.12 | 105.12 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 71 | `draft1/Aux` | `Mul` | Vector | 8.0 | 82.63 | 104.35 | 104.35 | — | 95.79% → 75.85% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.64µs |
| 72 | `prefill/Aux` | `TensorMove` | Vector | 2.0 | 92.23 | 96.26 | 96.26 | — | 82.72% → 79.26% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 73 | `draft1/Aux` | `_broadcast_union_inputs_kernel` | Vector | 1.0 | 86.51 | 86.51 | 86.51 | — | 30.93% → 30.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 74 | `prefill/Aux` | `GatherV2` | Vector | 17.0 | 76.37 | 74.34 | 74.34 | — | 22.31% → 22.92% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 75 | `draft1/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 1.0 | 75.20 | 71.81 | 71.81 | — | 81.17% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=71.81µs |
| 76 | `prefill/Aux` | `AscendQuantV2` | Vector | 10.0 | 75.03 | 68.02 | 68.02 | — | 38.14% → 42.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.10µs/次 |
| 77 | `prefill/Aux` | `Cast` | Vector | 42.0 | 70.41 | 68.01 | 68.01 | — | 0.98% → 1.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 78 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 71.18 | 64.57 | 64.57 | — | 64.98% → 71.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.50µs/次 |
| 79 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 59.19 | 63.36 | 63.36 | — | 79.75% → 74.51% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 80 | `draft1/Routed.activation` | `SwigluGroupQuant` | Vector | 1.0 | 83.85 | 63.11 | 63.11 | — | 63.98% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=63.11µs |
| 81 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 84.55 | 57.38 | 57.38 | — | 9.08% → 13.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=81.50µs/次 |
| 82 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 62.22 | 54.74 | 54.74 | — | 73.58% → 83.62% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=22.43µs/次 |
| 83 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 54.69 | 52.29 | 52.29 | — | 1.96% → 2.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.22µs/次 |
| 84 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 76.00 | 52.24 | 52.24 | — | 5.18% → 7.53% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.29µs/次 |
| 85 | `draft1/Aux` | `DynamicMxQuant` | Vector | 2.0 | 56.00 | 49.23 | 49.23 | — | 46.46% → 52.85% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.15µs/次 |
| 86 | `prefill/Aux` | `ClipByValueV2` | Vector | 20.0 | 50.41 | 48.36 | 48.36 | — | 0.98% → 1.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.31µs/次 |
| 87 | `prefill/Aux` | `Tile` | Vector | 1.0 | 44.83 | 44.88 | 44.88 | — | 85.10% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 88 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 45.11 | 41.81 | 41.81 | 88.05% → 95.00% | 18.27% → 19.71%<br>*(GM分块: 78.2%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 89 | `prefill/Aux` | `Sub` | Vector | 26.0 | 41.67 | 40.56 | 40.56 | — | 0.70% → 0.72% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 90 | `prefill/Aux` | `Add` | Vector | 16.0 | 39.41 | 37.90 | 37.90 | — | 1.21% → 1.26% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.28µs/次 |
| 91 | `prefill/Aux` | `Fill` | Vector | 24.0 | 38.24 | 37.14 | 37.14 | — | 0.12% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 92 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 44.08 | 36.83 | 36.83 | — | 51.94% → 62.15% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.73µs/次 |
| 93 | `prefill/Aux` | `Index` | Vector | 9.0 | 37.80 | 36.26 | 36.26 | — | 0.33% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 94 | `prefill/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 23.91 | 35.96 | 35.96 | — | 127.81% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.96µs |
| 95 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 35.38 | 35.90 | 35.90 | — | 86.27% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 96 | `prefill/Aux` | `FloorDiv` | Vector | 15.0 | 40.60 | 35.76 | 35.76 | — | 0.62% → 0.71% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.97µs/次 |
| 97 | `prefill/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 51.76 | 35.44 | 35.44 | — | 0.01% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=48.97µs/次 |
| 98 | `prefill/Sampling` | `_post_update_kernel` | Vector | 1.0 | 2.90 | 34.01 | 34.01 | — | 997.20% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=34.01µs |
| 99 | `prefill/Aux` | `SelectV2` | Vector | 13.0 | 26.01 | 24.51 | 24.51 | — | 0.85% → 0.90% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.35µs/次 |
| 100 | `prefill/Aux` | `Range` | Vector | 8.0 | 25.48 | 24.27 | 24.27 | — | 0.26% → 0.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.46µs/次 |
| 101 | `prefill/Aux` | `LogicalAnd` | Vector | 15.0 | 24.71 | 24.25 | 24.25 | — | 0.34% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.09µs/次 |
| 102 | `prefill/Aux` | `GreaterEqual` | Vector | 13.0 | 24.23 | 22.40 | 22.40 | — | 0.89% → 0.96% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 103 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 32.45 | 20.93 | 20.93 | 61.28% → 95.00% | 30.13% → 46.70%<br>*(GM分块: 52.9%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 104 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 25.33 | 20.91 | 20.91 | 78.41% → 95.00% | 34.97% → 42.37%<br>*(GM分块: 92.2%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 105 | `prefill/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 6.15 | 19.64 | 19.64 | — | 271.58% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.64µs |
| 106 | `prefill/Aux` | `Less` | Vector | 10.0 | 20.82 | 19.32 | 19.32 | — | 0.61% → 0.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.45µs/次 |
| 107 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 17.49 | 17.97 | 17.97 | — | 87.32% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=17.97µs |
| 108 | `prefill/Aux` | `FloorMod` | Vector | 6.0 | 18.02 | 15.58 | 15.58 | — | 0.83% → 0.96% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.22µs/次 |
| 109 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 17.93 | 14.78 | 14.78 | — | 64.49% → 78.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.44µs/次 |
| 110 | `prefill/Aux` | `Mul` | Vector | 5.0 | 13.65 | 12.97 | 12.97 | — | 0.66% → 0.69% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.41µs/次 |
| 111 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 15.81 | 12.21 | 12.21 | — | 42.42% → 54.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.80µs/次 |
| 112 | `prefill/Aux` | `Greater` | Vector | 7.0 | 12.74 | 12.14 | 12.14 | — | 0.13% → 0.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 113 | `draft1/Aux` | `Index` | Vector | 3.0 | 13.19 | 12.01 | 12.01 | — | 3.73% → 4.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.18µs/次 |
| 114 | `prefill/Aux` | `ViewCopy` | Vector | 4.0 | 11.92 | 11.26 | 11.26 | — | 0.32% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.49µs/次 |
| 115 | `draft1/Aux` | `Sub` | Vector | 2.0 | 12.12 | 10.56 | 10.56 | — | 53.10% → 60.98% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.35µs/次 |
| 116 | `prefill/Aux` | `AxpyV2` | Vector | 3.0 | 9.24 | 9.18 | 9.18 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 117 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 12.80 | 8.98 | 8.98 | 9.71% → 13.84% | 59.63% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 118 | `prefill/Aux` | `_token_request_mapping_kernel` | Vector | 3.0 | 10.29 | 8.98 | 8.98 | — | 0.22% → 0.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.31µs/次 |
| 119 | `draft1/Aux` | `Fill` | Vector | 5.0 | 8.91 | 8.51 | 8.51 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 120 | `prefill/Aux` | `Minimum` | Vector | 3.0 | 7.77 | 7.55 | 7.55 | — | 1.73% → 1.78% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.22µs/次 |
| 121 | `prefill/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 8.95 | 7.52 | 7.52 | — | 0.17% → 0.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.30µs/次 |
| 122 | `prefill/Aux` | `_categorical_prepare_mass_kernel` | Vector | 1.0 | 7.94 | 7.45 | 7.45 | — | 1.43% → 1.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.48µs/次 |
| 123 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 7.48 | 7.43 | 7.43 | — | 0.31% → 0.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 124 | `prefill/Sampling` | `_categorical_sample_kernel` | Vector | 1.0 | 7.74 | 6.61 | 6.61 | — | 0.00% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.39µs/次 |
| 125 | `draft1/Aux` | `Cast` | Vector | 3.0 | 7.00 | 6.58 | 6.58 | — | 0.45% → 0.48% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 126 | `prefill/Aux` | `MaskedFill` | Vector | 2.0 | 6.58 | 6.36 | 6.36 | — | 0.96% → 1.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 127 | `draft1/Aux` | `AscendQuantV2` | Vector | 1.0 | 6.64 | 5.94 | 5.94 | — | 43.07% → 48.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.12µs/次 |
| 128 | `draft1/Aux` | `BroadcastTo` | Vector | 3.0 | 5.57 | 5.46 | 5.46 | — | 0.13% → 0.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.10µs/次 |
| 129 | `draft1/QSA` | `_prepare_qsa_lightning_v2_inputs_kernel` | Vector | 1.0 | 5.61 | 5.22 | 5.22 | — | 0.53% → 0.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.18µs/次 |
| 130 | `prefill/Aux` | `Equal` | Vector | 2.0 | 4.57 | 4.24 | 4.24 | — | 0.73% → 0.79% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 131 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 4.38 | 4.19 | 4.19 | — | 2.04% → 2.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.59µs/次 |
| 132 | `prefill/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 4.23 | 3.97 | 3.97 | — | 0.36% → 0.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.79µs/次 |
| 133 | `prefill/Aux` | `Slice` | Vector | 1.0 | 3.90 | 3.90 | 3.91 | — | 2.29% → 2.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 134 | `prefill/Aux` | `Cumsum` | Vector | 2.0 | 4.04 | 3.85 | 3.85 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.29µs/次 |
| 135 | `prefill/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 3.18 | 3.13 | 3.13 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 136 | `draft1/Aux` | `IndexPutV2` | Vector | 1.0 | 3.42 | 3.08 | 3.08 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.03µs/次 |
| 137 | `prefill/Aux` | `_apply_write_kernel` | Vector | 1.0 | 2.98 | 2.94 | 2.94 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 138 | `prefill/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 2.49 | 2.41 | 2.41 | — | 0.31% → 0.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.25µs/次 |
| 139 | `prefill/Aux` | `ZerosLike` | Vector | 1.0 | 2.25 | 2.21 | 2.21 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 140 | `prefill/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 2.16 | 2.16 | 2.16 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 141 | `prefill/Aux` | `BroadcastTo` | Vector | 1.0 | 2.19 | 2.15 | 2.15 | — | 0.34% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 142 | `prefill/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.13 | 1.97 | 1.97 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.49µs/次 |
| 143 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 1.70 | 1.70 | 1.70 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8192 | 8192 | 1 | 9 | 100.00% | 0 |

<details><summary>代表步 0（实测 observed · T=8192 / T2=8192 / 活跃=1）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 3574.08 | 35740.82 |
| 2 | `prefill/HC/TextGatedResidual` | 81 | 381.74 | 30920.84 |
| 3 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 409.39 | 16375.67 |
| 4 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 487.36 | 14620.68 |
| 5 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 456.16 | 13684.77 |
| 6 | `prefill/GDN.projection/MatMulV3` | 60 | 175.96 | 10557.45 |
| 7 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 122.21 | 9776.88 |
| 8 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 964.04 | 9640.38 |
| 9 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 219.65 | 8785.90 |
| 10 | `prefill/Router/MoeInitRoutingV3` | 40 | 192.48 | 7699.21 |
| 11 | `prefill/GDN/CausalConv1d` | 30 | 233.06 | 6991.66 |
| 12 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 139.65 | 5585.88 |
| 13 | `prefill/QSA.projection/QuantBatchMatmulV3` | 20 | 276.75 | 5534.93 |
| 14 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 137.33 | 4120.03 |
| 15 | `prefill/Aux/UnionSparseGen` | 10 | 385.09 | 3850.92 |
| 16 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 3542.86 | 3542.86 |
| 17 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 115.31 | 3459.33 |
| 18 | `prefill/Routed.activation/SwigluGroupQuant` | 40 | 84.59 | 3383.51 |
| 19 | `prefill/Router/MoeGatingTopK` | 40 | 75.93 | 3037.25 |
| 20 | `prefill/PLE/_ple_conv_kernel` | 1 | 1857.87 | 1857.87 |
| 21 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 45.35 | 1813.98 |
| 22 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 43.90 | 1756.10 |
| 23 | `prefill/QSA/_qsa_main_q_gate_kernel` | 10 | 143.37 | 1433.66 |
| 24 | `prefill/Router/MatMulV3` | 40 | 32.76 | 1310.25 |
| 25 | `prefill/PLE/_lookup_quantized` | 1 | 1239.75 | 1239.75 |
| 26 | `prefill/QSA/_store_qsa_mxfp8_kv_kernel` | 10 | 116.78 | 1167.83 |
| 27 | `draft1/HC/TextGatedResidual` | 3 | 381.83 | 1145.49 |
| 28 | `draft1/QSA.Indexer/LightningIndexerV2` | 1 | 1056.34 | 1056.34 |
| 29 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 25.32 | 1012.88 |
| 30 | `prefill/Aux/_broadcast_union_inputs_kernel` | 10 | 84.62 | 846.22 |
| 31 | `draft1/QSA.projection/MatMulV3` | 2 | 403.32 | 806.65 |
| 32 | `prefill/PLE/MatMulV3` | 1 | 800.77 | 800.77 |
| 33 | `prefill/QSA/_qsa_sigmoid_mul_kernel` | 10 | 79.84 | 798.43 |
| 34 | `prefill/Shared.quant/DynamicMxQuant` | 40 | 18.45 | 738.14 |
| 35 | `prefill/QSA/_qsa_qli_query_kernel` | 10 | 70.17 | 701.67 |
| 36 | `prefill/GDN.projection.quant/DynamicMxQuant` | 30 | 22.34 | 670.23 |
| 37 | `prefill/Shared.activation/SwigluGroupQuant` | 40 | 15.35 | 614.04 |
| 38 | `draft1/QSA.projection/QuantBatchMatmulV3` | 3 | 186.02 | 558.05 |
| 39 | `prefill/Aux/DynamicMxQuant` | 20 | 27.81 | 556.24 |
| 40 | `prefill/Shared.gate/MatMulV3` | 40 | 12.85 | 514.06 |

</details>
