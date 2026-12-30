# A5 Qwen4 · C4 · 每物理角色卡

P 统计逻辑输入，D 统计 Stable 有效输出。时延分别为 TTFT、TPOT，单位 ms。结果为条件估算，验收见 [verify.json](../verify.json)。

## 基线与推演

| case | B0 | Braw | Bcal | V1.5 | F0-limit | F3 |
|---|---|---|---|---|---|---|
| [128k-1-pure-p](calls/128k-1-pure-p.md) | 26598.0201 | 16419.7634 | 26885.8517 | 26912.1479 | 26956.4129 | 35689.8066 |
| [128k-1-single-prefix-pure-p](calls/128k-1-single-prefix-pure-p.md) | 221189.8664 | 150655.8709 | 229946.2269 | 235988.7422 | 236175.2725 | 293080.5671 |
| [128k-1k-pure-d](calls/128k-1k-pure-d.md) | 4256.5782 | 649.7769 | 5034.8184 | 5319.8138 | 7836.6326 | 10060.2251 |
| [16k-1-pure-p](calls/16k-1-pure-p.md) | 33052.1687 | 16449.9972 | 32519.8430 | 33265.5263 | 33273.5890 | 40535.7432 |
| [16k-1k-pure-d](calls/16k-1k-pure-d.md) | 9460.7703 | 1653.6565 | 10093.4230 | 11077.5313 | 14293.1679 | 14293.1679 |

## 适用范围

H=4398046511104 B/s。裸峰值计价，IEEE FP32 27 TOPS。MFU 95%，MBU 85%，Vector 1.5×。PD 取 448 GB/s、4.5 µs，Host 112 GB/s，带宽项各乘 0.80。
Braw 来自 [ModelRunner 代表形状](../analytic.csv)，Attention 枚举为 FP8，KV 字节按版本覆盖。Bpeak 是 trace 裸峰估算，单独列账。F0-cal 等于 Bcal。留出按时间切分，稀疏桶为代理。
服务模型使用匿名到达时间。P 按平均未命中量回放，D 以全程采信率模拟两次草稿，首 token 来自 P。KV 以日志容量和 128 token 对齐粗筛。图补齐复用采样档，未采档按邻近图保守计时。未独立验证逐池显存、PD 暴露、逐请求历史和 Stable 内采信。
单次均值乘调用次数得到累计耗时，先加总异形，再按完整步频率加权。子表各步独立排名，跨流重叠和未覆盖间隔分别计入 O、G。所有档均保留榜外。

[误差](../errors.csv) · [留出](../holdout.csv) · [候选](../search.csv.gz) · [服务](../service.csv) · [问题映射](../issue17.csv)

## [128k-1-pure-p](calls/128k-1-pure-p.md) · P 单次 forward · 调度 chunk 含 MTP

按种子统计的淘汰记录 {'SLO': 39, 'unstable arrival': 36}。Bcal 相对实测的有符号误差 latency -34.3499%，tps 1.0822%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 7 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **47.41%**；单步总耗时 `144778.97 µs` (`Bcal`) → `119354.69 µs` (`V1.5`, **1.21×**) → `119354.69 µs` (`F0-limit`, **1.21×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `prefill/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 67670.19 | 67670.19 | 36785.42 | 1.84× | 6.31% → 11.61% | 11.03% → 20.29% | `vector` |
| 2 | `prefill/HC` | `TextGatedResidual` | Vector | 81.0 | 31393.05 | 22903.19 | 22903.19 | 1.37× | - | 10.34% → 14.18% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 3 | `prefill/Aux` | `Cast` | Vector | 66.9 | 15695.72 | 15617.19 | 15617.19 | 1.01× | - | 6.52% → 6.56% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 4 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 14785.19 | 14785.19 | 5770.55 | 2.56× | 2.35% → 6.02% | 15.65% → 40.09% | `vector` |
| 5 | `prefill/QSA.projection` | `MatMulV3` | Cube/CV | 40.0 | 14730.93 | 14730.93 | 14669.25 | 1.00× | 97.19% → 97.60% | 9.34% → 9.38% | `already above compute target` |
| 6 | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 14584.39 | 14584.39 | 14584.39 | 1.00× | 98.05% → 98.05% | 11.44% → 11.44% | `already above compute target` |
| 7 | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | Vector | 30.0 | 13646.92 | 10084.24 | 10084.24 | 1.35× | - | 10.35% → 14.01% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 8 | `prefill/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 10540.78 | 10540.78 | 10009.21 | 1.05× | 91.96% → 96.85% | 9.86% → 10.38% | `HBM` |
| 9 | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9722.00 | 8815.90 | 8815.90 | 1.10× | - | 56.51% → 62.32% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 10 | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 9183.58 | 9183.58 | 6690.06 | 1.37× | 69.21% → 95.00% | 48.60% → 66.71% | `cube` |
| 11 | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 7001.53 | 5895.62 | 5895.62 | 1.19× | - | 26.17% → 31.08% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `draft1/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 6895.48 | 6895.48 | 3745.39 | 1.84× | 6.19% → 11.40% | 10.82% → 19.93% | `vector` |
| 13 | `prefill/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 6172.43 | 4150.45 | 4150.45 | 1.49× | - | 1.24% → 1.84% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 6054.30 | 6054.30 | 4588.88 | 1.32× | 52.49% → 69.25% | 64.43% → 85.00% | `HBM` |
| 15 | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 6038.75 | 6038.75 | 5548.24 | 1.09× | 89.62% → 97.55% | 11.06% → 12.04% | `already above compute target` |
| 16 | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 6026.86 | 5916.00 | 5916.00 | 1.02× | - | 12.18% → 12.41% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |

### Bcal · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 6767.0193 | 67670.1935 | 1 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 387.5686 | 31393.0540 | 2 |
| 3 | prefill/Aux/Cast | 66.8571 | 234.7650 | 15695.7168 | 3 |
| 4 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 1478.5187 | 14785.1872 | 4 |
| 5 | prefill/QSA.projection/MatMulV3 | 40.0000 | 368.2732 | 14730.9295 | 5 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1462 | 14584.3865 | 6 |
| 7 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 454.8974 | 13646.9212 | 7 |
| 8 | prefill/GDN.projection/MatMulV3 | 60.0000 | 175.6797 | 10540.7838 | 8 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 121.5249 | 9721.9952 | 9 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 229.5895 | 9183.5782 | 10 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 233.3844 | 7001.5315 | 12 |
| 12 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 6895.4768 | 6895.4767 | 11 |
| 13 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 617.2427 | 6172.4267 | 13 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 151.3574 | 6054.2967 | 14 |
| 15 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 201.2915 | 6038.7452 | 15 |
| 16 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 150.6716 | 6026.8628 | 16 |

T_stage = Top16 + Tail − O + G = 240142.0858 + 65261.0276 − 23802.3979 + 9564.9564 = **291165.6719 µs**。W=305403.1134，U=281600.7155。

### F0-limit · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 3678.5417 | 36785.4172 | 1 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 282.7554 | 22903.1872 | 2 |
| 3 | prefill/Aux/Cast | 66.8571 | 233.5904 | 15617.1879 | 3 |
| 4 | prefill/QSA.projection/MatMulV3 | 40.0000 | 366.7313 | 14669.2534 | 5 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1462 | 14584.3865 | 6 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 336.1414 | 10084.2408 | 7 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 166.8202 | 10009.2105 | 8 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 110.1987 | 8815.8958 | 9 |
| 9 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 10 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 147.9000 | 5915.9984 | 16 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 196.5207 | 5895.6199 | 11 |
| 12 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 577.0553 | 5770.5532 | 4 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 184.9414 | 5548.2408 | 15 |
| 14 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 120.4582 | 4818.3275 | 17 |
| 15 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 114.7220 | 4588.8783 | 14 |
| 16 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 415.0450 | 4150.4505 | 13 |

T_stage = Top16 + Tail − O + G = 176846.9097 + 53124.8814 − 12454.4161 + 9564.9564 = **227082.3315 µs**。W=229971.7911，U=217517.3750。

## [128k-1-single-prefix-pure-p](calls/128k-1-single-prefix-pure-p.md) · P 单次 forward · 调度 chunk 含 MTP

按种子统计的淘汰记录 {'unstable arrival': 18, 'SLO': 27}。Bcal 相对实测的有符号误差 latency -53.8260%，tps 3.9588%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 7 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **45.67%**；单步总耗时 `155929.07 µs` (`Bcal`) → `134551.14 µs` (`V1.5`, **1.16×**) → `134551.14 µs` (`F0-limit`, **1.16×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `prefill/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 69283.07 | 69283.07 | 37838.33 | 1.83× | 7.09% → 12.98% | 12.15% → 22.25% | `vector` |
| 2 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 45625.80 | 45625.80 | 17384.37 | 2.62× | 2.67% → 7.02% | 17.54% → 46.03% | `vector` |
| 3 | `prefill/Aux` | `Cast` | Vector | 71.6 | 44200.28 | 43941.82 | 43941.82 | 1.01× | - | 1.92% → 1.93% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 4 | `prefill/HC` | `TextGatedResidual` | Vector | 81.0 | 28790.65 | 21740.55 | 21740.55 | 1.32× | - | 9.46% → 12.53% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 5 | `prefill/QSA.projection` | `MatMulV3` | Cube/CV | 40.0 | 12341.59 | 12341.59 | 12214.58 | 1.01× | 96.32% → 97.33% | 9.26% → 9.36% | `already above compute target` |
| 6 | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 12157.50 | 12157.50 | 12157.50 | 1.00× | 97.67% → 97.67% | 11.64% → 11.64% | `already above compute target` |
| 7 | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | Vector | 30.0 | 11440.68 | 8474.84 | 8474.84 | 1.35× | - | 10.33% → 13.94% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 8 | `prefill/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 8978.93 | 8978.93 | 8511.54 | 1.05× | 89.64% → 94.57% | 9.83% → 10.37% | `HBM` |
| 9 | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 8207.12 | 7447.99 | 7447.99 | 1.10× | - | 55.59% → 61.26% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 10 | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 8033.66 | 8033.66 | 5674.61 | 1.42× | 67.10% → 95.00% | 51.61% → 73.06% | `cube` |
| 11 | `draft1/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 6716.29 | 6716.29 | 3660.03 | 1.84× | 7.32% → 13.42% | 12.54% → 23.00% | `vector` |
| 12 | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 5895.11 | 4975.06 | 4975.06 | 1.18× | - | 25.82% → 30.59% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 13 | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 5217.11 | 5108.54 | 5108.54 | 1.02× | - | 11.69% → 11.94% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 5184.78 | 5184.78 | 4069.27 | 1.27× | 51.99% → 66.24% | 66.71% → 85.00% | `HBM` |
| 15 | `prefill/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 5134.27 | 3453.61 | 3453.61 | 1.49× | - | 1.23% → 1.83% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 16 | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 5063.76 | 5063.76 | 4643.77 | 1.09× | 88.75% → 96.78% | 11.18% → 12.19% | `cube` |

### Bcal · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 6928.3069 | 69283.0691 | 1 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 4562.5800 | 45625.8005 | 2 |
| 3 | prefill/Aux/Cast | 71.5714 | 617.5687 | 44200.2755 | 3 |
| 4 | prefill/HC/TextGatedResidual | 81.0000 | 355.4401 | 28790.6456 | 4 |
| 5 | prefill/QSA.projection/MatMulV3 | 40.0000 | 308.5399 | 12341.5946 | 5 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 405.2499 | 12157.4969 | 6 |
| 7 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 381.3559 | 11440.6775 | 7 |
| 8 | prefill/GDN.projection/MatMulV3 | 60.0000 | 149.6488 | 8978.9289 | 8 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 102.5890 | 8207.1235 | 9 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 200.8416 | 8033.6636 | 10 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 6716.2854 | 6716.2854 | 11 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 196.5037 | 5895.1115 | 12 |
| 13 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 130.4278 | 5217.1135 | 13 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 129.6195 | 5184.7791 | 14 |
| 15 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 513.4270 | 5134.2702 | 15 |
| 16 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 168.7922 | 5063.7648 | 16 |

T_stage = Top16 + Tail − O + G = 282270.6003 + 59172.9370 − 46885.2600 + 13353.3559 = **307911.6331 µs**。W=341443.5373，U=294558.2773。

### F0-limit · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/Aux/Cast | 71.5714 | 613.9576 | 43941.8215 | 3 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 3783.8332 | 37838.3317 | 1 |
| 3 | prefill/HC/TextGatedResidual | 81.0000 | 268.4019 | 21740.5503 | 4 |
| 4 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 1738.4367 | 17384.3672 | 2 |
| 5 | prefill/QSA.projection/MatMulV3 | 40.0000 | 305.3646 | 12214.5842 | 5 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 405.2499 | 12157.4969 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 141.8591 | 8511.5432 | 8 |
| 8 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 282.4948 | 8474.8439 | 7 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 93.0999 | 7447.9915 | 9 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 141.8651 | 5674.6058 | 10 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 127.7134 | 5108.5370 | 13 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 165.8355 | 4975.0646 | 12 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 154.7923 | 4643.7691 | 16 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 101.7317 | 4069.2661 | 14 |
| 15 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 101.0285 | 4041.1390 | 17 |
| 16 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 3660.0277 | 3660.0277 | 11 |

T_stage = Top16 + Tail − O + G = 201883.9396 + 47083.9777 − 21976.6717 + 13353.3559 = **240344.6015 µs**。W=248967.9173，U=226991.2457。

## [128k-1k-pure-d](calls/128k-1k-pure-d.md) · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按种子统计的淘汰记录 {}。Bcal 相对实测的有符号误差 latency 6.7445%，tps 18.2832%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 53 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **42.81%**；单步总耗时 `16674.27 µs` (`Bcal`) → `14546.95 µs` (`V1.5`, **1.15×**) → `14546.95 µs` (`F0-limit`, **1.15×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `verify/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 5085.56 | 5085.56 | 635.34 | 8.00× | 0.76% → 6.09% | 10.09% → 80.74% | `vector` |
| 2 | `verify/GDN` | `gdn_recoverssm_verify_chunked_kernel` | Vector | 30.0 | 4271.38 | 2948.82 | 2948.82 | 1.45× | - | 21.72% → 31.46% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 3 | `verify/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 4025.70 | 4025.70 | 1196.71 | 3.36× | 0.97% → 3.25% | 25.27% → 85.00% | `HBM` |
| 4 | `verify/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 2973.37 | 2973.37 | 3105.37 | 0.96× | 13.36% → 12.79% | 88.77% → 85.00% | `HBM` |
| 5 | `verify/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 1830.42 | 1830.42 | 1600.55 | 1.14× | 10.85% → 12.41% | 74.33% → 85.00% | `HBM` |
| 6 | `commit/GDN.state` | `gdn_recoverssm_state_commit_kernel` | Vector | 3.0 | 1646.93 | 1269.72 | 1269.72 | 1.30× | - | 56.33% → 73.06% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 7 | `verify/HC` | `_hc_combine_final_norm_segmented_kernel` | Vector | 79.0 | 1227.57 | 1227.57 | 1227.57 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 8 | `verify/HC` | `MatMulV3.272` | Cube/CV | 80.0 | 1056.21 | 1056.21 | 178.59 | 5.91× | 16.06% → 95.00% | 13.49% → 79.81% | `cube` |
| 9 | `verify/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 892.78 | 838.32 | 838.32 | 1.06× | - | 2.01% → 2.14% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 10 | `verify/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 781.61 | 781.61 | 261.00 | 2.99× | 31.12% → 93.21% | 17.75% → 53.15% | `HBM` |
| 11 | `verify/HC` | `_hc_gate_mix_kernel` | Vector | 81.0 | 724.32 | 724.32 | 724.32 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `verify/HC` | `MatMulV3.8192` | Cube/CV | 81.0 | 678.49 | 678.49 | 170.52 | 3.98× | 23.83% → 94.81% | 20.54% → 81.73% | `cube` |
| 13 | `verify/GDN` | `CausalConv1d` | Vector | 30.0 | 634.91 | 545.83 | 545.83 | 1.16× | - | 16.05% → 18.67% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `verify/Logits` | `MatMulV3` | Cube/CV | 1.0 | 564.92 | 564.92 | 509.51 | 1.11× | 85.68% → 95.00% | 44.86% → 49.74% | `cube` |
| 15 | `verify/QSA.projection` | `MatMulV3` | Cube/CV | 41.0 | 536.27 | 536.27 | 370.58 | 1.45× | 53.92% → 78.03% | 7.01% → 10.14% | `cube` |
| 16 | `verify/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 527.26 | 527.26 | 377.76 | 1.40× | 68.06% → 95.00% | 40.47% → 56.48% | `cube` |

### Bcal · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 508.5557 | 5085.5567 | 1 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 142.3792 | 4271.3772 | 2 |
| 3 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 402.5696 | 4025.6955 | 3 |
| 4 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 74.3342 | 2973.3679 | 4 |
| 5 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 45.7604 | 1830.4179 | 5 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 548.9761 | 1646.9284 | 6 |
| 7 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 15.5389 | 1227.5707 | 7 |
| 8 | verify/HC/MatMulV3.272 | 80.0000 | 13.2027 | 1056.2134 | 8 |
| 9 | verify/Router/MoeInitRoutingV3 | 40.0000 | 22.3194 | 892.7760 | 9 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 13.0268 | 781.6064 | 10 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 8.9423 | 724.3250 | 11 |
| 12 | verify/HC/MatMulV3.8192 | 81.0000 | 8.3764 | 678.4892 | 12 |
| 13 | verify/GDN/CausalConv1d | 30.0000 | 21.1637 | 634.9107 | 13 |
| 14 | verify/Logits/MatMulV3 | 1.0000 | 564.9158 | 564.9158 | 14 |
| 15 | verify/QSA.projection/MatMulV3 | 41.0000 | 13.0798 | 536.2710 | 15 |
| 16 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 17.5754 | 527.2630 | 16 |

T_stage = Top16 + Tail − O + G = 27457.6849 + 11487.7738 − 152.6898 + 469.5874 = **39262.3563 µs**。W=38945.4587，U=38792.7689。

### F0-limit · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 77.6343 | 3105.3715 | 4 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 98.2941 | 2948.8220 | 2 |
| 3 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 40.0137 | 1600.5465 | 5 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 423.2394 | 1269.7183 | 6 |
| 5 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 15.5389 | 1227.5707 | 7 |
| 6 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 119.6709 | 1196.7088 | 3 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 20.9580 | 838.3210 | 9 |
| 8 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 8.9423 | 724.3250 | 11 |
| 9 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 63.5342 | 635.3420 | 1 |
| 10 | verify/GDN/CausalConv1d | 30.0000 | 18.1942 | 545.8261 | 13 |
| 11 | verify/Logits/MatMulV3 | 1.0000 | 509.5133 | 509.5133 | 14 |
| 12 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 5.4560 | 436.4767 | 18 |
| 13 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 12.5919 | 377.7582 | 16 |
| 14 | verify/QSA.projection/MatMulV3 | 41.0000 | 9.0386 | 370.5820 | 15 |
| 15 | draft2/Logits/MatMulV3 | 1.0000 | 281.5600 | 281.5600 | 22 |
| 16 | draft1/Logits/MatMulV3 | 1.0000 | 280.9914 | 280.9914 | 23 |

T_stage = Top16 + Tail − O + G = 16349.4337 + 8301.9381 − 14.9507 + 469.5874 = **25106.0085 µs**。W=24651.3718，U=24636.4211。

## [16k-1-pure-p](calls/16k-1-pure-p.md) · P 单次 forward · 调度 chunk 含 MTP

按种子统计的淘汰记录 {'unstable arrival': 36, 'SLO': 39}。Bcal 相对实测的有符号误差 latency 123.0868%，tps -1.6106%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 9 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **52.60%**；单步总耗时 `134824.29 µs` (`Bcal`) → `109387.93 µs` (`V1.5`, **1.23×**) → `109387.93 µs` (`F0-limit`, **1.23×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `prefill/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 41944.81 | 41944.81 | 22394.77 | 1.87× | 7.55% → 14.14% | 13.27% → 24.86% | `vector` |
| 2 | `prefill/HC` | `TextGatedResidual` | Vector | 81.0 | 31191.84 | 22701.15 | 22701.15 | 1.37× | - | 10.41% → 14.30% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 3 | `prefill/QSA.projection` | `MatMulV3` | Cube/CV | 40.0 | 14727.26 | 14727.26 | 14666.36 | 1.00× | 97.21% → 97.61% | 9.34% → 9.38% | `already above compute target` |
| 4 | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 14584.35 | 14584.35 | 14584.35 | 1.00× | 98.05% → 98.05% | 11.44% → 11.44% | `already above compute target` |
| 5 | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | Vector | 30.0 | 13677.69 | 10109.84 | 10109.84 | 1.35× | - | 10.33% → 13.97% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 6 | `prefill/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 10532.58 | 10532.58 | 10005.60 | 1.05× | 92.03% → 96.88% | 9.86% → 10.38% | `HBM` |
| 7 | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9755.04 | 8847.50 | 8847.50 | 1.10× | - | 56.32% → 62.10% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 8 | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 9249.95 | 9249.95 | 6690.06 | 1.38× | 68.71% → 95.00% | 48.25% → 66.71% | `cube` |
| 9 | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 6980.94 | 5875.26 | 5875.26 | 1.19× | - | 26.25% → 31.18% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 10 | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 6202.22 | 6086.17 | 6086.17 | 1.02× | - | 11.84% → 12.07% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 11 | `prefill/QSA` | `_store_mxfp4_kv_kernel` | Vector | 10.0 | 6165.68 | 4146.08 | 4146.08 | 1.49× | - | 1.24% → 1.84% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 6082.01 | 6082.01 | 4588.88 | 1.33× | 52.25% → 69.25% | 64.13% → 85.00% | `HBM` |
| 13 | `prefill/Aux` | `Cast` | Vector | 67.3 | 6043.81 | 5963.79 | 5963.79 | 1.01× | - | 16.99% → 17.21% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 6035.22 | 6035.22 | 5547.19 | 1.09× | 89.68% → 97.57% | 11.07% → 12.04% | `already above compute target` |
| 15 | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5693.63 | 4758.56 | 4758.56 | 1.20× | - | 48.30% → 57.79% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 16 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 4699.64 | 4699.64 | 1786.04 | 2.63× | 2.00% → 5.25% | 13.96% → 36.74% | `vector` |

### Bcal · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 4194.4813 | 41944.8127 | 1 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 385.0844 | 31191.8360 | 2 |
| 3 | prefill/QSA.projection/MatMulV3 | 40.0000 | 368.1816 | 14727.2622 | 3 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1451 | 14584.3538 | 4 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 455.9229 | 13677.6877 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 175.5429 | 10532.5760 | 6 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 121.9380 | 9755.0432 | 7 |
| 8 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 231.2486 | 9249.9452 | 8 |
| 9 | prefill/GDN/CausalConv1d | 30.0000 | 232.6981 | 6980.9437 | 9 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 155.0554 | 6202.2172 | 10 |
| 11 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 616.5682 | 6165.6818 | 12 |
| 12 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 152.0503 | 6082.0100 | 13 |
| 13 | prefill/Aux/Cast | 67.3333 | 89.7596 | 6043.8148 | 11 |
| 14 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 201.1741 | 6035.2215 | 14 |
| 15 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 142.3408 | 5693.6327 | 15 |
| 16 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 469.9638 | 4699.6380 | 16 |

T_stage = Top16 + Tail − O + G = 193566.6764 + 62732.8828 − 14140.1249 + 10501.8528 = **252661.2871 µs**。W=256299.5592，U=242159.4343。

### F0-limit · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 280.2611 | 22701.1460 | 2 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 2239.4771 | 22394.7714 | 1 |
| 3 | prefill/QSA.projection/MatMulV3 | 40.0000 | 366.6590 | 14666.3610 | 3 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1451 | 14584.3538 | 4 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 336.9946 | 10109.8375 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 166.7599 | 10005.5955 | 6 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 110.5937 | 8847.4995 | 7 |
| 8 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 152.1543 | 6086.1731 | 10 |
| 10 | prefill/Aux/Cast | 67.3333 | 88.5712 | 5963.7922 | 13 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 195.8421 | 5875.2637 | 9 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 184.9063 | 5547.1877 | 14 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 118.9640 | 4758.5596 | 15 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 114.7220 | 4588.8783 | 12 |
| 15 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 414.6081 | 4146.0813 | 11 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 112.6020 | 3378.0588 | 18 |

T_stage = Top16 + Tail − O + G = 150343.6212 + 49552.5728 − 8608.3183 + 10501.8528 = **201789.7285 µs**。W=199896.1940，U=191287.8757。

## [16k-1k-pure-d](calls/16k-1k-pure-d.md) · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按种子统计的淘汰记录 {}。Bcal 相对实测的有符号误差 latency 5.9801%，tps 6.6871%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 41 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **56.26%**；单步总耗时 `28166.85 µs` (`Bcal`) → `23589.99 µs` (`V1.5`, **1.19×**) → `23589.99 µs` (`F0-limit`, **1.19×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `verify/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 8760.26 | 8760.26 | 1253.40 | 6.99× | 0.85% → 5.94% | 11.26% → 78.72% | `vector` |
| 2 | `verify/GDN` | `gdn_recoverssm_verify_chunked_kernel` | Vector | 30.0 | 8465.24 | 5802.70 | 5802.70 | 1.46× | - | 21.63% → 31.56% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 3 | `verify/HC` | `TextGatedResidual` | Vector | 81.0 | 5192.49 | 4679.59 | 4679.59 | 1.11× | - | 5.80% → 6.44% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 4 | `commit/GDN.state` | `gdn_recoverssm_state_commit_kernel` | Vector | 3.0 | 3297.69 | 2493.63 | 2493.63 | 1.32× | - | 55.53% → 73.43% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 5 | `verify/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 2387.40 | 2387.40 | 3154.86 | 0.76× | 16.64% → 12.59% | 112.32% → 85.00% | `HBM` |
| 6 | `verify/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 1469.86 | 1469.86 | 1669.48 | 0.88× | 13.51% → 11.90% | 96.54% → 85.00% | `HBM` |
| 7 | `verify/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 1082.21 | 1082.21 | 299.08 | 3.62× | 0.89% → 3.21% | 23.49% → 85.00% | `HBM` |
| 8 | `verify/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 1081.10 | 1019.56 | 1019.56 | 1.06× | - | 3.19% → 3.38% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 9 | `verify/Logits` | `MatMulV3` | Cube/CV | 1.0 | 1018.54 | 1018.54 | 951.69 | 1.07× | 88.77% → 95.00% | 27.00% → 28.89% | `cube` |
| 10 | `verify/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 1001.43 | 1001.43 | 486.06 | 2.06× | 45.37% → 93.48% | 15.93% → 32.81% | `HBM` |
| 11 | `draft1/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 914.22 | 914.22 | 125.34 | 7.29× | 0.81% → 5.94% | 10.79% → 78.72% | `vector` |
| 12 | `verify/QSA.projection` | `MatMulV3` | Cube/CV | 40.0 | 880.58 | 880.58 | 706.41 | 1.25× | 76.21% → 95.00% | 7.58% → 9.45% | `cube` |
| 13 | `verify/GDN` | `CausalConv1d` | Vector | 30.0 | 877.21 | 738.23 | 738.23 | 1.19× | - | 22.88% → 27.19% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `verify/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 858.87 | 858.87 | 705.59 | 1.22× | 78.05% → 95.00% | 28.75% → 35.00% | `cube` |
| 15 | `verify/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 835.19 | 835.19 | 835.19 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 16 | `verify/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 428.55 | 428.55 | 267.05 | 1.60× | 59.20% → 95.00% | 22.21% → 35.64% | `cube` |

### Bcal · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 876.0260 | 8760.2597 | 1 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 282.1747 | 8465.2421 | 2 |
| 3 | verify/HC/TextGatedResidual | 81.0000 | 64.1048 | 5192.4895 | 3 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 1099.2298 | 3297.6894 | 4 |
| 5 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 59.6850 | 2387.4000 | 5 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 36.7464 | 1469.8560 | 6 |
| 7 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 108.2210 | 1082.2100 | 7 |
| 8 | verify/Router/MoeInitRoutingV3 | 40.0000 | 27.0274 | 1081.0969 | 8 |
| 9 | verify/Logits/MatMulV3 | 1.0000 | 1018.5370 | 1018.5370 | 9 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 16.6905 | 1001.4290 | 10 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 914.2213 | 914.2213 | 11 |
| 12 | verify/QSA.projection/MatMulV3 | 40.0000 | 22.0146 | 880.5849 | 12 |
| 13 | verify/GDN/CausalConv1d | 30.0000 | 29.2404 | 877.2129 | 13 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 28.6289 | 858.8680 | 14 |
| 15 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4398 | 835.1868 | 15 |
| 16 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 14.2852 | 428.5546 | 16 |

T_stage = Top16 + Tail − O + G = 38550.8381 + 11511.8489 − 174.2014 + 379.5377 = **50268.0233 µs**。W=50062.6870，U=49888.4856。

### F0-limit · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 193.4233 | 5802.6984 | 2 |
| 2 | verify/HC/TextGatedResidual | 81.0000 | 57.7727 | 4679.5920 | 3 |
| 3 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 78.8715 | 3154.8607 | 5 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 831.2092 | 2493.6277 | 4 |
| 5 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 41.7369 | 1669.4779 | 6 |
| 6 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 125.3397 | 1253.3969 | 1 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 25.4890 | 1019.5608 | 8 |
| 8 | verify/Logits/MatMulV3 | 1.0000 | 951.6900 | 951.6900 | 9 |
| 9 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4398 | 835.1868 | 15 |
| 10 | verify/GDN/CausalConv1d | 30.0000 | 24.6076 | 738.2281 | 13 |
| 11 | verify/QSA.projection/MatMulV3 | 40.0000 | 17.6602 | 706.4091 | 12 |
| 12 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 23.5197 | 705.5924 | 14 |
| 13 | verify/GDN.projection/MatMulV3 | 60.0000 | 8.1010 | 486.0597 | 10 |
| 14 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 34.8765 | 348.7646 | 22 |
| 15 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 8.3127 | 332.5081 | 17 |
| 16 | verify/Router/MoeGatingTopK | 40.0000 | 7.9692 | 318.7669 | 18 |

T_stage = Top16 + Tail − O + G = 25496.4203 + 9337.0672 − 12.9902 + 379.5377 = **35200.0349 µs**。W=34833.4875，U=34820.4973。
