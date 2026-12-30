# A5 Qwen4 · C8 · 每物理角色卡

P 统计逻辑输入，D 统计 Stable 有效输出。时延分别为 TTFT、TPOT，单位 ms。结果为条件估算，验收见 [verify.json](../verify.json)。

## 基线与推演

| case | B0 | Braw | Bcal | V1.5 | F0-limit | F3 |
|---|---|---|---|---|---|---|
| [128k-1-pure-p](calls/128k-1-pure-p.md) | 30803.1505 | 15590.2766 | 31726.4410 | 31758.6639 | 31821.1613 | 42621.9277 |
| [128k-1-single-prefix-pure-p](calls/128k-1-single-prefix-pure-p.md) | 252946.0398 | 164736.2929 | 269112.7585 | 271756.6912 | 272034.4254 | 365077.3446 |
| [128k-1k-pure-d](calls/128k-1k-pure-d.md) | 3818.7773 | 372.7169 | 3544.5746 | 3666.4699 | 4748.5738 | 5778.2523 |
| [16k-1-pure-p](calls/16k-1-pure-p.md) | 37622.2591 | 15644.8796 | 37684.3237 | 37692.5519 | 37699.5977 | 46219.6816 |
| [16k-1k-pure-d](calls/16k-1k-pure-d.md) | 8607.1201 | 1590.7793 | 9626.4977 | 10558.2346 | 13760.1316 | 13760.1316 |

## 适用范围

H=4398046511104 B/s。裸峰值计价，IEEE FP32 27 TOPS。MFU 95%，MBU 85%，Vector 1.5×。PD 取 448 GB/s、4.5 µs，Host 112 GB/s，带宽项各乘 0.80。
Braw 来自 [ModelRunner 代表形状](../analytic.csv)，Attention 枚举为 FP8，KV 字节按版本覆盖。Bpeak 是 trace 裸峰估算，单独列账。F0-cal 等于 Bcal。留出按时间切分，稀疏桶为代理。
服务模型使用匿名到达时间。P 按平均未命中量回放，D 以全程采信率模拟两次草稿，首 token 来自 P。KV 以日志容量和 128 token 对齐粗筛。图补齐复用采样档，未采档按邻近图保守计时。未独立验证逐池显存、PD 暴露、逐请求历史和 Stable 内采信。
单次均值乘调用次数得到累计耗时，先加总异形，再按完整步频率加权。子表各步独立排名，跨流重叠和未覆盖间隔分别计入 O、G。所有档均保留榜外。

[误差](../errors.csv) · [留出](../holdout.csv) · [候选](../search.csv.gz) · [服务](../service.csv) · [问题映射](../issue17.csv)

## [128k-1-pure-p](calls/128k-1-pure-p.md) · P 单次 forward · 调度 chunk 含 MTP

按种子统计的淘汰记录 {'SLO': 33, 'unstable arrival': 42}。Bcal 相对实测的有符号误差 latency -55.8730%，tps 2.9974%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 9 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **46.47%**；单步总耗时 `113255.90 µs` (`Bcal`) → `92297.45 µs` (`V1.5`, **1.23×**) → `92297.45 µs` (`F0-limit`, **1.23×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `prefill/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 44223.46 | 44223.46 | 19830.23 | 2.23× | 20.36% → 45.41% | 33.25% → 74.16% | `vector` |
| 2 | `prefill/HC` | `TextGatedResidual` | Vector | 81.0 | 30958.38 | 22466.35 | 22466.35 | 1.38× | - | 10.49% → 14.45% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 3 | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 16234.16 | 16234.16 | 13380.12 | 1.21× | 78.30% → 95.00% | 31.25% → 37.92% | `cube` |
| 4 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 15904.91 | 15904.91 | 10002.68 | 1.59× | 5.62% → 8.94% | 35.92% → 57.12% | `vector` |
| 5 | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 14618.88 | 14618.88 | 14618.88 | 1.00× | 97.82% → 97.82% | 11.41% → 11.41% | `already above compute target` |
| 6 | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | Vector | 30.0 | 13678.95 | 10111.79 | 10111.79 | 1.35× | - | 10.33% → 13.97% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 7 | `prefill/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 10555.34 | 10555.34 | 10032.33 | 1.05× | 91.84% → 96.62% | 9.84% → 10.36% | `HBM` |
| 8 | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9779.18 | 8868.75 | 8868.75 | 1.10× | - | 56.18% → 61.95% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 9 | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 8728.97 | 8728.97 | 6690.06 | 1.30× | 72.81% → 95.00% | 46.43% → 60.58% | `cube` |
| 10 | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 7694.61 | 7215.60 | 7215.60 | 1.07× | - | 36.25% → 38.66% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 11 | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 7006.80 | 5898.84 | 5898.84 | 1.19× | - | 26.15% → 31.06% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5593.37 | 4658.71 | 4658.71 | 1.20× | - | 49.17% → 59.03% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 13 | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 20.0 | 5539.71 | 5539.71 | 5539.71 | 1.00× | 97.70% → 97.70% | 11.34% → 11.34% | `already above compute target` |
| 14 | `draft1/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 4396.94 | 4396.94 | 1915.38 | 2.30× | 20.48% → 47.01% | 33.45% → 76.78% | `vector` |
| 15 | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4122.20 | 3366.74 | 3366.74 | 1.22× | - | 33.49% → 41.00% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 16 | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3862.26 | 2806.93 | 2806.93 | 1.38× | - | 5.94% → 8.17% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |

### Bcal · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 4422.3455 | 44223.4552 | 1 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 382.2022 | 30958.3777 | 2 |
| 3 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 405.8540 | 16234.1592 | 4 |
| 4 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 1590.4909 | 15904.9093 | 3 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 487.2961 | 14618.8822 | 5 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 455.9651 | 13678.9525 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 175.9224 | 10555.3432 | 7 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 122.2397 | 9779.1772 | 8 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 218.2242 | 8728.9695 | 9 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 192.3653 | 7694.6108 | 10 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 233.5601 | 7006.8037 | 11 |
| 12 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 139.8342 | 5593.3662 | 12 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 276.9854 | 5539.7088 | 13 |
| 14 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 4396.9387 | 4396.9387 | 14 |
| 15 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 137.4066 | 4122.1988 | 15 |
| 16 | prefill/Aux/UnionSparseGen | 10.0000 | 386.2259 | 3862.2593 | 16 |

T_stage = Top16 + Tail − O + G = 202898.1122 + 40830.4872 − 773.9805 + 9497.0380 = **252451.6568 µs**。W=243728.5993，U=242954.6188。

### F0-limit · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 277.3624 | 22466.3524 | 2 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 1983.0225 | 19830.2255 | 1 |
| 3 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 487.2961 | 14618.8822 | 5 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 334.5031 | 13380.1232 | 3 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 337.0595 | 10111.7857 | 6 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 167.2056 | 10032.3349 | 7 |
| 7 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 1000.2677 | 10002.6765 | 4 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 110.8593 | 8868.7452 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 180.3900 | 7215.5992 | 10 |
| 10 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 9 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 196.6279 | 5898.8383 | 11 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 276.9854 | 5539.7088 | 13 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 116.4677 | 4658.7082 | 12 |
| 14 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 112.2247 | 3366.7403 | 15 |
| 15 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.5559 | 3346.6779 | 17 |
| 16 | prefill/Aux/UnionSparseGen | 10.0000 | 280.6932 | 2806.9323 | 16 |

T_stage = Top16 + Tail − O + G = 148834.3922 + 34167.4039 − 268.4058 + 9497.0380 = **192230.4283 µs**。W=183001.7961，U=182733.3903。

## [128k-1-single-prefix-pure-p](calls/128k-1-single-prefix-pure-p.md) · P 单次 forward · 调度 chunk 含 MTP

按种子统计的淘汰记录 {'unstable arrival': 54, 'SLO': 21}。Bcal 相对实测的有符号误差 latency -78.4309%，tps 6.3914%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 7 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **36.87%**；单步总耗时 `111465.82 µs` (`Bcal`) → `91081.49 µs` (`V1.5`, **1.22×**) → `91081.49 µs` (`F0-limit`, **1.22×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `prefill/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 76787.60 | 76787.60 | 39046.83 | 1.97× | 14.85% → 29.21% | 24.27% → 47.74% | `vector` |
| 2 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 39313.24 | 39313.24 | 22664.85 | 1.73× | 7.26% → 12.59% | 46.11% → 79.99% | `vector` |
| 3 | `prefill/HC` | `TextGatedResidual` | Vector | 81.0 | 30345.88 | 22083.07 | 22083.07 | 1.37× | - | 10.43% → 14.33% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 4 | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 15823.94 | 15823.94 | 13021.73 | 1.22× | 78.18% → 95.00% | 31.64% → 38.45% | `cube` |
| 5 | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 14206.65 | 14206.65 | 14206.65 | 1.00× | 97.96% → 97.96% | 11.46% → 11.46% | `already above compute target` |
| 6 | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | Vector | 30.0 | 13385.85 | 9904.00 | 9904.00 | 1.35× | - | 10.38% → 14.03% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 7 | `prefill/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 10331.29 | 10331.29 | 9816.49 | 1.05× | 91.31% → 96.10% | 9.82% → 10.33% | `HBM` |
| 8 | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9505.10 | 8623.03 | 8623.03 | 1.10× | - | 56.26% → 62.01% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 9 | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 8542.80 | 8542.80 | 6510.86 | 1.31× | 72.40% → 95.00% | 46.58% → 61.12% | `cube` |
| 10 | `draft1/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 7716.09 | 7716.09 | 3755.71 | 2.05× | 14.78% → 30.36% | 24.16% → 49.63% | `vector` |
| 11 | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 7471.45 | 7009.65 | 7009.65 | 1.07× | - | 36.34% → 38.73% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 6844.11 | 5767.35 | 5767.35 | 1.19× | - | 26.06% → 30.93% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 13 | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5465.30 | 4555.24 | 4555.24 | 1.20× | - | 48.97% → 58.76% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 20.0 | 5434.34 | 5434.34 | 5434.34 | 1.00× | 96.92% → 96.92% | 11.29% → 11.29% | `already above compute target` |
| 15 | `draft1/QSA.Indexer` | `LightningIndexerV2` | Cube/CV | 1.0 | 4436.06 | 4436.06 | 4132.30 | 1.07× | 12.88% → 13.82% | 79.18% → 85.00% | `HBM` |
| 16 | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4040.65 | 3306.45 | 3306.45 | 1.22× | - | 33.25% → 40.63% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |

### Bcal · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 7678.7598 | 76787.5982 | 1 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 3931.3239 | 39313.2386 | 2 |
| 3 | prefill/HC/TextGatedResidual | 81.0000 | 374.6405 | 30345.8794 | 3 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 395.5984 | 15823.9355 | 4 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 473.5549 | 14206.6459 | 5 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 446.1950 | 13385.8511 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 172.1882 | 10331.2903 | 7 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 118.8138 | 9505.1032 | 8 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 213.5701 | 8542.8044 | 9 |
| 10 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 7716.0946 | 7716.0946 | 10 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 186.7862 | 7471.4464 | 11 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 228.1370 | 6844.1104 | 12 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 136.6326 | 5465.3047 | 13 |
| 14 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 271.7168 | 5434.3358 | 14 |
| 15 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 4436.0567 | 4436.0567 | 15 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 134.6882 | 4040.6450 | 16 |

T_stage = Top16 + Tail − O + G = 259650.3401 + 42636.2989 − 758.2641 + 15983.3934 = **317511.7684 µs**。W=302286.6391，U=301528.3750。

### F0-limit · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 3904.6829 | 39046.8289 | 1 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 2266.4853 | 22664.8526 | 2 |
| 3 | prefill/HC/TextGatedResidual | 81.0000 | 272.6305 | 22083.0741 | 3 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 473.5549 | 14206.6459 | 5 |
| 5 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 325.5432 | 13021.7271 | 4 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 330.1333 | 9903.9997 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 163.6082 | 9816.4944 | 7 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 107.7879 | 8623.0300 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 175.2412 | 7009.6479 | 11 |
| 10 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 162.7716 | 6510.8635 | 9 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 192.2450 | 5767.3513 | 12 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 271.7168 | 5434.3358 | 14 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 113.8810 | 4555.2383 | 13 |
| 14 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 4132.3005 | 4132.3005 | 15 |
| 15 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 3755.7144 | 3755.7144 | 10 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 110.2150 | 3306.4502 | 16 |

T_stage = Top16 + Tail − O + G = 179838.5549 + 36964.9162 − 261.2157 + 15983.3934 = **232525.6488 µs**。W=216803.4710，U=216542.2553。

## [128k-1k-pure-d](calls/128k-1k-pure-d.md) · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按种子统计的淘汰记录 {}。Bcal 相对实测的有符号误差 latency 22.4925%，tps -7.1804%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 67 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **40.07%**；单步总耗时 `11006.97 µs` (`Bcal`) → `9880.80 µs` (`V1.5`, **1.11×**) → `9880.80 µs` (`F0-limit`, **1.11×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `verify/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 3274.68 | 3274.68 | 601.02 | 5.45× | 1.22% → 6.65% | 15.60% → 85.00% | `HBM` |
| 2 | `verify/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 3059.43 | 3059.43 | 3088.47 | 0.99× | 25.97% → 25.72% | 85.81% → 85.00% | `HBM` |
| 3 | `verify/GDN` | `gdn_recoverssm_verify_chunked_kernel` | Vector | 30.0 | 2286.62 | 1597.70 | 1597.70 | 1.43× | - | 20.86% → 29.85% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 4 | `verify/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 2007.70 | 2007.70 | 1566.68 | 1.28× | 19.78% → 25.35% | 66.33% → 85.00% | `HBM` |
| 5 | `verify/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 1683.55 | 1683.55 | 1197.92 | 1.41× | 2.38% → 3.35% | 60.48% → 85.00% | `HBM` |
| 6 | `commit/GDN.state` | `gdn_recoverssm_state_commit_kernel` | Vector | 3.0 | 864.36 | 664.39 | 664.39 | 1.30× | - | 55.18% → 71.79% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 7 | `verify/HC` | `MatMulV3.272` | Cube/CV | 80.0 | 841.01 | 841.01 | 132.69 | 6.34× | 10.66% → 67.58% | 13.41% → 85.00% | `HBM` |
| 8 | `verify/HC` | `_hc_combine_final_norm_segmented_kernel` | Vector | 79.0 | 777.77 | 777.77 | 777.77 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 9 | `verify/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 771.13 | 761.73 | 761.73 | 1.01× | - | 4.55% → 4.61% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 10 | `verify/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 644.66 | 644.66 | 150.39 | 4.29× | 19.94% → 85.49% | 19.83% → 85.00% | `HBM` |
| 11 | `verify/HC` | `_hc_gate_mix_kernel` | Vector | 81.0 | 536.34 | 536.34 | 536.34 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `verify/HC` | `MatMulV3.8192` | Cube/CV | 81.0 | 476.90 | 476.90 | 128.60 | 3.71× | 17.92% → 66.45% | 22.92% → 85.00% | `HBM` |
| 13 | `verify/GDN` | `CausalConv1d` | Vector | 30.0 | 453.70 | 401.14 | 401.14 | 1.13× | - | 11.60% → 13.12% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 14 | `verify/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 409.21 | 409.21 | 230.33 | 1.78× | 46.35% → 82.35% | 47.84% → 85.00% | `HBM` |
| 15 | `verify/HC` | `_hc_down_silu_inject_kernel` | Vector | 80.0 | 382.99 | 382.99 | 382.99 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 16 | `verify/Logits` | `MatMulV3` | Cube/CV | 1.0 | 352.16 | 352.16 | 285.48 | 1.23× | 72.64% → 89.61% | 68.90% → 85.00% | `HBM` |

### Bcal · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 327.4681 | 3274.6807 | 1 |
| 2 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 76.4859 | 3059.4343 | 2 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 76.2206 | 2286.6188 | 3 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 50.1925 | 2007.7005 | 4 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 168.3553 | 1683.5534 | 5 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 288.1189 | 864.3566 | 6 |
| 7 | verify/HC/MatMulV3.272 | 80.0000 | 10.5126 | 841.0114 | 7 |
| 8 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 9.8451 | 777.7656 | 8 |
| 9 | verify/Router/MoeInitRoutingV3 | 40.0000 | 19.2783 | 771.1322 | 9 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 10.7444 | 644.6648 | 10 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 6.6215 | 536.3385 | 11 |
| 12 | verify/HC/MatMulV3.8192 | 81.0000 | 5.8877 | 476.9035 | 12 |
| 13 | verify/GDN/CausalConv1d | 30.0000 | 15.1234 | 453.7034 | 13 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 13.6402 | 409.2050 | 14 |
| 15 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 4.7873 | 382.9859 | 15 |
| 16 | verify/Logits/MatMulV3 | 1.0000 | 352.1629 | 352.1629 | 16 |

T_stage = Top16 + Tail − O + G = 18822.2173 + 8643.8873 − 386.4977 + 3475.9723 = **30555.5793 µs**。W=27466.1047，U=27079.6070。

### F0-limit · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 77.2117 | 3088.4680 | 2 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 53.2568 | 1597.7037 | 3 |
| 3 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 39.1670 | 1566.6813 | 4 |
| 4 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 119.7919 | 1197.9186 | 5 |
| 5 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 9.8451 | 777.7656 | 8 |
| 6 | verify/Router/MoeInitRoutingV3 | 40.0000 | 19.0433 | 761.7331 | 9 |
| 7 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 221.4646 | 664.3939 | 6 |
| 8 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 60.1021 | 601.0208 | 1 |
| 9 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 6.6215 | 536.3385 | 11 |
| 10 | verify/GDN/CausalConv1d | 30.0000 | 13.3715 | 401.1444 | 13 |
| 11 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 4.7873 | 382.9859 | 15 |
| 12 | verify/PD/HixlBatchGet | 3.7463 | 83.5088 | 312.8463 | 18 |
| 13 | verify/Logits/MatMulV3 | 1.0000 | 285.4763 | 285.4763 | 16 |
| 14 | draft2/Logits/MatMulV3 | 1.0000 | 276.7878 | 276.7878 | 20 |
| 15 | draft1/Logits/MatMulV3 | 1.0000 | 276.6778 | 276.6778 | 19 |
| 16 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 6.0009 | 240.0357 | 22 |

T_stage = Top16 + Tail − O + G = 12967.9777 + 6383.7270 − 195.5704 + 3475.9941 = **22632.1284 µs**。W=19351.7047，U=19156.1343。

## [16k-1-pure-p](calls/16k-1-pure-p.md) · P 单次 forward · 调度 chunk 含 MTP

按种子统计的淘汰记录 {'unstable arrival': 30, 'SLO': 30}。Bcal 相对实测的有符号误差 latency -29.3874%，tps 0.1650%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 10 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **55.12%**；单步总耗时 `113315.58 µs` (`Bcal`) → `92245.92 µs` (`V1.5`, **1.23×**) → `92245.92 µs` (`F0-limit`, **1.23×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `prefill/HC` | `TextGatedResidual` | Vector | 81.0 | 31036.31 | 22544.97 | 22544.97 | 1.38× | - | 10.46% → 14.40% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 2 | `prefill/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 20946.01 | 20946.01 | 12429.88 | 1.69× | 30.82% → 51.94% | 50.44% → 85.00% | `HBM` |
| 3 | `prefill/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 16364.09 | 16364.09 | 13380.12 | 1.22× | 77.68% → 95.00% | 31.00% → 37.92% | `cube` |
| 4 | `prefill/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 14691.35 | 14691.35 | 14691.35 | 1.00× | 97.34% → 97.34% | 11.36% → 11.36% | `already above compute target` |
| 5 | `prefill/GDN` | `ChunkGatedDeltaRuleFwd` | Vector | 30.0 | 13767.72 | 10176.03 | 10176.03 | 1.35× | - | 10.26% → 13.88% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 6 | `prefill/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 10600.85 | 10600.85 | 10077.15 | 1.05× | 91.44% → 96.19% | 9.80% → 10.31% | `HBM` |
| 7 | `prefill/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 9809.18 | 8895.78 | 8895.78 | 1.10× | - | 56.01% → 61.76% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 8 | `prefill/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 8829.72 | 8829.72 | 6690.06 | 1.32× | 71.98% → 95.00% | 45.90% → 60.58% | `cube` |
| 9 | `prefill/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 7747.20 | 7270.09 | 7270.09 | 1.07× | - | 36.01% → 38.37% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 10 | `prefill/GDN` | `CausalConv1d` | Vector | 30.0 | 7009.68 | 5895.92 | 5895.92 | 1.19× | - | 26.14% → 31.08% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 11 | `prefill/Router.finalize` | `MoeFinalizeRoutingV2` | Vector | 40.0 | 5634.56 | 4694.81 | 4694.81 | 1.20× | - | 48.81% → 58.58% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 12 | `prefill/QSA.projection` | `QuantBatchMatmulV3` | Cube/CV | 20.0 | 5573.79 | 5573.79 | 5573.79 | 1.00× | 97.10% → 97.10% | 11.28% → 11.28% | `already above compute target` |
| 13 | `prefill/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 4248.18 | 4248.18 | 2049.04 | 2.07× | 4.68% → 9.70% | 30.78% → 63.81% | `vector` |
| 14 | `prefill/GDN.norm` | `_layer_norm_fwd_1pass_kernel_npu` | Vector | 30.0 | 4108.21 | 3352.26 | 3352.26 | 1.23× | - | 33.60% → 41.18% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 15 | `prefill/Aux` | `UnionSparseGen` | Vector | 10.0 | 3758.84 | 2720.71 | 2720.71 | 1.38× | - | 4.82% → 6.66% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 16 | `prefill/GDN` | `fused_gdn_projection_prepare_kernel` | Vector | 30.0 | 3438.85 | 3327.64 | 3327.64 | 1.03× | - | 80.08% → 82.75% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |

### Bcal · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 383.1644 | 31036.3136 | 1 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 2094.6010 | 20946.0102 | 2 |
| 3 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 409.1023 | 16364.0939 | 3 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 489.7116 | 14691.3486 | 4 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 458.9242 | 13767.7247 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 176.6808 | 10600.8457 | 6 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 122.6148 | 9809.1817 | 7 |
| 8 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 220.7429 | 8829.7163 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 193.6799 | 7747.1979 | 9 |
| 10 | prefill/GDN/CausalConv1d | 30.0000 | 233.6559 | 7009.6771 | 10 |
| 11 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 140.8639 | 5634.5559 | 11 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 278.6894 | 5573.7870 | 12 |
| 13 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 424.8182 | 4248.1821 | 13 |
| 14 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 136.9402 | 4108.2063 | 14 |
| 15 | prefill/Aux/UnionSparseGen | 10.0000 | 375.8841 | 3758.8413 | 15 |
| 16 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 114.6285 | 3438.8537 | 16 |

T_stage = Top16 + Tail − O + G = 167564.5359 + 38025.3102 − 774.6486 + 10754.5275 = **215569.7251 µs**。W=205589.8461，U=204815.1976。

### F0-limit · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 278.3329 | 22544.9668 | 1 |
| 2 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 489.7116 | 14691.3486 | 4 |
| 3 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 334.5031 | 13380.1232 | 3 |
| 4 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 1242.9879 | 12429.8790 | 2 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 339.2010 | 10176.0313 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 167.9524 | 10077.1464 | 6 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 111.1973 | 8895.7807 | 7 |
| 8 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 181.7523 | 7270.0918 | 9 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 8 |
| 10 | prefill/GDN/CausalConv1d | 30.0000 | 196.5306 | 5895.9181 | 10 |
| 11 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 278.6894 | 5573.7870 | 12 |
| 12 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 117.3703 | 4694.8102 | 11 |
| 13 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 111.7420 | 3352.2613 | 14 |
| 14 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 110.9215 | 3327.6445 | 16 |
| 15 | prefill/Aux/UnionSparseGen | 10.0000 | 272.0713 | 2720.7131 | 15 |
| 16 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 63.1113 | 2524.4539 | 17 |

T_stage = Top16 + Tail − O + G = 134245.0176 + 31733.9940 − 268.4058 + 10754.5275 = **176465.1332 µs**。W=165979.0116，U=165710.6057。

## [16k-1k-pure-d](calls/16k-1k-pure-d.md) · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按种子统计的淘汰记录 {}。Bcal 相对实测的有符号误差 latency 5.1390%，tps 11.8434%。


#### Top16 逐算子 MFU / MBU 与 Vector 1.5× 变化总览（一次 forward 总耗时，采样 41 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **53.93%**；单步总耗时 `27265.73 µs` (`Bcal`) → `22695.97 µs` (`V1.5`, **1.20×**) → `22695.97 µs` (`F0-limit`, **1.20×**)。

| 名次 | 模块路径 | 具体算子名 (Kernel/Type) | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项与瓶颈说明 |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `verify/QSA` | `GenericBlockSparseAttention` | Cube/CV | 10.0 | 10349.58 | 10349.58 | 2240.02 | 4.62× | 1.44% → 6.65% | 18.40% → 85.00% | `HBM` |
| 2 | `verify/GDN` | `gdn_recoverssm_verify_chunked_kernel` | Vector | 30.0 | 8517.86 | 5839.23 | 5839.23 | 1.46× | - | 21.50% → 31.36% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 3 | `verify/HC` | `TextGatedResidual` | Vector | 81.0 | 5234.77 | 4719.99 | 4719.99 | 1.11× | - | 5.75% → 6.38% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 4 | `commit/GDN.state` | `gdn_recoverssm_state_commit_kernel` | Vector | 3.0 | 3286.42 | 2485.13 | 2485.13 | 1.32× | - | 55.72% → 73.68% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 5 | `verify/Routed.GMM1` | `GroupedMatmul` | Cube/CV | 40.0 | 2785.40 | 2785.40 | 3188.52 | 0.87× | 28.52% → 24.92% | 97.30% → 85.00% | `HBM` |
| 6 | `verify/Routed.GMM2` | `GroupedMatmul` | Cube/CV | 40.0 | 1690.13 | 1690.13 | 1677.89 | 1.01× | 23.50% → 23.67% | 84.38% → 85.00% | `HBM` |
| 7 | `verify/Router` | `MoeInitRoutingV3` | Vector | 40.0 | 1239.93 | 1160.76 | 1160.76 | 1.07× | - | 10.55% → 11.27% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 8 | `draft1/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 1061.89 | 1061.89 | 224.00 | 4.74× | 1.40% → 6.65% | 17.93% → 85.00% | `HBM` |
| 9 | `verify/Logits` | `MatMulV3` | Cube/CV | 1.0 | 1018.08 | 1018.08 | 951.69 | 1.07× | 88.80% → 95.00% | 27.01% → 28.89% | `cube` |
| 10 | `verify/GDN.projection` | `MatMulV3` | Cube/CV | 60.0 | 1009.50 | 1009.50 | 486.06 | 2.08× | 45.01% → 93.48% | 15.80% → 32.81% | `HBM` |
| 11 | `verify/QSA.Indexer` | `QuantLightningIndexerV2` | Cube/CV | 10.0 | 894.60 | 894.60 | 577.08 | 1.55× | 2.15% → 3.33% | 54.83% → 85.00% | `HBM` |
| 12 | `verify/GDN` | `CausalConv1d` | Vector | 30.0 | 882.03 | 742.99 | 742.99 | 1.19× | - | 22.76% → 27.02% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 13 | `verify/GDN.projection` | `QuantBatchMatmulV3` | Cube/CV | 30.0 | 858.55 | 858.55 | 705.59 | 1.22× | 78.07% → 95.00% | 28.76% → 35.00% | `cube` |
| 14 | `verify/HC` | `_hc_combine_final_rowpair_kernel` | Vector | 80.0 | 836.01 | 836.01 | 836.01 | 1.00× | - | - | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |
| 15 | `draft2/QSA` | `GenericBlockSparseAttention` | Cube/CV | 1.0 | 422.34 | 422.34 | 74.77 | 5.65× | 1.18% → 6.64% | 15.05% → 85.00% | `HBM` |
| 16 | `verify/Routed.activation` | `SwigluGroupQuant` | Vector | 40.0 | 399.89 | 336.83 | 336.83 | 1.19× | - | 25.16% → 29.87% | 未拆出流水残余/不可提速部分 (`unresolved residual`，实测耗时中不可归入 MAC/Vector 的固定开销) |

### Bcal · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 1034.9575 | 10349.5750 | 1 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 283.9286 | 8517.8583 | 2 |
| 3 | verify/HC/TextGatedResidual | 81.0000 | 64.6268 | 5234.7723 | 3 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 1095.4724 | 3286.4171 | 4 |
| 5 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 69.6349 | 2785.3970 | 5 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 42.2534 | 1690.1345 | 6 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 30.9982 | 1239.9283 | 7 |
| 8 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 1061.8893 | 1061.8893 | 8 |
| 9 | verify/Logits/MatMulV3 | 1.0000 | 1018.0809 | 1018.0809 | 9 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 16.8249 | 1009.4958 | 10 |
| 11 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 89.4602 | 894.6015 | 11 |
| 12 | verify/GDN/CausalConv1d | 30.0000 | 29.4009 | 882.0267 | 12 |
| 13 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 28.6184 | 858.5534 | 13 |
| 14 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4502 | 836.0122 | 14 |
| 15 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 422.3387 | 422.3387 | 15 |
| 16 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 9.9974 | 399.8949 | 16 |

T_stage = Top16 + Tail − O + G = 40486.9758 + 10074.4107 − 171.7910 + 384.1748 = **50773.7703 µs**。W=50561.3865，U=50389.5955。

### F0-limit · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 194.6409 | 5839.2284 | 2 |
| 2 | verify/HC/TextGatedResidual | 81.0000 | 58.2715 | 4719.9879 | 3 |
| 3 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 79.7130 | 3188.5198 | 5 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 828.3779 | 2485.1338 | 4 |
| 5 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 224.0020 | 2240.0198 | 1 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 41.9473 | 1677.8927 | 6 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 29.0190 | 1160.7597 | 7 |
| 8 | verify/Logits/MatMulV3 | 1.0000 | 951.6900 | 951.6900 | 9 |
| 9 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4502 | 836.0122 | 14 |
| 10 | verify/GDN/CausalConv1d | 30.0000 | 24.7662 | 742.9865 | 12 |
| 11 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 23.5197 | 705.5924 | 13 |
| 12 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 57.7078 | 577.0776 | 11 |
| 13 | verify/GDN.projection/MatMulV3 | 60.0000 | 8.1010 | 486.0597 | 10 |
| 14 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 8.4208 | 336.8303 | 16 |
| 15 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 8.1190 | 324.7590 | 19 |
| 16 | verify/Router/MoeGatingTopK | 40.0000 | 8.0228 | 320.9101 | 17 |

T_stage = Top16 + Tail − O + G = 26593.4599 + 8280.1691 − 12.9904 + 384.1748 = **35244.8134 µs**。W=34873.6290，U=34860.6386。
