# `c8/128k-1-single-prefix-pure-p` · 128K 纯 P（~90% 单前缀缓存命中，输出 1 token）（Batch `b03`）

[返回 C8 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `2`）；KV 池容量 **`4,524,725` tokens**；采样峰值 KV 占用 `3.67%`；评分窗口 `total`（计入 `200` 条）。全量逐事件归档保留在本地 `b03/results/`。

- **纯 Vector 算子变化**：占 `Bcal` 核耗时 **22.04%**；`66616.69 µs` (`Bcal`) → `58281.16 µs` (`V1.5`, **1.14×**) → `58281.16 µs` (`F0-limit`, **1.14×**) → **`58556.87 µs` (`F3`, 占 28.00%)**。
- **CV 融合算子变化**：占 `Bcal` 核耗时 **66.84%**；`202059.06 µs` (`Bcal`) → `202059.06 µs` (`V1.5`, **1.00×**) → `117697.76 µs` (`F0-limit`, **1.72×**) → **`117477.95 µs` (`F3`, 占 56.17%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 2.073 | 50 | 2 / 1 | 3.40% (4.52M) | 4,384.30 | — | 252,946.04 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 2.073 | 50 | 1.0 / 2 | 2.90% (4.52M) | 945.65 | — | 269,112.76 | +6.39% | unstable arrival |
| `V1.5` | 原负载仅开纯 Vector 1.5× | 2.073 | 50 | 1.0 / 0 | 2.90% (4.52M) | 474.35 | — | 271,704.93 | +7.42% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 2.073 | 50 | 0.7 / 0 | 2.90% (4.52M) | 344.28 | — | 272,071.71 | +7.56% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **2.898** | **32** | **1.0 / 1** | **2.90% (4.52M)** | **346.75** | **—** | **379,921.85** | **+50.20%** | **满足 SLO 与 KV 约束** |

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / 双层 MBU 与瓶颈明细（P 单次 forward（调度 chunk 含 MTP））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | 外存 HBM MBU% (Bcal → F0/F3) 及 GM 分块对照 | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#1) | `prefill/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 76787.60 | 76787.60 | 39046.83 (1.97×) | **39238.61** | 14.85% → 29.23% | 24.27% → 47.77% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=3904.68µs |
| **2** (#2) | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 39313.24 | 39313.24 | 22664.85 (1.73×) | **22780.75** | 7.26% → 12.60% | 46.11% → 80.04% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=2266.49µs |
| **3** (#3) | `prefill/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 30345.88 | 30345.88 | 16525.61 (1.84×) | **16617.59** | 41.32% → 75.89% | 10.43% → 19.15%<br>*(GM分块: 97.4%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=204.02µs |
| **4** (#5) | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 14206.65 | 14206.65 | 14206.65 (1.00×) | **14288.18** | 97.96% → 97.95% | 11.46% → 11.45%<br>*(GM分块: 87.0%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **5** (#4) | `prefill/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 40.0 | 15823.94 | 15823.94 | 13021.73 (1.22×) | **13095.24** | 78.18% → 95.00% | 31.64% → 38.45% (F3: 38.34%)<br>*(GM分块: 85.8%, L2≈63%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=325.54µs |
| **6** (#7) | `prefill/GDN.projection` | `MatMulV3` | Cube / CV 融合 | 60.0 | 10331.29 | 10331.29 | 9816.49 (1.05×) | **9857.79** | 91.31% → 96.10% (F3: 96.24%) | 9.82% → 10.34%<br>*(GM分块: 73.9%, L2≈87%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.89µs |
| **7** (#8) | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9505.10 | 8623.03 | 8623.03 (1.10×) | **8668.40** | — | 56.26% → 62.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=33.08µs/次 |
| **8** (#11) | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 7471.45 | 7009.65 | 7009.65 (1.07×) | **7042.82** | — | 36.34% → 38.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.63µs/次 |
| **9** (#6) | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | CV 融合 | 30.0 | 13385.85 | 13385.85 | 6963.70 (1.92×) | **7003.41** | 13.01% → 25.01% | 10.38% → 19.95% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=232.12µs |
| **10** (#9) | `prefill/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 40.0 | 8542.80 | 8542.80 | 6510.86 (1.31×) | **6547.62** | 72.40% → 95.00% | 46.58% → 61.12% (F3: 61.01%)<br>*(GM分块: 100.4%, L2≈54%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=162.77µs |
| **11** (#12) | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 6844.11 | 5767.35 | 5767.35 (1.19×) | **5797.22** | — | 26.06% → 30.94% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=107.68µs/次 |
| **12** (#14) | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube | 20.0 | 5434.34 | 5434.34 | 5434.34 (1.00×) | **5456.32** | 96.92% → 96.92% (F3: 97.08%) | 11.29% → 11.30%<br>*(GM分块: 85.1%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **13** (#13) | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5465.30 | 4555.24 | 4555.24 (1.20×) | **4578.24** | — | 48.97% → 58.79% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=68.25µs/次 |
| **14** (#15) | `draft1/QSA.Indexer` | `LightningIndexerV2` | CV 融合 | 1.0 | 4436.06 | 4436.06 | 4132.30 (1.07×) | **4156.01** | 12.88% → 13.82% | 79.18% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=4132.30µs |
| **15** (#10) | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 7716.09 | 7716.09 | 3755.71 (2.05×) | **3772.75** | 14.78% → 30.40% | 24.16% → 49.63% (F3: 49.68%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=3755.71µs |
| **16** (#16) | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4040.64 | 3306.45 | 3306.45 (1.22×) | **3321.69** | — | 33.25% → 40.67% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=73.42µs/次 |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 259650.34 | 42636.30 | 758.26 | 15983.39 | 317511.77 | 1.00× |
| `V1.5` | 255585.45 | 38365.65 | 757.83 | 15983.39 | 309176.67 | 1.03× |
| `F0-limit` | 171340.79 | 36759.94 | 261.22 | 15983.39 | 223822.91 | 1.42× |
| **`F3`** | **172222.65** | **36937.25** | **262.69** | **18099.29** | **226996.50** | **1.40×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | 外存 HBM MBU% 及 GM 分块对照 | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 3347.08 | 3239.87 | 3260.15 | — | 80.07% → 82.72% (F3: 82.67%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.72µs/次 |
| 18 | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3880.82 | 2820.60 | 2837.64 | — | 5.75% → 7.91% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=318.07µs/次 |
| 19 | `prefill/Routed.activation` | `SwigluGroupQuant` | Vector | 40.0 | 3300.44 | 2456.84 | 2470.71 | — | 63.27% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=61.42µs |
| 20 | `prefill/Router` | `MoeGatingTopK` | Vector | 40.0 | 2952.31 | 2027.66 | 2037.95 | — | 5.19% → 7.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=69.35µs/次 |
| 21 | `prefill/PLE` | `_ple_conv_kernel` | Vector | 1.0 | 1910.62 | 1689.78 | 1695.74 | — | 6.22% → 7.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=662.50µs/次 |
| 22 | `prefill/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 1766.74 | 1627.72 | 1636.91 | 87.52% → 95.00% | 18.19% → 19.73%<br>*(GM分块: 77.7%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=40.69µs |
| 23 | `prefill/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 1696.69 | 1413.64 | 1421.81 | — | 52.52% → 63.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.23µs/次 |
| 24 | `prefill/PLE` | `_lookup_quantized` | Vector | 1.0 | 1339.94 | 1293.70 | 1300.61 | — | 0.83% → 0.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=138.72µs/次 |
| 25 | `prefill/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 10.0 | 1145.94 | 1145.94 | 1151.84 | — | 3.29% → 3.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 26 | `prefill/QSA` | `_qsa_main_q_gate_kernel` | Vector | 10.0 | 1414.31 | 1052.73 | 1057.07 | — | 52.53% → 70.57% (F3: 70.68%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=108.47µs/次 |
| 27 | `prefill/Router` | `MatMulV3` | Cube | 40.0 | 1279.62 | 814.80 | 819.40 | 60.49% → 95.00% | 29.76% → 46.73%<br>*(GM分块: 52.2%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.37µs |
| 28 | `prefill/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 990.36 | 813.86 | 818.45 | 78.07% → 95.00% | 34.85% → 42.40%<br>*(GM分块: 91.8%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.35µs |
| 29 | `prefill/Aux` | `_broadcast_union_inputs_kernel` | Vector | 10.0 | 808.27 | 808.25 | 814.54 | — | 32.22% → 32.22% (F3: 32.15%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.01µs/次 |
| 30 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 785.27 | 785.27 | 789.63 | 98.57% → 98.58% | 9.94% → 9.94%<br>*(GM分块: 80.4%, L2≈88%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 31 | `prefill/PLE` | `MatMulV3` | Cube | 1.0 | 780.05 | 780.05 | 784.37 | 99.23% → 99.24% | 6.93% → 6.93%<br>*(GM分块: 80.9%, L2≈91%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 32 | `prefill/QSA` | `_qsa_main_kv_c8_kernel` | Vector | 10.0 | 424.11 | 721.18 | 725.25 | — | 144.54% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=72.12µs |
| 33 | `prefill/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 10.0 | 706.95 | 698.83 | 702.77 | — | 84.02% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=69.88µs |
| 34 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 1117.40 | 608.28 | 611.65 | 41.56% → 76.36% | 10.49% → 19.26%<br>*(GM分块: 97.9%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=202.76µs |
| 35 | `prefill/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 713.20 | 589.33 | 592.13 | — | 63.12% → 76.38% (F3: 76.45%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.29µs/次 |
| 36 | `prefill/QSA` | `_qsa_qli_query_kernel` | Vector | 10.0 | 687.55 | 572.56 | 575.36 | — | 47.31% → 56.85% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=34.50µs/次 |
| 37 | `prefill/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 656.73 | 562.48 | 564.58 | — | 51.41% → 60.02% (F3: 60.14%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.42µs/次 |
| 38 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 545.57 | 541.16 | 543.80 | 96.54% → 97.33% (F3: 97.41%) | 11.95% → 12.05%<br>*(GM分块: 84.8%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 39 | `prefill/Aux` | `DynamicMxQuant` | Vector | 20.0 | 547.97 | 481.69 | 482.47 | — | 46.21% → 52.57% (F3: 52.78%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.94µs/次 |
| 40 | `prefill/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 609.87 | 472.12 | 472.90 | — | 42.80% → 55.29% (F3: 55.51%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.33µs/次 |
| 41 | `prefill/QSA.projection.quant` | `DynamicMxQuant` | Vector | 20.0 | 476.59 | 449.47 | 451.20 | — | 70.84% → 75.11% (F3: 75.25%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=13.71µs/次 |
| 42 | `prefill/Aux` | `Transpose` | Vector | 91.0 | 450.17 | 426.54 | 422.99 | — | 7.74% → 8.17% (F3: 8.28%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.78µs/次 |
| 43 | `prefill/QSA` | `_qsa_idx_k_compress_kernel` | Vector | 10.0 | 346.15 | 376.31 | 378.31 | — | 92.41% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=37.63µs |
| 44 | `prefill/GDN` | `fused_gdn_gating_kernel` | Vector | 30.0 | 411.08 | 373.28 | 374.81 | — | 4.23% → 4.67% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.78µs/次 |
| 45 | `prefill/Shared.gate` | `MatMulV3` | Cube | 40.0 | 504.11 | 349.63 | 351.60 | 9.60% → 13.84% | 58.95% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.74µs |
| 46 | `draft1/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 1.0 | 394.45 | 325.54 | 327.38 | 78.40% → 95.00% | 31.74% → 38.45% (F3: 38.34%)<br>*(GM分块: 86.1%, L2≈63%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=325.54µs |
| 47 | `prefill/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 406.69 | 297.23 | 298.88 | — | 16.43% → 22.49% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=328.38µs/次 |
| 48 | `prefill/GDN` | `_gather_ssm_states_kernel` | Vector | 30.0 | 280.88 | 280.88 | 280.73 | — | 10.19% → 10.19% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 49 | `prefill/Logits` | `MatMulV3` | Cube | 1.0 | 284.61 | 272.35 | 272.35 | 13.24% → 13.83% | 81.34% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=272.35µs |
| 50 | `draft1/Aux` | `UnionSparseGen` | Vector | 1.0 | 365.22 | 261.38 | 262.86 | — | 6.11% → 8.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=311.53µs/次 |
| 51 | `prefill/GDN` | `_scatter_ssm_states_kernel` | Vector | 30.0 | 240.06 | 240.06 | 240.29 | — | 11.92% → 11.91% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 52 | `prefill/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 11.0 | 35.55 | 230.15 | 230.15 | — | 550.35% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.92µs |
| 53 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 239.89 | 217.81 | 218.82 | — | 55.73% → 61.37% (F3: 61.44%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=33.12µs/次 |
| 54 | `draft1/QSA` | `press_qsa_groups_norm_mrope_store_segments_kernel` | Vector | 1.0 | 214.15 | 197.26 | 198.34 | — | 1.15% → 1.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=50.68µs/次 |
| 55 | `prefill/Aux` | `precopy_mamba_align_fused_kernel` | Vector | 1.0 | 198.08 | 198.06 | 197.97 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.08µs/次 |
| 56 | `draft1/Aux` | `TensorMove` | Vector | 4.0 | 172.88 | 181.65 | 182.55 | — | 70.86% → 67.49% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 57 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 185.52 | 173.69 | 174.67 | — | 36.58% → 39.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=35.51µs/次 |
| 58 | `prefill/Router.cast` | `Cast` | Vector | 40.0 | 181.17 | 174.26 | 174.48 | — | 1.92% → 2.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 59 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 166.77 | 166.77 | 168.47 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 60 | `draft1/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 1.0 | 216.19 | 162.77 | 163.69 | 71.53% → 95.00% | 46.02% → 61.12% (F3: 61.01%)<br>*(GM分块: 99.1%, L2≈54%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=162.77µs |
| 61 | `prefill/QSA.Indexer` | `LightningIndexerV2Metadata` | AI_CPU | 1.0 | 160.38 | 160.38 | 161.58 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 62 | `prefill/Aux` | `SearchSorted` | AI_CPU | 2.0 | 131.78 | 131.78 | 135.73 | — | 0.01% → 0.01% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 63 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 154.00 | 130.11 | 130.82 | — | 70.01% → 82.88% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=31.71µs |
| 64 | `prefill/Aux` | `_zero_kv_blocks_kernel` | Vector | 3.0 | 132.92 | 124.31 | 123.68 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.61µs/次 |
| 65 | `draft1/Aux` | `Slice` | Vector | 5.0 | 117.36 | 117.36 | 118.10 | — | 63.27% → 63.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 66 | `draft1/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 1.0 | 114.48 | 114.48 | 115.12 | — | 3.29% → 3.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 67 | `draft1/Aux` | `Add` | Vector | 8.0 | 141.41 | 113.51 | 114.02 | — | 51.69% → 64.40% (F3: 64.47%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.58µs/次 |
| 68 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 135.93 | 113.23 | 113.78 | — | 49.22% → 59.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=68.11µs/次 |
| 69 | `prefill/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 109.99 | 109.99 | 113.09 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 70 | `prefill/PLE` | `_ple_conv_writeback_kernel` | Vector | 1.0 | 9.53 | 104.82 | 105.42 | — | 934.81% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=104.82µs |
| 71 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 1.0 | 114.69 | 102.34 | 102.93 | — | 29.15% → 32.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=37.04µs/次 |
| 72 | `draft1/Aux` | `Mul` | Vector | 8.0 | 80.31 | 101.97 | 102.49 | — | 95.93% → 75.59% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.33µs |
| 73 | `prefill/Aux` | `TensorMove` | Vector | 2.0 | 89.76 | 93.40 | 93.83 | — | 82.72% → 79.50% (F3: 79.58%) | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=43.68µs |
| 74 | `draft1/Aux` | `_broadcast_union_inputs_kernel` | Vector | 1.0 | 82.89 | 82.89 | 83.47 | — | 31.42% → 31.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 75 | `prefill/Aux` | `GatherV2` | Vector | 17.0 | 76.13 | 74.45 | 74.38 | — | 21.78% → 22.27% (F3: 22.42%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.51µs/次 |
| 76 | `prefill/Aux` | `Cast` | Vector | 46.0 | 75.82 | 73.30 | 73.21 | — | 0.89% → 0.92% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 77 | `draft1/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 1.0 | 70.71 | 69.88 | 70.28 | — | 84.00% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=69.88µs |
| 78 | `prefill/Aux` | `AscendQuantV2` | Vector | 10.0 | 75.81 | 69.05 | 69.22 | — | 36.73% → 40.33% (F3: 40.45%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.03µs/次 |
| 79 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 68.30 | 62.64 | 62.98 | — | 65.90% → 71.88% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.18µs/次 |
| 80 | `draft1/Routed.activation` | `SwigluGroupQuant` | Vector | 1.0 | 82.69 | 61.42 | 61.77 | — | 63.14% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=61.42µs |
| 81 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 57.11 | 61.00 | 61.40 | — | 80.45% → 75.31% (F3: 75.25%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 82 | `prefill/Aux` | `ClipByValueV2` | Vector | 24.0 | 61.55 | 59.37 | 58.34 | — | 0.78% → 0.82% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.27µs/次 |
| 83 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 83.16 | 56.47 | 56.83 | — | 8.98% → 13.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=80.06µs/次 |
| 84 | `prefill/Aux` | `Add` | Vector | 20.0 | 56.72 | 54.97 | 54.00 | — | 0.82% → 0.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 85 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 59.92 | 53.04 | 53.43 | — | 74.35% → 83.99% (F3: 83.84%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.94µs/次 |
| 86 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 53.22 | 50.90 | 51.15 | — | 1.96% → 2.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.96µs/次 |
| 87 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 73.52 | 50.43 | 50.76 | — | 5.21% → 7.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=69.28µs/次 |
| 88 | `draft1/Aux` | `DynamicMxQuant` | Vector | 2.0 | 56.16 | 49.52 | 49.62 | — | 45.09% → 51.13% (F3: 51.32%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.96µs/次 |
| 89 | `prefill/Aux` | `Sub` | Vector | 30.0 | 50.48 | 49.64 | 49.18 | — | 0.56% → 0.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.08µs/次 |
| 90 | `prefill/Aux` | `Tile` | Vector | 1.0 | 41.94 | 43.68 | 43.92 | — | 88.52% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=43.68µs |
| 91 | `prefill/Aux` | `FloorDiv` | Vector | 19.0 | 49.90 | 44.41 | 43.78 | — | 0.49% → 0.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.87µs/次 |
| 92 | `prefill/Aux` | `_apply_write_kernel` | Vector | 3.7 | 13.24 | 45.22 | 42.75 | — | 251.05% → 73.52% (F3: 73.25%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.07µs/次 |
| 93 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 44.05 | 40.69 | 40.92 | 87.77% → 95.00% | 18.24% → 19.73%<br>*(GM分块: 78.0%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=40.69µs |
| 94 | `prefill/Aux` | `Fill` | Vector | 25.3 | 40.83 | 39.67 | 39.63 | — | 0.11% → 0.12% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 95 | `prefill/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 54.96 | 37.58 | 37.75 | — | 0.01% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=52.15µs/次 |
| 96 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 42.96 | 35.81 | 36.06 | — | 51.85% → 62.21% (F3: 62.13%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.45µs/次 |
| 97 | `prefill/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 20.04 | 34.99 | 35.19 | — | 148.40% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=34.99µs |
| 98 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 32.46 | 34.94 | 35.14 | — | 91.50% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=34.94µs |
| 99 | `prefill/Aux` | `Index` | Vector | 9.0 | 36.45 | 34.74 | 34.84 | — | 0.34% → 0.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 100 | `prefill/Sampling` | `_post_update_kernel` | Vector | 1.0 | 3.78 | 33.86 | 33.89 | — | 760.90% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=33.86µs |
| 101 | `prefill/Aux` | `Range` | Vector | 12.0 | 30.73 | 29.22 | 29.24 | — | 0.21% → 0.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.38µs/次 |
| 102 | `prefill/Aux` | `SelectV2` | Vector | 13.0 | 26.68 | 25.33 | 25.33 | — | 0.81% → 0.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.31µs/次 |
| 103 | `prefill/Aux` | `LogicalAnd` | Vector | 15.0 | 24.09 | 23.62 | 23.63 | — | 0.34% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.09µs/次 |
| 104 | `prefill/Aux` | `GreaterEqual` | Vector | 13.0 | 24.07 | 22.23 | 22.25 | — | 0.87% → 0.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 105 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 31.17 | 20.37 | 20.49 | 62.08% → 95.00% | 30.54% → 46.73%<br>*(GM分块: 53.6%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.37µs |
| 106 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 24.99 | 20.35 | 20.46 | 77.36% → 95.00% | 34.53% → 42.40%<br>*(GM分块: 91.0%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.35µs |
| 107 | `prefill/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 5.64 | 19.64 | 19.64 | — | 296.23% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.64µs |
| 108 | `prefill/Aux` | `Less` | Vector | 10.0 | 21.02 | 19.57 | 19.53 | — | 0.59% → 0.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 109 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 17.33 | 17.49 | 17.59 | — | 85.76% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=17.49µs |
| 110 | `prefill/Aux` | `FloorMod` | Vector | 6.0 | 20.05 | 17.52 | 17.11 | — | 0.72% → 0.85% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.27µs/次 |
| 111 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 17.75 | 14.67 | 14.77 | — | 63.41% → 76.71% (F3: 76.63%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.23µs/次 |
| 112 | `prefill/Aux` | `Mul` | Vector | 5.0 | 15.35 | 14.64 | 14.29 | — | 0.57% → 0.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 113 | `prefill/Aux` | `Greater` | Vector | 7.0 | 13.32 | 12.68 | 12.71 | — | 0.12% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.28µs/次 |
| 114 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 15.56 | 12.12 | 12.18 | — | 41.94% → 53.88% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.32µs/次 |
| 115 | `draft1/Aux` | `Index` | Vector | 3.0 | 12.85 | 11.65 | 11.66 | — | 3.73% → 4.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.20µs/次 |
| 116 | `prefill/Aux` | `ViewCopy` | Vector | 4.0 | 12.11 | 11.45 | 11.44 | — | 0.32% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 117 | `draft1/Aux` | `Sub` | Vector | 2.0 | 11.62 | 10.12 | 10.16 | — | 53.91% → 61.89% (F3: 62.02%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.32µs/次 |
| 118 | `prefill/Aux` | `_token_request_mapping_kernel` | Vector | 3.0 | 11.46 | 9.75 | 9.78 | — | 0.20% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.71µs/次 |
| 119 | `prefill/Aux` | `AxpyV2` | Vector | 3.0 | 9.45 | 9.37 | 9.34 | — | 0.07% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.08µs/次 |
| 120 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 12.71 | 8.74 | 8.79 | 9.51% → 13.84% | 58.43% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.74µs |
| 121 | `draft1/Aux` | `Fill` | Vector | 5.0 | 8.96 | 8.65 | 8.71 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 122 | `prefill/Aux` | `GatherElements` | Vector | 4.0 | 9.52 | 8.42 | 8.41 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.82µs/次 |
| 123 | `prefill/Aux` | `Minimum` | Vector | 3.0 | 8.78 | 8.56 | 8.35 | — | 1.49% → 1.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.22µs/次 |
| 124 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 8.15 | 8.09 | 8.23 | — | 0.28% → 0.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 125 | `prefill/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 9.11 | 7.97 | 8.21 | — | 0.16% → 0.18% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.42µs/次 |
| 126 | `prefill/Aux` | `_categorical_prepare_mass_kernel` | Vector | 1.0 | 7.95 | 7.39 | 7.39 | — | 2.85% → 3.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.68µs/次 |
| 127 | `prefill/Sampling` | `_categorical_sample_kernel` | Vector | 1.0 | 8.11 | 6.90 | 6.93 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.61µs/次 |
| 128 | `draft1/Aux` | `AscendQuantV2` | Vector | 1.0 | 7.18 | 6.48 | 6.48 | — | 38.81% → 42.95% (F3: 43.25%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.07µs/次 |
| 129 | `draft1/Aux` | `Cast` | Vector | 3.0 | 6.65 | 6.29 | 6.28 | — | 0.46% → 0.49% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.37µs/次 |
| 130 | `prefill/Aux` | `MaskedFill` | Vector | 2.0 | 6.21 | 5.99 | 6.04 | — | 0.99% → 1.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 131 | `prefill/Aux` | `Equal` | Vector | 2.0 | 4.96 | 4.65 | 4.65 | — | 0.66% → 0.71% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.46µs/次 |
| 132 | `draft1/Aux` | `postprocess_mamba_fused_kernel` | Vector | 1.0 | 4.46 | 4.46 | 4.45 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 133 | `prefill/Aux` | `Cumsum` | Vector | 2.0 | 4.55 | 4.33 | 4.35 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 134 | `draft1/QSA` | `_prepare_qsa_lightning_v2_inputs_kernel` | Vector | 1.0 | 4.68 | 4.29 | 4.32 | — | 0.62% → 0.68% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.15µs/次 |
| 135 | `prefill/Aux` | `ZerosLike` | Vector | 1.7 | 4.32 | 4.25 | 4.18 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 136 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 4.37 | 4.15 | 4.16 | — | 1.99% → 2.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.64µs/次 |
| 137 | `prefill/Aux` | `Slice` | Vector | 1.0 | 3.85 | 3.85 | 3.85 | — | 2.26% → 2.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 138 | `prefill/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 3.92 | 3.71 | 3.76 | — | 0.39% → 0.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.63µs/次 |
| 139 | `prefill/Aux` | `preprocess_mamba_align_fused_kernel` | Vector | 1.0 | 4.87 | 3.75 | 3.74 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.36µs/次 |
| 140 | `draft1/Aux` | `BroadcastTo` | Vector | 2.0 | 3.77 | 3.63 | 3.63 | — | 0.19% → 0.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.21µs/次 |
| 141 | `prefill/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 3.09 | 3.04 | 3.05 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 142 | `draft1/Aux` | `IndexPutV2` | Vector | 1.0 | 3.42 | 3.07 | 3.04 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.06µs/次 |
| 143 | `prefill/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 2.79 | 2.79 | 2.78 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 144 | `prefill/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.68 | 2.57 | 2.58 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.34µs/次 |
| 145 | `prefill/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 2.49 | 2.42 | 2.41 | — | 0.31% → 0.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.23µs/次 |
| 146 | `prefill/Aux` | `BroadcastTo` | Vector | 1.0 | 2.16 | 2.10 | 2.13 | — | 0.34% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 147 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 1.97 | 1.97 | 1.98 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8192 | 8192 | 2 | 4 | 57.14% | 0 |
| 7680 | 7680 | 2 | 3 | 42.86% | 1 |

<details><summary>代表步 0（实测 observed · T=8192 / T2=8192 / 活跃=2）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 7852.99 | 78529.91 |
| 2 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 3987.73 | 39877.25 |
| 3 | `prefill/HC/TextGatedResidual` | 81 | 382.65 | 30994.39 |
| 4 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 404.17 | 16166.94 |
| 5 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 487.21 | 14616.37 |
| 6 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 458.63 | 13759.00 |
| 7 | `prefill/GDN.projection/MatMulV3` | 60 | 175.92 | 10555.24 |
| 8 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 121.91 | 9752.42 |
| 9 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 218.55 | 8741.86 |
| 10 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 7876.48 | 7876.48 |
| 11 | `prefill/Router/MoeInitRoutingV3` | 40 | 191.64 | 7665.46 |
| 12 | `prefill/GDN/CausalConv1d` | 30 | 234.25 | 7027.44 |
| 13 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 140.01 | 5600.38 |
| 14 | `prefill/QSA.projection/QuantBatchMatmulV3` | 20 | 277.04 | 5540.75 |
| 15 | `draft1/QSA.Indexer/LightningIndexerV2` | 1 | 4483.27 | 4483.27 |
| 16 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 137.88 | 4136.36 |
| 17 | `prefill/Aux/UnionSparseGen` | 10 | 400.63 | 4006.26 |
| 18 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 115.29 | 3458.83 |
| 19 | `prefill/Routed.activation/SwigluGroupQuant` | 40 | 84.46 | 3378.46 |
| 20 | `prefill/Router/MoeGatingTopK` | 40 | 75.73 | 3029.10 |
| 21 | `prefill/PLE/_ple_conv_kernel` | 1 | 1938.43 | 1938.43 |
| 22 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 45.17 | 1806.99 |
| 23 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 43.51 | 1740.50 |
| 24 | `prefill/QSA/_qsa_main_q_gate_kernel` | 10 | 144.53 | 1445.28 |
| 25 | `prefill/PLE/_lookup_quantized` | 1 | 1372.88 | 1372.88 |
| 26 | `prefill/Router/MatMulV3` | 40 | 32.46 | 1298.52 |
| 27 | `prefill/QSA/_store_qsa_mxfp8_kv_kernel` | 10 | 117.70 | 1177.03 |
| 28 | `draft1/HC/TextGatedResidual` | 3 | 378.69 | 1136.08 |
| 29 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 25.38 | 1015.39 |
| 30 | `prefill/Aux/_broadcast_union_inputs_kernel` | 10 | 84.59 | 845.92 |
| 31 | `draft1/QSA.projection/MatMulV3` | 2 | 403.23 | 806.46 |
| 32 | `prefill/PLE/MatMulV3` | 1 | 801.00 | 801.00 |
| 33 | `prefill/Shared.quant/DynamicMxQuant` | 40 | 18.23 | 729.33 |
| 34 | `prefill/QSA/_qsa_sigmoid_mul_kernel` | 10 | 72.41 | 724.07 |
| 35 | `prefill/QSA/_qsa_qli_query_kernel` | 10 | 70.39 | 703.89 |
| 36 | `prefill/GDN.projection.quant/DynamicMxQuant` | 30 | 22.36 | 670.89 |
| 37 | `prefill/Shared.activation/SwigluGroupQuant` | 40 | 15.39 | 615.45 |
| 38 | `draft1/QSA.projection/QuantBatchMatmulV3` | 3 | 186.18 | 558.54 |
| 39 | `prefill/Aux/DynamicMxQuant` | 20 | 27.56 | 551.11 |
| 40 | `prefill/Shared.gate/MatMulV3` | 40 | 13.30 | 532.16 |

</details>

<details><summary>代表步 1（实测 observed · T=7680 / T2=7680 / 活跃=2）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 7396.29 | 73962.92 |
| 2 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 3829.37 | 38293.73 |
| 3 | `prefill/HC/TextGatedResidual` | 81 | 364.08 | 29490.42 |
| 4 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 384.54 | 15381.74 |
| 5 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 455.74 | 13672.27 |
| 6 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 430.27 | 12908.17 |
| 7 | `prefill/GDN.projection/MatMulV3` | 60 | 167.54 | 10052.41 |
| 8 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 114.78 | 9182.21 |
| 9 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 207.03 | 8281.08 |
| 10 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 7387.59 | 7387.59 |
| 11 | `prefill/Router/MoeInitRoutingV3` | 40 | 181.00 | 7240.03 |
| 12 | `prefill/GDN/CausalConv1d` | 30 | 220.34 | 6610.13 |
| 13 | `prefill/QSA.projection/QuantBatchMatmulV3` | 20 | 264.67 | 5293.44 |
| 14 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 132.10 | 5284.07 |
| 15 | `draft1/QSA.Indexer/LightningIndexerV2` | 1 | 4320.38 | 4320.38 |
| 16 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 130.33 | 3909.84 |
| 17 | `prefill/Aux/UnionSparseGen` | 10 | 374.38 | 3743.79 |
| 18 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 107.10 | 3212.86 |
| 19 | `prefill/Routed.activation/SwigluGroupQuant` | 40 | 79.90 | 3195.98 |
| 20 | `prefill/Router/MoeGatingTopK` | 40 | 71.35 | 2853.99 |
| 21 | `prefill/PLE/_ple_conv_kernel` | 1 | 1838.74 | 1838.74 |
| 22 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 42.74 | 1709.46 |
| 23 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 40.93 | 1637.28 |
| 24 | `prefill/QSA/_qsa_main_q_gate_kernel` | 10 | 137.07 | 1370.72 |
| 25 | `prefill/PLE/_lookup_quantized` | 1 | 1295.39 | 1295.39 |
| 26 | `prefill/Router/MatMulV3` | 40 | 31.38 | 1255.35 |
| 27 | `prefill/QSA/_store_qsa_mxfp8_kv_kernel` | 10 | 110.79 | 1107.92 |
| 28 | `draft1/HC/TextGatedResidual` | 3 | 361.19 | 1083.58 |
| 29 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 23.98 | 959.21 |
| 30 | `prefill/Aux/_broadcast_union_inputs_kernel` | 10 | 77.25 | 772.52 |
| 31 | `draft1/QSA.projection/MatMulV3` | 2 | 378.46 | 756.92 |
| 32 | `prefill/PLE/MatMulV3` | 1 | 751.62 | 751.62 |
| 33 | `prefill/QSA/_qsa_sigmoid_mul_kernel` | 10 | 68.91 | 689.12 |
| 34 | `prefill/Shared.quant/DynamicMxQuant` | 40 | 17.21 | 688.31 |
| 35 | `prefill/QSA/_qsa_qli_query_kernel` | 10 | 66.50 | 665.05 |
| 36 | `prefill/GDN.projection.quant/DynamicMxQuant` | 30 | 21.27 | 638.05 |
| 37 | `prefill/Shared.activation/SwigluGroupQuant` | 40 | 15.01 | 600.46 |
| 38 | `prefill/Aux/DynamicMxQuant` | 20 | 27.07 | 541.50 |
| 39 | `draft1/QSA.projection/QuantBatchMatmulV3` | 3 | 176.47 | 529.41 |
| 40 | `prefill/Aux/Transpose` | 91 | 5.27 | 479.99 |

</details>
