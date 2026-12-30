# `c8/16k-1k-pure-d` · 16K/1K 纯 D（Stable 窗口有效输出）

[返回 C8 评审报告](../REVIEW.md) · [返回根目录](../../README.md) · [基线快照](../../data/baseline.json) · [Top16 CSV](../../data/top16.csv) · [胜者步频](../../data/winner_steps.csv) · [原始 Type 汇总](../../data/raw_type.csv.gz)

> **环境与容量**：TP/PP/DP/EP = 1（单物理角色卡，卡号 `3`）；KV 池容量 **`4,679,417` tokens**；采样峰值 KV 占用 `63.70%`；评分窗口 `stable`（计入 `384` 条）。全量逐事件原始归档（`calls.csv.gz`、`roofline.csv.gz`、`mapping.csv.gz`）保留在本地 `b02/results/`。

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **26.36%**；单步总耗时 `13326.77 µs` (`Bcal`) → `11969.56 µs` (`V1.5`, **1.11×**) → `11969.56 µs` (`F0-limit`, **1.11×**) → **`11974.97 µs` (`F3`, 占 F3 总核耗时 34.33%)**。

## 一、并发、KV 占用与 TTFT/TPOT 全档位演进

| 档位 | 口径定位 | 发包率 RR (/s) | 客户端并发 CC | 在跑 / 排队 (active/wait) | KV 占用率 (总容量) | TTFT (ms) | TPOT (ms) | 吞吐 TPS/卡 | 相对 B0 | 状态/约束 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `B0` | 实测基线 | 0.000 | 128 | 128 / 0 | 61.16% (4.68M) | 778.80 | 18.10 | 8,607.12 | 0.00% | 实测基准 |
| `Bcal` | 原负载校准基线 | 0.000 | 128 | 125.3 / 0 | 47.97% (4.68M) | 50.91 | 19.03 | 9,626.50 | +11.84% | 满足 SLO 与 KV 约束 |
| `V1.5` | 原负载仅开 Vector 1.5× | 0.000 | 128 | 125.2 / 0 | 47.97% (4.68M) | 46.34 | 17.32 | 10,558.23 | +22.67% | 满足 SLO 与 KV 约束 |
| `F0-limit` | 原负载全算子 95/85/1.5× | 0.000 | 128 | 124.9 / 0 | 47.97% (4.68M) | 35.38 | 13.23 | 13,760.13 | +59.87% | 满足 SLO 与 KV 约束 |
| **`F3`** | **满压择优最终极限** | **0.000** | **128** | **124.9 / 0** | **47.97% (4.68M)** | **35.38** | **13.23** | **13,760.13** | **+59.87%** | **满足 SLO 与 KV 约束** |

> 注：未校准裸仿真 `Braw`（`ModelRunner` 代表形状对照）吞吐为 `1,590.78` TPS/卡（详见 [service.csv](../../data/service.csv)）。

## 二、最终极限 `F3` vs `Bcal / V1.5 / F0-limit` · Top16 算子 MFU / MBU 与瓶颈明细（D 整步（verify + draft1 + draft2 + 异步提交））

| F3 排名 (原排名) | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 (同负载提速) | **F3 最终 µs/步** | MFU% (Bcal → F0/F3) | MBU% (Bcal → F0/F3) | 主导限制项与物理瓶颈详解 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** (#2) | `verify/GDN` | `gdn_recoverssm_verify_chunked_kernel` | CV 融合 | 30.0 | 8517.86 | 5839.23 | 5839.23 (1.46×) | **5839.23** | — | 21.50% → 31.36% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=267.86µs/次 |
| **2** (#3) | `verify/HC` | `TextGatedResidual` | CV 融合 | 81.0 | 5234.77 | 4719.99 | 4719.99 (1.11×) | **4719.99** | — | 5.75% → 6.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=19.07µs/次 |
| **3** (#5) | `verify/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 40.0 | 2785.40 | 2785.40 | 3188.52 (0.87×) | **3188.52** | 28.52% → 24.92% | 97.30% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=79.71µs |
| **4** (#4) | `commit/GDN.state` | `gdn_recoverssm_state_commit_kernel` | Vector | 3.0 | 3286.42 | 2485.13 | 2485.13 (1.32×) | **2485.13** | — | 55.72% → 73.68% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=801.28µs/次 |
| **5** (#1) | `verify/QSA` | `GenericBlockSparseAttention` | CV 融合 | 10.0 | 10349.58 | 10349.58 | 2240.02 (4.62×) | **2240.02** | 1.44% → 6.65% | 18.40% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=224.00µs |
| **6** (#6) | `verify/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 40.0 | 1690.13 | 1690.13 | 1677.89 (1.01×) | **1677.89** | 23.50% → 23.67% | 84.38% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=41.95µs |
| **7** (#7) | `verify/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 1239.93 | 1160.76 | 1160.76 (1.07×) | **1160.76** | — | 10.55% → 11.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.94µs/次 |
| **8** (#9) | `verify/Logits` | `MatMulV3` | Cube | 1.0 | 1018.08 | 1018.08 | 951.69 (1.07×) | **951.69** | 88.80% → 95.00% | 27.01% → 28.89% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=951.69µs |
| **9** (#14) | `verify/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 836.01 | 836.01 | 836.01 (1.00×) | **836.01** | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.95µs/次 |
| **10** (#12) | `verify/GDN` | `CausalConv1d` | Vector | 30.0 | 882.03 | 742.99 | 742.99 (1.19×) | **742.99** | — | 22.76% → 27.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=13.90µs/次 |
| **11** (#13) | `verify/GDN.projection` | `QuantBatchMatmulV3` | Cube | 30.0 | 858.55 | 858.55 | 705.59 (1.22×) | **705.59** | 78.07% → 95.00% | 28.76% → 35.00% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=23.52µs |
| **12** (#11) | `verify/QSA.Indexer` | `QuantLightningIndexerV2` | CV 融合 | 10.0 | 894.60 | 894.60 | 577.08 (1.55×) | **577.08** | 2.15% → 3.33% | 54.83% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=57.71µs |
| **13** (#10) | `verify/GDN.projection` | `MatMulV3` | Cube / CV 融合 | 60.0 | 1009.50 | 1009.50 | 486.06 (2.08×) | **486.06** | 45.01% → 93.48% | 15.80% → 32.81% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=3.13µs |
| **14** (#16) | `verify/Routed.activation` | `SwigluGroupQuant` | Vector | 40.0 | 399.89 | 336.83 | 336.83 (1.19×) | **336.83** | — | 25.16% → 29.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.73µs/次 |
| **15** (#19) | `verify/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 377.18 | 324.76 | 324.76 (1.16×) | **324.76** | — | 34.18% → 39.70% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.93µs/次 |
| **16** (#17) | `verify/Router` | `MoeGatingTopK` | Vector | 40.0 | 386.57 | 320.91 | 320.91 (1.20×) | **320.91** | — | 1.91% → 2.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.92µs/次 |

### 阶段总耗时对账（`T_stage = Top16 + Tail − O + G`）

| 档位 | Top16 累计 µs | 榜外 Tail µs | 跨流重叠 O µs | 调度空泡 G µs | **阶段总耗时 T_stage µs** | 相对 Bcal 提速 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Bcal` | 40486.98 | 10074.41 | 171.79 | 384.17 | 50773.77 | 1.00× |
| `V1.5` | 36256.71 | 9734.92 | 171.64 | 384.17 | 46204.16 | 1.10× |
| `F0-limit` | 26593.46 | 8280.17 | 12.99 | 384.17 | 35244.81 | 1.44× |
| **`F3`** | **26593.46** | **8285.58** | **12.99** | **515.55** | **35381.60** | **1.44×** |

<details><summary>展开查看：F3 工况完整榜外算子明细（第 17 名及以后）</summary>

| F3 排名 | 模块路径 | 具体算子名 (Kernel/Type) | 类别 | F3 次/步 | Bcal µs/步 | F0-limit µs/步 | F3 最终 µs/步 | MFU% (Bcal → F0/F3) | MBU% (Bcal → F0/F3) | 主导限制项 |
| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 17 | `draft1/Logits` | `MatMulV3` | Cube | 1.0 | 349.02 | 317.23 | 317.23 | 86.35% → 95.00% | 70.44% → 77.50% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=317.23µs |
| 18 | `draft2/Logits` | `MatMulV3` | Cube | 1.0 | 351.25 | 317.23 | 317.23 | 85.80% → 95.00% | 69.99% → 77.50% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=317.23µs |
| 19 | `verify/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 308.66 | 308.66 | 308.66 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.47µs/次 |
| 20 | `verify/QSA.projection` | `QuantBatchMatmulV3` | Cube | 20.0 | 382.53 | 267.05 | 267.05 | 66.32% → 95.00% | 24.39% → 34.94% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=13.35µs |
| 21 | `verify/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 261.70 | 261.70 | 261.70 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.01µs/次 |
| 22 | `verify/QSA` | `_compress_qsa_groups_norm_mrope_store_segments_kernel` | Vector | 10.0 | 259.46 | 259.46 | 259.46 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.92µs/次 |
| 23 | `verify/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 40.0 | 249.42 | 249.42 | 249.42 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.64µs/次 |
| 24 | `verify/Shared.quant` | `DynamicMxQuant` | Vector | 40.0 | 267.64 | 248.86 | 248.86 | — | 8.10% → 8.71% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.41µs/次 |
| 25 | `verify/QSA.rope` | `split_qkv_rmsnorm_mrope_kernel` | Vector | 10.0 | 244.58 | 244.58 | 244.58 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=20.83µs/次 |
| 26 | `draft1/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 1061.89 | 224.00 | 224.00 | 1.40% → 6.65% | 17.93% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=224.00µs |
| 27 | `verify/QSA` | `_prepare_qsa_gbsa_rows_kernel` | Vector | 10.0 | 196.18 | 196.18 | 196.18 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.61µs/次 |
| 28 | `verify/Shared.activation` | `SwigluGroupQuant` | Vector | 40.0 | 201.21 | 192.15 | 192.15 | — | 6.25% → 6.54% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.68µs/次 |
| 29 | `verify/GDN.projection.quant` | `DynamicMxQuant` | Vector | 30.0 | 173.98 | 167.51 | 167.51 | — | 9.35% → 9.71% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.65µs/次 |
| 30 | `draft1/HC` | `TextGatedResidual` | CV 融合 | 3.0 | 186.33 | 167.19 | 167.19 | — | 5.98% → 6.66% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=19.14µs/次 |
| 31 | `verify/GDN.verify_init` | `ZerosLike` | Vector | 30.0 | 173.72 | 166.62 | 166.62 | — | 24.70% → 25.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.71µs/次 |
| 32 | `verify/PLE` | `_ple_conv_spec_writeback_kernel` | Vector | 1.0 | 159.05 | 159.05 | 159.05 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 33 | `verify/Sampling` | `_resample_kernel` | Vector | 1.0 | 186.94 | 127.30 | 127.30 | — | 23.26% → 34.15% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=178.92µs/次 |
| 34 | `commit/GDN.state` | `compact_dma_kernel` | Vector | 3.0 | 125.63 | 125.63 | 125.63 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 35 | `verify/PLE` | `_ple_conv_spec_kernel` | Vector | 1.0 | 117.64 | 117.64 | 117.64 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=41.21µs/次 |
| 36 | `draft1/QSA.Indexer` | `LightningIndexerV2` | CV 融合 | 1.0 | 100.27 | 111.57 | 111.57 | 3.84% → 3.45% | 94.58% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=111.57µs |
| 37 | `verify/QSA.projection.quant` | `DynamicMxQuant` | Vector | 20.0 | 114.84 | 108.74 | 108.74 | — | 14.16% → 14.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.91µs/次 |
| 38 | `verify/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 10.0 | 88.59 | 88.59 | 88.59 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.30µs/次 |
| 39 | `verify/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 10.0 | 88.36 | 88.36 | 88.36 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 40 | `verify/Sampling` | `_compute_local_logits_stats_kernel` | Vector | 1.0 | 114.72 | 82.55 | 82.55 | — | 0.06% → 0.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=96.52µs/次 |
| 41 | `verify/QSA.Indexer` | `QuantLightningIndexerV2Metadata` | AI_CPU | 1.0 | 82.11 | 82.11 | 82.11 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 42 | `draft2/QSA.Indexer` | `LightningIndexerV2Metadata` | AI_CPU | 1.0 | 80.13 | 80.13 | 80.13 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 43 | `draft1/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 1.0 | 70.34 | 79.71 | 79.71 | 28.24% → 24.92% | 96.33% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=79.71µs |
| 44 | `verify/Shared.projection` | `QuantBatchMatmulV3` | Cube | 40.0 | 313.04 | 78.40 | 78.40 | 23.79% → 95.00% | 10.92% → 43.62% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=1.96µs |
| 45 | `draft2/Routed.GMM1` | `GroupedMatmul` | CV 融合 | 1.0 | 47.81 | 77.43 | 77.43 | 41.54% → 25.65% | 137.66% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=77.43µs |
| 46 | `verify/Router.cast` | `Cast` | Vector | 40.0 | 78.20 | 75.74 | 75.74 | — | 0.21% → 0.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 47 | `draft2/QSA` | `GenericBlockSparseAttention` | CV 融合 | 1.0 | 422.34 | 74.77 | 74.77 | 1.18% → 6.64% | 15.05% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=74.77µs |
| 48 | `verify/QSA.Indexer` | `LightningIndexerV2Metadata` | AI_CPU | 1.0 | 74.12 | 74.12 | 74.12 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 49 | `verify/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 10.0 | 69.04 | 69.04 | 69.04 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.89µs/次 |
| 50 | `verify/Aux` | `Cast` | Vector | 49.0 | 70.56 | 68.92 | 68.92 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.10µs/次 |
| 51 | `verify/PLE` | `_lookup_quantized` | Vector | 1.0 | 69.19 | 66.84 | 66.84 | — | 0.78% → 0.80% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=7.06µs/次 |
| 52 | `verify/Aux` | `SearchSorted` | AI_CPU | 2.0 | 65.17 | 65.17 | 65.17 | — | 0.00% → 0.00% | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 53 | `verify/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 58.47 | 58.47 | 58.47 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 54 | `verify/Aux` | `DynamicMxQuant` | Vector | 10.0 | 56.29 | 53.49 | 53.49 | — | 2.41% → 2.53% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.84µs/次 |
| 55 | `verify/QSA.query.quant` | `DynamicMxQuant` | Vector | 10.0 | 57.19 | 53.43 | 53.43 | — | 18.95% → 20.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.13µs/次 |
| 56 | `draft1/Aux` | `TensorMove` | Vector | 5.0 | 47.44 | 53.13 | 53.13 | — | 75.01% → 66.98% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 57 | `verify/Aux` | `AscendQuantV2` | Vector | 10.0 | 52.77 | 51.44 | 51.44 | — | 2.55% → 2.61% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.40µs/次 |
| 58 | `verify/Sampling` | `_probabilistic_rejection_kernel` | Vector | 1.0 | 10.30 | 51.02 | 51.02 | — | 420.81% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=51.02µs |
| 59 | `verify/QSA.rotation` | `TensorMove` | Vector | 10.0 | 47.73 | 47.73 | 47.73 | — | 29.97% → 29.97% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 60 | `draft2/QSA` | `GenericBlockSparseAttentionMetadata` | AI_CPU | 1.0 | 44.84 | 44.84 | 44.84 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 61 | `verify/QSA.Indexer` | `_quantize_qsa_indexer_kernel` | Vector | 10.0 | 44.69 | 44.69 | 44.69 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.10µs/次 |
| 62 | `draft1/Aux` | `NotEqual` | Vector | 1.0 | 31.07 | 42.51 | 42.51 | — | 116.30% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 63 | `draft1/Sampling` | `MaskedFill` | Vector | 1.0 | 27.34 | 42.51 | 42.51 | — | 132.19% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 64 | `draft2/Aux` | `NotEqual` | Vector | 1.0 | 31.03 | 42.51 | 42.51 | — | 116.45% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 65 | `draft2/Sampling` | `MaskedFill` | Vector | 1.0 | 27.61 | 42.51 | 42.51 | — | 130.87% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=42.51µs |
| 66 | `draft1/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 1.0 | 43.04 | 41.95 | 41.95 | 23.07% → 23.67% | 82.84% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=41.95µs |
| 67 | `verify/PLE` | `_ple_gate_kernel` | Vector | 1.0 | 41.62 | 41.62 | 41.62 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=25.45µs/次 |
| 68 | `verify/Aux` | `ClipByValueV2` | Vector | 22.0 | 42.96 | 40.98 | 40.98 | — | 0.06% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.27µs/次 |
| 69 | `draft2/Aux` | `TensorMove` | Vector | 3.0 | 35.39 | 40.98 | 40.98 | — | 84.37% → 72.87% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 70 | `draft2/Aux` | `SearchSorted` | AI_CPU | 1.0 | 40.85 | 40.85 | 40.85 | — | — | 无完整硬件字节/算力模型（保守冻结，不作无依据提速） |
| 71 | `verify/Aux` | `Sub` | Vector | 27.0 | 41.52 | 40.78 | 40.78 | — | 0.05% → 0.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.08µs/次 |
| 72 | `draft2/Routed.GMM2` | `GroupedMatmul` | CV 融合 | 1.0 | 32.40 | 39.41 | 39.41 | 30.65% → 25.20% | 103.39% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=39.41µs |
| 73 | `draft1/QSA.projection` | `MatMulV3` | Cube | 2.0 | 50.71 | 39.24 | 39.24 | 73.53% → 95.00% | 14.58% → 18.83% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=19.62µs |
| 74 | `verify/PLE` | `MatMulV3` | Cube | 1.0 | 47.10 | 39.24 | 39.24 | 79.15% → 95.00% | 24.80% → 29.77% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=39.24µs |
| 75 | `verify/Router` | `MatMulV3` | Cube | 40.0 | 290.68 | 39.24 | 39.24 | 12.83% → 95.00% | 9.43% → 69.86% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 76 | `verify/Shared.down` | `QuantBatchMatmulV3` | Cube | 40.0 | 212.69 | 39.20 | 39.20 | 17.51% → 95.00% | 12.22% → 66.29% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 77 | `verify/Aux` | `GatherV2` | Vector | 17.0 | 41.05 | 38.84 | 38.84 | — | 1.95% → 2.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.39µs/次 |
| 78 | `draft2/QSA.Indexer` | `LightningIndexerV2` | CV 融合 | 1.0 | 105.66 | 37.29 | 37.29 | 1.21% → 3.44% | 30.00% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=37.29µs |
| 79 | `draft1/Aux` | `Mul` | Vector | 8.0 | 37.17 | 35.07 | 35.07 | — | 9.98% → 10.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.79µs/次 |
| 80 | `draft2/Aux` | `Mul` | Vector | 10.0 | 36.86 | 35.03 | 35.03 | — | 3.36% → 3.53% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.55µs/次 |
| 81 | `draft2/Aux` | `Cast` | Vector | 27.0 | 35.42 | 34.49 | 34.49 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.11µs/次 |
| 82 | `draft1/Sampling` | `ArgMaxV2` | Vector | 1.0 | 46.99 | 32.51 | 32.51 | — | 30.76% → 44.47% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=43.45µs/次 |
| 83 | `draft2/Sampling` | `ArgMaxV2` | Vector | 1.0 | 46.43 | 32.24 | 32.24 | — | 31.13% → 44.84% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=42.57µs/次 |
| 84 | `draft2/Aux` | `Add` | Vector | 16.0 | 33.82 | 32.21 | 32.21 | — | 3.64% → 3.83% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.30µs/次 |
| 85 | `verify/Aux` | `Fill` | Vector | 23.0 | 32.99 | 32.00 | 32.00 | — | 0.14% → 0.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 86 | `draft1/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 31.61 | 29.59 | 29.59 | — | 10.34% → 11.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.06µs/次 |
| 87 | `verify/Aux` | `Add` | Vector | 16.4 | 29.77 | 28.80 | 29.04 | — | 0.37% → 0.38% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 88 | `verify/Aux` | `Index` | Vector | 9.0 | 29.29 | 27.86 | 27.86 | — | 2.48% → 2.60% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.48µs/次 |
| 89 | `draft1/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 42.50 | 26.70 | 26.70 | 59.69% → 95.00% | 22.39% → 35.64% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=8.90µs |
| 90 | `verify/Aux` | `FloorDiv` | Vector | 16.0 | 30.32 | 26.66 | 26.66 | — | 0.05% → 0.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.69µs/次 |
| 91 | `draft1/Aux` | `Add` | Vector | 8.0 | 25.31 | 23.09 | 23.09 | — | 13.95% → 15.29% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.83µs/次 |
| 92 | `draft2/HC` | `_hc_combine_final_norm_segmented_kernel` | Vector | 2.0 | 22.37 | 22.37 | 22.37 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.19µs/次 |
| 93 | `draft1/Aux` | `RmsNorm` | Vector | 4.0 | 24.98 | 22.14 | 22.14 | — | 20.80% → 23.47% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.13µs/次 |
| 94 | `draft2/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 21.88 | 21.88 | 21.88 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.67µs/次 |
| 95 | `verify/Aux` | `SelectV2` | Vector | 13.0 | 21.91 | 21.14 | 21.14 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.18µs/次 |
| 96 | `draft1/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 2.0 | 21.00 | 21.00 | 21.00 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.08µs/次 |
| 97 | `verify/Aux` | `_zero_kv_blocks_kernel` | Vector | 1.3 | 18.77 | 17.55 | 20.76 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.35µs/次 |
| 98 | `draft2/Router` | `MoeInitRoutingV3` | Vector | 1.0 | 20.59 | 20.36 | 20.36 | — | 5.29% → 5.35% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.70µs/次 |
| 99 | `draft2/Aux` | `Sub` | Vector | 12.0 | 20.67 | 19.99 | 19.99 | — | 0.51% → 0.53% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 100 | `draft2/HC` | `_hc_gate_mix_kernel` | Vector | 3.0 | 19.93 | 19.93 | 19.93 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.14µs/次 |
| 101 | `draft1/QSA` | `_prepare_qsa_gbsa_rows_kernel` | Vector | 1.0 | 19.41 | 19.41 | 19.41 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=12.67µs/次 |
| 102 | `draft1/Aux` | `Index` | Vector | 4.0 | 20.01 | 19.22 | 19.22 | — | 6.08% → 6.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.59µs/次 |
| 103 | `draft2/Aux` | `RmsNorm` | Vector | 4.0 | 20.42 | 18.83 | 18.83 | — | 8.50% → 9.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.19µs/次 |
| 104 | `verify/Aux` | `GreaterEqual` | Vector | 13.0 | 19.28 | 18.31 | 18.31 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.23µs/次 |
| 105 | `draft2/Aux` | `GatherV2` | Vector | 10.0 | 20.22 | 18.20 | 18.20 | — | 1.20% → 1.33% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.61µs/次 |
| 106 | `draft2/Aux` | `Fill` | Vector | 13.0 | 18.28 | 17.71 | 17.71 | — | 0.16% → 0.17% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 107 | `draft1/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 18.85 | 17.63 | 17.63 | — | 11.50% → 12.30% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.22µs/次 |
| 108 | `verify/Aux` | `LogicalAnd` | Vector | 15.0 | 17.87 | 17.57 | 17.57 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 109 | `draft2/Aux` | `ClipByValueV2` | Vector | 10.0 | 18.41 | 17.47 | 17.47 | — | 0.02% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.28µs/次 |
| 110 | `draft1/Aux` | `Slice` | Vector | 4.0 | 17.47 | 17.47 | 17.47 | — | 18.43% → 18.43% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 111 | `verify/Shared.gate` | `MatMulV3` | Cube | 40.0 | 166.51 | 16.88 | 16.88 | 1.40% → 13.80% | 8.62% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.42µs |
| 112 | `verify/Aux` | `_compute_slot_mappings_kernel` | Vector | 1.0 | 19.75 | 16.80 | 16.80 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.85µs/次 |
| 113 | `verify/Aux` | `Range` | Vector | 9.4 | 17.34 | 16.57 | 16.73 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.25µs/次 |
| 114 | `draft2/QSA.projection.quant` | `DynamicMxQuant` | Vector | 3.0 | 17.12 | 16.21 | 16.21 | — | 4.22% → 4.46% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.92µs/次 |
| 115 | `draft1/Aux` | `ConcatD` | Vector | 4.0 | 16.10 | 16.10 | 16.10 | — | 13.74% → 13.74% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 116 | `draft2/Aux` | `ConcatD` | Vector | 4.0 | 15.64 | 15.64 | 15.64 | — | 4.72% → 4.72% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 117 | `verify/Aux` | `Less` | Vector | 10.0 | 16.07 | 15.26 | 15.26 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 118 | `draft2/Aux` | `Slice` | Vector | 4.0 | 15.08 | 15.08 | 15.08 | — | 7.11% → 7.11% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 119 | `draft2/QSA.projection` | `MatMulV3` | Cube / CV 融合 | 3.0 | 36.68 | 14.78 | 14.78 | 37.26% → 92.48% | 17.59% → 43.65% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=4.80µs |
| 120 | `draft2/Aux` | `Index` | Vector | 5.0 | 15.99 | 14.71 | 14.71 | — | 0.07% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.77µs/次 |
| 121 | `verify/Aux` | `AxpyV2` | Vector | 3.0 | 14.47 | 14.28 | 14.28 | — | 2.97% → 3.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.19µs/次 |
| 122 | `draft2/QSA` | `_prepare_qsa_gbsa_rows_kernel` | Vector | 1.0 | 13.95 | 13.95 | 13.95 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.10µs/次 |
| 123 | `verify/Aux` | `TensorMove` | Vector | 3.0 | 13.78 | 13.78 | 13.78 | — | 31.14% → 31.14% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 124 | `draft2/Aux` | `FloorDiv` | Vector | 8.0 | 15.62 | 13.75 | 13.75 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.70µs/次 |
| 125 | `draft1/QSA` | `_compress_qsa_groups_norm_mrope_store_segments_kernel` | Vector | 1.0 | 13.09 | 13.09 | 13.09 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.74µs/次 |
| 126 | `verify/Aux` | `BroadcastTo` | Vector | 5.0 | 13.15 | 13.09 | 13.09 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.03µs/次 |
| 127 | `verify/Sampling` | `_categorical_finalize_kernel` | Vector | 1.0 | 15.51 | 12.59 | 12.59 | — | 0.73% → 0.91% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=8.76µs/次 |
| 128 | `draft2/Aux` | `SelectV2` | Vector | 7.0 | 12.97 | 12.57 | 12.57 | — | 0.02% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 129 | `draft2/Aux` | `LogicalAnd` | Vector | 10.0 | 12.34 | 12.14 | 12.14 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.06µs/次 |
| 130 | `verify/Aux` | `_gather_block_tables_kernel` | Vector | 1.0 | 12.34 | 12.07 | 12.07 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.80µs/次 |
| 131 | `verify/Aux` | `Minimum` | Vector | 6.0 | 12.38 | 11.96 | 11.96 | — | 0.08% → 0.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.21µs/次 |
| 132 | `verify/Aux` | `_token_request_mapping_kernel` | Vector | 3.0 | 15.48 | 11.95 | 11.95 | — | 0.15% → 0.19% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.53µs/次 |
| 133 | `verify/Aux` | `Slice` | Vector | 4.0 | 11.79 | 11.79 | 11.79 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 134 | `verify/Sampling` | `_post_update_kernel` | Vector | 1.0 | 11.62 | 11.62 | 11.62 | — | 12.32% → 12.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 135 | `verify/Aux` | `FloorMod` | Vector | 6.0 | 13.25 | 11.31 | 11.31 | — | 0.05% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.97µs/次 |
| 136 | `draft2/HC` | `_hc_down_silu_inject_kernel` | Vector | 2.0 | 11.16 | 11.16 | 11.16 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.69µs/次 |
| 137 | `draft2/Aux` | `GreaterEqual` | Vector | 8.0 | 11.53 | 10.99 | 10.99 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 138 | `draft2/Aux` | `_token_request_mapping_kernel` | Vector | 2.0 | 10.73 | 10.73 | 10.73 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.75µs/次 |
| 139 | `draft1/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 1.0 | 10.37 | 10.37 | 10.37 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.33µs/次 |
| 140 | `draft2/Aux` | `AxpyV2` | Vector | 2.0 | 10.07 | 9.94 | 9.94 | — | 2.85% → 2.89% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.19µs/次 |
| 141 | `verify/Aux` | `ViewCopy` | Vector | 4.0 | 10.51 | 9.88 | 9.88 | — | 0.30% → 0.32% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.48µs/次 |
| 142 | `verify/Aux` | `_refill_mxfp_v_scale_pages_kernel` | Vector | 4.7 | 8.40 | 8.40 | 9.87 | — | 68.57% → 68.57% (F3: 68.36%) | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 143 | `draft2/Aux` | `Less` | Vector | 6.0 | 10.26 | 9.78 | 9.78 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.24µs/次 |
| 144 | `draft1/Aux` | `_prepare_prefill_inputs_kernel` | Vector | 1.0 | 9.88 | 9.72 | 9.72 | — | 0.23% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.48µs/次 |
| 145 | `verify/PLE` | `_ple_ngram_ids_kernel` | Vector | 1.0 | 9.33 | 9.33 | 9.33 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=6.90µs/次 |
| 146 | `draft2/QSA.projection` | `QuantBatchMatmulV3` | Cube | 3.0 | 30.33 | 9.00 | 9.00 | 27.88% → 93.95% | 25.19% → 84.86% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=3.00µs |
| 147 | `draft1/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 8.83 | 8.83 | 8.83 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=5.41µs/次 |
| 148 | `draft1/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 1.0 | 8.68 | 8.68 | 8.68 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 149 | `verify/Aux` | `Cumsum` | Vector | 2.0 | 10.00 | 8.29 | 8.29 | — | 0.00% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.58µs/次 |
| 150 | `draft1/Routed.activation` | `SwigluGroupQuant` | Vector | 1.0 | 9.79 | 8.27 | 8.27 | — | 25.68% → 30.42% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.58µs/次 |
| 151 | `draft2/QSA` | `_compress_qsa_groups_norm_mrope_store_segments_kernel` | Vector | 1.0 | 8.10 | 8.10 | 8.10 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.46µs/次 |
| 152 | `verify/Aux` | `Mul` | Vector | 4.4 | 8.41 | 7.94 | 8.09 | — | 0.06% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 153 | `draft1/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 9.35 | 8.05 | 8.05 | — | 34.48% → 40.05% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=3.90µs/次 |
| 154 | `draft2/Aux` | `_prepare_decode_inputs_kernel` | Vector | 1.0 | 8.03 | 8.03 | 8.03 | — | 0.28% → 0.28% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.00µs/次 |
| 155 | `draft1/Router` | `MoeGatingTopK` | Vector | 1.0 | 9.25 | 7.78 | 7.78 | — | 1.99% → 2.37% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=4.40µs/次 |
| 156 | `draft1/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 7.71 | 7.71 | 7.71 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.63µs/次 |
| 157 | `draft2/Aux` | `Range` | Vector | 4.0 | 7.99 | 7.63 | 7.63 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.27µs/次 |
| 158 | `draft2/Aux` | `_grouped_gemma_rmsnorm_kernel` | Vector | 1.0 | 7.47 | 7.47 | 7.47 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.63µs/次 |
| 159 | `draft1/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 1.0 | 6.99 | 6.99 | 6.99 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.91µs/次 |
| 160 | `verify/Sampling` | `_get_num_sampled_and_rejected_kernel` | Vector | 1.0 | 6.99 | 6.99 | 6.99 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 161 | `verify/Aux` | `_combine_sampled_and_draft_tokens_kernel` | Vector | 1.0 | 6.96 | 6.81 | 6.81 | — | 0.12% → 0.12% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.46µs/次 |
| 162 | `draft2/Router` | `MoeGatingTopK` | Vector | 1.0 | 7.48 | 6.76 | 6.76 | — | 0.82% → 0.91% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.14µs/次 |
| 163 | `draft2/QSA` | `_qsa_rmsnorm_mrope_kernel` | Vector | 1.0 | 6.70 | 6.70 | 6.70 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.17µs/次 |
| 164 | `verify/Aux` | `_prepare_pos_seq_lens_kernel` | Vector | 1.0 | 6.55 | 6.36 | 6.36 | — | 0.24% → 0.24% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.58µs/次 |
| 165 | `commit/GDN.state` | `gdn_recoverssm_plan_kernel` | Vector | 3.0 | 6.33 | 6.33 | 6.33 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.32µs/次 |
| 166 | `draft2/QSA` | `_pack_qsa_group_indices_kernel` | Vector | 1.0 | 6.32 | 6.32 | 6.32 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.70µs/次 |
| 167 | `draft2/Routed.activation` | `SwigluGroupQuant` | Vector | 1.0 | 6.94 | 6.18 | 6.18 | — | 12.09% → 13.56% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.26µs/次 |
| 168 | `draft2/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 1.0 | 6.63 | 6.11 | 6.11 | — | 16.20% → 17.59% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.57µs/次 |
| 169 | `draft1/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 6.09 | 6.09 | 6.09 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.61µs/次 |
| 170 | `draft2/Aux` | `ViewCopy` | Vector | 2.0 | 6.40 | 6.06 | 6.06 | — | 0.25% → 0.26% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.52µs/次 |
| 171 | `draft1/Aux` | `DynamicMxQuant` | Vector | 1.0 | 6.28 | 5.97 | 5.97 | — | 2.16% → 2.27% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.92µs/次 |
| 172 | `draft1/Aux` | `Sub` | Vector | 2.0 | 6.25 | 5.85 | 5.85 | — | 4.83% → 5.16% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.61µs/次 |
| 173 | `verify/Aux` | `Greater` | Vector | 3.0 | 6.10 | 5.81 | 5.81 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.28µs/次 |
| 174 | `draft1/Sampling` | `_scatter_num_accepted_kernel` | Vector | 1.0 | 5.80 | 5.80 | 5.80 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 175 | `verify/Aux` | `Tile` | Vector | 1.0 | 6.15 | 5.75 | 5.75 | — | 29.08% → 31.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.19µs/次 |
| 176 | `draft1/Aux` | `GatherV2` | Vector | 1.0 | 5.74 | 5.69 | 5.69 | — | 12.48% → 12.58% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.13µs/次 |
| 177 | `draft1/QSA.gate` | `Sigmoid` | Vector | 1.0 | 6.21 | 5.69 | 5.69 | — | 23.05% → 25.15% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.56µs/次 |
| 178 | `draft1/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 6.04 | 5.68 | 5.68 | — | 8.97% → 9.55% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.10µs/次 |
| 179 | `draft2/QSA` | `_store_qsa_key_position_rows_kernel` | Vector | 1.0 | 5.66 | 5.66 | 5.66 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 180 | `draft2/QSA` | `_store_qsa_mxfp8_kv_kernel` | Vector | 1.0 | 5.57 | 5.57 | 5.57 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 181 | `draft1/Aux` | `Cast` | Vector | 3.0 | 5.84 | 5.55 | 5.55 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.29µs/次 |
| 182 | `draft2/Shared.gate` | `_shared_expert_gate_add_kernel` | Vector | 1.0 | 5.54 | 5.54 | 5.54 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.89µs/次 |
| 183 | `draft1/QSA.query.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.85 | 5.49 | 5.49 | — | 18.54% → 19.76% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.08µs/次 |
| 184 | `draft2/Aux` | `DynamicMxQuant` | Vector | 1.0 | 5.41 | 5.24 | 5.24 | — | 0.83% → 0.86% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.51µs/次 |
| 185 | `verify/Aux` | `ZerosLike` | Vector | 1.0 | 5.42 | 5.20 | 5.20 | — | 13.19% → 13.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.67µs/次 |
| 186 | `draft2/Shared.quant` | `DynamicMxQuant` | Vector | 1.0 | 5.33 | 5.12 | 5.12 | — | 3.39% → 3.53% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.60µs/次 |
| 187 | `draft1/Aux` | `AscendQuantV2` | Vector | 1.0 | 5.28 | 5.11 | 5.11 | — | 2.54% → 2.63% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.50µs/次 |
| 188 | `draft2/HC` | `MatMulV3.8192` | Cube | 3.0 | 19.88 | 5.10 | 5.10 | 18.75% → 73.08% | 21.81% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1.70µs |
| 189 | `draft2/QSA` | `_qsa_sigmoid_mul_kernel` | Vector | 1.0 | 5.08 | 5.08 | 5.08 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.03µs/次 |
| 190 | `draft2/Aux` | `FloorMod` | Vector | 3.0 | 6.06 | 5.07 | 5.07 | — | 0.02% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.99µs/次 |
| 191 | `verify/Aux` | `_prepare_rope_positions_kernel` | Vector | 1.0 | 5.38 | 4.88 | 4.88 | — | 27.42% → 30.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.49µs/次 |
| 192 | `draft1/QSA.rotation` | `TensorMove` | Vector | 1.0 | 4.86 | 4.86 | 4.86 | — | 29.43% → 29.43% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 193 | `draft1/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 4.99 | 4.76 | 4.76 | — | 6.30% → 6.60% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.67µs/次 |
| 194 | `draft2/Aux` | `AscendQuantV2` | Vector | 1.0 | 4.95 | 4.76 | 4.76 | — | 0.91% → 0.94% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.57µs/次 |
| 195 | `draft2/QSA.query.quant` | `DynamicMxQuant` | Vector | 1.0 | 4.88 | 4.73 | 4.73 | — | 7.40% → 7.64% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.46µs/次 |
| 196 | `draft2/Shared.activation` | `SwigluGroupQuant` | Vector | 1.0 | 4.84 | 4.72 | 4.72 | — | 2.17% → 2.22% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.35µs/次 |
| 197 | `draft2/QSA.gate` | `Sigmoid` | Vector | 1.0 | 4.88 | 4.63 | 4.63 | — | 9.78% → 10.31% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.75µs/次 |
| 198 | `verify/Sampling` | `_gather_draft_sampled_kernel` | Vector | 1.0 | 5.50 | 4.63 | 4.63 | — | 0.05% → 0.06% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.61µs/次 |
| 199 | `draft2/Aux` | `Cumsum` | Vector | 1.0 | 5.44 | 4.51 | 4.51 | — | 0.00% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.81µs/次 |
| 200 | `draft1/QSA.gate` | `Mul` | Vector | 1.0 | 5.15 | 4.43 | 4.43 | — | 41.70% → 48.41% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=2.14µs/次 |
| 201 | `draft2/Aux` | `Greater` | Vector | 2.0 | 4.61 | 4.39 | 4.39 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 202 | `draft2/HC` | `_hc_silu_kernel` | Vector | 1.0 | 4.23 | 4.23 | 4.23 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.83µs/次 |
| 203 | `verify/Aux` | `ReduceSum` | Vector | 1.0 | 4.39 | 4.23 | 4.23 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.48µs/次 |
| 204 | `verify/Aux` | `MaskedFill` | Vector | 2.0 | 4.33 | 4.19 | 4.19 | — | 0.07% → 0.07% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.21µs/次 |
| 205 | `draft2/QSA.rotation` | `TensorMove` | Vector | 1.0 | 4.10 | 4.10 | 4.10 | — | 11.62% → 11.62% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 206 | `draft1/Aux` | `ViewCopy` | Vector | 1.0 | 4.31 | 4.09 | 4.09 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.66µs/次 |
| 207 | `verify/Aux` | `Equal` | Vector | 2.0 | 4.25 | 4.03 | 4.03 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 208 | `verify/Aux` | `_expand_idx_mapping_kernel` | Vector | 1.0 | 4.33 | 4.01 | 4.01 | — | 0.03% → 0.03% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.96µs/次 |
| 209 | `draft2/Sampling` | `_update_draft_inputs_kernel` | Vector | 1.0 | 4.00 | 4.00 | 4.00 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留） |
| 210 | `verify/Aux` | `Transpose` | Vector | 1.0 | 4.51 | 3.98 | 3.98 | — | 0.66% → 0.75% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.59µs/次 |
| 211 | `draft2/Aux` | `IndexPutV2` | Vector | 1.0 | 4.49 | 3.93 | 3.93 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.69µs/次 |
| 212 | `draft2/QSA.gate` | `Mul` | Vector | 1.0 | 4.00 | 3.59 | 3.59 | — | 17.89% → 19.95% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=1.24µs/次 |
| 213 | `draft2/Aux` | `Minimum` | Vector | 2.0 | 3.67 | 3.56 | 3.56 | — | 0.04% → 0.04% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.17µs/次 |
| 214 | `draft2/HC` | `MatMulV3.272` | CV 融合 | 2.0 | 23.77 | 3.54 | 3.54 | 11.11% → 74.53% | 12.67% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=1.77µs |
| 215 | `draft1/QSA` | `_prepare_qsa_lightning_v2_inputs_kernel` | Vector | 1.0 | 3.09 | 3.09 | 3.09 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.31µs/次 |
| 216 | `draft1/Aux` | `Fill` | Vector | 2.0 | 2.92 | 2.87 | 2.87 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.07µs/次 |
| 217 | `verify/Aux` | `NotEqual` | Vector | 1.0 | 2.86 | 2.75 | 2.75 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.33µs/次 |
| 218 | `draft2/Aux` | `Equal` | Vector | 1.0 | 2.83 | 2.68 | 2.68 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.44µs/次 |
| 219 | `draft2/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.66 | 2.66 | 2.66 | — | — | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.38µs/次 |
| 220 | `verify/QSA` | `_prepare_qsa_lengths_kernel` | Vector | 1.0 | 2.54 | 2.41 | 2.41 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.39µs/次 |
| 221 | `draft2/Aux` | `MaskedFill` | Vector | 1.0 | 2.45 | 2.33 | 2.33 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.38µs/次 |
| 222 | `draft1/Aux` | `BroadcastTo` | Vector | 1.0 | 2.27 | 2.22 | 2.22 | — | 0.02% → 0.02% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.15µs/次 |
| 223 | `draft1/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 7.77 | 1.96 | 1.96 | 23.96% → 95.00% | 11.00% → 43.62% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=1.96µs |
| 224 | `draft2/Aux` | `BroadcastTo` | Vector | 1.0 | 1.96 | 1.91 | 1.91 | — | 0.01% → 0.01% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.16µs/次 |
| 225 | `draft1/Router.cast` | `Cast` | Vector | 1.0 | 1.86 | 1.79 | 1.79 | — | 0.23% → 0.23% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.23µs/次 |
| 226 | `draft2/Router.cast` | `Cast` | Vector | 1.0 | 1.83 | 1.77 | 1.77 | — | 0.08% → 0.08% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.20µs/次 |
| 227 | `verify/Aux` | `_apply_write_kernel` | Vector | 0.4 | 1.08 | 1.06 | 1.24 | — | 0.00% → 0.00% | 未拆出固定开销残余受限（已识别 Vector 按 1.5× 缩短，其余固定/启动开销保留）；可缩短Vector=0.12µs/次 |
| 228 | `draft1/Router` | `MatMulV3` | Cube | 1.0 | 7.10 | 0.98 | 0.98 | 13.12% → 95.00% | 9.65% → 69.86% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 229 | `draft1/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 5.23 | 0.98 | 0.98 | 17.79% → 95.00% | 12.41% → 66.29% | Cube 95% 算力受限（矩阵有效算力与裸峰算力主导）；t_c=0.98µs |
| 230 | `draft2/Shared.projection` | `QuantBatchMatmulV3` | Cube | 1.0 | 5.94 | 0.72 | 0.72 | 10.46% → 86.09% | 10.32% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.72µs |
| 231 | `draft2/Router` | `MatMulV3` | Cube | 1.0 | 5.02 | 0.46 | 0.46 | 6.19% → 68.16% | 7.72% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.46µs |
| 232 | `draft2/Shared.down` | `QuantBatchMatmulV3` | Cube | 1.0 | 4.67 | 0.45 | 0.45 | 6.64% → 69.33% | 8.14% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.45µs |
| 233 | `draft1/Shared.gate` | `MatMulV3` | Cube | 1.0 | 4.08 | 0.42 | 0.42 | 1.43% → 13.80% | 8.80% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.42µs |
| 234 | `draft2/Shared.gate` | `MatMulV3` | Cube | 1.0 | 3.85 | 0.14 | 0.14 | 0.50% → 13.73% | 3.12% → 85.00% | HBM 85% 带宽受限（外存读写字节下界主导）；t_m=0.14µs |

</details>

## 三、采样步形状分布与代表步明细

| 主干 T | 末次草稿 T2 | 活跃请求数 | 采样步数 | 占比 | 代表步编号 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 384 | 128 | 128 | 41 | 100.00% | 0 |

<details><summary>代表步 0（实测 observed · T=384 / T2=128 / 活跃=128）</summary>

| 排名 | 完整路径与算子名 | 次/步 | 单次 µs | 累计 µs/步 |
| ---: | --- | ---: | ---: | ---: |
| 1 | `verify/QSA/GenericBlockSparseAttention` | 10 | 1040.28 | 10402.78 |
| 2 | `verify/GDN/gdn_recoverssm_verify_chunked_kernel` | 30 | 284.30 | 8529.01 |
| 3 | `verify/HC/TextGatedResidual` | 81 | 64.70 | 5240.61 |
| 4 | `commit/GDN.state/gdn_recoverssm_state_commit_kernel` | 3 | 1087.24 | 3261.72 |
| 5 | `verify/Routed.GMM1/GroupedMatmul` | 40 | 69.04 | 2761.78 |
| 6 | `verify/Routed.GMM2/GroupedMatmul` | 40 | 41.80 | 1672.03 |
| 7 | `verify/Router/MoeInitRoutingV3` | 40 | 31.06 | 1242.48 |
| 8 | `draft1/QSA/GenericBlockSparseAttention` | 1 | 1072.88 | 1072.88 |
| 9 | `verify/Logits/MatMulV3` | 1 | 1017.38 | 1017.38 |
| 10 | `verify/GDN.projection/MatMulV3` | 60 | 16.88 | 1012.86 |
| 11 | `verify/QSA.Indexer/QuantLightningIndexerV2` | 10 | 89.01 | 890.06 |
| 12 | `verify/GDN/CausalConv1d` | 30 | 29.46 | 883.86 |
| 13 | `verify/GDN.projection/QuantBatchMatmulV3` | 30 | 28.80 | 863.90 |
| 14 | `verify/HC/_hc_combine_final_rowpair_kernel` | 80 | 10.45 | 835.76 |
| 15 | `draft2/QSA/GenericBlockSparseAttention` | 1 | 431.20 | 431.20 |
| 16 | `verify/Routed.activation/SwigluGroupQuant` | 40 | 9.99 | 399.55 |
| 17 | `verify/Router/MoeGatingTopK` | 40 | 9.61 | 384.27 |
| 18 | `verify/QSA.projection/QuantBatchMatmulV3` | 20 | 19.13 | 382.54 |
| 19 | `verify/Router.finalize/MoeFinalizeRoutingV2` | 40 | 9.48 | 379.34 |
| 20 | `draft2/Logits/MatMulV3` | 1 | 352.88 | 352.88 |
| 21 | `draft1/Logits/MatMulV3` | 1 | 347.53 | 347.53 |
| 22 | `verify/Shared.projection/QuantBatchMatmulV3` | 40 | 7.94 | 317.59 |
| 23 | `verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu` | 30 | 10.20 | 306.03 |
| 24 | `verify/Router/MatMulV3` | 40 | 7.26 | 290.33 |
| 25 | `verify/Shared.quant/DynamicMxQuant` | 40 | 6.67 | 266.84 |
| 26 | `verify/GDN/fused_gdn_projection_prepare_kernel` | 30 | 8.73 | 261.89 |
| 27 | `verify/Shared.gate/_shared_expert_gate_add_kernel` | 40 | 6.23 | 249.36 |
| 28 | `verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel` | 10 | 24.47 | 244.70 |
| 29 | `verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel` | 10 | 24.24 | 242.40 |
| 30 | `verify/Shared.down/QuantBatchMatmulV3` | 40 | 5.32 | 212.76 |
| 31 | `verify/Shared.activation/SwigluGroupQuant` | 40 | 4.96 | 198.41 |
| 32 | `verify/QSA/_prepare_qsa_gbsa_rows_kernel` | 10 | 19.72 | 197.21 |
| 33 | `verify/Sampling/_resample_kernel` | 1 | 187.09 | 187.09 |
| 34 | `draft1/HC/TextGatedResidual` | 3 | 61.63 | 184.89 |
| 35 | `verify/GDN.verify_init/ZerosLike` | 30 | 5.80 | 174.12 |
| 36 | `verify/GDN.projection.quant/DynamicMxQuant` | 30 | 5.77 | 173.17 |
| 37 | `verify/Shared.gate/MatMulV3` | 40 | 4.21 | 168.24 |
| 38 | `verify/PLE/_ple_conv_spec_writeback_kernel` | 1 | 160.91 | 160.91 |
| 39 | `commit/GDN.state/compact_dma_kernel` | 3 | 42.00 | 125.99 |
| 40 | `verify/QSA.Indexer/QuantLightningIndexerV2Metadata` | 1 | 125.37 | 125.37 |

</details>
