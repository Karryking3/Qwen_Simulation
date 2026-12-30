# `c4/128k-1-pure-p` · 128K 纯 P（无前缀缓存，输出 1 token）（Batch `b03`）

[返回 C4 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `5`）；KV 池容量 **`8,698,578` tokens**；采样峰值 KV 占用 `1.50%`；评分窗口 `total`（计入 `80` 条）。全量逐事件归档保留在本地 `b03/results/`。

- **纯 Vector 算子变化**：占 `Bcal` 核耗时 **32.25%**；`103408.01 µs` (`Bcal`) → `90346.30 µs` (`V1.5`, **1.14×**) → `90346.30 µs` (`F0-limit`, **1.14×**) → **`85932.00 µs` (`F3`, 占 38.84%)**。
- **CV 融合算子变化**：占 `Bcal` 核耗时 **45.97%**；`147409.62 µs` (`Bcal`) → `147409.62 µs` (`V1.5`, **1.00×**) → `76424.09 µs` (`F0-limit`, **1.93×**) → **`71605.70 µs` (`F3`, 占 32.36%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 0.205 | 20 | 1 / 0 | 0.22% (8.70M) | 7,117.50 | — | 26,598.02 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 0.205 | 20 | 1.0 / 0 | 1.51% (8.70M) | 4,672.57 | — | 26,885.86 | +1.08% | 满足 SLO 与 KV 约束 |
| `V1.5` | 原负载仅开纯 Vector 1.5× | 0.205 | 20 | 0.9 / 0 | 1.51% (8.70M) | 4,489.35 | — | 26,898.49 | +1.13% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 0.205 | 20 | 0.7 / 0 | 1.51% (8.70M) | 3,506.16 | — | 26,966.51 | +1.39% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **0.285** | **128** | **1.0 / 1** | **1.51% (8.70M)** | **3,506.17** | **—** | **37,368.47** | **+40.49%** | **满足 SLO 与 KV 约束** |

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / 双层 MBU 与瓶颈明细（P 单次 forward（调度 chunk 含 MTP））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | 外存 HBM MBU% (Bcal → F0/F3) 及 GM 分块对照 | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#1) | `prefill/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 71971.91 | 71971.91 | 39117.93 (1.84×) | **36779.88** | 5.93% → 10.92% (F3: 10.26%) | 10.37% → 19.08% (F3: 18.13%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=3911.79µs |
| **2** (#2) | `prefill/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 31393.05 | 31393.05 | 16979.73 (1.85×) | **16979.73** | 41.04% → 75.88% | 10.34% → 19.13%<br>*(GM分块: 96.7%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=209.63µs |
| **3** (#3) | `prefill/Aux` | `Cast` | Vector | 67.2 (原66.9) | 20515.24 | 20434.48 | 20434.48 (1.00×) | **16024.67** | — | 4.99% → 5.01% (F3: 6.40%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.62µs/次 |
| **4** (#5) | `prefill/QSA.projection` | `MatMulV3` | Cube | 40.0 | 14730.93 | 14730.93 | 14669.25 (1.00×) | **14669.25** | 97.19% → 97.60% | 9.34% → 9.38%<br>*(GM分块: 23.3%, L2≈60%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **5** (#6) | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 14584.39 | 14584.39 | 14584.39 (1.00×) | **14584.39** | 98.05% → 98.05% | 11.44% → 11.44%<br>*(GM分块: 87.1%, L2≈87%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **6** (#8) | `prefill/GDN.projection` | `MatMulV3` | Cube | 60.0 | 10540.78 | 10540.78 | 10009.21 (1.05×) | **10009.21** | 91.96% → 96.85% | 9.86% → 10.38%<br>*(GM分块: 74.4%, L2≈87%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=20.37µs |
| **7** (#9) | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9722.00 | 8815.90 | 8815.90 (1.10×) | **8815.90** | — | 56.51% → 62.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=33.98µs/次 |
| **8** (#7) | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | CV 融合 | 30.0 | 13646.92 | 13646.92 | 7125.36 (1.92×) | **7125.36** | 13.11% → 25.12% | 10.35% → 19.83% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=237.51µs |
| **9** (#10) | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube | 40.0 | 9183.58 | 9183.58 | 6690.06 (1.37×) | **6690.06** | 69.21% → 95.00% | 48.60% → 66.71%<br>*(GM分块: 98.0%, L2≈50%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| **10** (#16) | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 6026.86 | 5916.00 | 5916.00 (1.02×) | **5916.00** | — | 12.18% → 12.41% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.31µs/次 |
| **11** (#12) | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 7001.53 | 5895.62 | 5895.62 (1.19×) | **5895.62** | — | 26.17% → 31.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=110.59µs/次 |
| **12** (#4) | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 20057.11 | 20057.11 | 7828.15 (2.56×) | **5770.55** | 1.73% → 4.44% (F3: 3.44%) | 11.53% → 29.55% (F3: 23.23%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=782.81µs |
| **13** (#15) | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 6038.75 | 6038.75 | 5548.24 (1.09×) | **5548.24** | 89.62% → 97.55% | 11.06% → 12.04%<br>*(GM分块: 78.7%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| **14** (#17) | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5754.27 | 4818.33 | 4818.33 (1.19×) | **4818.33** | — | 47.79% → 57.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.20µs/次 |
| **15** (#14) | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube | 40.0 | 6054.30 | 6054.30 | 4588.88 (1.32×) | **4588.88** | 52.49% → 69.25% | 64.43% → 85.00%<br>*(GM分块: 104.6%, L2≈38%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=114.72µs |
| **16** (#13) | `prefill/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 6172.43 | 4150.45 | 4150.45 (1.49×) | **4150.45** | — | 1.24% → 1.84% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=606.59µs/次 |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 254911.85 | 65782.05 | 28622.83 | 9564.96 | 301636.02 | 1.00× |
| `V1.5` | 251354.12 | 56278.07 | 27036.82 | 9564.96 | 290160.32 | 1.04× |
| `F0-limit` | 177171.98 | 53334.13 | 14335.70 | 9564.96 | 225735.37 | 1.34× |
| **`F3`** | **168366.52** | **52906.90** | **12581.75** | **10443.19** | **219134.87** | **1.38×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | 外存 HBM MBU% 及 GM 分块对照 | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 7272.08 | 3949.95 | 3745.39 | 5.87% → 10.81% (F3: 10.08%) | 10.26% → 18.89% (F3: 17.81%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=3949.95µs |
| 18 | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4163.69 | 3408.53 | 3408.53 | — | 33.15% → 40.50% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=75.52µs/次 |
| 19 | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 3459.22 | 3348.62 | 3348.62 | — | 79.61% → 82.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=11.06µs/次 |
| 20 | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3903.66 | 2862.91 | 2862.91 | — | 5.87% → 8.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=312.23µs/次 |
| 21 | `prefill/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 20.0 | 3872.95 | 2681.73 | 2681.73 | — | 17.01% → 24.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=178.68µs/次 |
| 22 | `prefill/QSA.rope` | `split_qkv_rmsnorm_mrope_kernel` | Vector | 10.0 | 3801.97 | 2544.94 | 2544.94 | — | 20.07% → 29.98% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=377.11µs/次 |
| 23 | `prefill/Routed.activation` | `SwiGlu` | Vector | 40.0 | 2700.58 | 2154.18 | 2154.18 | — | 67.80% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=53.85µs |
| 24 | `prefill/Router` | `MoeGatingTopK` | Vector | 40.0 | 3026.63 | 2076.49 | 2076.49 | — | 5.20% → 7.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.26µs/次 |
| 25 | `prefill/QSA` | `_compress_qsa_groups_kernel` | Vector | 10.0 | 2088.89 | 1790.10 | 1790.10 | — | 1.26% → 1.47% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=89.64µs/次 |
| 26 | `prefill/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 1815.17 | 1672.52 | 1672.52 | 87.53% → 95.00% | 18.16% → 19.71%<br>*(GM分块: 77.8%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 27 | `prefill/PLE` | `_ple_conv_kernel` | Vector | 1.0 | 1847.28 | 1620.05 | 1620.05 | — | 6.61% → 7.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=681.68µs/次 |
| 28 | `prefill/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 1751.64 | 1461.38 | 1461.38 | — | 52.28% → 62.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.77µs/次 |
| 29 | `prefill/QSA.rotation` | `Cast` | Vector | 40.8 | 1451.61 | 1434.76 | 1431.69 | — | 71.40% → 72.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.56µs/次 |
| 30 | `prefill/PLE` | `_lookup_quantized` | Vector | 1.0 | 1231.84 | 1184.13 | 1184.13 | — | 0.93% → 0.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=143.13µs/次 |
| 31 | `prefill/Routed.quant` | `DynamicMxQuant` | Vector | 40.0 | 998.47 | 908.80 | 908.80 | — | 77.37% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=22.72µs |
| 32 | `prefill/Router` | `MatMulV3` | Cube | 40.0 | 1305.34 | 837.23 | 837.23 | 60.93% → 95.00% | 29.95% → 46.70%<br>*(GM分块: 52.6%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 33 | `prefill/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 1012.35 | 836.26 | 836.26 | 78.48% → 95.00% | 35.00% → 42.37%<br>*(GM分块: 92.3%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 34 | `prefill/Aux` | `_broadcast_union_inputs_kernel` | Vector | 10.0 | 829.82 | 829.81 | 829.81 | — | 32.25% → 32.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 35 | `prefill/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 10.0 | 850.07 | 817.87 | 817.87 | — | 1.26% → 1.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.66µs/次 |
| 36 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 806.28 | 806.28 | 806.28 | 98.65% → 98.65% | 9.94% → 9.94%<br>*(GM分块: 80.4%, L2≈88%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 37 | `prefill/PLE` | `MatMulV3` | Cube | 1.0 | 800.87 | 800.87 | 800.87 | 99.31% → 99.31% | 6.91% → 6.91%<br>*(GM分块: 81.0%, L2≈91%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 38 | `prefill/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 10.0 | 774.64 | 774.64 | 774.64 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 39 | `prefill/QSA.Indexer` | `_store_indexer_keys` | Vector | 10.0 | 798.40 | 700.06 | 700.06 | — | 1.23% → 1.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=29.50µs/次 |
| 40 | `prefill/QSA.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 716.62 | 654.83 | 654.83 | — | 64.54% → 70.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.58µs/次 |
| 41 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 1146.02 | 624.77 | 624.77 | 41.64% → 76.38% | 10.49% → 19.25%<br>*(GM分块: 98.1%, L2≈89%)* | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=208.26µs |
| 42 | `prefill/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 729.37 | 601.79 | 601.79 | — | 63.42% → 76.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.57µs/次 |
| 43 | `prefill/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 676.91 | 580.29 | 580.29 | — | 51.25% → 59.78% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.66µs/次 |
| 44 | `draft1/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 1.0 | 1922.53 | 798.19 | 580.01 | 1.81% → 4.35% (F3: 3.42%) | 12.03% → 28.98% (F3: 23.11%) | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=798.19µs |
| 45 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 558.62 | 554.16 | 554.16 | 96.88% → 97.66% | 11.95% → 12.05%<br>*(GM分块: 85.0%, L2≈86%)* | 实测已超 95% 算力目标（保留实测耗时，不反向拉慢） |
| 46 | `prefill/QSA.gate` | `Mul` | Vector | 10.0 | 618.74 | 544.34 | 544.34 | — | 73.98% → 84.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=22.32µs/次 |
| 47 | `prefill/Aux` | `DynamicMxQuant` | Vector | 19.2 | 540.60 | 490.73 | 491.82 | — | 39.81% → 43.81% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.82µs/次 |
| 48 | `prefill/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 622.62 | 479.36 | 479.36 | — | 43.08% → 55.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.74µs/次 |
| 49 | `prefill/Router.prequant` | `DynamicMxQuant` | Vector | 40.0 | 460.89 | 454.40 | 454.40 | — | 83.80% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.36µs |
| 50 | `draft1/QSA` | `_store_mxfp4_kv_kernel` | Vector | 1.0 | 650.02 | 436.90 | 436.90 | — | 1.17% → 1.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=639.34µs/次 |
| 51 | `prefill/Aux` | `Transpose` | Vector | 91.0 | 425.48 | 408.17 | 408.17 | — | 8.41% → 8.77% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 52 | `prefill/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 11.0 | 33.78 | 394.94 | 394.94 | — | 993.68% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.90µs |
| 53 | `prefill/GDN` | `fused_gdn_gating_kernel` | Vector | 30.0 | 421.52 | 384.42 | 384.42 | — | 4.24% → 4.65% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.71µs/次 |
| 54 | `prefill/QSA.rotation` | `TensorMove` | Vector | 10.0 | 365.93 | 365.93 | 365.93 | — | 83.40% → 83.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 55 | `prefill/QSA.gate` | `Sigmoid` | Vector | 10.0 | 443.61 | 361.60 | 361.60 | — | 68.79% → 84.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=24.60µs/次 |
| 56 | `prefill/Shared.gate` | `MatMulV3` | Cube | 40.0 | 524.22 | 359.25 | 359.25 | 9.48% → 13.84% | 58.25% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 57 | `prefill/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 418.47 | 306.04 | 306.04 | — | 16.41% → 22.44% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=337.26µs/次 |
| 58 | `prefill/Logits` | `MatMulV3` | Cube | 1.0 | 285.35 | 272.21 | 272.21 | 13.20% → 13.84% | 81.09% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=272.21µs |
| 59 | `draft1/Aux` | `UnionSparseGen` | Vector | 1.0 | 365.56 | 261.70 | 261.70 | — | 6.27% → 8.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=311.58µs/次 |
| 60 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 243.82 | 221.23 | 221.23 | — | 56.34% → 62.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=33.89µs/次 |
| 61 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 2.0 | 278.89 | 219.49 | 219.49 | — | 23.62% → 30.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=89.09µs/次 |
| 62 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 192.07 | 192.07 | 192.07 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 63 | `draft1/QSA` | `_compress_qsa_groups_kernel` | Vector | 1.0 | 223.71 | 191.31 | 191.31 | — | 1.17% → 1.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=97.20µs/次 |
| 64 | `prefill/GDN` | `_gather_ssm_states_kernel` | Vector | 30.0 | 187.25 | 187.25 | 187.25 | — | 7.64% → 7.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 65 | `draft1/Aux` | `TensorMove` | Vector | 4.0 | 177.20 | 185.04 | 185.04 | — | 71.04% → 68.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 66 | `prefill/Router.cast` | `Cast` | Vector | 40.0 | 184.57 | 177.21 | 177.21 | — | 1.94% → 2.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.55µs/次 |
| 67 | `draft1/Routed.GMM1` | `GroupedMatmul` | Cube | 1.0 | 235.13 | 167.25 | 167.25 | 67.58% → 95.00% | 47.46% → 66.71%<br>*(GM分块: 95.7%, L2≈50%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=167.25µs |
| 68 | `prefill/GDN` | `_scatter_ssm_states_kernel` | Vector | 30.0 | 153.58 | 153.58 | 153.58 | — | 9.31% → 9.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 69 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 148.82 | 145.72 | 145.72 | — | 12.34% → 12.60% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.32µs/次 |
| 70 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 163.62 | 134.46 | 134.46 | — | 67.71% → 82.39% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=32.58µs |
| 71 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 141.43 | 118.10 | 118.10 | — | 48.61% → 58.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=70.00µs/次 |
| 72 | `draft1/Aux` | `Add` | Vector | 8.0 | 146.01 | 117.47 | 117.47 | — | 51.44% → 63.94% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.94µs/次 |
| 73 | `draft1/Routed.GMM2` | `GroupedMatmul` | Cube | 1.0 | 151.72 | 114.72 | 114.72 | 52.36% → 69.25% | 64.27% → 85.00%<br>*(GM分块: 104.3%, L2≈38%)* | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=114.72µs |
| 74 | `draft1/Aux` | `Slice` | Vector | 4.0 | 111.16 | 111.16 | 111.16 | — | 65.20% → 65.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 75 | `prefill/PLE` | `_ple_conv_writeback_kernel` | Vector | 1.0 | 8.20 | 107.71 | 107.71 | — | 1116.84% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=107.71µs |
| 76 | `draft1/Aux` | `Mul` | Vector | 8.0 | 83.19 | 105.59 | 105.59 | — | 95.15% → 74.97% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.64µs |
| 77 | `prefill/Aux` | `TensorMove` | Vector | 2.0 | 92.02 | 95.52 | 95.52 | — | 82.91% → 79.87% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 78 | `prefill/Aux` | `SearchSorted` | AI_CPU | 1.0 | 91.13 | 91.13 | 91.13 | — | 0.01% → 0.01% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 79 | `draft1/Aux` | `_broadcast_union_inputs_kernel` | Vector | 1.0 | 82.65 | 82.65 | 82.65 | — | 32.37% → 32.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 80 | `prefill/Aux` | `_zero_kv_blocks_kernel` | Vector | 3.0 | 87.50 | 82.86 | 81.33 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.64µs/次 |
| 81 | `draft1/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 74.47 | 74.47 | 74.47 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 82 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 70.31 | 64.87 | 64.87 | — | 65.79% → 71.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.52µs/次 |
| 83 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 59.49 | 63.07 | 63.07 | — | 79.35% → 74.85% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 84 | `prefill/Aux` | `GatherV2` | Vector | 13.0 | 60.63 | 59.32 | 59.32 | — | 27.96% → 28.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.58µs/次 |
| 85 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 83.44 | 56.69 | 56.69 | — | 9.20% → 13.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=80.27µs/次 |
| 86 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 62.75 | 55.32 | 55.32 | — | 72.94% → 82.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=22.30µs/次 |
| 87 | `draft1/Routed.activation` | `SwiGlu` | Vector | 1.0 | 67.42 | 53.85 | 53.85 | — | 67.90% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=53.85µs |
| 88 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 54.40 | 52.05 | 52.05 | — | 1.97% → 2.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.07µs/次 |
| 89 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 75.62 | 51.88 | 51.88 | — | 5.20% → 7.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=71.21µs/次 |
| 90 | `draft1/QSA.Indexer` | `_store_indexer_keys` | Vector | 1.0 | 58.94 | 48.95 | 48.95 | — | 1.67% → 2.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=29.98µs/次 |
| 91 | `prefill/Aux` | `Tile` | Vector | 1.0 | 49.62 | 44.88 | 44.88 | — | 76.88% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=44.88µs |
| 92 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 45.40 | 41.81 | 41.81 | 87.49% → 95.00% | 18.15% → 19.71%<br>*(GM分块: 77.7%, L2≈77%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=41.81µs |
| 93 | `draft1/Aux` | `DynamicMxQuant` | Vector | 1.0 | 44.02 | 39.72 | 39.72 | — | 43.87% → 48.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.89µs/次 |
| 94 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 46.43 | 38.31 | 38.31 | — | 65.73% → 79.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=24.35µs/次 |
| 95 | `draft1/QSA.rotation` | `TensorMove` | Vector | 1.0 | 37.00 | 37.00 | 37.00 | — | 82.49% → 82.49% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 96 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 43.73 | 36.43 | 36.43 | — | 52.35% → 62.83% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=21.88µs/次 |
| 97 | `prefill/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 23.84 | 35.96 | 35.96 | — | 128.18% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=35.96µs |
| 98 | `prefill/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 51.84 | 35.44 | 35.44 | — | 0.01% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=49.21µs/次 |
| 99 | `prefill/Sampling` | `_post_update_kernel` | Vector | 1.0 | 2.74 | 34.01 | 34.01 | — | 1055.93% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=34.01µs |
| 100 | `prefill/Aux` | `ClipByValueV2` | Vector | 12.0 | 32.67 | 31.30 | 31.30 | — | 1.03% → 1.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.34µs/次 |
| 101 | `prefill/Aux` | `Sub` | Vector | 19.0 | 31.95 | 31.17 | 31.17 | — | 0.59% → 0.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 102 | `prefill/Aux` | `Add` | Vector | 12.0 | 29.52 | 28.46 | 28.45 | — | 1.11% → 1.15% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.27µs/次 |
| 103 | `prefill/Aux` | `Index` | Vector | 7.0 | 28.70 | 27.39 | 27.39 | — | 0.26% → 0.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.56µs/次 |
| 104 | `prefill/Aux` | `Fill` | Vector | 17.0 | 27.01 | 26.15 | 26.15 | — | 0.12% → 0.12% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 105 | `draft1/Routed.quant` | `DynamicMxQuant` | Vector | 1.0 | 24.91 | 22.72 | 22.72 | — | 77.51% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=22.72µs |
| 106 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 32.68 | 20.93 | 20.93 | 60.84% → 95.00% | 29.91% → 46.70%<br>*(GM分块: 52.5%, L2≈43%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.93µs |
| 107 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 25.14 | 20.91 | 20.91 | 78.99% → 95.00% | 35.23% → 42.37%<br>*(GM分块: 92.9%, L2≈62%)* | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=20.91µs |
| 108 | `prefill/Aux` | `FloorDiv` | Vector | 8.0 | 23.07 | 20.23 | 20.23 | — | 0.65% → 0.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.07µs/次 |
| 109 | `prefill/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 5.99 | 19.64 | 19.64 | — | 278.70% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=19.64µs |
| 110 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 17.28 | 17.97 | 17.97 | — | 88.40% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=17.97µs |
| 111 | `prefill/Aux` | `Range` | Vector | 6.0 | 18.79 | 17.75 | 17.75 | — | 0.26% → 0.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 112 | `prefill/Aux` | `LogicalAnd` | Vector | 10.0 | 16.61 | 16.25 | 16.25 | — | 0.34% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.11µs/次 |
| 113 | `prefill/Aux` | `SelectV2` | Vector | 8.0 | 16.85 | 15.94 | 15.94 | — | 0.85% → 0.89% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.34µs/次 |
| 114 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 18.29 | 15.11 | 15.11 | — | 63.22% → 76.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=9.53µs/次 |
| 115 | `prefill/Aux` | `GreaterEqual` | Vector | 9.0 | 16.25 | 15.01 | 15.01 | — | 0.92% → 0.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.41µs/次 |
| 116 | `draft1/Aux` | `Index` | Vector | 3.0 | 13.86 | 12.63 | 12.63 | — | 3.55% → 3.89% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.23µs/次 |
| 117 | `prefill/Aux` | `Less` | Vector | 6.0 | 12.71 | 11.79 | 11.79 | — | 0.63% → 0.68% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.46µs/次 |
| 118 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 15.27 | 11.75 | 11.75 | — | 43.92% → 57.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=10.56µs/次 |
| 119 | `draft1/Router.prequant` | `DynamicMxQuant` | Vector | 1.0 | 11.83 | 11.36 | 11.36 | — | 81.60% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=11.36µs |
| 120 | `prefill/Aux` | `Mul` | Vector | 4.0 | 10.96 | 10.40 | 10.38 | — | 0.54% → 0.57% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 121 | `draft1/Aux` | `Sub` | Vector | 2.0 | 11.82 | 10.26 | 10.26 | — | 54.48% → 62.76% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=3.79µs |
| 122 | `prefill/Aux` | `Greater` | Vector | 6.0 | 10.47 | 9.98 | 9.98 | — | 0.16% → 0.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 123 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 12.95 | 8.98 | 8.98 | 9.59% → 13.84% | 58.93% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=8.98µs |
| 124 | `draft1/Aux` | `Fill` | Vector | 5.0 | 8.70 | 8.26 | 8.26 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 125 | `prefill/Aux` | `FloorMod` | Vector | 3.0 | 9.60 | 8.20 | 8.20 | — | 0.93% → 1.09% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.40µs/次 |
| 126 | `prefill/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 8.90 | 7.46 | 7.46 | — | 0.17% → 0.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.31µs/次 |
| 127 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 7.44 | 7.39 | 7.39 | — | 0.31% → 0.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 128 | `prefill/Aux` | `_categorical_prepare_mass_kernel` | Vector | 1.0 | 7.81 | 7.30 | 7.30 | — | 1.45% → 1.55% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.53µs/次 |
| 129 | `draft1/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 1.0 | 7.56 | 6.95 | 6.95 | — | 31.91% → 34.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.85µs/次 |
| 130 | `prefill/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 0.8 | 8.13 | 7.63 | 6.68 | — | 25.45% → 27.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.74µs/次 |
| 131 | `prefill/Aux` | `AxpyV2` | Vector | 2.0 | 6.64 | 6.60 | 6.60 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 132 | `prefill/Aux` | `_token_request_mapping_kernel` | Vector | 2.0 | 7.50 | 6.49 | 6.49 | — | 0.20% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.52µs/次 |
| 133 | `prefill/Aux` | `ViewCopy` | Vector | 2.0 | 6.82 | 6.44 | 6.44 | — | 0.28% → 0.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.56µs/次 |
| 134 | `prefill/Sampling` | `_categorical_sample_kernel` | Vector | 1.0 | 7.43 | 6.38 | 6.38 | — | 0.00% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.16µs/次 |
| 135 | `draft1/Aux` | `Cast` | Vector | 3.0 | 6.65 | 6.26 | 6.26 | — | 0.48% → 0.51% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.39µs/次 |
| 136 | `draft1/Aux` | `BroadcastTo` | Vector | 3.0 | 5.66 | 5.56 | 5.56 | — | 0.13% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.10µs/次 |
| 137 | `prefill/Aux` | `Minimum` | Vector | 2.0 | 5.56 | 5.40 | 5.40 | — | 1.61% → 1.65% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 138 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 4.76 | 4.57 | 4.57 | — | 1.88% → 1.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 139 | `prefill/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 4.02 | 3.74 | 3.74 | — | 0.38% → 0.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.81µs/次 |
| 140 | `prefill/Aux` | `Slice` | Vector | 1.0 | 3.72 | 3.72 | 3.72 | — | 2.40% → 2.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 141 | `prefill/Aux` | `MaskedFill` | Vector | 1.0 | 3.81 | 3.65 | 3.65 | — | 0.83% → 0.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 142 | `prefill/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 3.24 | 3.19 | 3.19 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 143 | `draft1/Aux` | `IndexPutV2` | Vector | 1.0 | 3.37 | 3.01 | 3.01 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.07µs/次 |
| 144 | `prefill/Aux` | `Equal` | Vector | 1.0 | 2.83 | 2.65 | 2.65 | — | 0.59% → 0.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 145 | `prefill/Aux` | `_apply_write_kernel` | Vector | 1.0 | 2.68 | 2.63 | 2.63 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 146 | `prefill/Aux` | `BroadcastTo` | Vector | 1.0 | 2.30 | 2.26 | 2.26 | — | 0.32% → 0.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 147 | `prefill/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 2.31 | 2.23 | 2.23 | — | 0.33% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 148 | `prefill/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 2.16 | 2.16 | 2.16 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 149 | `prefill/Aux` | `ZerosLike` | Vector | 1.0 | 2.19 | 2.15 | 2.15 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 150 | `prefill/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.30 | 2.14 | 2.14 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.48µs/次 |
| 151 | `prefill/Aux` | `Cumsum` | Vector | 1.0 | 2.31 | 2.14 | 2.14 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 152 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 1.80 | 1.80 | 1.80 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 8192 | 8192 | 1 | 7 | 100.00% | 0 |

<details><summary>代表步 0（实测 observed · T=8192 / T2=8192 / 活跃=1）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `prefill/QSA/GenericBlockSparseAttention` | 10 | 5939.55 | 59395.52 |
| 2 | `prefill/HC/TextGatedResidual` | 81 | 387.07 | 31352.55 |
| 3 | `prefill/QSA.projection/MatMulV3` | 40 | 368.22 | 14728.85 |
| 4 | `prefill/GDN.projection/QuantBatchMatmulV3` | 30 | 486.01 | 14580.44 |
| 5 | `prefill/GDN/ChunkGatedDeltaRuleFwd` | 30 | 455.24 | 13657.25 |
| 6 | `prefill/Aux/Cast` | 65 | 165.01 | 10725.93 |
| 7 | `prefill/GDN.projection/MatMulV3` | 60 | 175.60 | 10536.23 |
| 8 | `prefill/HC/_hc_combine_final_rowpair_kernel` | 80 | 121.63 | 9730.35 |
| 9 | `prefill/QSA.Indexer/QuantLightningIndexerV2` | 10 | 950.46 | 9504.56 |
| 10 | `prefill/Routed.GMM1/GroupedMatmul` | 40 | 230.24 | 9209.69 |
| 11 | `prefill/GDN/CausalConv1d` | 30 | 233.27 | 6998.08 |
| 12 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 6189.23 | 6189.23 |
| 13 | `prefill/QSA/_store_mxfp4_kv_kernel` | 10 | 617.11 | 6171.06 |
| 14 | `prefill/Routed.GMM2/GroupedMatmul` | 40 | 151.67 | 6066.91 |
| 15 | `prefill/QSA.projection/QuantBatchMatmulV3` | 30 | 201.21 | 6036.26 |
| 16 | `prefill/Router/MoeInitRoutingV3` | 40 | 150.66 | 6026.51 |
| 17 | `prefill/Router.finalize/MoeFinalizeRoutingV2` | 40 | 143.82 | 5752.65 |
| 18 | `prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 138.23 | 4147.00 |
| 19 | `prefill/Aux/UnionSparseGen` | 10 | 388.10 | 3880.99 |
| 20 | `prefill/QSA/_qsa_rmsnorm_mrope_kernel` | 20 | 193.38 | 3867.66 |
| 21 | `prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel` | 10 | 380.06 | 3800.62 |
| 22 | `prefill/GDN/fused_gdn_projection_prepare_kernel` | 30 | 114.87 | 3445.96 |
| 23 | `prefill/Router/MoeGatingTopK` | 40 | 75.55 | 3022.18 |
| 24 | `prefill/Routed.activation/SwiGlu` | 40 | 67.64 | 2705.76 |
| 25 | `prefill/QSA/_compress_qsa_groups_kernel` | 10 | 208.78 | 2087.84 |
| 26 | `prefill/PLE/_ple_conv_kernel` | 1 | 1833.66 | 1833.66 |
| 27 | `prefill/Shared.projection/QuantBatchMatmulV3` | 40 | 45.44 | 1817.58 |
| 28 | `prefill/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 43.91 | 1756.20 |
| 29 | `prefill/QSA.rotation/Cast` | 43 | 36.47 | 1568.32 |
| 30 | `prefill/Router/MatMulV3` | 40 | 32.73 | 1309.31 |
| 31 | `prefill/PLE/_lookup_quantized` | 1 | 1228.43 | 1228.43 |
| 32 | `draft1/HC/TextGatedResidual` | 3 | 389.49 | 1168.47 |
| 33 | `prefill/Shared.down/QuantBatchMatmulV3` | 40 | 25.37 | 1014.62 |
| 34 | `prefill/Routed.quant/DynamicMxQuant` | 40 | 25.05 | 1001.85 |
| 35 | `draft1/QSA.Indexer/QuantLightningIndexerV2` | 1 | 870.78 | 870.78 |
| 36 | `prefill/QSA/_store_qsa_key_position_rows_kernel` | 10 | 86.99 | 869.88 |
| 37 | `prefill/QSA/GenericBlockSparseAttentionMetadata` | 10 | 83.51 | 835.15 |
| 38 | `prefill/Aux/_broadcast_union_inputs_kernel` | 10 | 82.65 | 826.51 |
| 39 | `draft1/QSA.projection/MatMulV3` | 2 | 403.17 | 806.34 |
| 40 | `prefill/PLE/MatMulV3` | 1 | 800.56 | 800.56 |

</details>
