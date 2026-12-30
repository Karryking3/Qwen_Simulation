# `c4/128k-1-single-prefix-pure-p` · 128K 纯 P（~90% 单前缀缓存命中，输出 1 token）（Batch `b03`）

[返回 C4 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `0`）；KV 池容量 **`8,215,324` tokens**；采样峰值 KV 占用 `1.99%`；评分窗口 `total`（计入 `200` 条）。全量逐事件归档保留在本地 `b03/results/`。

- **纯 Vector 算子变化**：占 `Bcal` 核耗时 **33.57%**；`114636.62 µs` (`Bcal`) → `103534.06 µs` (`V1.5`, **1.11×**) → `103534.06 µs` (`F0-limit`, **1.11×**) → **`103715.92 µs` (`F3`, 占 43.48%)**。
- **CV 融合算子变化**：占 `Bcal` 核耗时 **50.05%**；`170887.35 µs` (`Bcal`) → `170887.35 µs` (`V1.5`, **1.00×**) → `84641.97 µs` (`F0-limit`, **2.02×**) → **`84810.72 µs` (`F3`, 占 35.56%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 1.800 | 50 | 1 / 1 | 1.70% (8.22M) | 4,355.80 | — | 221,189.87 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 1.800 | 50 | 1.0 / 6 | 1.60% (8.22M) | 2,011.25 | — | 229,946.23 | +3.96% | unstable arrival |
| `V1.5` | 原负载仅开纯 Vector 1.5× | 1.800 | 50 | 1.0 / 1 | 1.60% (8.22M) | 552.39 | — | 235,947.43 | +6.67% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 1.800 | 50 | 0.8 / 0 | 1.60% (8.22M) | 425.78 | — | 236,216.63 | +6.79% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **2.348** | **96** | **1.0 / 1** | **1.60% (8.22M)** | **427.90** | **—** | **307,819.62** | **+39.17%** | **满足 SLO 与 KV 约束** |

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / 双层 MBU 与瓶颈明细（P 单次 forward（调度 chunk 含 MTP））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | 外存 HBM MBU% (Bcal → F0/F3) 及 GM 分块对照 | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#3) | `prefill/Aux` | `Cast` | Vector | 71.7 (原71.6) | 44200.28 | 43941.82 | 43941.82 (1.01×) | **44183.53** | — | 1.92% → 1.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.83µs/次 |
| **2** (#1) | `prefill/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 69283.07 | 69283.07 | 37838.33 (1.83×) | **37811.81** | 7.09% → 12.97% | 12.15% → 22.24% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=3783.83µs |
| **3** (#2) | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 45625.80 | 45625.80 | 17384.37 (2.62×) | **17353.01** | 2.67% → 7.02% | 17.54% → 46.04% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=1738.44µs |
| **4** (#4) | `prefill/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 28790.65 | 28790.65 | 14100.19 (2.04×) | **14083.10** | 37.16% → 75.88% | 9.46% → 19.31%<br>*(GM分块: 87.6%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=174.08µs |
| **5** (#5) | `prefill/QSA.projection` | `MatMulV3` | Cube | 40.0 | 12341.59 | 12341.59 | 12214.58 (1.01×) | **12199.75** | 96.32% → 97.33% | 9.26% → 9.36%<br>*(GM分块: 23.1%, L2≈60%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **6** (#6) | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 12157.50 | 12157.50 | 12157.50 (1.00×) | **12142.54** | 97.67% → 97.67% | 11.64% → 11.64%<br>*(GM分块: 86.8%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **7** (#8) | `prefill/GDN.projection` | `MatMulV3` | Cube / CV 融合 | 60.0 | 8978.93 | 8978.93 | 8511.54 (1.05×) | **8501.17** | 89.64% → 94.57% | 9.83% → 10.37%<br>*(GM分块: 72.6%, L2≈86%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=17.30µs |
| **8** (#9) | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 8207.12 | 7447.99 | 7447.99 (1.10×) | **7439.74** | — | 55.59% → 61.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=28.47µs/次 |
| **9** (#7) | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | CV 融合 | 30.0 | 11440.68 | 11440.68 | 5931.67 (1.93×) | **5925.10** | 12.99% → 25.05% | 10.33% → 19.93% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=197.72µs |
| **10** (#10) | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube | 40.0 | 8033.66 | 8033.66 | 5674.61 (1.42×) | **5661.34** | 67.10% → 95.00% | 51.61% → 73.06% (F3: 73.20%)<br>*(GM分块: 98.5%, L2≈48%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=141.87µs |
| **11** (#13) | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 5217.11 | 5108.54 | 5108.54 (1.02×) | **5103.16** | — | 11.69% → 11.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.14µs/次 |
| **12** (#12) | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 5895.11 | 4975.06 | 4975.06 (1.18×) | **4969.70** | — | 25.82% → 30.59% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=92.00µs/次 |
| **13** (#16) | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 5063.76 | 5063.76 | 4643.77 (1.09×) | **4637.95** | 88.75% → 96.78% | 11.18% → 12.19%<br>*(GM分块: 77.9%, L2≈86%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=157.68µs |
| **14** (#14) | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube | 40.0 | 5184.78 | 5184.78 | 4069.27 (1.27×) | **4066.23** | 51.99% → 66.24% (F3: 66.13%) | 66.71% → 85.00%<br>*(GM分块: 105.7%, L2≈37%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=101.73µs |
| **15** (#17) | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 4820.73 | 4041.14 | 4041.14 (1.19×) | **4035.38** | — | 47.37% → 56.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=58.47µs/次 |
| **16** (#11) | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 6716.29 | 6716.29 | 3660.03 (1.84×) | **3657.20** | 7.32% → 13.41% | 12.54% → 22.99% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=3660.03µs |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 282270.60 | 59172.94 | 46885.26 | 13353.36 | 307911.63 | 1.00× |
| `V1.5` | 279589.73 | 50751.25 | 45410.90 | 13353.36 | 298283.44 | 1.03× |
| `F0-limit` | 191700.40 | 46801.18 | 21976.67 | 13353.36 | 229878.27 | 1.34× |
| **`F3`** | **191770.73** | **46752.18** | **22095.03** | **13363.22** | **229791.10** | **1.34×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | 外存 HBM MBU% 及 GM 分块对照 | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `prefill/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 5134.27 | 3453.61 | 3449.37 | — | 1.23% → 1.83% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=504.20µs/次 |
| 18 | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 3510.04 | 2881.62 | 2878.07 | — | 32.66% → 39.78% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=62.84µs/次 |
| 19 | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 2853.64 | 2761.77 | 2758.74 | — | 80.13% → 82.79% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.19µs/次 |
| 20 | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3365.83 | 2454.92 | 2450.37 | — | 5.66% → 7.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=273.27µs/次 |
| 21 | `prefill/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 20.0 | 3332.38 | 2315.40 | 2311.94 | — | 16.42% → 23.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=152.55µs/次 |
| 22 | `prefill/QSA.rope` | `split_qkv_rmsnorm_mrope_kernel` | Vector | 10.0 | 3165.77 | 2120.82 | 2118.41 | — | 20.01% → 29.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=313.48µs/次 |
| 23 | `prefill/Routed.activation` | `SwiGlu` | Vector | 40.0 | 2245.87 | 1788.74 | 1786.60 | — | 67.70% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.72µs |
| 24 | `prefill/Router` | `MoeGatingTopK` | Vector | 40.0 | 2552.69 | 1760.38 | 1758.59 | — | 5.12% → 7.42% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=59.42µs/次 |
| 25 | `draft1/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 1.0 | 4499.61 | 1738.36 | 1735.19 | 2.71% → 7.02% | 17.78% → 46.04% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=1738.36µs |
| 26 | `prefill/QSA` | `_compress_qsa_groups_kernel` | Vector | 10.0 | 1754.53 | 1504.66 | 1502.36 | — | 1.44% → 1.69% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=74.96µs/次 |
| 27 | `prefill/PLE` | `_ple_conv_kernel` | Vector | 1.0 | 1578.97 | 1391.03 | 1387.19 | — | 6.42% → 7.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=563.82µs/次 |
| 28 | `prefill/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 1586.60 | 1388.79 | 1387.13 | 83.16% → 95.00% | 17.46% → 19.95%<br>*(GM分块: 73.9%, L2≈76%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=34.72µs |
| 29 | `prefill/QSA.rotation` | `Cast` | Vector | 40.3 | 1177.06 | 1210.28 | 1206.84 | — | 73.23% → 71.22% (F3: 70.89%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.11µs/次 |
| 30 | `prefill/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 1424.27 | 1180.26 | 1178.99 | — | 53.38% → 64.41% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=18.30µs/次 |
| 31 | `prefill/PLE` | `_lookup_quantized` | Vector | 1.0 | 1137.19 | 1097.76 | 1096.32 | — | 0.84% → 0.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=118.30µs/次 |
| 32 | `prefill/Routed.quant` | `DynamicMxQuant` | Vector | 40.0 | 815.71 | 754.62 | 753.72 | — | 78.64% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=18.87µs |
| 33 | `prefill/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 10.0 | 712.94 | 712.94 | 711.82 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 34 | `prefill/Router` | `MatMulV3` | Cube | 40.0 | 1157.91 | 695.20 | 694.37 | 57.04% → 95.00% | 28.18% → 46.94%<br>*(GM分块: 49.2%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=17.38µs |
| 35 | `prefill/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 879.29 | 694.39 | 693.56 | 75.02% → 95.00% | 33.65% → 42.62%<br>*(GM分块: 88.3%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=17.36µs |
| 36 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 674.12 | 672.28 | 671.46 | 97.97% → 98.24% | 9.96% → 9.99%<br>*(GM分块: 79.9%, L2≈88%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 37 | `prefill/PLE` | `MatMulV3` | Cube | 1.0 | 671.07 | 671.07 | 670.07 | 98.41% → 98.45% | 7.09% → 7.09%<br>*(GM分块: 80.2%, L2≈91%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 38 | `prefill/Aux` | `_broadcast_union_inputs_kernel` | Vector | 10.0 | 653.88 | 653.87 | 652.89 | — | 33.98% → 33.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.01µs/次 |
| 39 | `prefill/QSA.Indexer` | `_store_indexer_keys` | Vector | 10.0 | 677.50 | 606.15 | 607.84 | — | 1.21% → 1.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.40µs/次 |
| 40 | `prefill/QSA.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 611.10 | 561.87 | 561.26 | — | 62.85% → 68.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.50µs/次 |
| 41 | `prefill/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 644.67 | 537.93 | 537.42 | — | 59.58% → 71.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.01µs/次 |
| 42 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 1061.12 | 518.89 | 518.23 | 37.34% → 76.37% | 9.50% → 19.43%<br>*(GM分块: 88.0%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=172.96µs |
| 43 | `prefill/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 10.0 | 528.33 | 506.08 | 505.24 | — | 1.69% → 1.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.67µs/次 |
| 44 | `prefill/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 574.08 | 493.72 | 493.53 | — | 50.18% → 58.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.04µs/次 |
| 45 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 473.27 | 464.15 | 463.57 | 94.96% → 96.83% | 11.96% → 12.19%<br>*(GM分块: 83.4%, L2≈86%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=157.68µs |
| 46 | `prefill/Aux` | `Transpose` | Vector | 91.0 | 479.61 | 450.08 | 450.15 | — | 6.20% → 6.60% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.97µs/次 |
| 47 | `prefill/QSA.gate` | `Mul` | Vector | 10.0 | 482.63 | 447.19 | 446.65 | — | 78.76% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.72µs |
| 48 | `prefill/Aux` | `DynamicMxQuant` | Vector | 19.2 | 483.27 | 441.12 | 441.01 | — | 37.04% → 40.57% (F3: 40.51%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.56µs/次 |
| 49 | `prefill/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 559.22 | 438.68 | 438.40 | — | 39.83% → 50.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.04µs/次 |
| 50 | `prefill/Router.prequant` | `DynamicMxQuant` | Vector | 40.0 | 421.59 | 377.31 | 376.86 | — | 76.07% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=9.43µs |
| 51 | `prefill/GDN` | `fused_gdn_gating_kernel` | Vector | 30.0 | 413.36 | 374.25 | 374.11 | — | 3.59% → 3.96% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.91µs/次 |
| 52 | `draft1/QSA` | `_store_mxfp4_kv_kernel` | Vector | 1.0 | 541.04 | 363.81 | 363.41 | — | 1.17% → 1.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=531.68µs/次 |
| 53 | `prefill/QSA.rotation` | `TensorMove` | Vector | 10.0 | 337.37 | 337.37 | 336.98 | — | 75.11% → 75.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 54 | `prefill/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 11.0 | 31.38 | 327.94 | 327.55 | — | 888.38% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=29.81µs |
| 55 | `prefill/QSA.gate` | `Sigmoid` | Vector | 10.0 | 394.23 | 325.23 | 325.25 | — | 64.28% → 77.92% (F3: 77.82%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=20.70µs/次 |
| 56 | `prefill/Shared.gate` | `MatMulV3` | Cube | 40.0 | 412.53 | 298.31 | 297.96 | 10.01% → 13.84% | 61.47% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=7.46µs |
| 57 | `prefill/Logits` | `MatMulV3` | Cube | 1.0 | 286.93 | 272.27 | 272.27 | 13.13% → 13.84% | 80.66% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=272.27µs |
| 58 | `prefill/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 344.56 | 251.07 | 250.76 | — | 16.55% → 22.71% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=280.48µs/次 |
| 59 | `prefill/GDN` | `_gather_ssm_states_kernel` | Vector | 30.0 | 226.46 | 226.46 | 229.24 | — | 9.02% → 9.02% (F3: 9.11%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 60 | `draft1/Aux` | `UnionSparseGen` | Vector | 1.0 | 316.04 | 225.75 | 225.24 | — | 6.03% → 8.44% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=270.85µs/次 |
| 61 | `prefill/GDN` | `_scatter_ssm_states_kernel` | Vector | 30.0 | 192.46 | 192.46 | 195.02 | — | 10.62% → 10.62% (F3: 10.71%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 62 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 206.43 | 187.51 | 187.41 | — | 55.25% → 60.79% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=28.39µs/次 |
| 63 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 2.0 | 232.99 | 183.68 | 183.48 | — | 23.47% → 29.77% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=73.96µs/次 |
| 64 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 174.73 | 174.73 | 173.41 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 65 | `prefill/Router.cast` | `Cast` | Vector | 40.0 | 163.60 | 157.81 | 157.80 | — | 1.82% → 1.88% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 66 | `draft1/QSA` | `_compress_qsa_groups_kernel` | Vector | 1.0 | 183.97 | 157.34 | 157.17 | — | 1.38% → 1.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=79.89µs/次 |
| 67 | `draft1/Aux` | `TensorMove` | Vector | 4.0 | 144.60 | 154.31 | 154.12 | — | 72.29% → 67.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 68 | `prefill/Aux` | `precopy_mamba_align_fused_kernel` | Vector | 1.0 | 149.57 | 149.55 | 152.15 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.08µs/次 |
| 69 | `draft1/Routed.GMM1` | `GroupedMatmul` | Cube | 1.0 | 209.16 | 141.87 | 141.53 | 64.44% → 95.00% | 49.56% → 73.06% (F3: 73.20%)<br>*(GM分块: 94.6%, L2≈48%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=141.87µs |
| 70 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 128.83 | 125.84 | 125.72 | — | 11.83% → 12.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.98µs/次 |
| 71 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 133.27 | 110.89 | 110.76 | — | 69.02% → 82.95% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=27.06µs |
| 72 | `draft1/Routed.GMM2` | `GroupedMatmul` | Cube | 1.0 | 130.59 | 101.73 | 101.66 | 51.60% → 66.24% (F3: 66.13%) | 66.21% → 85.00%<br>*(GM分块: 104.9%, L2≈37%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=101.73µs |
| 73 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 119.09 | 99.64 | 99.54 | — | 47.94% → 57.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=58.36µs/次 |
| 74 | `draft1/Aux` | `Add` | Vector | 8.0 | 121.82 | 97.47 | 97.39 | — | 51.20% → 63.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.15µs/次 |
| 75 | `draft1/Aux` | `Slice` | Vector | 4.0 | 92.76 | 92.76 | 92.73 | — | 64.88% → 64.88% (F3: 64.82%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 76 | `prefill/Aux` | `SearchSorted` | AI_CPU | 1.0 | 91.78 | 91.78 | 90.69 | — | 0.01% → 0.01% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 77 | `draft1/Aux` | `Mul` | Vector | 8.0 | 73.52 | 89.62 | 89.55 | — | 89.40% → 73.31% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=9.67µs |
| 78 | `prefill/PLE` | `_ple_conv_writeback_kernel` | Vector | 1.0 | 8.70 | 89.44 | 89.33 | — | 874.13% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=89.44µs |
| 79 | `prefill/Aux` | `TensorMove` | Vector | 2.0 | 74.88 | 77.35 | 77.27 | — | 84.60% → 81.89% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=37.27µs |
| 80 | `prefill/Aux` | `_zero_kv_blocks_kernel` | Vector | 3.0 | 75.51 | 71.62 | 71.67 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.88µs/次 |
| 81 | `draft1/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 68.01 | 68.01 | 68.01 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 82 | `draft1/Aux` | `_broadcast_union_inputs_kernel` | Vector | 1.0 | 64.56 | 64.56 | 64.42 | — | 34.41% → 34.45% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.01µs/次 |
| 83 | `prefill/Aux` | `GatherV2` | Vector | 13.0 | 62.28 | 60.21 | 60.19 | — | 22.60% → 23.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 84 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 60.77 | 56.01 | 55.94 | — | 63.20% → 68.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.49µs/次 |
| 85 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 46.65 | 54.30 | 54.21 | — | 84.03% → 72.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 86 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 69.78 | 47.53 | 47.49 | — | 9.13% → 13.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=66.75µs/次 |
| 87 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 48.31 | 44.72 | 44.67 | — | 78.68% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.72µs |
| 88 | `draft1/Routed.activation` | `SwiGlu` | Vector | 1.0 | 55.60 | 44.72 | 44.67 | — | 68.36% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.72µs |
| 89 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 46.67 | 44.59 | 44.53 | — | 1.91% → 2.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.25µs/次 |
| 90 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 64.32 | 44.46 | 44.41 | — | 5.08% → 7.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=59.57µs/次 |
| 91 | `prefill/Aux` | `ClipByValueV2` | Vector | 16.0 | 43.94 | 42.57 | 42.52 | — | 0.63% → 0.65% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 92 | `prefill/Aux` | `Add` | Vector | 16.0 | 43.27 | 41.88 | 42.08 | — | 0.65% → 0.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 93 | `draft1/QSA.Indexer` | `_store_indexer_keys` | Vector | 1.0 | 49.26 | 41.09 | 41.03 | — | 1.66% → 1.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=24.51µs/次 |
| 94 | `prefill/Aux` | `Sub` | Vector | 23.0 | 41.07 | 40.11 | 40.10 | — | 0.38% → 0.39% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 95 | `prefill/Aux` | `Tile` | Vector | 1.0 | 37.39 | 37.27 | 37.22 | — | 84.72% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=37.27µs |
| 96 | `draft1/Aux` | `DynamicMxQuant` | Vector | 1.0 | 38.69 | 35.13 | 35.05 | — | 41.45% → 45.69% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.67µs/次 |
| 97 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 39.69 | 34.72 | 34.68 | 83.10% → 95.00% | 17.45% → 19.95%<br>*(GM分块: 73.8%, L2≈76%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=34.72µs |
| 98 | `draft1/QSA.rotation` | `TensorMove` | Vector | 1.0 | 34.28 | 34.28 | 34.25 | — | 73.92% → 73.89% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 99 | `prefill/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 45.75 | 31.45 | 31.46 | — | 0.01% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=42.92µs/次 |
| 100 | `prefill/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 18.90 | 29.87 | 29.83 | — | 134.35% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=29.87µs |
| 101 | `prefill/Sampling` | `_post_update_kernel` | Vector | 1.0 | 3.87 | 29.81 | 29.78 | — | 654.55% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=29.81µs |
| 102 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 35.04 | 29.81 | 29.78 | — | 72.32% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=29.81µs |
| 103 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 35.60 | 29.53 | 29.50 | — | 53.40% → 64.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=18.19µs/次 |
| 104 | `prefill/Aux` | `FloorDiv` | Vector | 12.0 | 33.03 | 29.44 | 29.39 | — | 0.37% → 0.42% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.90µs/次 |
| 105 | `prefill/Aux` | `Fill` | Vector | 17.9 | 29.73 | 28.86 | 28.99 | — | 0.11% → 0.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 106 | `prefill/Aux` | `Index` | Vector | 7.0 | 29.19 | 27.94 | 27.96 | — | 0.22% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.54µs/次 |
| 107 | `prefill/Aux` | `_apply_write_kernel` | Vector | 2.8 | 9.05 | 25.76 | 27.47 | — | 198.78% → 69.80% (F3: 70.32%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.08µs/次 |
| 108 | `prefill/Aux` | `Range` | Vector | 10.0 | 24.35 | 23.10 | 23.07 | — | 0.17% → 0.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.38µs/次 |
| 109 | `prefill/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 5.65 | 19.64 | 19.64 | — | 295.61% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.64µs |
| 110 | `draft1/Routed.quant` | `DynamicMxQuant` | Vector | 1.0 | 20.99 | 18.87 | 18.84 | — | 76.39% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=18.87µs |
| 111 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 28.87 | 17.38 | 17.36 | 57.20% → 95.00% | 28.26% → 46.94%<br>*(GM分块: 49.4%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=17.38µs |
| 112 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 21.69 | 17.36 | 17.34 | 76.03% → 95.00% | 34.11% → 42.62%<br>*(GM分块: 89.4%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=17.36µs |
| 113 | `prefill/Aux` | `SelectV2` | Vector | 8.0 | 17.72 | 16.81 | 16.79 | — | 0.67% → 0.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.34µs/次 |
| 114 | `prefill/Aux` | `LogicalAnd` | Vector | 10.0 | 16.44 | 16.09 | 16.07 | — | 0.28% → 0.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.10µs/次 |
| 115 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 15.43 | 15.40 | 15.40 | — | 82.19% → 82.34% (F3: 82.28%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.09µs/次 |
| 116 | `prefill/Aux` | `GreaterEqual` | Vector | 9.0 | 16.44 | 15.26 | 15.25 | — | 0.75% → 0.81% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.39µs/次 |
| 117 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 16.52 | 13.85 | 13.87 | — | 58.12% → 69.32% (F3: 69.15%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.01µs/次 |
| 118 | `draft1/Aux` | `Index` | Vector | 3.0 | 13.17 | 12.02 | 12.00 | — | 3.10% → 3.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.15µs/次 |
| 119 | `prefill/Aux` | `Less` | Vector | 6.0 | 12.78 | 11.89 | 11.89 | — | 0.52% → 0.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.45µs/次 |
| 120 | `prefill/Aux` | `Mul` | Vector | 4.0 | 12.21 | 11.62 | 11.64 | — | 0.41% → 0.43% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.45µs/次 |
| 121 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 14.17 | 11.16 | 11.16 | — | 39.28% → 49.88% (F3: 49.82%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.04µs/次 |
| 122 | `prefill/Aux` | `Greater` | Vector | 6.0 | 10.90 | 10.33 | 10.33 | — | 0.13% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.28µs/次 |
| 123 | `prefill/Aux` | `FloorMod` | Vector | 3.0 | 11.61 | 10.02 | 10.03 | — | 0.64% → 0.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.59µs/次 |
| 124 | `draft1/Router.prequant` | `DynamicMxQuant` | Vector | 1.0 | 10.10 | 9.43 | 9.42 | — | 79.37% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=9.43µs |
| 125 | `draft1/Aux` | `Sub` | Vector | 2.0 | 10.60 | 9.21 | 9.21 | — | 50.43% → 58.03% (F3: 57.94%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.08µs/次 |
| 126 | `draft1/Aux` | `Fill` | Vector | 5.0 | 8.49 | 8.16 | 8.16 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 127 | `prefill/Aux` | `GatherElements` | Vector | 4.0 | 9.01 | 8.10 | 8.11 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.68µs/次 |
| 128 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 10.29 | 7.46 | 7.45 | 10.03% → 13.84% | 61.63% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=7.46µs |
| 129 | `prefill/Aux` | `_categorical_prepare_mass_kernel` | Vector | 1.0 | 7.94 | 7.41 | 7.41 | — | 2.04% → 2.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.59µs/次 |
| 130 | `prefill/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 8.23 | 7.18 | 7.16 | — | 0.15% → 0.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.13µs/次 |
| 131 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 7.05 | 7.00 | 6.99 | — | 0.32% → 0.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 132 | `prefill/Sampling` | `_categorical_sample_kernel` | Vector | 1.0 | 8.12 | 6.94 | 6.94 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.52µs/次 |
| 133 | `draft1/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 1.0 | 7.03 | 6.45 | 6.47 | — | 28.51% → 31.06% (F3: 30.92%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.73µs/次 |
| 134 | `prefill/Aux` | `_token_request_mapping_kernel` | Vector | 2.0 | 7.35 | 6.37 | 6.39 | — | 0.20% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.47µs/次 |
| 135 | `prefill/Aux` | `ViewCopy` | Vector | 2.0 | 6.61 | 6.24 | 6.24 | — | 0.28% → 0.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.54µs/次 |
| 136 | `prefill/Aux` | `Minimum` | Vector | 2.0 | 6.37 | 6.23 | 6.22 | — | 1.17% → 1.19% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.21µs/次 |
| 137 | `prefill/Aux` | `AxpyV2` | Vector | 2.0 | 6.25 | 6.20 | 6.20 | — | 0.05% → 0.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.07µs/次 |
| 138 | `draft1/Aux` | `Cast` | Vector | 3.0 | 6.45 | 6.10 | 6.10 | — | 0.41% → 0.43% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.36µs/次 |
| 139 | `prefill/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 0.8 | 5.31 | 4.94 | 5.49 | — | 26.79% → 28.81% (F3: 28.26%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.56µs/次 |
| 140 | `draft1/Aux` | `BroadcastTo` | Vector | 2.5 | 5.02 | 4.90 | 4.85 | — | 0.12% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 141 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 4.43 | 4.28 | 4.29 | — | 1.68% → 1.73% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 142 | `prefill/Aux` | `preprocess_mamba_align_fused_kernel` | Vector | 1.0 | 5.25 | 4.03 | 4.02 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.65µs/次 |
| 143 | `draft1/Aux` | `postprocess_mamba_fused_kernel` | Vector | 1.0 | 3.83 | 3.83 | 3.85 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 144 | `prefill/Aux` | `Slice` | Vector | 1.0 | 3.73 | 3.73 | 3.73 | — | 1.99% → 1.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 145 | `prefill/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 3.69 | 3.51 | 3.48 | — | 0.41% → 0.44% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.55µs/次 |
| 146 | `prefill/Aux` | `ZerosLike` | Vector | 1.5 | 3.27 | 3.21 | 3.28 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 147 | `prefill/Aux` | `MaskedFill` | Vector | 1.0 | 3.40 | 3.26 | 3.25 | — | 0.77% → 0.81% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 148 | `draft1/Aux` | `IndexPutV2` | Vector | 1.0 | 3.40 | 3.05 | 3.05 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.04µs/次 |
| 149 | `prefill/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 3.03 | 2.97 | 2.97 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.19µs/次 |
| 150 | `prefill/Aux` | `Equal` | Vector | 1.0 | 2.87 | 2.66 | 2.66 | — | 0.49% → 0.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.62µs/次 |
| 151 | `prefill/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.59 | 2.47 | 2.48 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.35µs/次 |
| 152 | `prefill/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 2.37 | 2.37 | 2.38 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 153 | `prefill/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 2.34 | 2.22 | 2.22 | — | 0.33% → 0.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.36µs/次 |
| 154 | `prefill/Aux` | `BroadcastTo` | Vector | 1.0 | 2.20 | 2.14 | 2.13 | — | 0.28% → 0.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 155 | `prefill/Aux` | `Cumsum` | Vector | 1.0 | 2.22 | 2.10 | 2.11 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.36µs/次 |
| 156 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 1.79 | 1.79 | 1.81 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6912 | 6912 | 1 | 4 | 57.14% | 0 |
| 6656 | 6656 | 2 | 3 | 42.86% | 1 |

<details><summary>代表步 0（实测 observed · T=6912 / T2=6912 / 活跃=1）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 6999.34 | 69993.42 |
| 2 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 4670.47 | 46704.75 |
| 3 | `prefill/Aux/Cast` | 71 | 610.25 | 43327.69 |
| 4 | `prefill/HC/TextGatedResidual` | 81 | 356.58 | 28883.25 |
| 5 | `prefill/QSA.projection/MatMulV3` | 40 | 313.05 | 12521.82 |
| 6 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 412.01 | 12360.37 |
| 7 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 385.88 | 11576.26 |
| 8 | `prefill/GDN.projection/MatMulV3` | 60 | 152.10 | 9126.27 |
| 9 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 104.31 | 8344.89 |
| 10 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 202.50 | 8100.17 |
| 11 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 6774.77 | 6774.77 |
| 12 | `prefill/GDN/CausalConv1d` | 30 | 199.53 | 5985.95 |
| 13 | `prefill/Router/MoeInitRoutingV3` | 40 | 132.16 | 5286.39 |
| 14 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 131.26 | 5250.47 |
| 15 | `prefill/QSA/_store_mxfp4_kv_kernel` | 10 | 522.21 | 5222.12 |
| 16 | `prefill/QSA.projection/QuantBatchMatmulV3` | 30 | 172.83 | 5184.78 |
| 17 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 122.43 | 4897.22 |
| 18 | `draft1/QSA.Indexer/QuantLightningIndexerV2` | 1 | 4611.96 | 4611.96 |
| 19 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 118.87 | 3566.23 |
| 20 | `prefill/Aux/UnionSparseGen` | 10 | 343.82 | 3438.17 |
| 21 | `prefill/QSA/_qsa_rmsnorm_mrope_kernel` | 20 | 170.19 | 3403.70 |
| 22 | `prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel` | 10 | 321.70 | 3217.05 |
| 23 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 96.72 | 2901.57 |
| 24 | `prefill/Router/MoeGatingTopK` | 40 | 64.65 | 2586.09 |
| 25 | `prefill/Routed.activation/SwiGlu` | 40 | 57.30 | 2291.88 |
| 26 | `prefill/QSA/_compress_qsa_groups_kernel` | 10 | 179.37 | 1793.67 |
| 27 | `prefill/PLE/_ple_conv_kernel` | 1 | 1631.55 | 1631.55 |
| 28 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 40.35 | 1613.83 |
| 29 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 36.15 | 1445.86 |
| 30 | `prefill/QSA.rotation/Cast` | 41 | 30.50 | 1250.44 |
| 31 | `prefill/Router/MatMulV3` | 40 | 29.15 | 1166.08 |
| 32 | `prefill/PLE/_lookup_quantized` | 1 | 1152.40 | 1152.40 |
| 33 | `draft1/HC/TextGatedResidual` | 3 | 354.65 | 1063.94 |
| 34 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 22.42 | 896.94 |
| 35 | `prefill/Routed.quant/DynamicMxQuant` | 40 | 20.60 | 823.99 |
| 36 | `prefill/QSA/GenericBlockSparseAttentionMetadata` | 10 | 76.19 | 761.94 |
| 37 | `draft1/QSA.projection/MatMulV3` | 2 | 343.03 | 686.07 |
| 38 | `prefill/PLE/MatMulV3` | 1 | 684.71 | 684.71 |
| 39 | `prefill/Aux/_broadcast_union_inputs_kernel` | 10 | 67.06 | 670.61 |
| 40 | `prefill/Shared.quant/DynamicMxQuant` | 40 | 16.32 | 652.83 |

</details>

<details><summary>代表步 1（实测 observed · T=6656 / T2=6656 / 活跃=2）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 6830.35 | 68303.51 |
| 2 | `prefill/Aux/Cast` | 72 | 628.20 | 45230.25 |
| 3 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 4415.70 | 44156.99 |
| 4 | `prefill/HC/TextGatedResidual` | 81 | 354.28 | 28696.47 |
| 5 | `prefill/QSA.projection/MatMulV3` | 40 | 302.54 | 12101.79 |
| 6 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 396.28 | 11888.45 |
| 7 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 375.40 | 11262.00 |
| 8 | `prefill/GDN.projection/MatMulV3` | 60 | 146.36 | 8781.51 |
| 9 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 100.48 | 8038.14 |
| 10 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 198.46 | 7938.24 |
| 11 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 6634.89 | 6634.89 |
| 12 | `prefill/GDN/CausalConv1d` | 30 | 192.58 | 5777.34 |
| 13 | `prefill/Router/MoeInitRoutingV3` | 40 | 127.88 | 5115.24 |
| 14 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 127.35 | 5094.14 |
| 15 | `prefill/QSA/_store_mxfp4_kv_kernel` | 10 | 501.63 | 5016.32 |
| 16 | `prefill/QSA.projection/QuantBatchMatmulV3` | 30 | 163.67 | 4910.14 |
| 17 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 117.44 | 4697.61 |
| 18 | `draft1/QSA.Indexer/QuantLightningIndexerV2` | 1 | 4347.49 | 4347.49 |
| 19 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 114.42 | 3432.66 |
| 20 | `prefill/Aux/UnionSparseGen` | 10 | 325.66 | 3256.57 |
| 21 | `prefill/QSA/_qsa_rmsnorm_mrope_kernel` | 20 | 162.49 | 3249.86 |
| 22 | `prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel` | 10 | 310.53 | 3105.31 |
| 23 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 93.12 | 2793.53 |
| 24 | `prefill/Router/MoeGatingTopK` | 40 | 62.56 | 2502.59 |
| 25 | `prefill/Routed.activation/SwiGlu` | 40 | 54.67 | 2186.60 |
| 26 | `prefill/QSA/_compress_qsa_groups_kernel` | 10 | 170.50 | 1704.98 |
| 27 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 38.68 | 1547.40 |
| 28 | `prefill/PLE/_ple_conv_kernel` | 1 | 1505.37 | 1505.37 |
| 29 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 34.90 | 1395.93 |
| 30 | `prefill/Router/MatMulV3` | 40 | 28.60 | 1144.03 |
| 31 | `prefill/QSA.rotation/Cast` | 40 | 27.86 | 1114.43 |
| 32 | `prefill/PLE/_lookup_quantized` | 1 | 1108.73 | 1108.73 |
| 33 | `draft1/HC/TextGatedResidual` | 3 | 352.69 | 1058.07 |
| 34 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 21.33 | 853.23 |
| 35 | `prefill/Routed.quant/DynamicMxQuant` | 40 | 20.14 | 805.64 |
| 36 | `prefill/QSA.Indexer/_store_indexer_keys` | 10 | 72.17 | 721.75 |
| 37 | `prefill/QSA/GenericBlockSparseAttentionMetadata` | 10 | 69.02 | 690.21 |
| 38 | `draft1/QSA.projection/MatMulV3` | 2 | 328.86 | 657.71 |
| 39 | `prefill/PLE/MatMulV3` | 1 | 652.75 | 652.75 |
| 40 | `prefill/Shared.quant/DynamicMxQuant` | 40 | 15.93 | 637.04 |

</details>
