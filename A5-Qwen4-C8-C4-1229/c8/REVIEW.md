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

---

## Top16 算子 MFU / MBU 与 Vector 1.5× 变化明细（按一次 forward 总耗时）

> 以下均直接由 `b02/results/roofline.csv.gz`（全量 509,311 条 kernel 事件）按单步均值（总计 ÷ 采样步数）复算；`MFU = F_exec / (P_dtype × 耗时)`，`MBU = B_est / (H × 耗时)`，`H = 4×1024⁴ B/s`。


### 128k-1-pure-p（采样 9 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **46.47%**；单步总耗时 `113255.90 µs` (`Bcal`) → `92297.45 µs` (`V1.5`, **1.23×**) → `92297.45 µs` (`F0-limit`, **1.23×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 80.0 | 54247.77 | 54000.33 | 27125.54 | 2.00× | 18.26% → 36.51% | 35.01% → 70.01% | `unresolved residual` |
| 2 | `HC` | Vector | 166.0 | 42126.10 | 32388.66 | 32388.66 | 1.30× | - | 21.36% → 27.79% | `unresolved residual` |
| 3 | `GDN.projection` | Cube/CV | 90.0 | 25174.23 | 25174.23 | 24651.22 | 1.02× | 96.23% → 98.27% | 10.75% → 10.98% | `already above compute target` |
| 4 | `GDN` | Vector | 180.0 | 24909.98 | 20085.89 | 20085.89 | 1.24× | - | 24.27% → 30.10% | `unresolved residual` |
| 5 | `QSA.Indexer` | Cube/CV | 13.0 | 18108.35 | 18108.35 | 11726.51 | 1.54× | 5.73% → 8.85% | 37.65% → 58.14% | `vector` |
| 6 | `Routed.GMM1` | Cube/CV | 41.0 | 16629.27 | 16629.27 | 13714.63 | 1.21× | 78.35% → 95.00% | 31.27% → 37.92% | `cube` |
| 7 | `Router` | Vector | 123.0 | 12336.40 | 10869.61 | 10390.00 | 1.19× | 6.61% → 7.85% | 27.73% → 32.93% | `unresolved residual` |
| 8 | `Routed.GMM2` | Cube/CV | 41.0 | 8948.26 | 8948.26 | 6857.31 | 1.30× | 72.80% → 95.00% | 46.43% → 60.58% | `cube` |
| 9 | `Aux` | Vector | 493.0 | 8212.14 | 7112.65 | 7112.65 | 1.15× | - | 22.10% → 25.52% | `unresolved residual` |
| 10 | `QSA.projection` | Cube/CV | 25.0 | 6918.52 | 6918.52 | 6913.66 | 1.00× | 97.55% → 97.62% | 11.21% → 11.21% | `already above compute target` |
| 11 | `Router.finalize` | Vector | 41.0 | 5731.85 | 4773.88 | 4773.88 | 1.20× | - | 49.18% → 59.05% | `unresolved residual` |
| 12 | `PLE` | Vector | 6.0 | 4377.24 | 4074.18 | 4074.18 | 1.07× | 18.17% → 19.52% | 7.98% → 8.57% | `unresolved residual` |
| 13 | `GDN.norm` | Vector | 30.0 | 4122.20 | 3366.74 | 3366.74 | 1.22× | - | 33.49% → 41.00% | `unresolved residual` |
| 14 | `Routed.activation` | Vector | 41.0 | 3467.80 | 2587.57 | 2587.57 | 1.34× | - | 63.42% → 85.00% | `HBM` |
| 15 | `Shared.gate` | Vector | 82.0 | 2325.12 | 2027.73 | 1866.47 | 1.25× | 2.19% → 2.73% | 53.83% → 67.06% | `HBM` |
| 16 | `Shared.projection` | Cube/CV | 41.0 | 1858.47 | 1858.47 | 1714.33 | 1.08× | 87.63% → 95.00% | 18.18% → 19.71% | `cube` |

### 128k-1-single-prefix-pure-p（采样 7 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **36.87%**；单步总耗时 `111465.82 µs` (`Bcal`) → `91081.49 µs` (`V1.5`, **1.22×**) → `91081.49 µs` (`F0-limit`, **1.22×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 80.0 | 89996.46 | 89779.43 | 48078.28 | 1.87× | 13.94% → 26.09% | 25.83% → 48.34% | `unresolved residual` |
| 2 | `QSA.Indexer` | Cube/CV | 13.0 | 44076.45 | 44076.45 | 27124.31 | 1.62× | 7.50% → 12.19% | 49.10% → 79.79% | `vector` |
| 3 | `HC` | Vector | 166.0 | 41208.27 | 31737.18 | 31737.18 | 1.30× | - | 21.26% → 27.61% | `unresolved residual` |
| 4 | `GDN.projection` | Cube/CV | 90.0 | 24537.94 | 24537.94 | 24023.14 | 1.02× | 96.19% → 98.25% | 10.77% → 11.00% | `already above compute target` |
| 5 | `GDN` | Vector | 180.0 | 24509.06 | 19805.44 | 19805.44 | 1.24× | - | 24.19% → 29.93% | `unresolved residual` |
| 6 | `Routed.GMM1` | Cube/CV | 41.0 | 16218.39 | 16218.39 | 13347.27 | 1.22× | 78.18% → 95.00% | 31.65% → 38.45% | `cube` |
| 7 | `Router` | Vector | 123.0 | 11993.59 | 10572.21 | 10096.59 | 1.19× | 6.62% → 7.86% | 27.76% → 32.98% | `unresolved residual` |
| 8 | `Routed.GMM2` | Cube/CV | 41.0 | 8758.99 | 8758.99 | 6673.64 | 1.31× | 72.38% → 95.00% | 46.57% → 61.12% | `cube` |
| 9 | `Aux` | Vector | 528.0 | 8475.71 | 7403.00 | 7403.00 | 1.14× | - | 21.30% → 24.39% | `unresolved residual` |
| 10 | `QSA.projection` | Cube/CV | 25.0 | 6765.18 | 6765.18 | 6760.76 | 1.00× | 96.99% → 97.06% | 11.18% → 11.19% | `already above compute target` |
| 11 | `Router.finalize` | Vector | 41.0 | 5601.24 | 4668.47 | 4668.47 | 1.20× | - | 48.98% → 58.76% | `unresolved residual` |
| 12 | `PLE` | Vector | 6.0 | 4501.79 | 4203.17 | 4203.17 | 1.07× | 17.19% → 18.42% | 7.55% → 8.09% | `unresolved residual` |
| 13 | `GDN.norm` | Vector | 30.0 | 4040.65 | 3306.45 | 3306.45 | 1.22× | - | 33.25% → 40.63% | `unresolved residual` |
| 14 | `Routed.activation` | Vector | 41.0 | 3383.13 | 2518.26 | 2518.26 | 1.34× | - | 63.27% → 85.00% | `HBM` |
| 15 | `Shared.gate` | Vector | 82.0 | 2256.48 | 1966.28 | 1807.82 | 1.25× | 2.20% → 2.74% | 53.98% → 67.38% | `HBM` |
| 16 | `Shared.projection` | Cube/CV | 41.0 | 1810.79 | 1810.79 | 1668.41 | 1.09× | 87.53% → 95.00% | 18.19% → 19.74% | `cube` |

### 128k-1k-pure-d（采样 67 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **40.07%**；单步总耗时 `11006.97 µs` (`Bcal`) → `9880.80 µs` (`V1.5`, **1.11×**) → `9880.80 µs` (`F0-limit`, **1.11×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 81.0 | 4371.24 | 4371.17 | 1286.84 | 3.40× | 1.04% → 3.52% | 13.26% → 45.03% | `unresolved residual` |
| 2 | `Routed.GMM1` | Cube/CV | 42.0 | 3203.54 | 3203.54 | 3242.29 | 0.99× | 26.04% → 25.73% | 86.03% → 85.00% | `HBM` |
| 3 | `HC` | Vector | 429.0 | 3193.75 | 3193.75 | 2077.01 | 1.54× | 5.72% → 8.80% | 7.34% → 11.29% | `unresolved residual` |
| 4 | `GDN` | Vector | 90.0 | 2917.86 | 2176.39 | 2176.39 | 1.34× | - | 18.15% → 24.33% | `unresolved residual` |
| 5 | `QSA.Indexer` | Cube/CV | 25.0 | 2275.24 | 2275.24 | 1724.35 | 1.32× | 2.20% → 2.90% | 56.39% → 74.41% | `HBM` |
| 6 | `Routed.GMM2` | Cube/CV | 42.0 | 2103.82 | 2103.82 | 1644.34 | 1.28× | 19.83% → 25.36% | 66.44% → 85.00% | `HBM` |
| 7 | `Aux` | Vector | 578.7 | 1512.24 | 1463.47 | 1463.47 | 1.03× | - | 3.32% → 3.43% | `unresolved residual` |
| 8 | `Router` | Vector | 126.0 | 1296.74 | 1261.05 | 1066.19 | 1.22× | 0.84% → 1.02% | 4.11% → 5.00% | `unresolved residual` |
| 9 | `GDN.projection` | Cube/CV | 90.0 | 1053.87 | 1053.87 | 380.72 | 2.77× | 34.72% → 96.12% | 30.71% → 85.00% | `HBM` |
| 10 | `Logits` | Cube/CV | 3.0 | 967.88 | 967.88 | 838.94 | 1.15× | 48.16% → 55.56% | 73.68% → 85.00% | `HBM` |
| 11 | `GDN.state` | Vector | 9.0 | 912.05 | 712.08 | 712.08 | 1.28× | - | 52.30% → 66.98% | `unresolved residual` |
| 12 | `QSA.projection` | Cube/CV | 33.0 | 355.09 | 355.09 | 124.83 | 2.84× | 28.16% → 80.10% | 28.49% → 81.05% | `HBM` |
| 13 | `Shared.gate` | Vector | 84.0 | 347.15 | 347.15 | 205.32 | 1.69× | 0.20% → 0.33% | 1.15% → 1.95% | `HBM` |
| 14 | `PD` | Cube/CV | 3.8 | 319.46 | 319.46 | 319.46 | 1.00× | - | - | `unpriced freeze` |
| 15 | `Shared.projection` | Cube/CV | 42.0 | 300.49 | 300.49 | 29.04 | 10.35× | 7.26% → 75.14% | 8.21% → 85.00% | `HBM` |
| 16 | `Routed.activation` | Vector | 42.0 | 276.12 | 251.67 | 251.67 | 1.10× | - | 10.11% → 11.09% | `unresolved residual` |

### 16k-1-pure-p（采样 10 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **55.12%**；单步总耗时 `113315.58 µs` (`Bcal`) → `92245.92 µs` (`V1.5`, **1.23×**) → `92245.92 µs` (`F0-limit`, **1.23×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `HC` | Vector | 166.0 | 42240.92 | 32501.07 | 32501.07 | 1.30× | - | 21.30% → 27.69% | `unresolved residual` |
| 2 | `QSA` | Vector | 80.0 | 28933.15 | 28580.90 | 19046.74 | 1.52× | 24.55% → 37.29% | 49.90% → 75.80% | `HBM` |
| 3 | `GDN.projection` | Cube/CV | 90.0 | 25292.19 | 25292.19 | 24768.49 | 1.02× | 95.77% → 97.80% | 10.70% → 10.93% | `already above compute target` |
| 4 | `GDN` | Vector | 180.0 | 24971.62 | 20112.07 | 20112.07 | 1.24× | - | 24.21% → 30.06% | `unresolved residual` |
| 5 | `Routed.GMM1` | Cube/CV | 41.0 | 16765.25 | 16765.25 | 13714.63 | 1.22× | 77.71% → 95.00% | 31.02% → 37.92% | `cube` |
| 6 | `Router` | Vector | 123.0 | 12362.59 | 10898.81 | 10439.13 | 1.18× | 6.59% → 7.81% | 27.67% → 32.77% | `unresolved residual` |
| 7 | `Routed.GMM2` | Cube/CV | 41.0 | 9052.50 | 9052.50 | 6857.31 | 1.32× | 71.96% → 95.00% | 45.89% → 60.58% | `cube` |
| 8 | `Aux` | Vector | 496.0 | 7810.09 | 6757.75 | 6757.75 | 1.16× | - | 21.92% → 25.33% | `unresolved residual` |
| 9 | `QSA.projection` | Cube/CV | 25.0 | 6956.04 | 6956.04 | 6950.12 | 1.00× | 97.01% → 97.10% | 11.15% → 11.16% | `already above compute target` |
| 10 | `Router.finalize` | Vector | 41.0 | 5774.21 | 4811.08 | 4811.08 | 1.20× | - | 48.82% → 58.59% | `unresolved residual` |
| 11 | `QSA.Indexer` | Cube/CV | 13.0 | 4958.59 | 4958.59 | 2696.95 | 1.84× | 4.60% → 8.45% | 31.41% → 57.75% | `vector` |
| 12 | `PLE` | Vector | 6.0 | 4480.12 | 4175.30 | 4175.30 | 1.07× | 17.75% → 19.05% | 7.79% → 8.36% | `unresolved residual` |
| 13 | `GDN.norm` | Vector | 30.0 | 4108.21 | 3352.26 | 3352.26 | 1.23× | - | 33.60% → 41.18% | `unresolved residual` |
| 14 | `Routed.activation` | Vector | 41.0 | 3472.68 | 2587.57 | 2587.57 | 1.34× | - | 63.34% → 85.00% | `HBM` |
| 15 | `Shared.gate` | Vector | 82.0 | 2314.60 | 2016.81 | 1849.41 | 1.25× | 2.20% → 2.76% | 54.07% → 67.67% | `HBM` |
| 16 | `Shared.projection` | Cube/CV | 41.0 | 1863.60 | 1863.60 | 1714.33 | 1.09× | 87.39% → 95.00% | 18.13% → 19.71% | `cube` |

### 16k-1k-pure-d（采样 41 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **53.93%**；单步总耗时 `27265.73 µs` (`Bcal`) → `22695.97 µs` (`V1.5`, **1.20×**) → `22695.97 µs` (`F0-limit`, **1.20×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 81.0 | 12773.50 | 12773.36 | 3478.35 | 3.67× | 1.32% → 4.85% | 16.89% → 62.04% | `unresolved residual` |
| 2 | `GDN` | Vector | 90.0 | 9661.59 | 6843.92 | 6843.92 | 1.41× | - | 21.03% → 29.69% | `unresolved residual` |
| 3 | `HC` | Vector | 179.0 | 6379.47 | 5845.55 | 5810.54 | 1.10× | 0.10% → 0.11% | 5.01% → 5.50% | `unresolved residual` |
| 4 | `GDN.state` | Vector | 9.0 | 3418.38 | 2617.10 | 2617.10 | 1.31× | - | 53.56% → 69.96% | `unresolved residual` |
| 5 | `Routed.GMM1` | Cube/CV | 42.0 | 2903.55 | 2903.55 | 3345.67 | 0.87× | 28.73% → 24.93% | 97.94% → 85.00% | `HBM` |
| 6 | `Router` | Vector | 126.0 | 1998.24 | 1848.97 | 1586.85 | 1.26× | 1.93% → 2.43% | 8.57% → 10.79% | `unresolved residual` |
| 7 | `GDN.projection` | Cube/CV | 90.0 | 1868.05 | 1868.05 | 1191.65 | 1.57× | 65.84% → 103.21% | 21.76% → 34.10% | `cube` |
| 8 | `Routed.GMM2` | Cube/CV | 42.0 | 1765.58 | 1765.58 | 1759.25 | 1.00× | 23.62% → 23.71% | 84.70% → 85.00% | `HBM` |
| 9 | `Logits` | Cube/CV | 3.0 | 1718.35 | 1718.35 | 1586.15 | 1.08× | 87.69% → 95.00% | 44.62% → 48.33% | `cube` |
| 10 | `Aux` | Vector | 562.6 | 1633.53 | 1600.79 | 1600.79 | 1.02× | - | 11.27% → 11.50% | `unresolved residual` |
| 11 | `QSA.Indexer` | Cube/CV | 25.0 | 1381.58 | 1381.58 | 1006.99 | 1.37× | 1.74% → 2.38% | 44.66% → 61.28% | `HBM` |
| 12 | `QSA.projection` | Cube/CV | 31.0 | 542.75 | 542.75 | 356.78 | 1.52× | 62.72% → 95.41% | 22.90% → 34.84% | `cube` |
| 13 | `Sampling` | Vector | 13.0 | 509.74 | 456.25 | 456.25 | 1.12× | - | 37.20% → 41.56% | `unresolved residual` |
| 14 | `PLE` | Vector | 6.0 | 443.94 | 441.58 | 433.72 | 1.02× | 8.40% → 8.60% | 2.75% → 2.82% | `unresolved residual` |
| 15 | `Shared.gate` | Vector | 84.0 | 435.48 | 435.48 | 278.49 | 1.56× | 0.55% → 0.86% | 3.41% → 5.32% | `HBM` |
| 16 | `Routed.activation` | Vector | 42.0 | 416.62 | 351.28 | 351.28 | 1.19× | - | 24.95% → 29.59% | `unresolved residual` |
