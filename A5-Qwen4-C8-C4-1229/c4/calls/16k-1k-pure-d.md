# `c4/16k-1k-pure-d` · 16K/1K 纯 D（Stable 窗口有效输出）

[返回 C4 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `1`）；KV 池容量 **`8,698,578` tokens**；采样峰值 KV 占用 `40.34%`；评分窗口 `stable`（计入 `384` 条）。全量逐事件原始归档（`calls.csv.gz`、`roofline.csv.gz`、`mapping.csv.gz`）保留在本地 `b02/results/`。

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **28.61%**；单步总耗时 `14325.05 µs` (`Bcal`) → `12942.74 µs` (`V1.5`, **1.11×**) → `12942.74 µs` (`F0-limit`, **1.11×**) → **`12942.74 µs` (`F3`, 占 F3 总核耗时 37.16%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 0.000 | 128 | 128 / 0 | 40.34% (8.70M) | 988.10 | 17.20 | 9,460.77 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 0.000 | 128 | 125.6 / 0 | 25.80% (8.70M) | 50.40 | 18.23 | 10,093.42 | +6.69% | 满足 SLO 与 KV 约束 |
| `V1.5` | 原负载仅开 Vector 1.5× | 0.000 | 128 | 125.4 / 0 | 25.80% (8.70M) | 45.82 | 16.57 | 11,077.53 | +17.09% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 0.000 | 128 | 125.1 / 0 | 25.80% (8.70M) | 35.33 | 12.78 | 14,293.17 | +51.08% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **0.000** | **128** | **125.1 / 0** | **25.80% (8.70M)** | **35.33** | **12.78** | **14,293.17** | **+51.08%** | **满足 SLO 与 KV 约束** |

> 注：未校准裸仿真 `Braw`（`ModelRunner` 代表形状对照）吞吐为 `1,653.66` TPS/卡（详见 [service.csv](../../data/service.csv)）。

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / MBU 与瓶颈明细（D 整步（verify + draft1 + draft2 + 异步提交））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | MBU% (Bcal → F0/F3) | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#2) | `verify/GDN` | `gdn_recoverssm_verify_chunked_kernel` | CV 融合 | 30.0 | 8465.24 | 5802.70 | 5802.70 (1.46×) | **5802.70** | — | 21.63% → 31.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=266.25µs/次 |
| **2** (#3) | `verify/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 5192.49 | 4679.59 | 4679.59 (1.11×) | **4679.59** | — | 5.80% → 6.44% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=19.00µs/次 |
| **3** (#5) | `verify/Routed.GMM1` | `GroupedMatmul` | Cube | 40.0 | 2387.40 | 2387.40 | 3154.86 (0.76×) | **3154.86** | 16.64% → 12.59% | 112.32% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=78.87µs |
| **4** (#4) | `commit/GDN.state` | `gdn_recoverssm_state_commit_kernel` | Vector | 3.0 | 3297.69 | 2493.63 | 2493.63 (1.32×) | **2493.63** | — | 55.53% → 73.43% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=804.06µs/次 |
| **5** (#6) | `verify/Routed.GMM2` | `GroupedMatmul` | Cube | 40.0 | 1469.86 | 1469.86 | 1669.48 (0.88×) | **1669.48** | 13.51% → 11.90% | 96.54% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=41.74µs |
| **6** (#1) | `verify/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 8760.26 | 8760.26 | 1253.40 (6.99×) | **1253.40** | 0.85% → 5.94% | 11.26% → 78.72% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=125.34µs |
| **7** (#8) | `verify/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 1081.10 | 1019.56 | 1019.56 (1.06×) | **1019.56** | — | 3.19% → 3.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.62µs/次 |
| **8** (#9) | `verify/Logits` | `MatMulV3` | Cube | 1.0 | 1018.54 | 1018.54 | 951.69 (1.07×) | **951.69** | 88.77% → 95.00% | 27.00% → 28.89% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=951.69µs |
| **9** (#15) | `verify/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 835.19 | 835.19 | 835.19 (1.00×) | **835.19** | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.02µs/次 |
| **10** (#13) | `verify/GDN` | `CausalConv1d` | Vector | 30.0 | 877.21 | 738.23 | 738.23 (1.19×) | **738.23** | — | 22.88% → 27.19% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=13.90µs/次 |
| **11** (#12) | `verify/QSA.projection` | `MatMulV3` | Cube | 40.0 | 880.58 | 880.58 | 706.41 (1.25×) | **706.41** | 76.21% → 95.00% | 7.58% → 9.45% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=17.66µs |
| **12** (#14) | `verify/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 858.87 | 858.87 | 705.59 (1.22×) | **705.59** | 78.05% → 95.00% | 28.75% → 35.00% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=23.52µs |
| **13** (#10) | `verify/GDN.projection` | `MatMulV3` | Cube / CV 融合 | 60.0 | 1001.43 | 1001.43 | 486.06 (2.06×) | **486.06** | 45.37% → 93.48% | 15.93% → 32.81% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=3.13µs |
| **14** (#22) | `verify/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 348.76 | 348.76 | 348.76 (1.00×) | **348.76** | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=31.52µs/次 |
| **15** (#17) | `verify/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 386.42 | 332.51 | 332.51 (1.16×) | **332.51** | — | 33.36% → 38.77% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.04µs/次 |
| **16** (#18) | `verify/Router` | `MoeGatingTopK` | Vector | 40.0 | 382.83 | 318.77 | 318.77 (1.20×) | **318.77** | — | 1.93% → 2.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.80µs/次 |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 38550.84 | 11511.85 | 174.20 | 379.54 | 50268.02 | 1.00× |
| `V1.5` | 34370.81 | 11115.02 | 174.05 | 379.54 | 45691.33 | 1.10× |
| `F0-limit` | 25496.42 | 9337.07 | 12.99 | 379.54 | 35200.03 | 1.43× |
| **`F3`** | **25496.42** | **9337.07** | **12.99** | **510.24** | **35330.73** | **1.42×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | MBU% (Bcal → F0/F3) | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `draft1/Logits` | `MatMulV3` | Cube | 1.0 | 349.01 | 317.23 | 317.23 | 86.35% → 95.00% | 70.44% → 77.50% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=317.23µs |
| 18 | `draft2/Logits` | `MatMulV3` | Cube | 1.0 | 353.08 | 317.23 | 317.23 | 85.35% → 95.00% | 69.63% → 77.50% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=317.23µs |
| 19 | `verify/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 307.25 | 307.25 | 307.25 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.52µs/次 |
| 20 | `verify/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 1082.21 | 299.08 | 299.08 | 0.89% → 3.21% | 23.49% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=29.91µs |
| 21 | `verify/QSA.rotation` | `Cast` | Vector | 80.0 | 309.86 | 293.22 | 293.22 | — | 31.16% → 32.93% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.62µs/次 |
| 22 | `verify/Routed.activation` | `SwiGlu` | Vector | 40.0 | 323.83 | 275.97 | 275.97 | — | 26.50% → 31.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.59µs/次 |
| 23 | `verify/QSA.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 428.55 | 267.05 | 267.05 | 59.20% → 95.00% | 22.21% → 35.64% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=8.90µs |
| 24 | `verify/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 20.0 | 264.95 | 264.95 | 264.95 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.74µs/次 |
| 25 | `verify/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 259.34 | 259.34 | 259.34 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.04µs/次 |
| 26 | `verify/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 250.38 | 250.38 | 250.38 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.55µs/次 |
| 27 | `verify/QSA.rope` | `split_qkv_rmsnorm_mrope_kernel` | Vector | 10.0 | 229.17 | 229.17 | 229.17 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=19.76µs/次 |
| 28 | `verify/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 237.48 | 220.46 | 220.46 | — | 9.13% → 9.83% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.28µs/次 |
| 29 | `verify/Router.prequant` | `DynamicMxQuant` | Vector | 40.0 | 232.08 | 214.08 | 214.08 | — | 7.80% → 8.46% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.35µs/次 |
| 30 | `verify/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 219.03 | 206.71 | 206.71 | — | 5.74% → 6.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.92µs/次 |
| 31 | `verify/Routed.quant` | `DynamicMxQuant` | Vector | 40.0 | 205.45 | 195.47 | 195.47 | — | 17.62% → 18.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.75µs/次 |
| 32 | `verify/QSA` | `_prepare_qsa_gbsa_rows_kernel` | Vector | 10.0 | 186.72 | 186.72 | 186.72 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.31µs/次 |
| 33 | `verify/QSA` | `_compress_qsa_groups_kernel` | Vector | 10.0 | 173.16 | 173.16 | 173.16 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.40µs/次 |
| 34 | `verify/QSA.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 181.43 | 168.57 | 168.57 | — | 11.95% → 12.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.29µs/次 |
| 35 | `verify/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 174.82 | 168.41 | 168.41 | — | 9.30% → 9.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.64µs/次 |
| 36 | `verify/GDN.verify_init` | `ZerosLike` | Vector | 30.0 | 174.45 | 167.35 | 167.35 | — | 24.60% → 25.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.71µs/次 |
| 37 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 184.06 | 164.96 | 164.96 | — | 6.05% → 6.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=19.10µs/次 |
| 38 | `verify/PLE` | `_ple_conv_spec_writeback_kernel` | Vector | 1.0 | 149.10 | 149.10 | 149.10 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 39 | `verify/Sampling` | `_resample_kernel` | Vector | 1.0 | 187.06 | 127.40 | 127.40 | — | 23.24% → 34.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=178.99µs/次 |
| 40 | `commit/GDN.state` | `compact_dma_kernel` | Vector | 3.0 | 126.29 | 126.29 | 126.29 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 41 | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 914.22 | 125.34 | 125.34 | 0.81% → 5.94% | 10.79% → 78.72% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=125.34µs |
| 42 | `verify/PLE` | `_ple_conv_spec_kernel` | Vector | 1.0 | 116.29 | 116.29 | 116.29 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=40.98µs/次 |
| 43 | `verify/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 10.0 | 88.28 | 88.28 | 88.28 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.17µs/次 |
| 44 | `draft2/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 85.13 | 85.13 | 85.13 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 45 | `verify/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 83.32 | 83.32 | 83.32 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 46 | `verify/Sampling` | `_compute_local_logits_stats_kernel` | Vector | 1.0 | 114.33 | 82.20 | 82.20 | — | 0.06% → 0.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=96.40µs/次 |
| 47 | `draft1/Routed.GMM1` | `GroupedMatmul` | Cube | 1.0 | 65.55 | 78.87 | 78.87 | 15.15% → 12.59% | 102.28% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=78.87µs |
| 48 | `verify/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 310.96 | 78.40 | 78.40 | 23.95% → 95.00% | 11.00% → 43.62% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=1.96µs |
| 49 | `draft2/Routed.GMM1` | `GroupedMatmul` | Cube | 1.0 | 47.72 | 77.15 | 77.15 | 20.81% → 12.87% | 137.41% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=77.15µs |
| 50 | `verify/PLE` | `_lookup_quantized` | Vector | 1.0 | 73.85 | 71.51 | 71.51 | — | 0.73% → 0.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.03µs/次 |
| 51 | `verify/Router.cast` | `Cast` | Vector | 40.0 | 71.45 | 69.29 | 69.29 | — | 0.23% → 0.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.16µs/次 |
| 52 | `verify/Aux` | `Cast` | Vector | 45.0 | 70.83 | 68.06 | 68.06 | — | 0.04% → 0.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.19µs/次 |
| 53 | `verify/QSA.Indexer` | `_store_indexer_keys` | Vector | 10.0 | 67.24 | 67.24 | 67.24 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.77µs/次 |
| 54 | `verify/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 10.0 | 62.67 | 62.67 | 62.67 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.43µs/次 |
| 55 | `verify/QSA.gate` | `Sigmoid` | Vector | 10.0 | 64.28 | 59.26 | 59.26 | — | 22.25% → 24.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.51µs/次 |
| 56 | `verify/Aux` | `Sub` | Vector | 30.0 | 58.64 | 57.79 | 57.79 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.09µs/次 |
| 57 | `verify/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 55.78 | 55.78 | 55.78 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 58 | `verify/QSA.query.quant` | `DynamicMxQuant` | Vector | 10.0 | 57.49 | 54.34 | 54.34 | — | 15.75% → 16.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.94µs/次 |
| 59 | `verify/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 10.0 | 56.56 | 53.51 | 53.51 | — | 2.00% → 2.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.92µs/次 |
| 60 | `draft1/Aux` | `TensorMove` | Vector | 5.0 | 45.95 | 52.59 | 52.59 | — | 77.44% → 67.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 61 | `verify/Sampling` | `_probabilistic_rejection_kernel` | Vector | 1.0 | 10.32 | 51.02 | 51.02 | — | 420.00% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=51.02µs |
| 62 | `verify/QSA.rotation` | `TensorMove` | Vector | 10.0 | 47.89 | 47.89 | 47.89 | — | 29.87% → 29.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 63 | `draft2/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 46.62 | 46.62 | 46.62 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 64 | `verify/QSA.gate` | `Mul` | Vector | 10.0 | 50.43 | 43.46 | 43.46 | — | 42.55% → 49.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.09µs/次 |
| 65 | `draft2/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 366.54 | 42.96 | 42.96 | 0.68% → 5.78% | 9.00% → 76.76% | Vector 1.5× 提速上限受限（向量流水线 1.5× 主导）；v/1.5=42.96µs |
| 66 | `draft2/Aux` | `SearchSorted` | AI_CPU | 1.0 | 42.73 | 42.73 | 42.73 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 67 | `draft1/Aux` | `NotEqual` | Vector | 1.0 | 30.90 | 42.51 | 42.51 | — | 116.96% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 68 | `draft1/Sampling` | `MaskedFill` | Vector | 1.0 | 27.37 | 42.51 | 42.51 | — | 132.04% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 69 | `draft2/Aux` | `NotEqual` | Vector | 1.0 | 30.96 | 42.51 | 42.51 | — | 116.73% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 70 | `draft2/Sampling` | `MaskedFill` | Vector | 1.0 | 27.20 | 42.51 | 42.51 | — | 132.87% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 71 | `verify/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 42.07 | 42.07 | 42.07 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=25.99µs/次 |
| 72 | `draft1/Routed.GMM2` | `GroupedMatmul` | Cube | 1.0 | 40.10 | 41.74 | 41.74 | 12.38% → 11.90% | 88.47% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=41.74µs |
| 73 | `draft2/Aux` | `TensorMove` | Vector | 3.0 | 35.13 | 40.73 | 40.73 | — | 85.01% → 73.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 74 | `draft2/Routed.GMM2` | `GroupedMatmul` | Cube | 1.0 | 31.89 | 39.34 | 39.34 | 15.57% → 12.62% | 104.86% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=39.34µs |
| 75 | `verify/Router` | `MatMulV3` | Cube | 40.0 | 286.74 | 39.24 | 39.24 | 13.00% → 95.00% | 9.56% → 69.86% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 76 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 50.66 | 39.24 | 39.24 | 73.60% → 95.00% | 14.59% → 18.83% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=19.62µs |
| 77 | `verify/PLE` | `MatMulV3` | Cube | 1.0 | 46.75 | 39.24 | 39.24 | 79.74% → 95.00% | 24.99% → 29.77% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=39.24µs |
| 78 | `verify/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 213.65 | 39.20 | 39.20 | 17.43% → 95.00% | 12.16% → 66.29% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 79 | `verify/Aux` | `SearchSorted` | AI_CPU | 1.0 | 38.99 | 38.99 | 38.99 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 80 | `draft1/Aux` | `Mul` | Vector | 8.0 | 37.50 | 35.55 | 35.55 | — | 9.89% → 10.44% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.73µs/次 |
| 81 | `draft1/QSA` | `_store_mxfp4_kv_kernel` | Vector | 1.0 | 35.05 | 35.05 | 35.05 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=31.55µs/次 |
| 82 | `draft2/Aux` | `Mul` | Vector | 10.0 | 36.53 | 34.57 | 34.57 | — | 3.39% → 3.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.59µs/次 |
| 83 | `draft2/Aux` | `Cast` | Vector | 27.0 | 35.40 | 34.40 | 34.40 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.11µs/次 |
| 84 | `draft1/Sampling` | `ArgMaxV2` | Vector | 1.0 | 46.82 | 32.48 | 32.48 | — | 30.88% → 44.51% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=43.01µs/次 |
| 85 | `draft2/Sampling` | `ArgMaxV2` | Vector | 1.0 | 46.77 | 32.47 | 32.47 | — | 30.90% → 44.52% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=42.91µs/次 |
| 86 | `verify/Aux` | `GatherV2` | Vector | 13.0 | 33.14 | 31.10 | 31.10 | — | 2.41% → 2.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 87 | `verify/Aux` | `Minimum` | Vector | 15.0 | 32.06 | 31.04 | 31.04 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 88 | `draft2/Aux` | `Add` | Vector | 16.0 | 32.22 | 30.63 | 30.63 | — | 3.82% → 4.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.30µs/次 |
| 89 | `draft1/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 1.0 | 107.82 | 29.91 | 29.91 | 0.89% → 3.21% | 23.58% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=29.91µs |
| 90 | `verify/Aux` | `ClipByValueV2` | Vector | 14.0 | 29.07 | 27.73 | 27.73 | — | 0.07% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.29µs/次 |
| 91 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 43.02 | 26.70 | 26.70 | 58.97% → 95.00% | 22.12% → 35.64% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=8.90µs |
| 92 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 27.14 | 25.34 | 25.34 | — | 3.17% → 3.40% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.41µs/次 |
| 93 | `verify/Aux` | `Index` | Vector | 7.0 | 24.75 | 23.83 | 23.83 | — | 2.92% → 3.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.40µs/次 |
| 94 | `verify/Aux` | `Fill` | Vector | 16.0 | 23.93 | 23.19 | 23.19 | — | 0.13% → 0.13% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 95 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 2.0 | 22.44 | 22.44 | 22.44 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.87µs/次 |
| 96 | `draft1/Aux` | `Add` | Vector | 8.0 | 24.34 | 22.18 | 22.18 | — | 14.51% → 15.92% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.81µs/次 |
| 97 | `verify/Aux` | `Add` | Vector | 12.0 | 22.77 | 22.07 | 22.07 | — | 0.33% → 0.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 98 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 24.69 | 21.86 | 21.86 | — | 21.05% → 23.77% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.12µs/次 |
| 99 | `draft2/HC` | `_hc_combine_final_norm_segmented_kernel` | Vector | 2.0 | 21.79 | 21.79 | 21.79 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.97µs/次 |
| 100 | `draft2/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 21.65 | 21.65 | 21.65 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.71µs/次 |
| 101 | `draft2/HC` | `_hc_gate_mix_kernel` | Vector | 3.0 | 21.02 | 21.02 | 21.02 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.40µs/次 |
| 102 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 20.04 | 20.04 | 20.04 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.92µs/次 |
| 103 | `draft1/Aux` | `Index` | Vector | 4.0 | 20.65 | 19.82 | 19.82 | — | 5.89% → 6.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.62µs/次 |
| 104 | `draft2/Aux` | `Sub` | Vector | 12.0 | 20.27 | 19.56 | 19.56 | — | 0.52% → 0.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 105 | `draft1/QSA` | `_prepare_qsa_gbsa_rows_kernel` | Vector | 1.0 | 18.81 | 18.81 | 18.81 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.35µs/次 |
| 106 | `draft2/Aux` | `RmsNorm` | Vector | 4.0 | 20.27 | 18.74 | 18.74 | — | 8.56% → 9.26% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.15µs/次 |
| 107 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 19.76 | 18.38 | 18.38 | — | 10.97% → 11.80% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.38µs/次 |
| 108 | `draft2/Aux` | `GatherV2` | Vector | 10.0 | 20.30 | 18.34 | 18.34 | — | 1.20% → 1.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.59µs/次 |
| 109 | `draft2/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 18.19 | 18.15 | 18.15 | — | 1.58% → 1.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.11µs/次 |
| 110 | `draft2/Aux` | `Fill` | Vector | 13.0 | 18.37 | 17.76 | 17.76 | — | 0.16% → 0.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.14µs/次 |
| 111 | `draft2/Aux` | `ClipByValueV2` | Vector | 10.0 | 18.30 | 17.33 | 17.33 | — | 0.02% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.29µs/次 |
| 112 | `draft2/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 18.05 | 17.03 | 17.03 | — | 4.00% → 4.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.02µs/次 |
| 113 | `verify/Shared.gate` | `MatMulV3` | Cube | 40.0 | 163.44 | 16.88 | 16.88 | 1.43% → 13.80% | 8.78% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.42µs |
| 114 | `verify/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 19.70 | 16.72 | 16.72 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.91µs/次 |
| 115 | `draft1/QSA` | `_compress_qsa_groups_kernel` | Vector | 1.0 | 16.70 | 16.70 | 16.70 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.42µs/次 |
| 116 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 15.72 | 15.72 | 15.72 | — | 14.08% → 14.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 117 | `draft2/Aux` | `ConcatD` | Vector | 4.0 | 15.64 | 15.64 | 15.64 | — | 4.72% → 4.72% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 118 | `verify/Aux` | `FloorDiv` | Vector | 9.0 | 17.78 | 15.59 | 15.59 | — | 0.05% → 0.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.73µs/次 |
| 119 | `draft2/QSA` | `_store_mxfp4_kv_kernel` | Vector | 1.0 | 15.40 | 15.40 | 15.40 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.08µs/次 |
| 120 | `draft2/QSA.projection` | `MatMulV3` | Cube / CV 融合 | 3.0 | 36.56 | 14.78 | 14.78 | 37.39% → 92.48% | 17.65% → 43.65% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=4.80µs |
| 121 | `draft2/Aux` | `Index` | Vector | 5.0 | 15.63 | 14.35 | 14.35 | — | 0.07% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.77µs/次 |
| 122 | `verify/Aux` | `TensorMove` | Vector | 3.0 | 13.92 | 13.92 | 13.92 | — | 30.83% → 30.83% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 123 | `draft1/Aux` | `Slice` | Vector | 3.0 | 13.79 | 13.79 | 13.79 | — | 22.04% → 22.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 124 | `draft2/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 2.0 | 13.77 | 13.77 | 13.77 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.31µs/次 |
| 125 | `verify/Aux` | `SelectV2` | Vector | 8.0 | 14.16 | 13.61 | 13.61 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 126 | `draft2/QSA` | `_prepare_qsa_gbsa_rows_kernel` | Vector | 1.0 | 13.41 | 13.41 | 13.41 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.08µs/次 |
| 127 | `verify/Aux` | `GreaterEqual` | Vector | 9.0 | 13.88 | 13.12 | 13.12 | — | 0.05% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.25µs/次 |
| 128 | `draft2/Aux` | `FloorDiv` | Vector | 8.0 | 14.90 | 13.00 | 13.00 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.71µs/次 |
| 129 | `verify/Aux` | `BroadcastTo` | Vector | 5.0 | 12.86 | 12.81 | 12.81 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.03µs/次 |
| 130 | `verify/Sampling` | `_categorical_finalize_kernel` | Vector | 1.0 | 15.66 | 12.69 | 12.69 | — | 0.73% → 0.90% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.92µs/次 |
| 131 | `verify/Aux` | `Range` | Vector | 7.0 | 12.96 | 12.38 | 12.38 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.25µs/次 |
| 132 | `draft2/Aux` | `Slice` | Vector | 3.0 | 12.36 | 12.36 | 12.36 | — | 8.20% → 8.20% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 133 | `verify/Aux` | `LogicalAnd` | Vector | 10.0 | 12.33 | 12.16 | 12.16 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.05µs/次 |
| 134 | `draft2/Aux` | `LogicalAnd` | Vector | 10.0 | 12.10 | 11.91 | 11.91 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 135 | `draft2/Aux` | `SelectV2` | Vector | 7.0 | 12.35 | 11.89 | 11.89 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 136 | `verify/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 12.20 | 11.86 | 11.86 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.02µs/次 |
| 137 | `verify/Aux` | `Slice` | Vector | 4.0 | 11.61 | 11.61 | 11.61 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 138 | `draft2/HC` | `_hc_down_silu_inject_kernel` | Vector | 2.0 | 11.44 | 11.44 | 11.44 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.74µs/次 |
| 139 | `verify/Sampling` | `_post_update_kernel` | Vector | 1.0 | 11.32 | 11.32 | 11.32 | — | 12.64% → 12.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 140 | `draft2/Aux` | `GreaterEqual` | Vector | 8.0 | 11.63 | 11.00 | 11.00 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 141 | `draft2/Aux` | `_token_request_mapping_kernel` | Vector | 2.0 | 10.63 | 10.63 | 10.63 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.65µs/次 |
| 142 | `draft2/Aux` | `AxpyV2` | Vector | 2.0 | 10.42 | 10.29 | 10.29 | — | 2.68% → 2.71% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.19µs/次 |
| 143 | `verify/Aux` | `Less` | Vector | 6.0 | 10.81 | 10.26 | 10.26 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.28µs/次 |
| 144 | `draft2/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 1.0 | 108.24 | 10.07 | 10.07 | 0.30% → 3.18% | 7.91% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=10.07µs |
| 145 | `verify/Aux` | `AxpyV2` | Vector | 2.0 | 10.19 | 10.06 | 10.06 | — | 2.73% → 2.77% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 146 | `draft2/Aux` | `Less` | Vector | 6.0 | 10.55 | 10.03 | 10.03 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 147 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 9.74 | 9.58 | 9.58 | — | 0.23% → 0.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 148 | `draft2/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 30.68 | 9.00 | 9.00 | 27.57% → 93.95% | 24.90% → 84.86% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=3.00µs |
| 149 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 8.97 | 8.97 | 8.97 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.31µs/次 |
| 150 | `verify/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 8.94 | 8.94 | 8.94 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.43µs/次 |
| 151 | `draft2/QSA` | `_compress_qsa_groups_kernel` | Vector | 1.0 | 8.47 | 8.47 | 8.47 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.88µs/次 |
| 152 | `verify/Aux` | `_token_request_mapping_kernel` | Vector | 2.0 | 10.88 | 8.46 | 8.46 | — | 0.14% → 0.18% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.63µs/次 |
| 153 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 9.70 | 8.34 | 8.34 | — | 33.23% → 38.67% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.09µs/次 |
| 154 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 9.83 | 8.18 | 8.18 | — | 1.88% → 2.25% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.94µs/次 |
| 155 | `draft1/Aux` | `Sub` | Vector | 3.0 | 8.49 | 8.08 | 8.08 | — | 3.56% → 3.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 156 | `draft2/Aux` | `_prepare_decode_inputs_kernel` | Vector | 1.0 | 8.04 | 8.04 | 8.04 | — | 0.28% → 0.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 157 | `draft2/Aux` | `_grouped_gemma_rmsnorm_kernel` | Vector | 1.0 | 7.45 | 7.45 | 7.45 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.53µs/次 |
| 158 | `draft2/Aux` | `Range` | Vector | 4.0 | 7.57 | 7.23 | 7.23 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.26µs/次 |
| 159 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 7.21 | 7.21 | 7.21 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.37µs/次 |
| 160 | `draft1/Routed.activation` | `SwiGlu` | Vector | 1.0 | 8.14 | 6.98 | 6.98 | — | 26.35% → 30.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.49µs/次 |
| 161 | `draft1/Aux` | `Cast` | Vector | 4.0 | 7.32 | 6.91 | 6.91 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.31µs/次 |
| 162 | `verify/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 6.77 | 6.77 | 6.77 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 163 | `draft2/Router` | `MoeGatingTopK` | Vector | 1.0 | 7.31 | 6.68 | 6.68 | — | 0.84% → 0.92% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.89µs/次 |
| 164 | `draft1/QSA.Indexer` | `_store_indexer_keys` | Vector | 1.0 | 6.66 | 6.66 | 6.66 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.84µs/次 |
| 165 | `verify/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 6.85 | 6.64 | 6.64 | — | 0.12% → 0.12% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.62µs/次 |
| 166 | `commit/GDN.state` | `gdn_recoverssm_plan_kernel` | Vector | 3.0 | 6.51 | 6.51 | 6.51 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.37µs/次 |
| 167 | `verify/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 6.67 | 6.36 | 6.36 | — | 0.23% → 0.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.93µs/次 |
| 168 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 6.17 | 6.17 | 6.17 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.57µs/次 |
| 169 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 6.53 | 6.05 | 6.05 | — | 21.90% → 23.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.44µs/次 |
| 170 | `verify/Aux` | `Tile` | Vector | 1.0 | 6.41 | 5.99 | 5.99 | — | 27.88% → 29.84% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.26µs/次 |
| 171 | `draft2/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 5.97 | 5.97 | 5.97 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.48µs/次 |
| 172 | `draft2/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 6.40 | 5.89 | 5.89 | — | 16.78% → 18.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.53µs/次 |
| 173 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 5.85 | 5.80 | 5.80 | — | 12.25% → 12.34% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 174 | `draft2/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 5.74 | 5.74 | 5.74 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 175 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 5.74 | 5.74 | 5.74 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 176 | `verify/Aux` | `ViewCopy` | Vector | 2.0 | 5.89 | 5.58 | 5.58 | — | 0.27% → 0.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.47µs/次 |
| 177 | `draft2/Aux` | `ViewCopy` | Vector | 2.0 | 5.83 | 5.54 | 5.54 | — | 0.27% → 0.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.42µs/次 |
| 178 | `verify/Aux` | `FloorMod` | Vector | 3.0 | 6.54 | 5.50 | 5.50 | — | 0.06% → 0.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.04µs/次 |
| 179 | `draft2/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 5.44 | 5.44 | 5.44 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.76µs/次 |
| 180 | `draft1/QSA.Indexer.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.77 | 5.40 | 5.40 | — | 1.96% → 2.10% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.14µs/次 |
| 181 | `verify/Aux` | `Mul` | Vector | 3.0 | 5.71 | 5.38 | 5.38 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 182 | `draft1/Router.prequant` | `DynamicMxQuant` | Vector | 1.0 | 5.85 | 5.35 | 5.35 | — | 7.74% → 8.45% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.48µs/次 |
| 183 | `draft2/Aux` | `FloorMod` | Vector | 3.0 | 6.22 | 5.28 | 5.28 | — | 0.02% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.94µs/次 |
| 184 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 5.54 | 5.25 | 5.25 | — | 5.67% → 5.99% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.88µs/次 |
| 185 | `draft2/Router.prequant` | `DynamicMxQuant` | Vector | 1.0 | 5.58 | 5.24 | 5.24 | — | 2.71% → 2.88% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.02µs/次 |
| 186 | `draft2/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.45 | 5.22 | 5.22 | — | 3.32% → 3.46% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.67µs/次 |
| 187 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.63 | 5.22 | 5.22 | — | 9.63% → 10.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.22µs/次 |
| 188 | `draft1/QSA.query.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.46 | 5.15 | 5.15 | — | 16.57% → 17.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.94µs/次 |
| 189 | `draft2/Aux` | `DynamicMxQuant` | Vector | 1.0 | 5.58 | 5.13 | 5.13 | — | 0.68% → 0.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.36µs/次 |
| 190 | `verify/Aux` | `ZerosLike` | Vector | 1.0 | 5.31 | 5.12 | 5.12 | — | 13.46% → 13.98% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.59µs/次 |
| 191 | `draft2/HC` | `MatMulV3.8192` | Cube | 3.0 | 19.54 | 5.10 | 5.10 | 19.08% → 73.08% | 22.19% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1.70µs |
| 192 | `draft2/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 5.29 | 5.09 | 5.09 | — | 1.98% → 2.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.62µs/次 |
| 193 | `draft2/QSA.query.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.35 | 5.02 | 5.02 | — | 5.64% → 6.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.99µs/次 |
| 194 | `draft2/Routed.activation` | `SwiGlu` | Vector | 1.0 | 5.68 | 5.00 | 5.00 | — | 12.58% → 14.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.06µs/次 |
| 195 | `draft2/QSA.Indexer` | `_store_indexer_keys` | Vector | 1.0 | 4.99 | 4.99 | 4.99 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.61µs/次 |
| 196 | `verify/Aux` | `Greater` | Vector | 2.0 | 5.24 | 4.97 | 4.97 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.40µs/次 |
| 197 | `verify/Aux` | `Cumsum` | Vector | 1.0 | 5.86 | 4.97 | 4.97 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.68µs/次 |
| 198 | `draft2/QSA.gate` | `Sigmoid` | Vector | 1.0 | 5.09 | 4.90 | 4.90 | — | 9.36% → 9.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.59µs/次 |
| 199 | `verify/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 5.26 | 4.89 | 4.89 | — | 28.03% → 30.19% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.13µs/次 |
| 200 | `draft1/QSA.rotation` | `TensorMove` | Vector | 1.0 | 4.89 | 4.89 | 4.89 | — | 29.27% → 29.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 201 | `draft2/Aux` | `Greater` | Vector | 2.0 | 5.10 | 4.84 | 4.84 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.39µs/次 |
| 202 | `draft1/Routed.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.03 | 4.78 | 4.78 | — | 18.00% → 18.92% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.73µs/次 |
| 203 | `draft2/Aux` | `Cumsum` | Vector | 1.0 | 5.59 | 4.63 | 4.63 | — | 0.00% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.86µs/次 |
| 204 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 5.14 | 4.43 | 4.43 | — | 41.72% → 48.49% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.15µs/次 |
| 205 | `draft2/Routed.quant` | `DynamicMxQuant` | Vector | 1.0 | 4.39 | 4.27 | 4.27 | — | 6.88% → 7.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 206 | `verify/Sampling` | `_gather_draft_sampled_kernel` | Vector | 1.0 | 5.02 | 4.16 | 4.16 | — | 0.06% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.58µs/次 |
| 207 | `draft2/HC` | `_hc_silu_kernel` | Vector | 1.0 | 4.08 | 4.08 | 4.08 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.93µs/次 |
| 208 | `verify/Aux` | `_expand_idx_mapping_kernel` | Vector | 1.0 | 4.39 | 4.08 | 4.08 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.92µs/次 |
| 209 | `draft2/QSA.rotation` | `TensorMove` | Vector | 1.0 | 4.04 | 4.04 | 4.04 | — | 11.81% → 11.81% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 210 | `draft1/Aux` | `ViewCopy` | Vector | 1.0 | 4.26 | 4.04 | 4.04 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.66µs/次 |
| 211 | `verify/Aux` | `Transpose` | Vector | 1.0 | 4.45 | 3.95 | 3.95 | — | 0.67% → 0.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.52µs/次 |
| 212 | `draft2/Sampling` | `_update_draft_inputs_kernel` | Vector | 1.0 | 3.95 | 3.95 | 3.95 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 213 | `verify/Aux` | `ReduceSum` | Vector | 1.0 | 4.09 | 3.89 | 3.89 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.60µs/次 |
| 214 | `draft2/Aux` | `Minimum` | Vector | 2.0 | 3.71 | 3.60 | 3.60 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.16µs/次 |
| 215 | `draft2/HC` | `MatMulV3.272` | CV 融合 | 2.0 | 24.65 | 3.54 | 3.54 | 10.72% → 74.53% | 12.22% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1.77µs |
| 216 | `draft2/QSA.gate` | `Mul` | Vector | 1.0 | 3.91 | 3.51 | 3.51 | — | 18.28% → 20.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.20µs/次 |
| 217 | `draft2/Aux` | `IndexPutV2` | Vector | 1.0 | 3.97 | 3.45 | 3.45 | — | 0.04% → 0.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.57µs/次 |
| 218 | `draft1/Aux` | `Fill` | Vector | 2.0 | 2.85 | 2.81 | 2.81 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.07µs/次 |
| 219 | `verify/Aux` | `NotEqual` | Vector | 1.0 | 2.94 | 2.79 | 2.79 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.44µs/次 |
| 220 | `draft2/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.67 | 2.67 | 2.67 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.37µs/次 |
| 221 | `verify/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.71 | 2.59 | 2.59 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.37µs/次 |
| 222 | `draft2/Aux` | `MaskedFill` | Vector | 1.0 | 2.50 | 2.43 | 2.43 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.21µs/次 |
| 223 | `verify/Aux` | `MaskedFill` | Vector | 1.0 | 2.48 | 2.41 | 2.41 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.22µs/次 |
| 224 | `verify/Aux` | `Equal` | Vector | 1.0 | 2.36 | 2.24 | 2.24 | — | 0.03% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.35µs/次 |
| 225 | `draft2/Aux` | `Equal` | Vector | 1.0 | 2.34 | 2.23 | 2.23 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.32µs/次 |
| 226 | `draft1/Aux` | `Minimum` | Vector | 1.0 | 2.26 | 2.18 | 2.18 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 227 | `draft1/Aux` | `BroadcastTo` | Vector | 1.0 | 2.15 | 2.10 | 2.10 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 228 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 8.09 | 1.96 | 1.96 | 23.01% → 95.00% | 10.56% → 43.62% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=1.96µs |
| 229 | `draft2/Aux` | `BroadcastTo` | Vector | 1.0 | 1.97 | 1.92 | 1.92 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.16µs/次 |
| 230 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 1.95 | 1.89 | 1.89 | — | 0.22% → 0.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 231 | `draft2/Router.cast` | `Cast` | Vector | 1.0 | 1.85 | 1.78 | 1.78 | — | 0.08% → 0.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.21µs/次 |
| 232 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 7.51 | 0.98 | 0.98 | 12.41% → 95.00% | 9.13% → 69.86% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 233 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 5.34 | 0.98 | 0.98 | 17.42% → 95.00% | 12.16% → 66.29% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 234 | `draft2/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 6.30 | 0.72 | 0.72 | 9.86% → 86.09% | 9.73% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.72µs |
| 235 | `draft2/Router` | `MatMulV3` | Cube | 1.0 | 5.08 | 0.46 | 0.46 | 6.12% → 68.16% | 7.63% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.46µs |
| 236 | `draft2/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 4.44 | 0.45 | 0.45 | 6.99% → 69.33% | 8.57% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.45µs |
| 237 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 4.17 | 0.42 | 0.42 | 1.40% → 13.80% | 8.60% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.42µs |
| 238 | `draft2/Shared.gate` | `MatMulV3` | Cube | 1.0 | 3.82 | 0.14 | 0.14 | 0.51% → 13.73% | 3.15% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.14µs |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 384 | 128 | 128 | 41 | 100.00% | 0 |

<details><summary>代表步 0（实测 observed · T=384 / T2=128 / 活跃=128）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `verify/QSA/GenericBlockSparseAttention` | 10 | 891.27 | 8912.70 |
| 2 | `verify/GDN/gdn_recoverssm_verify_chunked_kernel` | 30 | 281.99 | 8459.65 |
| 3 | `verify/HC/TextGatedResidual` | 81 | 64.11 | 5193.11 |
| 4 | `commit/GDN.state/gdn_recoverssm_state_commit_kernel` | 3 | 1093.40 | 3280.19 |
| 5 | `verify/Routed.GMM1/GroupedMatmul` | 40 | 60.34 | 2413.71 |
| 6 | `verify/Routed.GMM2/GroupedMatmul` | 40 | 37.13 | 1485.28 |
| 7 | `verify/Router/MoeInitRoutingV3` | 40 | 26.94 | 1077.62 |
| 8 | `verify/QSA.Indexer/QuantLightningIndexerV2` | 10 | 103.99 | 1039.90 |
| 9 | `verify/Logits/MatMulV3` | 1 | 1018.85 | 1018.85 |
| 10 | `verify/GDN.projection/MatMulV3` | 60 | 16.64 | 998.25 |
| 11 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 917.11 | 917.11 |
| 12 | `verify/QSA.projection/MatMulV3` | 40 | 22.05 | 881.83 |
| 13 | `verify/GDN/CausalConv1d` | 30 | 29.34 | 880.18 |
| 14 | `verify/GDN.projection/QuantBatchMatmulV3` | 30 | 28.71 | 861.38 |
| 15 | `verify/HC/_hc_combine_final_rowpair_kernel` | 80 | 10.39 | 831.44 |
| 16 | `verify/QSA.projection/QuantBatchMatmulV3` | 30 | 14.27 | 428.03 |
| 17 | `verify/Router.finalize/MoeFinalizeRoutingV2` | 40 | 9.70 | 388.11 |
| 18 | `verify/Router/MoeGatingTopK` | 40 | 9.63 | 385.11 |
| 19 | `draft2/QSA/GenericBlockSparseAttention` | 1 | 370.70 | 370.70 |
| 20 | `draft2/Logits/MatMulV3` | 1 | 354.64 | 354.64 |
| 21 | `draft1/Logits/MatMulV3` | 1 | 350.03 | 350.03 |
| 22 | `verify/QSA/_store_mxfp4_kv_kernel` | 10 | 34.91 | 349.13 |
| 23 | `verify/Routed.activation/SwiGlu` | 40 | 8.09 | 323.76 |
| 24 | `verify/Shared.projection/QuantBatchMatmulV3` | 40 | 7.76 | 310.26 |
| 25 | `verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 10.32 | 309.71 |
| 26 | `verify/QSA.rotation/Cast` | 80 | 3.86 | 308.83 |
| 27 | `verify/Router/MatMulV3` | 40 | 7.19 | 287.58 |
| 28 | `verify/QSA/_qsa_rmsnorm_mrope_kernel` | 20 | 13.20 | 263.96 |
| 29 | `verify/GDN/fused_gdn_projection_prepare_kernel` | 30 | 8.63 | 258.81 |
| 30 | `verify/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 6.21 | 248.45 |
| 31 | `verify/Shared.quant/DynamicMxQuant` | 40 | 5.89 | 235.72 |
| 32 | `verify/Router.prequant/DynamicMxQuant` | 40 | 5.80 | 232.08 |
| 33 | `verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel` | 10 | 22.72 | 227.22 |
| 34 | `verify/Shared.activation/SwigluGroupQuant` | 40 | 5.49 | 219.60 |
| 35 | `verify/Shared.down/QuantBatchMatmulV3` | 40 | 5.33 | 213.37 |
| 36 | `verify/Routed.quant/DynamicMxQuant` | 40 | 5.11 | 204.28 |
| 37 | `verify/QSA/_prepare_qsa_gbsa_rows_kernel` | 10 | 18.71 | 187.12 |
| 38 | `verify/Sampling/_resample_kernel` | 1 | 186.67 | 186.67 |
| 39 | `draft1/HC/TextGatedResidual` | 3 | 61.18 | 183.55 |
| 40 | `verify/QSA.projection.quant/DynamicMxQuant` | 30 | 6.04 | 181.09 |

</details>
