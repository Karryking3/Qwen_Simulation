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

---

## Top16 算子 MFU / MBU 与 Vector 1.5× 变化明细（按一次 forward 总耗时）

> 以下均直接由 `b02/results/roofline.csv.gz`（全量 509,311 条 kernel 事件）按单步均值（总计 ÷ 采样步数）复算；`MFU = F_exec / (P_dtype × 耗时)`，`MBU = B_est / (H × 耗时)`，`H = 4×1024⁴ B/s`。


### 128k-1-pure-p（采样 7 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **47.41%**；单步总耗时 `144778.97 µs` (`Bcal`) → `119354.69 µs` (`V1.5`, **1.21×**) → `119354.69 µs` (`F0-limit`, **1.21×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 79.0 | 89691.88 | 85813.51 | 51778.65 | 1.73× | 5.24% → 9.07% | 10.11% → 17.51% | `unresolved residual` |
| 2 | `HC` | Vector | 166.0 | 42504.89 | 32773.94 | 32773.94 | 1.30× | - | 21.17% → 27.46% | `unresolved residual` |
| 3 | `GDN.projection` | Cube/CV | 90.0 | 25125.17 | 25125.17 | 24593.60 | 1.02× | 96.44% → 98.52% | 10.78% → 11.01% | `already above compute target` |
| 4 | `GDN` | Vector | 180.0 | 24870.02 | 20053.73 | 20053.73 | 1.24× | - | 24.31% → 30.14% | `unresolved residual` |
| 5 | `Aux` | Vector | 431.0 | 23505.25 | 22543.34 | 22543.34 | 1.04× | - | 12.30% → 12.82% | `unresolved residual` |
| 6 | `QSA.projection` | Cube/CV | 75.0 | 22134.58 | 22134.58 | 21577.94 | 1.03× | 91.12% → 93.47% | 9.90% → 10.15% | `already above compute target` |
| 7 | `QSA.Indexer` | Cube/CV | 23.0 | 17231.62 | 17123.30 | 7291.65 | 2.36× | 2.22% → 5.24% | 14.83% → 35.05% | `unresolved residual` |
| 8 | `Router` | Vector | 123.0 | 10615.95 | 9528.11 | 9048.25 | 1.17× | 7.68% → 9.01% | 12.38% → 14.53% | `unresolved residual` |
| 9 | `Routed.GMM1` | Cube/CV | 41.0 | 9418.70 | 9418.70 | 6857.31 | 1.37× | 69.17% → 95.00% | 48.57% → 66.71% | `cube` |
| 10 | `Routed.GMM2` | Cube/CV | 41.0 | 6206.02 | 6206.02 | 4703.60 | 1.32× | 52.48% → 69.25% | 64.42% → 85.00% | `HBM` |
| 11 | `Router.finalize` | Vector | 41.0 | 5895.71 | 4936.42 | 4936.42 | 1.19× | - | 47.81% → 57.10% | `unresolved residual` |
| 12 | `PLE` | Vector | 6.0 | 4358.50 | 4054.25 | 4054.25 | 1.08× | 18.25% → 19.62% | 8.01% → 8.61% | `unresolved residual` |
| 13 | `GDN.norm` | Vector | 30.0 | 4163.69 | 3408.53 | 3408.53 | 1.22× | - | 33.15% → 40.50% | `unresolved residual` |
| 14 | `QSA.rope` | Vector | 10.0 | 3801.97 | 2544.94 | 2544.94 | 1.49× | - | 20.07% → 29.98% | `unresolved residual` |
| 15 | `Routed.activation` | Vector | 41.0 | 2768.00 | 2208.04 | 2208.04 | 1.25× | - | 67.80% → 85.00% | `HBM` |
| 16 | `Shared.gate` | Vector | 82.0 | 2332.55 | 2034.99 | 1866.05 | 1.25× | 2.18% → 2.73% | 53.66% → 67.07% | `HBM` |

### 128k-1-single-prefix-pure-p（采样 7 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **45.67%**；单步总耗时 `155929.07 µs` (`Bcal`) → `134551.14 µs` (`V1.5`, **1.16×**) → `134551.14 µs` (`F0-limit`, **1.16×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 79.0 | 88606.86 | 85359.49 | 50858.49 | 1.74× | 6.10% → 10.63% | 11.26% → 19.62% | `unresolved residual` |
| 2 | `Aux` | Vector | 465.4 | 51271.06 | 50230.76 | 50230.76 | 1.02× | - | 4.72% → 4.82% | `unresolved residual` |
| 3 | `QSA.Indexer` | Cube/CV | 23.0 | 51026.89 | 50947.38 | 19944.70 | 2.56× | 2.63% → 6.73% | 17.27% → 44.18% | `unresolved residual` |
| 4 | `HC` | Vector | 166.0 | 38265.33 | 30177.73 | 30177.73 | 1.27× | - | 19.60% → 24.85% | `unresolved residual` |
| 5 | `GDN.projection` | Cube/CV | 90.0 | 21136.43 | 21136.43 | 20669.04 | 1.02× | 95.51% → 97.67% | 10.87% → 11.12% | `already above compute target` |
| 6 | `GDN` | Vector | 180.0 | 21021.71 | 17004.85 | 17004.85 | 1.24× | - | 24.00% → 29.67% | `unresolved residual` |
| 7 | `QSA.projection` | Cube/CV | 75.0 | 18552.76 | 18552.76 | 17994.78 | 1.03× | 90.18% → 92.98% | 9.88% → 10.18% | `cube` |
| 8 | `Router` | Vector | 123.0 | 9149.72 | 8225.99 | 7751.79 | 1.18× | 7.40% → 8.73% | 11.95% → 14.11% | `unresolved residual` |
| 9 | `Routed.GMM1` | Cube/CV | 41.0 | 8242.82 | 8242.82 | 5816.47 | 1.42× | 67.04% → 95.00% | 51.56% → 73.06% | `cube` |
| 10 | `Routed.GMM2` | Cube/CV | 41.0 | 5315.37 | 5315.37 | 4171.00 | 1.27× | 51.98% → 66.24% | 66.70% → 85.00% | `HBM` |
| 11 | `Router.finalize` | Vector | 41.0 | 4939.82 | 4140.78 | 4140.78 | 1.19× | - | 47.38% → 56.53% | `unresolved residual` |
| 12 | `PLE` | Vector | 6.0 | 3786.24 | 3531.81 | 3531.81 | 1.07× | 17.44% → 18.70% | 7.70% → 8.25% | `unresolved residual` |
| 13 | `GDN.norm` | Vector | 30.0 | 3510.04 | 2881.62 | 2881.62 | 1.22× | - | 32.66% → 39.78% | `unresolved residual` |
| 14 | `QSA.rope` | Vector | 10.0 | 3165.77 | 2120.82 | 2120.82 | 1.49× | - | 20.01% → 29.87% | `unresolved residual` |
| 15 | `Routed.activation` | Vector | 41.0 | 2301.47 | 1833.46 | 1833.46 | 1.26× | - | 67.71% → 85.00% | `HBM` |
| 16 | `Shared.gate` | Vector | 82.0 | 1882.68 | 1632.61 | 1515.56 | 1.24× | 2.25% → 2.79% | 55.20% → 68.57% | `HBM` |

### 128k-1k-pure-d（采样 53 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **42.81%**；单步总耗时 `16674.27 µs` (`Bcal`) → `14546.95 µs` (`V1.5`, **1.15×**) → `14546.95 µs` (`F0-limit`, **1.15×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 100.0 | 6859.47 | 6859.35 | 1745.86 | 3.93× | 0.64% → 2.52% | 8.49% → 33.37% | `unresolved residual` |
| 2 | `GDN` | Vector | 90.0 | 5117.53 | 3705.89 | 3705.89 | 1.38× | - | 20.12% → 27.78% | `unresolved residual` |
| 3 | `QSA.Indexer` | Cube/CV | 26.0 | 5027.36 | 5027.36 | 1561.60 | 3.22× | 0.88% → 2.83% | 22.98% → 73.97% | `unresolved residual` |
| 4 | `HC` | Vector | 429.0 | 4348.72 | 4348.72 | 2890.62 | 1.50× | 7.94% → 11.95% | 6.83% → 10.27% | `unresolved residual` |
| 5 | `Routed.GMM1` | Cube/CV | 42.0 | 3115.96 | 3115.96 | 3259.78 | 0.96× | 13.39% → 12.79% | 88.92% → 85.00% | `HBM` |
| 6 | `Routed.GMM2` | Cube/CV | 42.0 | 1919.68 | 1919.68 | 1679.37 | 1.14× | 10.86% → 12.42% | 74.36% → 85.00% | `HBM` |
| 7 | `GDN.state` | Vector | 9.0 | 1726.37 | 1349.16 | 1349.16 | 1.28× | - | 53.74% → 68.76% | `unresolved residual` |
| 8 | `Router` | Vector | 126.0 | 1496.75 | 1398.71 | 1176.78 | 1.27× | 1.38% → 1.75% | 2.81% → 3.58% | `unresolved residual` |
| 9 | `Aux` | Vector | 503.5 | 1327.33 | 1295.49 | 1295.49 | 1.02× | - | 7.20% → 7.38% | `unresolved residual` |
| 10 | `GDN.projection` | Cube/CV | 90.0 | 1308.87 | 1308.87 | 638.76 | 2.05× | 52.35% → 107.27% | 26.90% → 55.12% | `cube` |
| 11 | `Logits` | Cube/CV | 3.0 | 1190.54 | 1190.54 | 1072.06 | 1.11× | 71.34% → 79.23% | 61.45% → 68.24% | `HBM` |
| 12 | `QSA.projection` | Cube/CV | 83.0 | 1014.25 | 1014.25 | 568.81 | 1.78× | 39.16% → 69.82% | 14.56% → 25.96% | `cube` |
| 13 | `Shared.gate` | Vector | 84.0 | 394.88 | 394.88 | 248.23 | 1.59× | 0.33% → 0.52% | 1.96% → 3.11% | `HBM` |
| 14 | `QSA.rotation` | Vector | 92.0 | 320.36 | 307.01 | 307.01 | 1.04× | - | 18.31% → 19.10% | `unresolved residual` |
| 15 | `Sampling` | Vector | 13.0 | 319.41 | 281.81 | 281.81 | 1.13× | - | 31.03% → 35.17% | `unresolved residual` |
| 16 | `Router.finalize` | Vector | 42.0 | 317.15 | 279.67 | 279.67 | 1.13× | - | 21.85% → 24.78% | `unresolved residual` |

### 16k-1-pure-p（采样 9 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **52.60%**；单步总耗时 `134824.29 µs` (`Bcal`) → `109387.93 µs` (`V1.5`, **1.23×**) → `109387.93 µs` (`F0-limit`, **1.23×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 79.0 | 61566.15 | 57685.05 | 36050.79 | 1.71× | 5.66% → 9.67% | 11.34% → 19.37% | `unresolved residual` |
| 2 | `HC` | Vector | 166.0 | 42342.63 | 32609.39 | 32609.39 | 1.30× | - | 21.25% → 27.60% | `unresolved residual` |
| 3 | `GDN.projection` | Cube/CV | 90.0 | 25116.93 | 25116.93 | 24589.95 | 1.02× | 96.46% → 98.52% | 10.78% → 11.01% | `already above compute target` |
| 4 | `GDN` | Vector | 180.0 | 24887.18 | 20061.27 | 20061.27 | 1.24× | - | 24.29% → 30.13% | `unresolved residual` |
| 5 | `QSA.projection` | Cube/CV | 75.0 | 22127.70 | 22127.70 | 21574.43 | 1.03× | 91.16% → 93.50% | 9.90% → 10.15% | `already above compute target` |
| 6 | `Aux` | Vector | 434.3 | 13543.56 | 12620.40 | 12620.40 | 1.07× | - | 20.69% → 22.20% | `unresolved residual` |
| 7 | `Router` | Vector | 123.0 | 10797.63 | 9704.73 | 9221.97 | 1.17× | 7.55% → 8.84% | 12.18% → 14.26% | `unresolved residual` |
| 8 | `Routed.GMM1` | Cube/CV | 41.0 | 9485.69 | 9485.69 | 6857.31 | 1.38× | 68.68% → 95.00% | 48.23% → 66.71% | `cube` |
| 9 | `Routed.GMM2` | Cube/CV | 41.0 | 6233.44 | 6233.44 | 4703.60 | 1.33× | 52.25% → 69.25% | 64.14% → 85.00% | `HBM` |
| 10 | `QSA.Indexer` | Cube/CV | 23.0 | 6163.88 | 6045.53 | 2939.07 | 2.10× | 1.67% → 3.51% | 11.89% → 24.93% | `unresolved residual` |
| 11 | `Router.finalize` | Vector | 41.0 | 5835.66 | 4877.21 | 4877.21 | 1.20× | - | 48.30% → 57.80% | `unresolved residual` |
| 12 | `PLE` | Vector | 6.0 | 4359.03 | 4053.52 | 4053.52 | 1.08× | 18.25% → 19.62% | 8.01% → 8.61% | `unresolved residual` |
| 13 | `GDN.norm` | Vector | 30.0 | 4132.41 | 3378.06 | 3378.06 | 1.22× | - | 33.41% → 40.87% | `unresolved residual` |
| 14 | `QSA.rope` | Vector | 10.0 | 3803.30 | 2545.47 | 2545.47 | 1.49× | - | 20.06% → 29.97% | `unresolved residual` |
| 15 | `Routed.activation` | Vector | 41.0 | 2780.77 | 2208.04 | 2208.04 | 1.26× | - | 67.49% → 85.00% | `HBM` |
| 16 | `Shared.gate` | Vector | 82.0 | 2328.24 | 2030.49 | 1864.22 | 1.25× | 2.19% → 2.73% | 53.76% → 67.14% | `HBM` |

### 16k-1k-pure-d（采样 41 步均值）

- **Vector 算子汇总变化**：占 `Bcal` 总核耗时 **56.26%**；单步总耗时 `28166.85 µs` (`Bcal`) → `23589.99 µs` (`V1.5`, **1.19×**) → `23589.99 µs` (`F0-limit`, **1.19×**)。

| 名次 | 分支/路径/Type | 类型 | 次/步 | Bcal µs/步 | V1.5 µs/步 | F0-limit µs/步 | 加速比 | MFU% (Bcal→F0) | MBU% (Bcal→F0) | 主导限制项 |
|---:|---|---|---:|---:|---:|---:|---:|---|---|---|
| 1 | `QSA` | Vector | 100.0 | 11445.28 | 11445.16 | 2825.84 | 4.05× | 0.74% → 2.99% | 9.77% → 39.58% | `unresolved residual` |
| 2 | `GDN` | Vector | 90.0 | 9601.79 | 6800.27 | 6800.27 | 1.41× | - | 21.16% → 29.88% | `unresolved residual` |
| 3 | `HC` | Vector | 179.0 | 6334.29 | 5802.30 | 5766.76 | 1.10× | 0.10% → 0.11% | 5.05% → 5.54% | `unresolved residual` |
| 4 | `GDN.state` | Vector | 9.0 | 3430.49 | 2626.43 | 2626.43 | 1.31× | - | 53.38% → 69.72% | `unresolved residual` |
| 5 | `Routed.GMM1` | Cube/CV | 42.0 | 2500.67 | 2500.67 | 3310.89 | 0.76× | 16.68% → 12.60% | 112.54% → 85.00% | `HBM` |
| 6 | `GDN.projection` | Cube/CV | 90.0 | 1860.30 | 1860.30 | 1191.65 | 1.56× | 66.02% → 103.07% | 21.85% → 34.10% | `cube` |
| 7 | `Router` | Vector | 126.0 | 1825.73 | 1696.01 | 1437.36 | 1.27× | 2.11% → 2.68% | 3.93% → 4.99% | `unresolved residual` |
| 8 | `Logits` | Cube/CV | 3.0 | 1720.63 | 1720.63 | 1586.15 | 1.08× | 87.58% → 95.00% | 44.56% → 48.33% | `cube` |
| 9 | `QSA.Indexer` | Cube/CV | 26.0 | 1545.61 | 1545.61 | 586.40 | 2.64× | 0.70% → 1.86% | 18.65% → 49.15% | `unresolved residual` |
| 10 | `Routed.GMM2` | Cube/CV | 42.0 | 1541.85 | 1541.85 | 1750.56 | 0.88× | 13.53% → 11.91% | 96.51% → 85.00% | `HBM` |
| 11 | `QSA.projection` | Cube/CV | 81.0 | 1470.05 | 1470.05 | 1063.19 | 1.38× | 58.24% → 80.53% | 13.12% → 18.15% | `cube` |
| 12 | `Aux` | Vector | 477.0 | 1368.61 | 1348.49 | 1348.49 | 1.01× | - | 12.77% → 12.96% | `unresolved residual` |
| 13 | `Sampling` | Vector | 13.0 | 508.32 | 455.20 | 455.20 | 1.12× | - | 37.31% → 41.66% | `unresolved residual` |
| 14 | `PLE` | Vector | 6.0 | 437.00 | 434.66 | 427.15 | 1.02× | 8.53% → 8.73% | 2.80% → 2.86% | `unresolved residual` |
| 15 | `Shared.gate` | Vector | 84.0 | 433.42 | 433.42 | 279.45 | 1.55× | 0.56% → 0.86% | 3.42% → 5.31% | `HBM` |
| 16 | `Router.finalize` | Vector | 42.0 | 402.52 | 346.74 | 346.74 | 1.16× | - | 33.09% → 38.42% | `unresolved residual` |
