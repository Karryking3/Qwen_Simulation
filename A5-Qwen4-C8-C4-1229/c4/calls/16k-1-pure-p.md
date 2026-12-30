# `c4/16k-1-pure-p` · 16K 纯 P（无前缀缓存，输出 1 token）（Batch `b03`）

[返回 C4 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `4`）；KV 池容量 **`8,698,578` tokens**；采样峰值 KV 占用 `0.32%`；评分窗口 `total`（计入 `444` 条）。全量逐事件归档保留在本地 `b03/results/`。

- **纯 Vector 算子变化**：占 `Bcal` 核耗时 **34.65%**；`88803.58 µs` (`Bcal`) → `75738.10 µs` (`V1.5`, **1.17×**) → `75738.10 µs` (`F0-limit`, **1.17×**) → **`75705.56 µs` (`F3`, 占 39.79%)**。
- **CV 融合算子变化**：占 `Bcal` 核耗时 **38.06%**；`97544.35 µs` (`Bcal`) → `97544.35 µs` (`V1.5`, **1.00×**) → `51524.67 µs` (`F0-limit`, **1.89×**) → **`50815.27 µs` (`F3`, 占 26.71%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 2.030 | 111 | 1 / 0 | 0.32% (8.70M) | 1,339.90 | — | 33,052.17 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 2.030 | 111 | 1.0 / 10 | 0.19% (8.70M) | 2,989.14 | — | 32,519.84 | -1.61% | SLO |
| `V1.5` | 原负载仅开纯 Vector 1.5× | 2.030 | 111 | 1.0 / 0 | 0.19% (8.70M) | 480.93 | — | 33,261.76 | +0.63% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 2.030 | 111 | 0.8 / 0 | 0.19% (8.70M) | 385.38 | — | 33,276.30 | +0.68% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **2.585** | **111** | **1.0 / 1** | **0.19% (8.70M)** | **387.25** | **—** | **42,355.03** | **+28.15%** | **满足 SLO 与 KV 约束** |

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / 双层 MBU 与瓶颈明细（P 单次 forward（调度 chunk 含 MTP））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | 外存 HBM MBU% (Bcal → F0/F3) 及 GM 分块对照 | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#1) | `prefill/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 41944.81 | 41944.81 | 22394.77 (1.87×) | **21755.63** | 7.55% → 14.14% (F3: 14.84%) | 13.27% → 24.86% (F3: 26.00%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=2239.48µs |
| **2** (#2) | `prefill/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 31191.84 | 31191.84 | 16981.38 (1.84×) | **16981.38** | 41.31% → 75.88% | 10.41% → 19.12%<br>*(GM分块: 97.3%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=209.65µs |
| **3** (#3) | `prefill/QSA.projection` | `MatMulV3` | Cube | 40.0 | 14727.26 | 14727.26 | 14666.36 (1.00×) | **14666.36** | 97.21% → 97.61% | 9.34% → 9.38%<br>*(GM分块: 23.3%, L2≈60%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **4** (#4) | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 14584.35 | 14584.35 | 14584.35 (1.00×) | **14584.35** | 98.05% → 98.05% | 11.44% → 11.44%<br>*(GM分块: 87.1%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **5** (#6) | `prefill/GDN.projection` | `MatMulV3` | Cube | 60.0 | 10532.58 | 10532.58 | 10005.60 (1.05×) | **10005.60** | 92.03% → 96.88% | 9.86% → 10.38%<br>*(GM分块: 74.5%, L2≈87%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.37µs |
| **6** (#7) | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9755.04 | 8847.50 | 8847.50 (1.10×) | **8847.50** | — | 56.32% → 62.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.03µs/次 |
| **7** (#5) | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | CV 融合 | 30.0 | 13677.69 | 13677.69 | 7135.70 (1.92×) | **7135.70** | 13.08% → 25.08% | 10.33% → 19.80% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=237.86µs |
| **8** (#8) | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube | 40.0 | 9249.95 | 9249.95 | 6690.06 (1.38×) | **6690.06** | 68.71% → 95.00% | 48.25% → 66.71%<br>*(GM分块: 97.3%, L2≈50%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| **9** (#10) | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 6202.22 | 6086.17 | 6086.17 (1.02×) | **6086.17** | — | 11.84% → 12.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.70µs/次 |
| **10** (#13) | `prefill/Aux` | `Cast` | Vector | 67.3 | 6043.81 | 5963.79 | 5963.79 (1.01×) | **5963.79** | — | 16.99% → 17.21% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.57µs/次 |
| **11** (#9) | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 6980.94 | 5875.26 | 5875.26 (1.19×) | **5875.26** | — | 26.25% → 31.18% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=110.57µs/次 |
| **12** (#14) | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 6035.22 | 6035.22 | 5547.19 (1.09×) | **5547.19** | 89.68% → 97.57% | 11.07% → 12.04%<br>*(GM分块: 78.7%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **13** (#15) | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5693.63 | 4758.56 | 4758.56 (1.20×) | **4758.56** | — | 48.30% → 57.79% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.13µs/次 |
| **14** (#12) | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube | 40.0 | 6082.01 | 6082.01 | 4588.88 (1.33×) | **4588.88** | 52.25% → 69.25% | 64.13% → 85.00%<br>*(GM分块: 104.1%, L2≈38%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=114.72µs |
| **15** (#11) | `prefill/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 6165.68 | 4146.08 | 4146.08 (1.49×) | **4146.08** | — | 1.24% → 1.84% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=605.88µs/次 |
| **16** (#18) | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4132.41 | 3378.06 | 3378.06 (1.22×) | **3378.06** | — | 33.41% → 40.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=75.43µs/次 |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 193566.68 | 62732.88 | 14140.12 | 10501.85 | 252661.29 | 1.00× |
| `V1.5` | 188758.66 | 54475.42 | 12519.36 | 10501.85 | 241216.57 | 1.05× |
| `F0-limit` | 141649.72 | 49338.41 | 8608.32 | 10501.85 | 192881.66 | 1.31× |
| **`F3`** | **141010.58** | **49235.61** | **8608.32** | **11054.41** | **192692.28** | **1.31×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | 外存 HBM MBU% 及 GM 分块对照 | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 3468.28 | 3357.34 | 3357.34 | — | 79.40% → 82.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=11.09µs/次 |
| 18 | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3840.25 | 2810.19 | 2808.09 | — | 4.86% → 6.64% (F3: 6.46%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=309.02µs/次 |
| 19 | `prefill/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 20.0 | 3894.89 | 2699.08 | 2699.08 | — | 16.92% → 24.41% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=179.37µs/次 |
| 20 | `prefill/QSA.rope` | `split_qkv_rmsnorm_mrope_kernel` | Vector | 10.0 | 3803.30 | 2545.47 | 2545.47 | — | 20.06% → 29.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=377.35µs/次 |
| 21 | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 4502.03 | 2417.80 | 2347.54 | 7.04% → 13.10% (F3: 13.75%) | 12.37% → 23.03% (F3: 24.09%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=2417.80µs |
| 22 | `prefill/Routed.activation` | `SwiGlu` | Vector | 40.0 | 2713.94 | 2154.18 | 2154.18 | — | 67.47% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=53.85µs |
| 23 | `prefill/Router` | `MoeGatingTopK` | Vector | 40.0 | 3025.72 | 2075.91 | 2075.91 | — | 5.20% → 7.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.24µs/次 |
| 24 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 4699.64 | 1786.04 | 1786.04 | 2.00% → 5.25% (F3: 5.56%) | 13.96% → 36.74% (F3: 38.76%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=178.60µs |
| 25 | `prefill/QSA` | `_compress_qsa_groups_kernel` | Vector | 10.0 | 2079.53 | 1780.65 | 1780.65 | — | 1.26% → 1.47% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=89.66µs/次 |
| 26 | `prefill/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 1816.92 | 1672.52 | 1672.52 | 87.45% → 95.00% | 18.14% → 19.71%<br>*(GM分块: 77.7%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 27 | `prefill/PLE` | `_ple_conv_kernel` | Vector | 1.0 | 1855.96 | 1627.64 | 1627.64 | — | 6.58% → 7.50% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=684.95µs/次 |
| 28 | `prefill/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 1749.93 | 1459.45 | 1459.45 | — | 52.33% → 62.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.79µs/次 |
| 29 | `prefill/QSA.rotation` | `Cast` | Vector | 40.7 | 1480.77 | 1451.65 | 1451.65 | — | 69.81% → 71.21% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.63µs/次 |
| 30 | `prefill/PLE` | `_lookup_quantized` | Vector | 1.0 | 1225.35 | 1177.65 | 1177.65 | — | 0.94% → 0.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=143.10µs/次 |
| 31 | `prefill/Routed.quant` | `DynamicMxQuant` | Vector | 40.0 | 1004.78 | 908.80 | 908.80 | — | 76.88% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=22.72µs |
| 32 | `prefill/Router` | `MatMulV3` | Cube | 40.0 | 1307.96 | 837.23 | 837.23 | 60.81% → 95.00% | 29.89% → 46.70%<br>*(GM分块: 52.5%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 33 | `prefill/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 1010.74 | 836.26 | 836.26 | 78.60% → 95.00% | 35.06% → 42.37%<br>*(GM分块: 92.5%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 34 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 806.60 | 806.60 | 806.60 | 98.61% → 98.61% | 9.93% → 9.93%<br>*(GM分块: 80.4%, L2≈88%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 35 | `prefill/PLE` | `MatMulV3` | Cube | 1.0 | 800.92 | 800.92 | 800.92 | 99.31% → 99.31% | 6.91% → 6.91%<br>*(GM分块: 81.0%, L2≈91%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 36 | `prefill/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 10.0 | 827.54 | 795.22 | 795.22 | — | 1.30% → 1.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.70µs/次 |
| 37 | `prefill/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 10.0 | 777.04 | 777.04 | 777.04 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 38 | `prefill/QSA.Indexer` | `_store_indexer_keys` | Vector | 10.0 | 841.57 | 733.09 | 733.09 | — | 1.17% → 1.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=32.54µs/次 |
| 39 | `prefill/QSA.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 718.25 | 654.90 | 654.90 | — | 64.40% → 70.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.55µs/次 |
| 40 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 1151.19 | 624.68 | 624.68 | 41.45% → 76.39% | 10.45% → 19.25%<br>*(GM分块: 97.7%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=208.23µs |
| 41 | `prefill/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 730.24 | 602.43 | 602.43 | — | 63.34% → 76.78% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.59µs/次 |
| 42 | `prefill/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 671.84 | 575.45 | 575.45 | — | 51.63% → 60.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.64µs/次 |
| 43 | `prefill/Aux` | `_broadcast_union_inputs_kernel` | Vector | 10.0 | 601.64 | 601.63 | 571.48 | — | 34.53% → 34.53% (F3: 35.05%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 44 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 558.62 | 554.29 | 554.29 | 96.89% → 97.64% | 11.95% → 12.05%<br>*(GM分块: 85.1%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 45 | `prefill/QSA.gate` | `Mul` | Vector | 10.0 | 627.86 | 553.01 | 553.01 | — | 72.91% → 82.78% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=22.46µs/次 |
| 46 | `prefill/Aux` | `DynamicMxQuant` | Vector | 19.3 | 550.15 | 500.37 | 500.37 | — | 39.20% → 43.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.72µs/次 |
| 47 | `prefill/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 626.74 | 482.52 | 482.52 | — | 42.80% → 55.59% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.82µs/次 |
| 48 | `prefill/Router.prequant` | `DynamicMxQuant` | Vector | 40.0 | 462.21 | 454.40 | 454.40 | — | 83.56% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.36µs |
| 49 | `draft1/QSA` | `_store_mxfp4_kv_kernel` | Vector | 1.0 | 649.72 | 436.71 | 436.71 | — | 1.17% → 1.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=639.04µs/次 |
| 50 | `prefill/Aux` | `Transpose` | Vector | 91.0 | 422.76 | 405.34 | 405.34 | — | 8.47% → 8.83% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 51 | `prefill/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 11.0 | 36.78 | 394.94 | 394.94 | — | 912.64% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 52 | `prefill/GDN` | `fused_gdn_gating_kernel` | Vector | 30.0 | 424.82 | 387.58 | 387.58 | — | 4.21% → 4.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.72µs/次 |
| 53 | `prefill/Shared.gate` | `MatMulV3` | Cube | 40.0 | 521.49 | 359.25 | 359.25 | 9.53% → 13.84% | 58.56% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 54 | `prefill/QSA.gate` | `Sigmoid` | Vector | 10.0 | 438.43 | 359.03 | 359.03 | — | 69.61% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 55 | `prefill/QSA.rotation` | `TensorMove` | Vector | 10.0 | 345.01 | 359.03 | 359.03 | — | 88.45% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 56 | `prefill/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 416.71 | 304.38 | 304.38 | — | 16.48% → 22.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=336.98µs/次 |
| 57 | `prefill/Logits` | `MatMulV3` | Cube | 1.0 | 284.34 | 272.21 | 272.21 | 13.25% → 13.84% | 81.37% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=272.21µs |
| 58 | `draft1/Aux` | `UnionSparseGen` | Vector | 1.0 | 355.62 | 253.68 | 253.30 | — | 5.25% → 7.35% (F3: 7.16%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=305.80µs/次 |
| 59 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 244.56 | 221.89 | 221.89 | — | 56.17% → 61.90% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.00µs/次 |
| 60 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 2.0 | 279.84 | 220.48 | 220.48 | — | 23.54% → 29.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=89.05µs/次 |
| 61 | `draft1/QSA` | `_compress_qsa_groups_kernel` | Vector | 1.0 | 223.05 | 190.68 | 190.68 | — | 1.18% → 1.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=97.13µs/次 |
| 62 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 187.51 | 187.51 | 187.51 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 63 | `draft1/Aux` | `TensorMove` | Vector | 4.0 | 176.99 | 186.27 | 186.27 | — | 71.12% → 67.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 64 | `draft1/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 1.0 | 377.16 | 184.29 | 184.29 | 2.49% → 5.09% (F3: 5.39%) | 17.40% → 35.60% (F3: 37.56%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=184.29µs |
| 65 | `prefill/Router.cast` | `Cast` | Vector | 40.0 | 183.49 | 176.46 | 176.46 | — | 1.95% → 2.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.53µs/次 |
| 66 | `prefill/GDN` | `_gather_ssm_states_kernel` | Vector | 30.0 | 177.58 | 173.39 | 173.39 | — | 8.06% → 8.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 67 | `draft1/Routed.GMM1` | `GroupedMatmul` | Cube | 1.0 | 235.75 | 167.25 | 167.25 | 67.40% → 95.00% | 47.33% → 66.71%<br>*(GM分块: 95.5%, L2≈50%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| 68 | `prefill/GDN` | `_scatter_ssm_states_kernel` | Vector | 30.0 | 157.86 | 157.86 | 157.86 | — | 9.06% → 9.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 69 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 153.20 | 149.83 | 149.83 | — | 11.98% → 12.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.12µs/次 |
| 70 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 160.64 | 133.38 | 133.38 | — | 68.96% → 83.06% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=32.58µs |
| 71 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 142.03 | 118.65 | 118.65 | — | 48.41% → 57.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.13µs/次 |
| 72 | `draft1/Aux` | `Add` | Vector | 8.0 | 143.35 | 115.09 | 115.09 | — | 52.40% → 65.26% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.83µs/次 |
| 73 | `draft1/Routed.GMM2` | `GroupedMatmul` | Cube | 1.0 | 151.43 | 114.72 | 114.72 | 52.46% → 69.25% | 64.39% → 85.00%<br>*(GM分块: 104.5%, L2≈38%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=114.72µs |
| 74 | `draft1/Aux` | `Slice` | Vector | 4.0 | 113.56 | 113.56 | 113.56 | — | 63.82% → 63.82% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 75 | `prefill/PLE` | `_ple_conv_writeback_kernel` | Vector | 1.0 | 8.66 | 107.71 | 107.71 | — | 1057.33% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=107.71µs |
| 76 | `draft1/Aux` | `Mul` | Vector | 8.0 | 82.89 | 105.37 | 105.37 | — | 95.50% → 75.12% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.64µs |
| 77 | `prefill/Aux` | `TensorMove` | Vector | 2.0 | 92.12 | 96.30 | 96.30 | — | 82.82% → 79.22% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 78 | `prefill/Aux` | `_zero_kv_blocks_kernel` | Vector | 3.0 | 96.96 | 91.87 | 91.87 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.09µs/次 |
| 79 | `prefill/Aux` | `SearchSorted` | AI_CPU | 1.0 | 84.63 | 84.63 | 84.63 | — | 0.01% → 0.01% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 80 | `draft1/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 79.86 | 79.86 | 79.86 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 81 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 71.49 | 64.87 | 64.87 | — | 64.70% → 71.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.51µs/次 |
| 82 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 55.65 | 63.24 | 63.24 | — | 84.83% → 74.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 83 | `prefill/Aux` | `GatherV2` | Vector | 13.0 | 62.97 | 61.91 | 61.91 | — | 26.92% → 27.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.58µs/次 |
| 84 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 84.79 | 57.58 | 57.58 | — | 9.05% → 13.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=81.64µs/次 |
| 85 | `draft1/Aux` | `_broadcast_union_inputs_kernel` | Vector | 1.0 | 59.59 | 59.59 | 56.16 | — | 34.86% → 34.86% (F3: 35.66%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 86 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 62.04 | 54.59 | 54.59 | — | 73.79% → 83.85% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=22.34µs/次 |
| 87 | `draft1/Routed.activation` | `SwiGlu` | Vector | 1.0 | 66.83 | 53.85 | 53.85 | — | 68.50% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=53.85µs |
| 88 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 55.08 | 52.72 | 52.72 | — | 1.95% → 2.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.08µs/次 |
| 89 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 75.57 | 51.90 | 51.90 | — | 5.21% → 7.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.00µs/次 |
| 90 | `draft1/QSA.Indexer` | `_store_indexer_keys` | Vector | 1.0 | 58.00 | 48.13 | 48.13 | — | 1.70% → 2.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=29.61µs/次 |
| 91 | `prefill/Aux` | `Tile` | Vector | 1.0 | 50.09 | 45.09 | 45.09 | — | 76.16% → 84.59% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=14.97µs/次 |
| 92 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 45.35 | 41.81 | 41.81 | 87.60% → 95.00% | 18.17% → 19.71%<br>*(GM分块: 77.8%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 93 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 49.29 | 41.08 | 41.08 | — | 61.91% → 74.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=24.64µs/次 |
| 94 | `draft1/Aux` | `DynamicMxQuant` | Vector | 1.0 | 45.07 | 40.76 | 40.76 | — | 42.85% → 47.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.93µs/次 |
| 95 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 43.81 | 36.55 | 36.55 | — | 52.25% → 62.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.81µs/次 |
| 96 | `prefill/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 22.26 | 35.96 | 35.96 | — | 137.30% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.96µs |
| 97 | `draft1/QSA.rotation` | `TensorMove` | Vector | 1.0 | 35.80 | 35.90 | 35.90 | — | 85.25% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 98 | `prefill/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 51.43 | 35.21 | 35.21 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=48.66µs/次 |
| 99 | `prefill/Sampling` | `_post_update_kernel` | Vector | 1.0 | 3.43 | 34.01 | 34.01 | — | 842.90% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=34.01µs |
| 100 | `prefill/Aux` | `_apply_write_kernel` | Vector | 3.0 | 7.84 | 29.41 | 32.73 | — | 268.01% → 71.44% (F3: 72.21%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.07µs/次 |
| 101 | `prefill/Aux` | `Sub` | Vector | 19.0 | 32.01 | 31.19 | 31.19 | — | 0.59% → 0.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 102 | `prefill/Aux` | `ClipByValueV2` | Vector | 12.0 | 32.43 | 31.11 | 31.11 | — | 1.03% → 1.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 103 | `prefill/Aux` | `Add` | Vector | 12.0 | 29.34 | 28.29 | 28.29 | — | 1.12% → 1.16% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 104 | `prefill/Aux` | `Fill` | Vector | 17.5 | 28.29 | 27.44 | 27.53 | — | 0.11% → 0.12% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 105 | `prefill/Aux` | `Index` | Vector | 7.0 | 27.78 | 26.43 | 26.43 | — | 0.27% → 0.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.58µs/次 |
| 106 | `draft1/Routed.quant` | `DynamicMxQuant` | Vector | 1.0 | 24.62 | 22.72 | 22.72 | — | 78.45% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=22.72µs |
| 107 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 32.96 | 20.93 | 20.93 | 60.32% → 95.00% | 29.66% → 46.70%<br>*(GM分块: 52.1%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 108 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 25.14 | 20.91 | 20.91 | 79.01% → 95.00% | 35.24% → 42.37%<br>*(GM分块: 92.9%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 109 | `prefill/Aux` | `FloorDiv` | Vector | 8.0 | 23.01 | 20.09 | 20.09 | — | 0.65% → 0.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.09µs/次 |
| 110 | `prefill/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 5.48 | 19.64 | 19.64 | — | 304.76% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.64µs |
| 111 | `prefill/Aux` | `Range` | Vector | 6.0 | 19.06 | 18.00 | 18.00 | — | 0.25% → 0.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.53µs/次 |
| 112 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 18.02 | 17.99 | 17.99 | — | 84.74% → 84.90% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.10µs/次 |
| 113 | `prefill/Aux` | `SelectV2` | Vector | 8.0 | 17.16 | 16.20 | 16.20 | — | 0.83% → 0.88% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.36µs/次 |
| 114 | `prefill/Aux` | `LogicalAnd` | Vector | 10.0 | 16.08 | 15.74 | 15.74 | — | 0.35% → 0.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.10µs/次 |
| 115 | `prefill/Aux` | `GreaterEqual` | Vector | 9.0 | 16.80 | 15.55 | 15.55 | — | 0.89% → 0.96% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 116 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 18.32 | 15.17 | 15.17 | — | 63.13% → 76.21% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.43µs/次 |
| 117 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 16.07 | 12.35 | 12.35 | — | 41.72% → 54.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=11.16µs/次 |
| 118 | `prefill/Aux` | `Less` | Vector | 6.0 | 12.97 | 12.03 | 12.03 | — | 0.62% → 0.67% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 119 | `draft1/Aux` | `Index` | Vector | 3.0 | 13.14 | 11.91 | 11.91 | — | 3.74% → 4.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.23µs/次 |
| 120 | `draft1/Router.prequant` | `DynamicMxQuant` | Vector | 1.0 | 11.86 | 11.36 | 11.36 | — | 81.41% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.36µs |
| 121 | `prefill/Aux` | `Greater` | Vector | 6.0 | 11.07 | 10.54 | 10.54 | — | 0.15% → 0.16% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.27µs/次 |
| 122 | `draft1/Aux` | `Sub` | Vector | 2.0 | 12.07 | 10.47 | 10.47 | — | 53.31% → 61.51% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.41µs/次 |
| 123 | `prefill/Aux` | `Mul` | Vector | 4.0 | 10.76 | 10.20 | 10.20 | — | 0.55% → 0.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 124 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 13.01 | 8.98 | 8.98 | 9.56% → 13.84% | 58.69% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 125 | `draft1/Aux` | `Fill` | Vector | 5.0 | 9.00 | 8.56 | 8.56 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 126 | `prefill/Aux` | `FloorMod` | Vector | 3.0 | 9.52 | 8.16 | 8.16 | — | 0.94% → 1.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.36µs/次 |
| 127 | `prefill/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 8.88 | 7.46 | 7.46 | — | 0.17% → 0.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.24µs/次 |
| 128 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 7.43 | 7.38 | 7.38 | — | 0.31% → 0.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 129 | `prefill/Aux` | `_categorical_prepare_mass_kernel` | Vector | 1.0 | 7.85 | 7.36 | 7.36 | — | 1.44% → 1.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.45µs/次 |
| 130 | `prefill/Sampling` | `_categorical_sample_kernel` | Vector | 1.0 | 8.02 | 6.94 | 6.94 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.23µs/次 |
| 131 | `draft1/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 1.0 | 7.52 | 6.87 | 6.87 | — | 32.08% → 35.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.95µs/次 |
| 132 | `prefill/Aux` | `AxpyV2` | Vector | 2.0 | 6.70 | 6.66 | 6.66 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 133 | `prefill/Aux` | `_token_request_mapping_kernel` | Vector | 2.0 | 7.41 | 6.36 | 6.36 | — | 0.20% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.57µs/次 |
| 134 | `prefill/Aux` | `ViewCopy` | Vector | 2.0 | 6.69 | 6.32 | 6.32 | — | 0.29% → 0.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.56µs/次 |
| 135 | `draft1/Aux` | `Cast` | Vector | 3.0 | 6.64 | 6.24 | 6.24 | — | 0.48% → 0.51% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.39µs/次 |
| 136 | `prefill/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 0.7 | 6.20 | 5.81 | 5.81 | — | 25.96% → 27.68% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.74µs/次 |
| 137 | `draft1/Aux` | `BroadcastTo` | Vector | 3.0 | 5.67 | 5.58 | 5.58 | — | 0.13% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.09µs/次 |
| 138 | `prefill/Aux` | `Minimum` | Vector | 2.0 | 5.55 | 5.40 | 5.40 | — | 1.61% → 1.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 139 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 4.65 | 4.46 | 4.46 | — | 1.92% → 2.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 140 | `prefill/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 4.28 | 3.97 | 3.97 | — | 0.35% → 0.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.92µs/次 |
| 141 | `prefill/Aux` | `Slice` | Vector | 1.0 | 3.72 | 3.72 | 3.72 | — | 2.40% → 2.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 142 | `prefill/Aux` | `MaskedFill` | Vector | 1.0 | 3.58 | 3.42 | 3.42 | — | 0.88% → 0.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.48µs/次 |
| 143 | `prefill/Aux` | `ZerosLike` | Vector | 1.5 | 3.26 | 3.20 | 3.32 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 144 | `draft1/Aux` | `IndexPutV2` | Vector | 1.0 | 3.51 | 3.16 | 3.16 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.05µs/次 |
| 145 | `prefill/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 3.09 | 3.04 | 3.04 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 146 | `prefill/Aux` | `Equal` | Vector | 1.0 | 2.79 | 2.59 | 2.59 | — | 0.60% → 0.65% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.61µs/次 |
| 147 | `prefill/Aux` | `Cumsum` | Vector | 1.0 | 2.44 | 2.29 | 2.29 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.44µs/次 |
| 148 | `prefill/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 2.22 | 2.22 | 2.22 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 149 | `prefill/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 2.29 | 2.19 | 2.19 | — | 0.34% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.30µs/次 |
| 150 | `prefill/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.28 | 2.11 | 2.11 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 151 | `prefill/Aux` | `BroadcastTo` | Vector | 1.0 | 2.16 | 2.10 | 2.10 | — | 0.35% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.16µs/次 |
| 152 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 1.74 | 1.74 | 1.74 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8192 | 8192 | 1 | 9 | 100.00% | 0 |

<details><summary>代表步 0（实测 observed · T=8192 / T2=8192 / 活跃=1）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 5115.92 | 51159.24 |
| 2 | `prefill/HC/TextGatedResidual` | 81 | 386.57 | 31312.20 |
| 3 | `prefill/QSA.projection/MatMulV3` | 40 | 368.13 | 14725.21 |
| 4 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 486.28 | 14588.29 |
| 5 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 455.92 | 13677.59 |
| 6 | `prefill/GDN.projection/MatMulV3` | 60 | 175.54 | 10532.66 |
| 7 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 122.00 | 9760.05 |
| 8 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 230.31 | 9212.25 |
| 9 | `prefill/Aux/Cast` | 68 | 109.04 | 7414.84 |
| 10 | `prefill/GDN/CausalConv1d` | 30 | 233.65 | 7009.44 |
| 11 | `prefill/Router/MoeInitRoutingV3` | 40 | 155.38 | 6215.31 |
| 12 | `prefill/QSA/_store_mxfp4_kv_kernel` | 10 | 617.09 | 6170.93 |
| 13 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 151.49 | 6059.62 |
| 14 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 605.45 | 6054.46 |
| 15 | `prefill/QSA.projection/QuantBatchMatmulV3` | 30 | 201.04 | 6031.15 |
| 16 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 143.69 | 5747.76 |
| 17 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 5518.28 | 5518.28 |
| 18 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 137.90 | 4136.98 |
| 19 | `prefill/QSA/_qsa_rmsnorm_mrope_kernel` | 20 | 194.42 | 3888.36 |
| 20 | `prefill/Aux/UnionSparseGen` | 10 | 385.78 | 3857.83 |
| 21 | `prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel` | 10 | 380.21 | 3802.10 |
| 22 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 115.89 | 3476.79 |
| 23 | `prefill/Router/MoeGatingTopK` | 40 | 75.63 | 3025.38 |
| 24 | `prefill/Routed.activation/SwiGlu` | 40 | 67.94 | 2717.52 |
| 25 | `prefill/QSA/_compress_qsa_groups_kernel` | 10 | 208.02 | 2080.22 |
| 26 | `prefill/PLE/_ple_conv_kernel` | 1 | 1852.99 | 1852.99 |
| 27 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 45.44 | 1817.59 |
| 28 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 43.81 | 1752.52 |
| 29 | `prefill/QSA.rotation/Cast` | 40 | 36.10 | 1443.88 |
| 30 | `prefill/Router/MatMulV3` | 40 | 32.65 | 1306.19 |
| 31 | `prefill/PLE/_lookup_quantized` | 1 | 1227.56 | 1227.56 |
| 32 | `draft1/HC/TextGatedResidual` | 3 | 383.28 | 1149.85 |
| 33 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 25.30 | 1011.94 |
| 34 | `prefill/Routed.quant/DynamicMxQuant` | 40 | 25.07 | 1002.87 |
| 35 | `prefill/QSA/_store_qsa_key_position_rows_kernel` | 10 | 84.57 | 845.70 |
| 36 | `prefill/Aux/_broadcast_union_inputs_kernel` | 10 | 84.17 | 841.67 |
| 37 | `prefill/QSA/GenericBlockSparseAttentionMetadata` | 10 | 82.60 | 826.01 |
| 38 | `prefill/QSA.Indexer/_store_indexer_keys` | 10 | 81.70 | 817.02 |
| 39 | `draft1/QSA.projection/MatMulV3` | 2 | 403.27 | 806.55 |
| 40 | `prefill/PLE/MatMulV3` | 1 | 801.52 | 801.52 |

</details>
