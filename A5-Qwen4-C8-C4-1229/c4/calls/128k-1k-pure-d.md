# c4/128k-1k-pure-d · D 整步（service step）· verify + draft1 + draft2 + 异步提交

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 1。KV 容量 8698578 token，采样峰值 99.2727%。P 命中采样 98.438%，正式全程 98.4383%。
评分窗口 stable，计入 384 条。D 客户端 actual 120.5533，MTP 全程代理 82.2481%。总窗 TPS 4051.2366。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 0 | 128 | 512 | 63/57 | 98.47 | 14642.0 | 14.0 | 4256.5782 | 0 | 实测 |
| Braw | 0.0000 | 128 | 512 | 63.6289/63 | 98.8042 | 115941.6728 | 116.9086 | 649.7769 | -84.7348 | SLO |
| Bcal | 0.0000 | 128 | 512 | 63.5879/63 | 98.8042 | 14919.9295 | 14.9442 | 5034.8184 | 18.2832 | 条件可行 |
| V1.5 | 0.0000 | 128 | 512 | 63.5763/63 | 98.8042 | 14130.3426 | 14.1382 | 5319.8138 | 24.9786 | 条件可行 |
| F0-limit | 0.0000 | 128 | 512 | 63.5113/63 | 98.8042 | 9579.3670 | 9.5845 | 7836.6326 | 84.1064 | 条件可行 |
| F3 | 0.0000 | 64 | 256 | 62.6808/0 | 97.2841 | 24.1450 | 9.1388 | 10060.2251 | 136.3454 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 201 | 72 | 65 | 45 | 0.8491 | 0 |
| 192 | 64 | 64 | 8 | 0.1509 | 2 |

| 档 | 评分 N | Stable 秒 | Total 秒 | Stable TPS | Total TPS |
|---|---|---|---|---|---|
| B0 | 384 | 92.3784 | 129.4143 | 4256.5782 | 4051.2366 |
| Braw | 383.6667 | 604.6299 | 962.3018 | 649.7769 | 544.8271 |
| Bcal | 383.6667 | 78.0316 | 123.3064 | 5034.8184 | 4251.9123 |
| V1.5 | 383.6667 | 73.8512 | 116.6861 | 5319.8138 | 4493.1500 |
| F0-limit | 383.6667 | 50.1331 | 79.1815 | 7836.6326 | 6621.3497 |
| F3 | 191.6667 | 19.5092 | 38.1753 | 10060.2251 | 6866.8489 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 201 / 72 / 65</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 515.6567 | 5156.5670 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 142.9095 | 4287.2860 |
| 3 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 403.4324 | 4034.3240 |
| 4 | verify/Routed.GMM1/GroupedMatmul | 40 | 74.3427 | 2973.7060 |
| 5 | verify/Routed.GMM2/GroupedMatmul | 40 | 45.8066 | 1832.2630 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 545.9507 | 1637.8520 |
| 7 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 15.7207 | 1241.9320 |
| 8 | verify/HC/MatMulV3.272 | 80 | 13.2014 | 1056.1140 |
| 9 | verify/Router/MoeInitRoutingV3 | 40 | 22.1998 | 887.9920 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 13.0783 | 784.6980 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81 | 8.9980 | 728.8390 |
| 12 | verify/HC/MatMulV3.8192 | 81 | 8.3994 | 680.3510 |
| 13 | verify/GDN/CausalConv1d | 30 | 21.9989 | 659.9660 |
| 14 | verify/Logits/MatMulV3 | 1 | 569.5740 | 569.5740 |
| 15 | verify/QSA.projection/MatMulV3 | 41 | 13.2430 | 542.9650 |
| 16 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 17.7209 | 531.6280 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 520.5370 | 520.5370 |
| 18 | verify/HC/_hc_down_silu_inject_kernel | 80 | 5.3963 | 431.7030 |
| 19 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 399.8710 | 399.8710 |
| 20 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1 | 399.2790 | 399.2790 |
| 21 | verify/QSA.projection/QuantBatchMatmulV3 | 30 | 11.4507 | 343.5210 |
| 22 | draft1/Logits/MatMulV3 | 1 | 324.3970 | 324.3970 |
| 23 | draft2/Logits/MatMulV3 | 1 | 318.8090 | 318.8090 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 7.6471 | 305.8840 |
| 25 | verify/Router/MoeGatingTopK | 40 | 7.5751 | 303.0060 |
| 26 | verify/QSA.rotation/Cast | 80 | 3.3896 | 271.1690 |
| 27 | verify/Routed.activation/SwiGlu | 40 | 6.7424 | 269.6980 |
| 28 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 6.6381 | 265.5240 |
| 29 | verify/Shared.quant/DynamicMxQuant | 40 | 6.0242 | 240.9660 |
| 30 | draft2/QSA/GenericBlockSparseAttention | 1 | 234.5670 | 234.5670 |
| 31 | verify/Router/MatMulV3 | 40 | 5.8415 | 233.6600 |
| 32 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 5.6656 | 226.6240 |
| 33 | verify/QSA/_store_mxfp4_kv_kernel | 10 | 22.6474 | 226.4740 |
| 34 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 7.4232 | 222.6970 |
| 35 | verify/Router.prequant/DynamicMxQuant | 40 | 5.5593 | 222.3730 |
| 36 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 7.0928 | 212.7840 |
| 37 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 5.0624 | 202.4940 |
| 38 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.8407 | 193.6270 |
| 39 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 9.5634 | 191.2680 |
| 40 | verify/Routed.quant/DynamicMxQuant | 40 | 4.6157 | 184.6280 |
| 41 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 17.5068 | 175.0680 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 30 | 5.7227 | 171.6810 |
| 43 | verify/GDN.verify_init/ZerosLike | 30 | 5.4062 | 162.1850 |
| 44 | verify/Aux/SearchSorted | 1 | 156.2740 | 156.2740 |
| 45 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 154.5870 | 154.5870 |
| 46 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 4.9641 | 148.9220 |
| 47 | verify/Shared.gate/MatMulV3 | 40 | 3.7045 | 148.1780 |
| 48 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 13.7329 | 137.3290 |
| 49 | verify/QSA/_compress_qsa_groups_kernel | 10 | 11.6592 | 116.5920 |
| 50 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 111.0360 | 111.0360 |
| 51 | verify/Sampling/_resample_kernel | 1 | 97.0690 | 97.0690 |
| 52 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 96.5450 | 96.5450 |
| 53 | draft2/Aux/SearchSorted | 1 | 91.8520 | 91.8520 |
| 54 | draft1/Routed.GMM1/GroupedMatmul | 1 | 81.3940 | 81.3940 |
| 55 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 80.0920 | 80.0920 |
| 56 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 77.0100 | 77.0100 |
| 57 | verify/Aux/Cast | 45 | 1.6416 | 73.8720 |
| 58 | commit/GDN.state/compact_dma_kernel | 3 | 24.6107 | 73.8320 |
| 59 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 7.2856 | 72.8560 |
| 60 | verify/Router.cast/Cast | 40 | 1.7407 | 69.6300 |
| 61 | verify/PLE/_ple_conv_spec_kernel | 1 | 66.7700 | 66.7700 |
| 62 | draft2/Routed.GMM1/GroupedMatmul | 1 | 64.9610 | 64.9610 |
| 63 | verify/QSA.Indexer/_store_indexer_keys | 10 | 6.1123 | 61.1230 |
| 64 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 58.8110 | 58.8110 |
| 65 | verify/Aux/Sub | 30 | 1.9199 | 57.5960 |
| 66 | verify/QSA.query.quant/DynamicMxQuant | 10 | 5.6841 | 56.8410 |
| 67 | verify/QSA.gate/Sigmoid | 10 | 5.5207 | 55.2070 |
| 68 | verify/QSA/_store_qsa_key_position_rows_kernel | 10 | 5.2609 | 52.6090 |
| 69 | verify/QSA.Indexer.quant/DynamicMxQuant | 10 | 5.0444 | 50.4440 |
| 70 | draft1/Routed.GMM2/GroupedMatmul | 1 | 49.6040 | 49.6040 |
| 71 | draft1/Sampling/ArgMaxV2 | 1 | 46.3890 | 46.3890 |
| 72 | draft2/Sampling/ArgMaxV2 | 1 | 46.2840 | 46.2840 |
| 73 | verify/QSA.gate/Mul | 10 | 4.5550 | 45.5500 |
| 74 | draft1/QSA.projection/MatMulV3 | 3 | 14.7610 | 44.2830 |
| 75 | verify/PLE/_lookup_quantized | 1 | 44.2710 | 44.2710 |
| 76 | verify/Aux/Fill | 29 | 1.5111 | 43.8230 |
| 77 | verify/QSA.rotation/TensorMove | 10 | 4.1975 | 41.9750 |
| 78 | draft2/Routed.GMM2/GroupedMatmul | 1 | 41.9150 | 41.9150 |
| 79 | verify/Aux/Minimum | 18 | 2.2729 | 40.9130 |
| 80 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 11.7593 | 35.2780 |
| 81 | draft2/Aux/Cast | 27 | 1.2944 | 34.9480 |
| 82 | verify/Aux/GatherV2 | 13 | 2.5755 | 33.4810 |
| 83 | draft1/Aux/Mul | 8 | 4.1450 | 33.1600 |
| 84 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 16.4525 | 32.9050 |
| 85 | draft2/Aux/Mul | 10 | 3.2815 | 32.8150 |
| 86 | draft2/QSA.projection/MatMulV3 | 3 | 10.4323 | 31.2970 |
| 87 | draft2/Aux/Add | 16 | 1.9341 | 30.9460 |
| 88 | verify/Aux/ClipByValueV2 | 14 | 2.1296 | 29.8150 |
| 89 | verify/PLE/MatMulV3 | 1 | 29.6360 | 29.6360 |
| 90 | draft1/Aux/TensorMove | 5 | 5.7614 | 28.8070 |
| 91 | draft1/HC/_hc_gate_mix_kernel | 3 | 9.0787 | 27.2360 |
| 92 | draft1/HC/MatMulV3.272 | 2 | 13.4945 | 26.9890 |
| 93 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.8077 | 26.4230 |
| 94 | draft1/HC/MatMulV3.8192 | 3 | 8.3890 | 25.1670 |
| 95 | verify/PLE/_ple_gate_kernel | 1 | 24.8910 | 24.8910 |
| 96 | verify/Aux/Index | 7 | 3.5009 | 24.5060 |
| 97 | draft1/Router/MoeInitRoutingV3 | 1 | 23.8940 | 23.8940 |
| 98 | draft1/Aux/Add | 8 | 2.9251 | 23.4010 |
| 99 | verify/Aux/Add | 12 | 1.9429 | 23.3150 |
| 100 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 22.6150 | 22.6150 |
| 101 | draft1/Aux/RmsNorm | 4 | 5.3830 | 21.5320 |
| 102 | draft2/HC/MatMulV3.272 | 2 | 10.6415 | 21.2830 |
| 103 | draft2/Aux/TensorMove | 3 | 6.9863 | 20.9590 |
| 104 | draft2/Aux/Sub | 12 | 1.7370 | 20.8440 |
| 105 | draft2/Aux/GatherV2 | 10 | 2.0380 | 20.3800 |
| 106 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 9.9265 | 19.8530 |
| 107 | draft1/Aux/Index | 4 | 4.7957 | 19.1830 |
| 108 | verify/Aux/FloorDiv | 9 | 2.0290 | 18.2610 |
| 109 | draft2/HC/_hc_gate_mix_kernel | 3 | 6.0720 | 18.2160 |
| 110 | draft2/Aux/NotEqual | 1 | 18.1460 | 18.1460 |
| 111 | draft2/Aux/RmsNorm | 4 | 4.5315 | 18.1260 |
| 112 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 6.0097 | 18.0290 |
| 113 | draft1/Aux/NotEqual | 1 | 17.8770 | 17.8770 |
| 114 | draft2/Aux/ClipByValueV2 | 10 | 1.7858 | 17.8580 |
| 115 | draft2/Aux/Fill | 13 | 1.3652 | 17.7480 |
| 116 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.7570 | 17.2710 |
| 117 | draft2/Router/MoeInitRoutingV3 | 1 | 17.2380 | 17.2380 |
| 118 | verify/Aux/BroadcastTo | 8 | 2.1480 | 17.1840 |
| 119 | draft2/HC/MatMulV3.8192 | 3 | 5.7133 | 17.1400 |
| 120 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 8.3085 | 16.6170 |
| 121 | draft2/Aux/Index | 5 | 3.0366 | 15.1830 |
| 122 | draft2/Aux/FloorDiv | 8 | 1.8894 | 15.1150 |
| 123 | draft2/HC/_hc_combine_norm_kernel | 2 | 7.5060 | 15.0120 |
| 124 | verify/Aux/SelectV2 | 8 | 1.8417 | 14.7340 |
| 125 | verify/Aux/GreaterEqual | 9 | 1.5759 | 14.1830 |
| 126 | draft2/Sampling/MaskedFill | 1 | 14.0820 | 14.0820 |
| 127 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 13.9300 | 13.9300 |
| 128 | draft1/Aux/ConcatD | 4 | 3.4800 | 13.9200 |
| 129 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 6.9375 | 13.8750 |
| 130 | draft1/Sampling/MaskedFill | 1 | 13.7100 | 13.7100 |
| 131 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 13.7060 | 13.7060 |
| 132 | verify/Aux/LogicalAnd | 10 | 1.3641 | 13.6410 |
| 133 | verify/Aux/Range | 7 | 1.9351 | 13.5460 |
| 134 | draft2/Aux/ConcatD | 4 | 3.3063 | 13.2250 |
| 135 | verify/Aux/_compute_slot_mappings_kernel | 1 | 13.1270 | 13.1270 |
| 136 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 6.5230 | 13.0460 |
| 137 | draft2/QSA/_store_mxfp4_kv_kernel | 1 | 12.7200 | 12.7200 |
| 138 | draft2/Aux/SelectV2 | 7 | 1.7759 | 12.4310 |
| 139 | verify/Aux/Slice | 4 | 3.0927 | 12.3710 |
| 140 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 12.3620 | 12.3620 |
| 141 | verify/Sampling/_categorical_finalize_kernel | 1 | 12.1510 | 12.1510 |
| 142 | draft2/Aux/GreaterEqual | 8 | 1.5049 | 12.0390 |
| 143 | draft2/Aux/LogicalAnd | 10 | 1.2020 | 12.0200 |
| 144 | draft1/Aux/Slice | 3 | 3.9140 | 11.7420 |
| 145 | verify/Aux/TensorMove | 3 | 3.7433 | 11.2300 |
| 146 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 11.0960 | 11.0960 |
| 147 | verify/Aux/Less | 6 | 1.8377 | 11.0260 |
| 148 | draft2/Aux/Less | 6 | 1.8108 | 10.8650 |
| 149 | verify/Aux/ZerosLike | 3 | 3.5430 | 10.6290 |
| 150 | draft2/Aux/AxpyV2 | 2 | 5.1995 | 10.3990 |
| 151 | draft2/Aux/Slice | 3 | 3.4563 | 10.3690 |
| 152 | verify/Aux/_token_request_mapping_kernel | 2 | 5.0800 | 10.1600 |
| 153 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 5.0520 | 10.1040 |
| 154 | verify/Sampling/_post_update_kernel | 1 | 10.1040 | 10.1040 |
| 155 | verify/Aux/AxpyV2 | 2 | 5.0380 | 10.0760 |
| 156 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.9640 | 9.9280 |
| 157 | verify/Aux/_gather_block_tables_kernel | 1 | 9.7660 | 9.7660 |
| 158 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 9.4030 | 9.4030 |
| 159 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 8.8860 | 8.8860 |
| 160 | draft1/Aux/Sub | 3 | 2.7737 | 8.3210 |
| 161 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.2250 | 8.2250 |
| 162 | verify/PLE/_ple_ngram_ids_kernel | 1 | 8.0600 | 8.0600 |
| 163 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 7.9170 | 7.9170 |
| 164 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 7.8530 | 7.8530 |
| 165 | draft1/Router/MoeGatingTopK | 1 | 7.7530 | 7.7530 |
| 166 | draft1/Aux/Cast | 4 | 1.9195 | 7.6780 |
| 167 | draft2/Aux/Range | 4 | 1.9127 | 7.6510 |
| 168 | draft1/Routed.activation/SwiGlu | 1 | 7.3490 | 7.3490 |
| 169 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 7.2590 | 7.2590 |
| 170 | verify/Aux/FloorMod | 3 | 2.3267 | 6.9800 |
| 171 | draft2/QSA/_compress_qsa_groups_kernel | 1 | 6.8650 | 6.8650 |
| 172 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 6.8380 | 6.8380 |
| 173 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 6.4140 | 6.4140 |
| 174 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 6.4070 | 6.4070 |
| 175 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 2.0843 | 6.2530 |
| 176 | verify/Aux/Mul | 3 | 2.0687 | 6.2060 |
| 177 | draft2/Aux/FloorMod | 3 | 2.0353 | 6.1060 |
| 178 | draft1/Router/MatMulV3 | 1 | 6.0630 | 6.0630 |
| 179 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 6.0310 | 6.0310 |
| 180 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 5.9860 | 5.9860 |
| 181 | verify/Aux/Tile | 1 | 5.9640 | 5.9640 |
| 182 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.9560 | 5.9560 |
| 183 | draft1/QSA.gate/Sigmoid | 1 | 5.9150 | 5.9150 |
| 184 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 5.8690 | 5.8690 |
| 185 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 5.8580 | 5.8580 |
| 186 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.8020 | 5.8020 |
| 187 | verify/Aux/ViewCopy | 2 | 2.8705 | 5.7410 |
| 188 | draft2/Aux/ViewCopy | 2 | 2.8315 | 5.6630 |
| 189 | draft2/Router/MoeGatingTopK | 1 | 5.6260 | 5.6260 |
| 190 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 5.6190 | 5.6190 |
| 191 | draft1/Router.prequant/DynamicMxQuant | 1 | 5.6060 | 5.6060 |
| 192 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 5.5960 | 5.5960 |
| 193 | verify/Aux/Greater | 2 | 2.7965 | 5.5930 |
| 194 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 5.5330 | 5.5330 |
| 195 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.5250 | 5.5250 |
| 196 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 5.4750 | 5.4750 |
| 197 | draft2/Router.prequant/DynamicMxQuant | 1 | 5.4040 | 5.4040 |
| 198 | draft2/Routed.activation/SwiGlu | 1 | 5.3870 | 5.3870 |
| 199 | draft2/Aux/DynamicMxQuant | 1 | 5.3740 | 5.3740 |
| 200 | draft1/Aux/GatherV2 | 1 | 5.3710 | 5.3710 |
| 201 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 5.3670 | 5.3670 |
| 202 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.3100 | 5.3100 |
| 203 | draft1/Aux/Fill | 3 | 1.7237 | 5.1710 |
| 204 | draft2/Aux/Greater | 2 | 2.5535 | 5.1070 |
| 205 | draft1/Shared.quant/DynamicMxQuant | 1 | 5.0610 | 5.0610 |
| 206 | draft2/Shared.quant/DynamicMxQuant | 1 | 5.0610 | 5.0610 |
| 207 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 5.0310 | 5.0310 |
| 208 | draft2/QSA.Indexer/_store_indexer_keys | 1 | 5.0070 | 5.0070 |
| 209 | draft2/Router/MatMulV3 | 1 | 4.8800 | 4.8800 |
| 210 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 4.8460 | 4.8460 |
| 211 | verify/Aux/_prepare_rope_positions_kernel | 1 | 4.7620 | 4.7620 |
| 212 | draft1/Routed.quant/DynamicMxQuant | 1 | 4.7370 | 4.7370 |
| 213 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 4.7170 | 4.7170 |
| 214 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.7070 | 4.7070 |
| 215 | draft2/QSA.gate/Sigmoid | 1 | 4.6530 | 4.6530 |
| 216 | draft1/QSA.gate/Mul | 1 | 4.6420 | 4.6420 |
| 217 | verify/Aux/_expand_idx_mapping_kernel | 1 | 4.6300 | 4.6300 |
| 218 | draft2/HC/_hc_silu_kernel | 1 | 4.5170 | 4.5170 |
| 219 | draft2/Routed.quant/DynamicMxQuant | 1 | 4.4720 | 4.4720 |
| 220 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.4610 | 4.4610 |
| 221 | draft1/HC/_hc_silu_kernel | 1 | 4.4540 | 4.4540 |
| 222 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 4.3810 | 4.3810 |
| 223 | verify/HC/_hc_silu_kernel | 1 | 4.3580 | 4.3580 |
| 224 | draft2/Aux/IndexPutV2 | 1 | 4.3140 | 4.3140 |
| 225 | verify/Aux/Transpose | 1 | 4.2900 | 4.2900 |
| 226 | verify/Aux/ReduceSum | 1 | 4.2810 | 4.2810 |
| 227 | draft1/QSA.rotation/TensorMove | 1 | 4.2700 | 4.2700 |
| 228 | draft2/Shared.activation/SwigluGroupQuant | 1 | 4.2280 | 4.2280 |
| 229 | draft1/Aux/ViewCopy | 1 | 4.0250 | 4.0250 |
| 230 | draft1/Shared.gate/MatMulV3 | 1 | 4.0000 | 4.0000 |
| 231 | draft2/Aux/Minimum | 2 | 1.9700 | 3.9400 |
| 232 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.8370 | 3.8370 |
| 233 | draft2/QSA.rotation/TensorMove | 1 | 3.8170 | 3.8170 |
| 234 | draft2/QSA.gate/Mul | 1 | 3.5630 | 3.5630 |
| 235 | draft2/Shared.gate/MatMulV3 | 1 | 3.5160 | 3.5160 |
| 236 | verify/Aux/NotEqual | 1 | 2.9290 | 2.9290 |
| 237 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.7390 | 2.7390 |
| 238 | verify/Aux/Equal | 1 | 2.6140 | 2.6140 |
| 239 | draft2/Aux/Cumsum | 1 | 2.5380 | 2.5380 |
| 240 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.5090 | 2.5090 |
| 241 | verify/Aux/MaskedFill | 1 | 2.5040 | 2.5040 |
| 242 | draft2/Aux/Equal | 1 | 2.4980 | 2.4980 |
| 243 | draft2/Aux/MaskedFill | 1 | 2.4330 | 2.4330 |
| 244 | draft1/Aux/BroadcastTo | 1 | 2.2550 | 2.2550 |
| 245 | verify/Aux/Cumsum | 1 | 2.2420 | 2.2420 |
| 246 | draft1/Aux/Minimum | 1 | 2.1370 | 2.1370 |
| 247 | draft1/Router.cast/Cast | 1 | 1.8510 | 1.8510 |
| 248 | draft2/Router.cast/Cast | 1 | 1.8150 | 1.8150 |
| 249 | draft2/Aux/BroadcastTo | 1 | 1.6340 | 1.6340 |

</details>

<details><summary>代表步 2 · T / T2 / 活跃 192 / 64 / 64</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 488.1559 | 4881.5590 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 139.9812 | 4199.4350 |
| 3 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 401.8422 | 4018.4220 |
| 4 | verify/Routed.GMM1/GroupedMatmul | 40 | 72.9049 | 2916.1950 |
| 5 | verify/Routed.GMM2/GroupedMatmul | 40 | 44.0233 | 1760.9330 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 542.5957 | 1627.7870 |
| 7 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 14.4659 | 1142.8040 |
| 8 | verify/HC/MatMulV3.272 | 80 | 13.0038 | 1040.3000 |
| 9 | verify/Router/MoeInitRoutingV3 | 40 | 22.2459 | 889.8350 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 12.8842 | 773.0510 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81 | 8.7871 | 711.7570 |
| 12 | verify/HC/MatMulV3.8192 | 81 | 8.2389 | 667.3500 |
| 13 | verify/Logits/MatMulV3 | 1 | 543.1560 | 543.1560 |
| 14 | verify/GDN/CausalConv1d | 30 | 17.2005 | 516.0150 |
| 15 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 16.9928 | 509.7840 |
| 16 | verify/QSA.projection/MatMulV3 | 41 | 12.2710 | 503.1090 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 495.5500 | 495.5500 |
| 18 | verify/HC/_hc_down_silu_inject_kernel | 80 | 5.3906 | 431.2460 |
| 19 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 399.5650 | 399.5650 |
| 20 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1 | 397.2810 | 397.2810 |
| 21 | verify/PD/HixlBatchGet | 3 | 128.4770 | 385.4310 |
| 22 | verify/QSA.projection/QuantBatchMatmulV3 | 30 | 11.1789 | 335.3660 |
| 23 | verify/Router/MoeGatingTopK | 40 | 7.8086 | 312.3430 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 7.4603 | 298.4100 |
| 25 | draft2/Logits/MatMulV3 | 1 | 295.0060 | 295.0060 |
| 26 | draft1/Logits/MatMulV3 | 1 | 291.9060 | 291.9060 |
| 27 | verify/QSA.rotation/Cast | 80 | 3.3341 | 266.7260 |
| 28 | verify/Routed.activation/SwiGlu | 40 | 6.4971 | 259.8840 |
| 29 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 6.4162 | 256.6500 |
| 30 | verify/Shared.quant/DynamicMxQuant | 39 | 6.2909 | 245.3460 |
| 31 | verify/Router/MatMulV3 | 40 | 5.7758 | 231.0310 |
| 32 | verify/Router.prequant/DynamicMxQuant | 40 | 5.6095 | 224.3790 |
| 33 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 5.5511 | 222.0430 |
| 34 | verify/Shared.activation/SwigluGroupQuant | 40 | 5.3144 | 212.5770 |
| 35 | verify/QSA/_store_mxfp4_kv_kernel | 10 | 20.9316 | 209.3160 |
| 36 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 6.9001 | 207.0020 |
| 37 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 6.8919 | 206.7570 |
| 38 | draft2/QSA/GenericBlockSparseAttention | 1 | 201.6350 | 201.6350 |
| 39 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.9795 | 199.1790 |
| 40 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 9.0904 | 181.8070 |
| 41 | verify/QSA.projection.quant/DynamicMxQuant | 31 | 5.8275 | 180.6520 |
| 42 | verify/Routed.quant/DynamicMxQuant | 40 | 4.5026 | 180.1050 |
| 43 | verify/GDN.verify_init/ZerosLike | 30 | 5.5179 | 165.5380 |
| 44 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 5.1257 | 153.7710 |
| 45 | verify/Shared.gate/MatMulV3 | 40 | 3.7429 | 149.7150 |
| 46 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 14.6583 | 146.5830 |
| 47 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 13.0309 | 130.3090 |
| 48 | verify/QSA/_compress_qsa_groups_kernel | 10 | 11.4966 | 114.9660 |
| 49 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 96.8680 | 96.8680 |
| 50 | verify/Sampling/_resample_kernel | 1 | 95.4830 | 95.4830 |
| 51 | draft1/Routed.GMM1/GroupedMatmul | 1 | 78.7810 | 78.7810 |
| 52 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 76.5850 | 76.5850 |
| 53 | commit/GDN.state/compact_dma_kernel | 3 | 23.8880 | 71.6640 |
| 54 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 70.7700 | 70.7700 |
| 55 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 6.8771 | 68.7710 |
| 56 | verify/Aux/Cast | 45 | 1.5222 | 68.5010 |
| 57 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 63.5190 | 63.5190 |
| 58 | verify/Router.cast/Cast | 40 | 1.5864 | 63.4580 |
| 59 | verify/PLE/_ple_conv_spec_kernel | 1 | 63.1870 | 63.1870 |
| 60 | draft2/Routed.GMM1/GroupedMatmul | 1 | 61.9040 | 61.9040 |
| 61 | verify/QSA.Indexer/_store_indexer_keys | 10 | 6.1509 | 61.5090 |
| 62 | verify/QSA.query.quant/DynamicMxQuant | 10 | 6.0689 | 60.6890 |
| 63 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 60.3710 | 60.3710 |
| 64 | verify/QSA.gate/Sigmoid | 10 | 5.5215 | 55.2150 |
| 65 | verify/Aux/Sub | 30 | 1.7967 | 53.9000 |
| 66 | verify/QSA.Indexer.quant/DynamicMxQuant | 10 | 5.2871 | 52.8710 |
| 67 | draft2/Aux/SearchSorted | 1 | 52.5770 | 52.5770 |
| 68 | verify/QSA/_store_qsa_key_position_rows_kernel | 10 | 5.2325 | 52.3250 |
| 69 | draft1/Routed.GMM2/GroupedMatmul | 1 | 48.6870 | 48.6870 |
| 70 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 48.6620 | 48.6620 |
| 71 | verify/QSA.gate/Mul | 10 | 4.4226 | 44.2260 |
| 72 | verify/PLE/_lookup_quantized | 1 | 42.7180 | 42.7180 |
| 73 | draft1/QSA.projection/MatMulV3 | 3 | 14.1573 | 42.4720 |
| 74 | verify/QSA.rotation/TensorMove | 10 | 4.2156 | 42.1560 |
| 75 | draft2/Routed.GMM2/GroupedMatmul | 1 | 41.0920 | 41.0920 |
| 76 | verify/Aux/SearchSorted | 1 | 39.1610 | 39.1610 |
| 77 | draft2/Aux/Mul | 10 | 3.6016 | 36.0160 |
| 78 | draft2/Aux/Cast | 27 | 1.2837 | 34.6590 |
| 79 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 11.4223 | 34.2670 |
| 80 | draft1/Aux/Mul | 8 | 4.1857 | 33.4860 |
| 81 | verify/Aux/Minimum | 15 | 2.2151 | 33.2260 |
| 82 | verify/Aux/GatherV2 | 13 | 2.3306 | 30.2980 |
| 83 | verify/PLE/MatMulV3 | 1 | 29.6030 | 29.6030 |
| 84 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 14.7050 | 29.4100 |
| 85 | draft1/Aux/TensorMove | 5 | 5.8284 | 29.1420 |
| 86 | draft2/Aux/Add | 16 | 1.8180 | 29.0880 |
| 87 | draft2/QSA.projection/MatMulV3 | 3 | 9.6470 | 28.9410 |
| 88 | draft1/Sampling/ArgMaxV2 | 1 | 27.3260 | 27.3260 |
| 89 | verify/Aux/ClipByValueV2 | 14 | 1.9194 | 26.8710 |
| 90 | draft2/Sampling/ArgMaxV2 | 1 | 26.6400 | 26.6400 |
| 91 | draft1/HC/_hc_gate_mix_kernel | 3 | 8.8757 | 26.6270 |
| 92 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.6763 | 26.0290 |
| 93 | draft1/HC/MatMulV3.272 | 2 | 13.0010 | 26.0020 |
| 94 | verify/Aux/Fill | 17 | 1.5072 | 25.6220 |
| 95 | draft1/HC/MatMulV3.8192 | 3 | 8.2687 | 24.8060 |
| 96 | verify/Aux/Index | 7 | 3.3247 | 23.2730 |
| 97 | verify/PLE/_ple_gate_kernel | 1 | 23.2520 | 23.2520 |
| 98 | draft1/Aux/Add | 8 | 2.8268 | 22.6140 |
| 99 | draft1/Aux/RmsNorm | 4 | 5.6270 | 22.5080 |
| 100 | draft2/Aux/RmsNorm | 4 | 5.5445 | 22.1780 |
| 101 | verify/Aux/Add | 12 | 1.8418 | 22.1020 |
| 102 | draft1/Router/MoeInitRoutingV3 | 1 | 22.0260 | 22.0260 |
| 103 | draft2/HC/MatMulV3.272 | 2 | 10.8650 | 21.7300 |
| 104 | draft1/Aux/Index | 4 | 5.2627 | 21.0510 |
| 105 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 20.7820 | 20.7820 |
| 106 | draft2/Aux/TensorMove | 3 | 6.8387 | 20.5160 |
| 107 | draft2/Aux/Sub | 12 | 1.6172 | 19.4060 |
| 108 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 6.4620 | 19.3860 |
| 109 | draft2/Aux/GatherV2 | 10 | 1.9289 | 19.2890 |
| 110 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 9.4260 | 18.8520 |
| 111 | draft2/HC/_hc_gate_mix_kernel | 3 | 6.1417 | 18.4250 |
| 112 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 6.1400 | 18.4200 |
| 113 | draft2/Aux/Fill | 13 | 1.4106 | 18.3380 |
| 114 | draft1/Aux/NotEqual | 1 | 17.3220 | 17.3220 |
| 115 | verify/Aux/FloorDiv | 9 | 1.9117 | 17.2050 |
| 116 | draft2/Aux/NotEqual | 1 | 16.9530 | 16.9530 |
| 117 | draft2/HC/MatMulV3.8192 | 3 | 5.4520 | 16.3560 |
| 118 | draft2/Aux/ClipByValueV2 | 10 | 1.6144 | 16.1440 |
| 119 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 8.0705 | 16.1410 |
| 120 | draft2/Router/MoeInitRoutingV3 | 1 | 16.0060 | 16.0060 |
| 121 | draft1/Aux/ConcatD | 4 | 3.9787 | 15.9150 |
| 122 | draft2/Aux/Index | 5 | 3.1198 | 15.5990 |
| 123 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 14.1700 | 14.1700 |
| 124 | draft2/HC/_hc_combine_norm_kernel | 2 | 7.0130 | 14.0260 |
| 125 | draft2/Aux/ConcatD | 4 | 3.4830 | 13.9320 |
| 126 | draft2/Aux/FloorDiv | 8 | 1.7283 | 13.8260 |
| 127 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 13.5480 | 13.5480 |
| 128 | verify/Aux/SelectV2 | 8 | 1.6894 | 13.5150 |
| 129 | draft1/Sampling/MaskedFill | 1 | 12.9220 | 12.9220 |
| 130 | verify/Aux/GreaterEqual | 9 | 1.4356 | 12.9200 |
| 131 | draft2/Aux/LogicalAnd | 10 | 1.2858 | 12.8580 |
| 132 | verify/Aux/TensorMove | 3 | 4.2710 | 12.8130 |
| 133 | draft1/Aux/Slice | 3 | 4.2643 | 12.7930 |
| 134 | verify/Aux/_compute_slot_mappings_kernel | 1 | 12.7180 | 12.7180 |
| 135 | draft2/Sampling/MaskedFill | 1 | 12.6800 | 12.6800 |
| 136 | verify/Aux/BroadcastTo | 5 | 2.4980 | 12.4900 |
| 137 | verify/Sampling/_categorical_finalize_kernel | 1 | 12.2380 | 12.2380 |
| 138 | draft2/Aux/SelectV2 | 7 | 1.7254 | 12.0780 |
| 139 | verify/Aux/Range | 7 | 1.7204 | 12.0430 |
| 140 | draft2/Aux/GreaterEqual | 8 | 1.4931 | 11.9450 |
| 141 | draft2/Aux/Slice | 3 | 3.9770 | 11.9310 |
| 142 | verify/Aux/LogicalAnd | 10 | 1.1505 | 11.5050 |
| 143 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 11.4980 | 11.4980 |
| 144 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 5.7220 | 11.4440 |
| 145 | verify/Aux/Slice | 4 | 2.8073 | 11.2290 |
| 146 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 5.5770 | 11.1540 |
| 147 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.0860 | 11.0860 |
| 148 | draft2/QSA/_store_mxfp4_kv_kernel | 1 | 10.9470 | 10.9470 |
| 149 | draft2/Aux/Less | 6 | 1.8198 | 10.9190 |
| 150 | verify/Aux/Less | 6 | 1.8178 | 10.9070 |
| 151 | verify/Aux/_token_request_mapping_kernel | 2 | 5.0330 | 10.0660 |
| 152 | draft2/Aux/AxpyV2 | 2 | 4.9850 | 9.9700 |
| 153 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.9400 | 9.8800 |
| 154 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 4.8980 | 9.7960 |
| 155 | verify/Aux/AxpyV2 | 2 | 4.8750 | 9.7500 |
| 156 | verify/Aux/_gather_block_tables_kernel | 1 | 9.4260 | 9.4260 |
| 157 | verify/Sampling/_post_update_kernel | 1 | 9.0290 | 9.0290 |
| 158 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 9.0020 | 9.0020 |
| 159 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 8.3650 | 8.3650 |
| 160 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 8.2080 | 8.2080 |
| 161 | draft1/Aux/Sub | 3 | 2.6640 | 7.9920 |
| 162 | verify/PLE/_ple_ngram_ids_kernel | 1 | 7.8590 | 7.8590 |
| 163 | draft1/Router/MoeGatingTopK | 1 | 7.7990 | 7.7990 |
| 164 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.7450 | 7.7450 |
| 165 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 7.5260 | 7.5260 |
| 166 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 7.5090 | 7.5090 |
| 167 | draft1/Aux/Cast | 4 | 1.8447 | 7.3790 |
| 168 | draft2/Router/MoeGatingTopK | 1 | 7.3330 | 7.3330 |
| 169 | draft2/Aux/Range | 4 | 1.8165 | 7.2660 |
| 170 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 7.0940 | 7.0940 |
| 171 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 7.0300 | 7.0300 |
| 172 | draft2/QSA/_compress_qsa_groups_kernel | 1 | 6.4440 | 6.4440 |
| 173 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 6.4230 | 6.4230 |
| 174 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 6.3840 | 6.3840 |
| 175 | verify/Aux/FloorMod | 3 | 2.0947 | 6.2840 |
| 176 | draft1/Routed.activation/SwiGlu | 1 | 6.1600 | 6.1600 |
| 177 | draft2/Aux/ViewCopy | 2 | 2.9875 | 5.9750 |
| 178 | verify/Aux/Tile | 1 | 5.8950 | 5.8950 |
| 179 | draft1/Aux/GatherV2 | 1 | 5.8760 | 5.8760 |
| 180 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 5.8670 | 5.8670 |
| 181 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 5.8450 | 5.8450 |
| 182 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.8350 | 5.8350 |
| 183 | draft2/Shared.quant/DynamicMxQuant | 1 | 5.8320 | 5.8320 |
| 184 | draft1/QSA.gate/Sigmoid | 1 | 5.8200 | 5.8200 |
| 185 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.8010 | 5.8010 |
| 186 | verify/Aux/ViewCopy | 2 | 2.8810 | 5.7620 |
| 187 | draft1/Router/MatMulV3 | 1 | 5.7050 | 5.7050 |
| 188 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.6530 | 5.6530 |
| 189 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 5.6080 | 5.6080 |
| 190 | draft1/Shared.quant/DynamicMxQuant | 1 | 5.5740 | 5.5740 |
| 191 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.8490 | 5.5470 |
| 192 | draft1/Shared.activation/SwigluGroupQuant | 1 | 5.4720 | 5.4720 |
| 193 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 5.4720 | 5.4720 |
| 194 | draft2/Aux/FloorMod | 3 | 1.8063 | 5.4190 |
| 195 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.4160 | 5.4160 |
| 196 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 5.3920 | 5.3920 |
| 197 | draft2/Aux/DynamicMxQuant | 1 | 5.3530 | 5.3530 |
| 198 | draft1/Router.prequant/DynamicMxQuant | 1 | 5.3320 | 5.3320 |
| 199 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.3240 | 5.3240 |
| 200 | draft2/Shared.activation/SwigluGroupQuant | 1 | 5.2720 | 5.2720 |
| 201 | verify/Aux/ZerosLike | 1 | 5.2640 | 5.2640 |
| 202 | draft2/Router.prequant/DynamicMxQuant | 1 | 5.2600 | 5.2600 |
| 203 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 5.2080 | 5.2080 |
| 204 | verify/Aux/Greater | 2 | 2.5960 | 5.1920 |
| 205 | draft1/Aux/Fill | 3 | 1.6973 | 5.0920 |
| 206 | draft2/Aux/Greater | 2 | 2.5075 | 5.0150 |
| 207 | verify/Aux/Mul | 3 | 1.6543 | 4.9630 |
| 208 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 4.9060 | 4.9060 |
| 209 | draft2/Routed.activation/SwiGlu | 1 | 4.8070 | 4.8070 |
| 210 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 4.7900 | 4.7900 |
| 211 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 4.7810 | 4.7810 |
| 212 | draft2/Routed.quant/DynamicMxQuant | 1 | 4.7020 | 4.7020 |
| 213 | draft2/QSA.gate/Sigmoid | 1 | 4.6340 | 4.6340 |
| 214 | verify/Aux/_prepare_rope_positions_kernel | 1 | 4.6220 | 4.6220 |
| 215 | draft1/QSA.rotation/TensorMove | 1 | 4.5960 | 4.5960 |
| 216 | draft2/QSA.Indexer/_store_indexer_keys | 1 | 4.5520 | 4.5520 |
| 217 | draft1/HC/_hc_silu_kernel | 1 | 4.5490 | 4.5490 |
| 218 | draft2/Router/MatMulV3 | 1 | 4.4710 | 4.4710 |
| 219 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 4.4570 | 4.4570 |
| 220 | verify/HC/_hc_silu_kernel | 1 | 4.4440 | 4.4440 |
| 221 | draft1/Routed.quant/DynamicMxQuant | 1 | 4.3890 | 4.3890 |
| 222 | draft1/QSA.gate/Mul | 1 | 4.3710 | 4.3710 |
| 223 | draft1/Aux/ViewCopy | 1 | 4.3210 | 4.3210 |
| 224 | verify/Aux/_expand_idx_mapping_kernel | 1 | 4.3160 | 4.3160 |
| 225 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.2870 | 4.2870 |
| 226 | verify/Aux/Transpose | 1 | 4.2350 | 4.2350 |
| 227 | verify/Aux/ReduceSum | 1 | 4.2230 | 4.2230 |
| 228 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.9690 | 3.9690 |
| 229 | draft2/QSA.rotation/TensorMove | 1 | 3.9480 | 3.9480 |
| 230 | draft1/Shared.gate/MatMulV3 | 1 | 3.8410 | 3.8410 |
| 231 | draft2/Aux/IndexPutV2 | 1 | 3.8160 | 3.8160 |
| 232 | draft2/HC/_hc_silu_kernel | 1 | 3.7470 | 3.7470 |
| 233 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.6520 | 3.6520 |
| 234 | draft2/Aux/Minimum | 2 | 1.8165 | 3.6330 |
| 235 | draft2/QSA.gate/Mul | 1 | 3.4350 | 3.4350 |
| 236 | draft2/Shared.gate/MatMulV3 | 1 | 3.4180 | 3.4180 |
| 237 | verify/Aux/NotEqual | 1 | 3.0810 | 3.0810 |
| 238 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.8670 | 2.8670 |
| 239 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.5320 | 2.5320 |
| 240 | draft2/Aux/Equal | 1 | 2.5190 | 2.5190 |
| 241 | verify/Aux/MaskedFill | 1 | 2.4720 | 2.4720 |
| 242 | draft2/Aux/Cumsum | 1 | 2.4220 | 2.4220 |
| 243 | verify/Aux/Cumsum | 1 | 2.3730 | 2.3730 |
| 244 | draft2/Aux/MaskedFill | 1 | 2.3460 | 2.3460 |
| 245 | verify/Aux/Equal | 1 | 2.2780 | 2.2780 |
| 246 | draft1/Aux/Minimum | 1 | 2.1790 | 2.1790 |
| 247 | draft1/Aux/BroadcastTo | 1 | 2.1760 | 2.1760 |
| 248 | draft1/Router.cast/Cast | 1 | 1.9520 | 1.9520 |
| 249 | draft2/Router.cast/Cast | 1 | 1.8740 | 1.8740 |
| 250 | draft2/Aux/BroadcastTo | 1 | 1.6290 | 1.6290 |

</details>

### observed · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 506.9743 | 5069.7432 | 新 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 142.3033 | 4269.0981 | 新 |
| 3 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 402.6352 | 4026.3519 | 新 |
| 4 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 74.5336 | 2981.3460 | 新 |
| 5 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 45.8549 | 1834.1978 | 新 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 550.9456 | 1652.8368 | 新 |
| 7 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 15.5274 | 1226.6658 | 新 |
| 8 | verify/HC/MatMulV3.272 | 80.0000 | 13.2138 | 1057.1068 | 新 |
| 9 | verify/Router/MoeInitRoutingV3 | 40.0000 | 22.3326 | 893.3026 | 新 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 13.0272 | 781.6298 | 新 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 8.9415 | 724.2584 | 新 |
| 12 | verify/HC/MatMulV3.8192 | 81.0000 | 8.3755 | 678.4172 | 新 |
| 13 | verify/GDN/CausalConv1d | 30.0000 | 21.1382 | 634.1465 | 新 |
| 14 | verify/Logits/MatMulV3 | 1.0000 | 565.0101 | 565.0101 | 新 |
| 15 | verify/QSA.projection/MatMulV3 | 41.0000 | 13.0785 | 536.2198 | 新 |
| 16 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 17.5728 | 527.1839 | 新 |

T_stage = Top16 + Tail − O + G = 27457.5146 + 11484.7805 − 154.6848 + 471.7168 = **39259.3271 µs**。W=38942.2951，U=38787.6103。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 517.8023 | 517.8023 | 新 |
| 18 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 5.4493 | 435.9423 | 新 |
| 19 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 399.9591 | 399.9591 | 新 |
| 20 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 399.2670 | 399.2670 | 新 |
| 21 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 11.3806 | 341.4170 | 新 |
| 22 | draft2/Logits/MatMulV3 | 1.0000 | 313.5950 | 313.5950 | 新 |
| 23 | draft1/Logits/MatMulV3 | 1.0000 | 312.5105 | 312.5105 | 新 |
| 24 | verify/Router/MoeGatingTopK | 40.0000 | 7.6565 | 306.2601 | 新 |
| 25 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 7.6037 | 304.1498 | 新 |
| 26 | verify/QSA.rotation/Cast | 80.0000 | 3.3653 | 269.2202 | 新 |
| 27 | verify/Routed.activation/SwiGlu | 40.0000 | 6.6765 | 267.0602 | 新 |
| 28 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 6.5765 | 263.0586 | 新 |
| 29 | verify/Shared.quant/DynamicMxQuant | 39.9811 | 6.1037 | 244.0344 | 新 |
| 30 | verify/Router/MatMulV3 | 40.0000 | 5.8539 | 234.1580 | 新 |
| 31 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 230.6486 | 230.6486 | 新 |
| 32 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 5.7265 | 229.0611 | 新 |
| 33 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 22.2834 | 222.8337 | 新 |
| 34 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.5519 | 222.0771 | 新 |
| 35 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 7.2923 | 218.7680 | 新 |
| 36 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 7.0469 | 211.4066 | 新 |
| 37 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 5.0642 | 202.5677 | 新 |
| 38 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.9193 | 196.7736 | 新 |
| 39 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 9.5643 | 191.2866 | 新 |
| 40 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 4.6167 | 184.6693 | 新 |
| 41 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 17.1273 | 171.2729 | 新 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 30.0189 | 5.6385 | 169.2608 | 新 |
| 43 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.3765 | 161.2941 | 新 |
| 44 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 4.9669 | 149.0058 | 新 |
| 45 | verify/Shared.gate/MatMulV3 | 40.0000 | 3.7110 | 148.4413 | 新 |
| 46 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 13.6184 | 136.1838 | 新 |
| 47 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 11.7892 | 117.8919 | 新 |
| 48 | verify/Sampling/_resample_kernel | 1.0000 | 96.9307 | 96.9307 | 新 |
| 49 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 80.2185 | 80.2185 | 新 |
| 50 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 79.5955 | 79.5955 | 新 |
| 51 | commit/GDN.state/compact_dma_kernel | 3.0000 | 24.4226 | 73.2677 | 新 |
| 52 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 7.2753 | 72.7531 | 新 |
| 53 | verify/Aux/Cast | 45.0000 | 1.5590 | 70.1549 | 新 |
| 54 | verify/Router.cast/Cast | 40.0000 | 1.7112 | 68.4471 | 新 |
| 55 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 66.1107 | 66.1107 | 新 |
| 56 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 65.8902 | 65.8902 | 新 |
| 57 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 63.4456 | 63.4456 | 新 |
| 58 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 61.8623 | 61.8623 | 新 |
| 59 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.0239 | 60.2390 | 新 |
| 60 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 59.5249 | 59.5249 | 新 |
| 61 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.8750 | 58.7497 | 新 |
| 62 | verify/QSA.gate/Sigmoid | 10.0000 | 5.6372 | 56.3718 | 新 |
| 63 | verify/Aux/Sub | 30.0000 | 1.8764 | 56.2932 | 新 |
| 64 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 5.2571 | 52.5705 | 新 |
| 65 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 5.0495 | 50.4952 | 新 |
| 66 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 49.0681 | 49.0681 | 新 |
| 67 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 48.7734 | 48.7734 | 新 |
| 68 | verify/QSA.gate/Mul | 10.0000 | 4.5822 | 45.8220 | 新 |
| 69 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 44.7403 | 44.7403 | 新 |
| 70 | draft1/QSA.projection/MatMulV3 | 3.0000 | 14.7300 | 44.1900 | 新 |
| 71 | verify/PLE/_lookup_quantized | 1.0000 | 43.6537 | 43.6537 | 新 |
| 72 | verify/QSA.rotation/TensorMove | 10.0000 | 4.3051 | 43.0511 | 新 |
| 73 | draft2/Sampling/ArgMaxV2 | 1.0000 | 42.6765 | 42.6765 | 新 |
| 74 | draft1/Sampling/ArgMaxV2 | 1.0000 | 42.4716 | 42.4716 | 新 |
| 75 | draft2/Aux/SearchSorted | 1.0000 | 40.6315 | 40.6315 | 新 |
| 76 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 39.9148 | 39.9148 | 新 |
| 77 | verify/Aux/Fill | 27.2264 | 1.4197 | 38.6547 | 新 |
| 78 | verify/Aux/SearchSorted | 1.0000 | 38.2130 | 38.2130 | 新 |
| 79 | verify/Aux/Minimum | 17.5472 | 2.1424 | 37.5926 | 新 |
| 80 | draft2/Aux/Cast | 27.0000 | 1.3045 | 35.2210 | 新 |
| 81 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 11.6903 | 35.0709 | 新 |
| 82 | draft1/Aux/Mul | 8.0000 | 4.1093 | 32.8741 | 新 |
| 83 | draft2/Aux/Mul | 10.0000 | 3.2498 | 32.4978 | 新 |
| 84 | verify/Aux/GatherV2 | 13.0000 | 2.4969 | 32.4597 | 新 |
| 85 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 15.8705 | 31.7411 | 新 |
| 86 | draft2/Aux/Add | 16.0000 | 1.9230 | 30.7684 | 新 |
| 87 | draft2/QSA.projection/MatMulV3 | 3.0000 | 10.2106 | 30.6318 | 新 |
| 88 | verify/PLE/MatMulV3 | 1.0000 | 29.6417 | 29.6417 | 新 |
| 89 | draft1/Aux/TensorMove | 5.0000 | 5.8214 | 29.1068 | 新 |
| 90 | verify/Aux/ClipByValueV2 | 14.0000 | 2.0209 | 28.2927 | 新 |
| 91 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 8.9941 | 26.9823 | 新 |
| 92 | draft1/HC/MatMulV3.272 | 2.0000 | 13.4820 | 26.9639 | 新 |
| 93 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.9080 | 26.7241 | 新 |
| 94 | draft1/HC/MatMulV3.8192 | 3.0000 | 8.3443 | 25.0330 | 新 |
| 95 | verify/PLE/_ple_gate_kernel | 1.0000 | 24.7688 | 24.7688 | 新 |
| 96 | verify/Aux/Index | 7.0000 | 3.4680 | 24.2760 | 新 |
| 97 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 22.9554 | 22.9554 | 新 |
| 98 | verify/Aux/Add | 12.2453 | 1.8635 | 22.8187 | 新 |
| 99 | draft1/Aux/Add | 8.0000 | 2.8499 | 22.7993 | 新 |
| 100 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 22.4603 | 22.4603 | 新 |
| 101 | draft2/Aux/TensorMove | 3.0000 | 7.1765 | 21.5294 | 新 |
| 102 | draft1/Aux/RmsNorm | 4.0000 | 5.3743 | 21.4971 | 新 |
| 103 | draft2/HC/MatMulV3.272 | 2.0000 | 10.6342 | 21.2685 | 新 |
| 104 | draft2/Aux/Sub | 12.0000 | 1.7017 | 20.4201 | 新 |
| 105 | draft2/Aux/GatherV2 | 10.0000 | 1.9992 | 19.9921 | 新 |
| 106 | draft1/Aux/Index | 4.0000 | 4.9699 | 19.8796 | 新 |
| 107 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 9.9242 | 19.8484 | 新 |
| 108 | draft2/Aux/RmsNorm | 4.0000 | 4.7328 | 18.9310 | 新 |
| 109 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.2536 | 18.7607 | 新 |
| 110 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.0850 | 18.2550 | 新 |
| 111 | draft2/Aux/NotEqual | 1.0000 | 18.0349 | 18.0349 | 新 |
| 112 | draft2/Aux/Fill | 13.0000 | 1.3859 | 18.0168 | 新 |
| 113 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.9007 | 17.7021 | 新 |
| 114 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.7643 | 17.6433 | 新 |
| 115 | draft1/Aux/NotEqual | 1.0000 | 17.3983 | 17.3983 | 新 |
| 116 | draft2/HC/MatMulV3.8192 | 3.0000 | 5.7714 | 17.3141 | 新 |
| 117 | verify/Aux/FloorDiv | 9.0000 | 1.9198 | 17.2783 | 新 |
| 118 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 8.4120 | 16.8240 | 新 |
| 119 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 16.3232 | 16.3232 | 新 |
| 120 | verify/Aux/BroadcastTo | 7.5472 | 2.1563 | 16.2741 | 新 |
| 121 | draft2/Aux/Index | 5.0000 | 3.0560 | 15.2800 | 新 |
| 122 | draft2/Aux/FloorDiv | 8.0000 | 1.8773 | 15.0181 | 新 |
| 123 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 7.4049 | 14.8098 | 新 |
| 124 | draft1/Aux/ConcatD | 4.0000 | 3.6514 | 14.6055 | 新 |
| 125 | draft2/Sampling/MaskedFill | 1.0000 | 14.1828 | 14.1828 | 新 |
| 126 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 14.0875 | 14.0875 | 新 |
| 127 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.8493 | 13.8493 | 新 |
| 128 | verify/Aux/SelectV2 | 8.0000 | 1.7288 | 13.8305 | 新 |
| 129 | draft2/Aux/ConcatD | 4.0000 | 3.4324 | 13.7296 | 新 |
| 130 | verify/Aux/GreaterEqual | 9.0000 | 1.5090 | 13.5811 | 新 |
| 131 | draft1/Sampling/MaskedFill | 1.0000 | 13.5099 | 13.5099 | 新 |
| 132 | verify/Aux/Range | 7.2453 | 1.8607 | 13.4809 | 新 |
| 133 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 13.0966 | 13.0966 | 新 |
| 134 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 12.7227 | 12.7227 | 新 |
| 135 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.3552 | 12.7103 | 新 |
| 136 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 2.6981 | 4.6365 | 12.5098 | 新 |
| 137 | verify/Aux/LogicalAnd | 10.0000 | 1.2430 | 12.4303 | 新 |
| 138 | verify/PD/HixlBatchGet | 0.1132 | 109.1718 | 12.3591 | 新 |
| 139 | draft2/Aux/SelectV2 | 7.0000 | 1.7560 | 12.2919 | 新 |
| 140 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 12.2530 | 12.2530 | 新 |
| 141 | verify/Aux/Slice | 4.0000 | 3.0585 | 12.2339 | 新 |
| 142 | draft2/Aux/LogicalAnd | 10.0000 | 1.2172 | 12.1723 | 新 |
| 143 | draft1/Aux/Slice | 3.0000 | 4.0528 | 12.1585 | 新 |
| 144 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 11.9671 | 11.9671 | 新 |
| 145 | draft2/Aux/GreaterEqual | 8.0000 | 1.4853 | 11.8821 | 新 |
| 146 | verify/Aux/TensorMove | 3.0000 | 3.9479 | 11.8436 | 新 |
| 147 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7753 | 11.5507 | 新 |
| 148 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 11.4249 | 11.4249 | 新 |
| 149 | draft2/Aux/Less | 6.0000 | 1.7914 | 10.7482 | 新 |
| 150 | verify/Aux/Less | 6.0000 | 1.7739 | 10.6432 | 新 |
| 151 | draft2/Aux/Slice | 3.0000 | 3.5295 | 10.5886 | 新 |
| 152 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 5.0206 | 10.0411 | 新 |
| 153 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 4.9987 | 9.9975 | 新 |
| 154 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.9737 | 9.9473 | 新 |
| 155 | draft2/Aux/AxpyV2 | 2.0000 | 4.8826 | 9.7652 | 新 |
| 156 | verify/Sampling/_post_update_kernel | 1.0000 | 9.7066 | 9.7066 | 新 |
| 157 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 9.5138 | 9.5138 | 新 |
| 158 | verify/Aux/AxpyV2 | 2.0000 | 4.7545 | 9.5090 | 新 |
| 159 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 9.3657 | 9.3657 | 新 |
| 160 | verify/Aux/ZerosLike | 2.7358 | 3.3814 | 9.2509 | 新 |
| 161 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 8.5912 | 8.5912 | 新 |
| 162 | verify/Aux/_zero_kv_blocks_kernel | 0.6226 | 13.6317 | 8.4877 | 新 |
| 163 | draft1/Aux/Sub | 3.0000 | 2.8219 | 8.4656 | 新 |
| 164 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 8.2951 | 8.2951 | 新 |
| 165 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.9352 | 7.9352 | 新 |
| 166 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.8741 | 7.8741 | 新 |
| 167 | draft1/Router/MoeGatingTopK | 1.0000 | 7.6966 | 7.6966 | 新 |
| 168 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 7.6767 | 7.6767 | 新 |
| 169 | draft2/Aux/Range | 4.0000 | 1.8902 | 7.5608 | 新 |
| 170 | draft1/Aux/Cast | 4.0000 | 1.8511 | 7.4045 | 新 |
| 171 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 7.3354 | 7.3354 | 新 |
| 172 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 7.0571 | 7.0571 | 新 |
| 173 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 6.8433 | 6.8433 | 新 |
| 174 | draft1/Routed.activation/SwiGlu | 1.0000 | 6.6933 | 6.6933 | 新 |
| 175 | verify/Aux/FloorMod | 3.0000 | 2.1941 | 6.5824 | 新 |
| 176 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 6.5071 | 6.5071 | 新 |
| 177 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 6.3941 | 6.3941 | 新 |
| 178 | verify/Aux/Mul | 3.2453 | 1.9396 | 6.2945 | 新 |
| 179 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.0294 | 6.0881 | 新 |
| 180 | draft2/Aux/FloorMod | 3.0000 | 2.0191 | 6.0573 | 新 |
| 181 | draft1/Router/MatMulV3 | 1.0000 | 5.9722 | 5.9722 | 新 |
| 182 | draft2/Router/MoeGatingTopK | 1.0000 | 5.9421 | 5.9421 | 新 |
| 183 | verify/Aux/ViewCopy | 2.0000 | 2.9349 | 5.8697 | 新 |
| 184 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.8660 | 5.8660 | 新 |
| 185 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.8554 | 5.8554 | 新 |
| 186 | draft2/Aux/ViewCopy | 2.0000 | 2.9136 | 5.8272 | 新 |
| 187 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.8188 | 5.8188 | 新 |
| 188 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 5.8101 | 5.8101 | 新 |
| 189 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 5.7712 | 5.7712 | 新 |
| 190 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.7412 | 5.7412 | 新 |
| 191 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.7357 | 5.7357 | 新 |
| 192 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.7253 | 5.7253 | 新 |
| 193 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6698 | 5.6698 | 新 |
| 194 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.6633 | 5.6633 | 新 |
| 195 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.5723 | 5.5723 | 新 |
| 196 | draft1/QSA.gate/Sigmoid | 1.0000 | 5.5300 | 5.5300 | 新 |
| 197 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.5018 | 5.5018 | 新 |
| 198 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.4921 | 5.4921 | 新 |
| 199 | draft1/Aux/GatherV2 | 1.0000 | 5.4791 | 5.4791 | 新 |
| 200 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.4491 | 5.4491 | 新 |
| 201 | verify/Aux/Tile | 1.0000 | 5.3884 | 5.3884 | 新 |
| 202 | draft1/Aux/Fill | 3.0000 | 1.7863 | 5.3589 | 新 |
| 203 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.3377 | 5.3377 | 新 |
| 204 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.2728 | 5.2728 | 新 |
| 205 | verify/Aux/Greater | 2.0000 | 2.5775 | 5.1549 | 新 |
| 206 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.1446 | 5.1446 | 新 |
| 207 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.1409 | 5.1409 | 新 |
| 208 | draft2/Aux/Greater | 2.0000 | 2.5646 | 5.1293 | 新 |
| 209 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 5.0338 | 5.0338 | 新 |
| 210 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.0205 | 5.0205 | 新 |
| 211 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.9859 | 4.9859 | 新 |
| 212 | draft2/Routed.activation/SwiGlu | 1.0000 | 4.9666 | 4.9666 | 新 |
| 213 | draft2/Router/MatMulV3 | 1.0000 | 4.9523 | 4.9523 | 新 |
| 214 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.9468 | 4.9468 | 新 |
| 215 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.8585 | 4.8585 | 新 |
| 216 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.8455 | 4.8455 | 新 |
| 217 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.7128 | 4.7128 | 新 |
| 218 | draft1/QSA.gate/Mul | 1.0000 | 4.6399 | 4.6399 | 新 |
| 219 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 4.5983 | 4.5983 | 新 |
| 220 | verify/Aux/Transpose | 1.0000 | 4.5939 | 4.5939 | 新 |
| 221 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.5316 | 4.5316 | 新 |
| 222 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.5271 | 4.5271 | 新 |
| 223 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 4.4769 | 4.4769 | 新 |
| 224 | verify/HC/_hc_silu_kernel | 1.0000 | 4.4689 | 4.4689 | 新 |
| 225 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.3565 | 4.3565 | 新 |
| 226 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.3160 | 4.3160 | 新 |
| 227 | draft1/Aux/ViewCopy | 1.0000 | 4.2232 | 4.2232 | 新 |
| 228 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.1889 | 4.1889 | 新 |
| 229 | verify/Aux/ReduceSum | 1.0000 | 4.1682 | 4.1682 | 新 |
| 230 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 4.1375 | 4.1375 | 新 |
| 231 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.0961 | 4.0961 | 新 |
| 232 | draft2/Aux/IndexPutV2 | 1.0000 | 4.0565 | 4.0565 | 新 |
| 233 | draft2/QSA.rotation/TensorMove | 1.0000 | 3.9975 | 3.9975 | 新 |
| 234 | draft2/Aux/Minimum | 2.0000 | 1.9885 | 3.9771 | 新 |
| 235 | draft1/Shared.gate/MatMulV3 | 1.0000 | 3.8965 | 3.8965 | 新 |
| 236 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 3.8534 | 3.8534 | 新 |
| 237 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.5199 | 3.5199 | 新 |
| 238 | draft2/QSA.gate/Mul | 1.0000 | 3.4807 | 3.4807 | 新 |
| 239 | verify/Aux/NotEqual | 1.0000 | 3.0179 | 3.0179 | 新 |
| 240 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.8199 | 2.8199 | 新 |
| 241 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5491 | 2.5491 | 新 |
| 242 | draft2/Aux/MaskedFill | 1.0000 | 2.4771 | 2.4771 | 新 |
| 243 | verify/Aux/Cumsum | 1.0000 | 2.4707 | 2.4707 | 新 |
| 244 | verify/Aux/MaskedFill | 1.0000 | 2.4281 | 2.4281 | 新 |
| 245 | draft2/Aux/Equal | 1.0000 | 2.3489 | 2.3489 | 新 |
| 246 | verify/Aux/Equal | 1.0000 | 2.2867 | 2.2867 | 新 |
| 247 | draft2/Aux/Cumsum | 1.0000 | 2.2786 | 2.2786 | 新 |
| 248 | draft1/Aux/BroadcastTo | 1.0000 | 2.2476 | 2.2476 | 新 |
| 249 | draft1/Aux/Minimum | 1.0000 | 2.1573 | 2.1573 | 新 |
| 250 | draft1/Router.cast/Cast | 1.0000 | 1.9408 | 1.9408 | 新 |
| 251 | draft2/Router.cast/Cast | 1.0000 | 1.8816 | 1.8816 | 新 |
| 252 | draft2/Aux/BroadcastTo | 1.0000 | 1.8614 | 1.8614 | 新 |
| 253 | verify/Aux/_apply_write_kernel | 0.3774 | 3.1266 | 1.1799 | 新 |
| 254 | verify/Aux/_prepare_prefill_inputs_kernel | 0.0377 | 4.4630 | 0.1684 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 518.0005 | 518.0005 | 17 |
| 18 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 5.4560 | 436.4767 | 18 |
| 19 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 399.8644 | 399.8644 | 19 |
| 20 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 399.0739 | 399.0739 | 20 |
| 21 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 11.3815 | 341.4439 | 21 |
| 22 | draft2/Logits/MatMulV3 | 1.0000 | 313.4249 | 313.4249 | 22 |
| 23 | draft1/Logits/MatMulV3 | 1.0000 | 312.2018 | 312.2018 | 23 |
| 24 | verify/Router/MoeGatingTopK | 40.0000 | 7.6518 | 306.0733 | 24 |
| 25 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 7.5947 | 303.7879 | 25 |
| 26 | verify/QSA.rotation/Cast | 80.0000 | 3.3619 | 268.9539 | 26 |
| 27 | verify/Routed.activation/SwiGlu | 40.0000 | 6.6729 | 266.9170 | 27 |
| 28 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 6.5795 | 263.1786 | 28 |
| 29 | verify/Shared.quant/DynamicMxQuant | 39.9811 | 6.0771 | 242.9682 | 29 |
| 30 | verify/Router/MatMulV3 | 40.0000 | 5.8527 | 234.1100 | 30 |
| 31 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 230.5534 | 230.5534 | 31 |
| 32 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 5.7188 | 228.7507 | 32 |
| 33 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 22.2735 | 222.7351 | 33 |
| 34 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.5612 | 222.4494 | 34 |
| 35 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 7.2645 | 217.9356 | 35 |
| 36 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 7.0413 | 211.2400 | 36 |
| 37 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 5.0681 | 202.7255 | 37 |
| 38 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.9162 | 196.6467 | 38 |
| 39 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 9.5670 | 191.3395 | 39 |
| 40 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 4.6143 | 184.5724 | 40 |
| 41 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 17.1409 | 171.4095 | 41 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 30.0189 | 5.6449 | 169.4533 | 42 |
| 43 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.3696 | 161.0891 | 43 |
| 44 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 4.9711 | 149.1343 | 44 |
| 45 | verify/Shared.gate/MatMulV3 | 40.0000 | 3.7085 | 148.3396 | 45 |
| 46 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 13.6267 | 136.2670 | 46 |
| 47 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 11.7926 | 117.9262 | 47 |
| 48 | verify/Sampling/_resample_kernel | 1.0000 | 96.9007 | 96.9007 | 48 |
| 49 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 80.4656 | 80.4656 | 49 |
| 50 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 79.5966 | 79.5966 | 50 |
| 51 | commit/GDN.state/compact_dma_kernel | 3.0000 | 24.4494 | 73.3483 | 51 |
| 52 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 7.2672 | 72.6724 | 52 |
| 53 | verify/Aux/Cast | 45.0000 | 1.5635 | 70.3584 | 53 |
| 54 | verify/Router.cast/Cast | 40.0000 | 1.7084 | 68.3358 | 54 |
| 55 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 67.1253 | 67.1253 | 55 |
| 56 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 65.8670 | 65.8670 | 56 |
| 57 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 64.9122 | 64.9122 | 57 |
| 58 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 62.1261 | 62.1261 | 58 |
| 59 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.0107 | 60.1068 | 59 |
| 60 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 59.5087 | 59.5087 | 60 |
| 61 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.8769 | 58.7695 | 61 |
| 62 | verify/Aux/Sub | 30.0000 | 1.8793 | 56.3777 | 63 |
| 63 | verify/QSA.gate/Sigmoid | 10.0000 | 5.6249 | 56.2487 | 62 |
| 64 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 5.2698 | 52.6980 | 64 |
| 65 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 5.0452 | 50.4517 | 65 |
| 66 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 49.1938 | 49.1938 | 66 |
| 67 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 49.1163 | 49.1163 | 67 |
| 68 | verify/QSA.gate/Mul | 10.0000 | 4.5882 | 45.8816 | 68 |
| 69 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 45.0562 | 45.0562 | 69 |
| 70 | draft1/QSA.projection/MatMulV3 | 3.0000 | 14.7345 | 44.2035 | 70 |
| 71 | verify/PLE/_lookup_quantized | 1.0000 | 43.7080 | 43.7080 | 71 |
| 72 | verify/QSA.rotation/TensorMove | 10.0000 | 4.3055 | 43.0545 | 72 |
| 73 | draft2/Sampling/ArgMaxV2 | 1.0000 | 42.6317 | 42.6317 | 73 |
| 74 | draft1/Sampling/ArgMaxV2 | 1.0000 | 42.4717 | 42.4717 | 74 |
| 75 | draft2/Aux/SearchSorted | 1.0000 | 41.4410 | 41.4410 | 75 |
| 76 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 40.0683 | 40.0683 | 76 |
| 77 | verify/Aux/SearchSorted | 1.0000 | 39.6526 | 39.6526 | 78 |
| 78 | verify/Aux/Fill | 27.2264 | 1.4208 | 38.6832 | 77 |
| 79 | verify/Aux/Minimum | 17.5472 | 2.1475 | 37.6822 | 79 |
| 80 | draft2/Aux/Cast | 27.0000 | 1.3048 | 35.2304 | 80 |
| 81 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 11.6800 | 35.0401 | 81 |
| 82 | draft1/Aux/Mul | 8.0000 | 4.1080 | 32.8637 | 82 |
| 83 | verify/Aux/GatherV2 | 13.0000 | 2.4997 | 32.4961 | 84 |
| 84 | draft2/Aux/Mul | 10.0000 | 3.2492 | 32.4918 | 83 |
| 85 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 15.8904 | 31.7809 | 85 |
| 86 | draft2/Aux/Add | 16.0000 | 1.9220 | 30.7519 | 86 |
| 87 | draft2/QSA.projection/MatMulV3 | 3.0000 | 10.1822 | 30.5467 | 87 |
| 88 | verify/PLE/MatMulV3 | 1.0000 | 29.6875 | 29.6875 | 88 |
| 89 | draft1/Aux/TensorMove | 5.0000 | 5.8207 | 29.1034 | 89 |
| 90 | verify/Aux/ClipByValueV2 | 14.0000 | 2.0200 | 28.2805 | 90 |
| 91 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 8.9985 | 26.9955 | 91 |
| 92 | draft1/HC/MatMulV3.272 | 2.0000 | 13.4698 | 26.9395 | 92 |
| 93 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.9143 | 26.7429 | 93 |
| 94 | draft1/HC/MatMulV3.8192 | 3.0000 | 8.3547 | 25.0642 | 94 |
| 95 | verify/PLE/_ple_gate_kernel | 1.0000 | 24.7452 | 24.7452 | 95 |
| 96 | verify/Aux/Index | 7.0000 | 3.4663 | 24.2642 | 96 |
| 97 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 22.8686 | 22.8686 | 97 |
| 98 | verify/Aux/Add | 12.2453 | 1.8649 | 22.8368 | 98 |
| 99 | draft1/Aux/Add | 8.0000 | 2.8434 | 22.7472 | 99 |
| 100 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 22.5148 | 22.5148 | 100 |
| 101 | draft1/Aux/RmsNorm | 4.0000 | 5.3857 | 21.5427 | 102 |
| 102 | draft2/Aux/TensorMove | 3.0000 | 7.1546 | 21.4637 | 101 |
| 103 | draft2/HC/MatMulV3.272 | 2.0000 | 10.6418 | 21.2835 | 103 |
| 104 | draft2/Aux/Sub | 12.0000 | 1.7023 | 20.4279 | 104 |
| 105 | draft2/Aux/GatherV2 | 10.0000 | 2.0025 | 20.0249 | 105 |
| 106 | draft1/Aux/Index | 4.0000 | 4.9785 | 19.9142 | 106 |
| 107 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 9.9347 | 19.8694 | 107 |
| 108 | draft2/Aux/RmsNorm | 4.0000 | 4.7389 | 18.9556 | 108 |
| 109 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.2159 | 18.6477 | 109 |
| 110 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.0504 | 18.1513 | 110 |
| 111 | draft2/Aux/Fill | 13.0000 | 1.3863 | 18.0225 | 112 |
| 112 | draft2/Aux/NotEqual | 1.0000 | 18.0175 | 18.0175 | 111 |
| 113 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.7681 | 17.6813 | 114 |
| 114 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.8761 | 17.6282 | 113 |
| 115 | draft1/Aux/NotEqual | 1.0000 | 17.4262 | 17.4262 | 115 |
| 116 | draft2/HC/MatMulV3.8192 | 3.0000 | 5.7885 | 17.3656 | 116 |
| 117 | verify/Aux/FloorDiv | 9.0000 | 1.9196 | 17.2767 | 117 |
| 118 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 8.4253 | 16.8505 | 118 |
| 119 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 16.3838 | 16.3838 | 119 |
| 120 | verify/Aux/BroadcastTo | 7.5472 | 2.1583 | 16.2890 | 120 |
| 121 | draft2/Aux/Index | 5.0000 | 3.0568 | 15.2841 | 121 |
| 122 | draft2/Aux/FloorDiv | 8.0000 | 1.8731 | 14.9850 | 122 |
| 123 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 7.4076 | 14.8152 | 123 |
| 124 | draft1/Aux/ConcatD | 4.0000 | 3.6421 | 14.5685 | 124 |
| 125 | draft2/Sampling/MaskedFill | 1.0000 | 14.1673 | 14.1673 | 125 |
| 126 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 14.1123 | 14.1123 | 126 |
| 127 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.8639 | 13.8639 | 127 |
| 128 | verify/Aux/SelectV2 | 8.0000 | 1.7236 | 13.7885 | 128 |
| 129 | draft2/Aux/ConcatD | 4.0000 | 3.4335 | 13.7341 | 129 |
| 130 | verify/Aux/GreaterEqual | 9.0000 | 1.5074 | 13.5669 | 130 |
| 131 | draft1/Sampling/MaskedFill | 1.0000 | 13.5224 | 13.5224 | 131 |
| 132 | verify/Aux/Range | 7.2453 | 1.8639 | 13.5047 | 132 |
| 133 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 13.1452 | 13.1452 | 133 |
| 134 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.3522 | 12.7043 | 135 |
| 135 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 12.6621 | 12.6621 | 134 |
| 136 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 2.6981 | 4.6350 | 12.5056 | 136 |
| 137 | verify/Aux/LogicalAnd | 10.0000 | 1.2427 | 12.4270 | 137 |
| 138 | verify/PD/HixlBatchGet | 0.1132 | 109.1718 | 12.3591 | 138 |
| 139 | draft2/Aux/SelectV2 | 7.0000 | 1.7580 | 12.3059 | 139 |
| 140 | verify/Aux/Slice | 4.0000 | 3.0533 | 12.2131 | 141 |
| 141 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 12.2076 | 12.2076 | 140 |
| 142 | draft1/Aux/Slice | 3.0000 | 4.0649 | 12.1946 | 143 |
| 143 | draft2/Aux/LogicalAnd | 10.0000 | 1.2158 | 12.1584 | 142 |
| 144 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 11.9488 | 11.9488 | 144 |
| 145 | draft2/Aux/GreaterEqual | 8.0000 | 1.4879 | 11.9030 | 145 |
| 146 | verify/Aux/TensorMove | 3.0000 | 3.9162 | 11.7486 | 146 |
| 147 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7561 | 11.5122 | 147 |
| 148 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 11.4784 | 11.4784 | 148 |
| 149 | draft2/Aux/Less | 6.0000 | 1.7889 | 10.7336 | 149 |
| 150 | verify/Aux/Less | 6.0000 | 1.7697 | 10.6184 | 150 |
| 151 | draft2/Aux/Slice | 3.0000 | 3.5236 | 10.5709 | 151 |
| 152 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 5.0272 | 10.0544 | 152 |
| 153 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.0006 | 10.0013 | 153 |
| 154 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.9774 | 9.9549 | 154 |
| 155 | draft2/Aux/AxpyV2 | 2.0000 | 4.8891 | 9.7783 | 155 |
| 156 | verify/Sampling/_post_update_kernel | 1.0000 | 9.6959 | 9.6959 | 156 |
| 157 | verify/Aux/AxpyV2 | 2.0000 | 4.7623 | 9.5247 | 158 |
| 158 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 9.5121 | 9.5121 | 157 |
| 159 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 9.3304 | 9.3304 | 159 |
| 160 | verify/Aux/ZerosLike | 2.7358 | 3.3981 | 9.2968 | 160 |
| 161 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 8.5671 | 8.5671 | 161 |
| 162 | verify/Aux/_zero_kv_blocks_kernel | 0.6226 | 13.6098 | 8.4740 | 162 |
| 163 | draft1/Aux/Sub | 3.0000 | 2.8244 | 8.4733 | 163 |
| 164 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 8.2668 | 8.2668 | 164 |
| 165 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.9297 | 7.9297 | 165 |
| 166 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.8722 | 7.8722 | 166 |
| 167 | draft1/Router/MoeGatingTopK | 1.0000 | 7.6916 | 7.6916 | 167 |
| 168 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 7.6479 | 7.6479 | 168 |
| 169 | draft2/Aux/Range | 4.0000 | 1.8860 | 7.5440 | 169 |
| 170 | draft1/Aux/Cast | 4.0000 | 1.8468 | 7.3871 | 170 |
| 171 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 7.3038 | 7.3038 | 171 |
| 172 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 7.0351 | 7.0351 | 172 |
| 173 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 6.8036 | 6.8036 | 173 |
| 174 | draft1/Routed.activation/SwiGlu | 1.0000 | 6.7270 | 6.7270 | 174 |
| 175 | verify/Aux/FloorMod | 3.0000 | 2.1882 | 6.5645 | 175 |
| 176 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 6.5312 | 6.5312 | 176 |
| 177 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 6.4133 | 6.4133 | 177 |
| 178 | verify/Aux/Mul | 3.2453 | 1.9298 | 6.2628 | 178 |
| 179 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.0297 | 6.0890 | 179 |
| 180 | draft2/Aux/FloorMod | 3.0000 | 2.0169 | 6.0508 | 180 |
| 181 | draft1/Router/MatMulV3 | 1.0000 | 5.9572 | 5.9572 | 181 |
| 182 | draft2/Router/MoeGatingTopK | 1.0000 | 5.9374 | 5.9374 | 182 |
| 183 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.8880 | 5.8880 | 185 |
| 184 | verify/Aux/ViewCopy | 2.0000 | 2.9326 | 5.8653 | 183 |
| 185 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.8440 | 5.8440 | 184 |
| 186 | draft2/Aux/ViewCopy | 2.0000 | 2.9188 | 5.8376 | 186 |
| 187 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.8186 | 5.8186 | 187 |
| 188 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 5.8040 | 5.8040 | 188 |
| 189 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.7504 | 5.7504 | 191 |
| 190 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 5.7495 | 5.7495 | 189 |
| 191 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.7170 | 5.7170 | 192 |
| 192 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.7123 | 5.7123 | 190 |
| 193 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.6767 | 5.6767 | 194 |
| 194 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6478 | 5.6478 | 193 |
| 195 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.5602 | 5.5602 | 195 |
| 196 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.5447 | 5.5447 | 197 |
| 197 | draft1/QSA.gate/Sigmoid | 1.0000 | 5.5252 | 5.5252 | 196 |
| 198 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.4897 | 5.4897 | 198 |
| 199 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.4578 | 5.4578 | 200 |
| 200 | draft1/Aux/GatherV2 | 1.0000 | 5.4495 | 5.4495 | 199 |
| 201 | verify/Aux/Tile | 1.0000 | 5.4005 | 5.4005 | 201 |
| 202 | draft1/Aux/Fill | 3.0000 | 1.7897 | 5.3691 | 202 |
| 203 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.3680 | 5.3680 | 203 |
| 204 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.2607 | 5.2607 | 204 |
| 205 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.1798 | 5.1798 | 206 |
| 206 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.1660 | 5.1660 | 207 |
| 207 | verify/Aux/Greater | 2.0000 | 2.5649 | 5.1299 | 205 |
| 208 | draft2/Aux/Greater | 2.0000 | 2.5583 | 5.1167 | 208 |
| 209 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 5.0926 | 5.0926 | 209 |
| 210 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.0375 | 5.0375 | 210 |
| 211 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.0043 | 5.0043 | 214 |
| 212 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.9893 | 4.9893 | 211 |
| 213 | draft2/Router/MatMulV3 | 1.0000 | 4.9478 | 4.9478 | 213 |
| 214 | draft2/Routed.activation/SwiGlu | 1.0000 | 4.9176 | 4.9176 | 212 |
| 215 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.8549 | 4.8549 | 216 |
| 216 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.8354 | 4.8354 | 215 |
| 217 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.7224 | 4.7224 | 217 |
| 218 | draft1/QSA.gate/Mul | 1.0000 | 4.6239 | 4.6239 | 218 |
| 219 | verify/Aux/Transpose | 1.0000 | 4.6139 | 4.6139 | 220 |
| 220 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 4.5836 | 4.5836 | 219 |
| 221 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.5541 | 4.5541 | 222 |
| 222 | verify/HC/_hc_silu_kernel | 1.0000 | 4.5037 | 4.5037 | 224 |
| 223 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 4.4992 | 4.4992 | 223 |
| 224 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.4880 | 4.4880 | 221 |
| 225 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.3550 | 4.3550 | 225 |
| 226 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.3144 | 4.3144 | 226 |
| 227 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.2172 | 4.2172 | 228 |
| 228 | draft1/Aux/ViewCopy | 1.0000 | 4.2077 | 4.2077 | 227 |
| 229 | verify/Aux/ReduceSum | 1.0000 | 4.1670 | 4.1670 | 229 |
| 230 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 4.1606 | 4.1606 | 230 |
| 231 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.1145 | 4.1145 | 231 |
| 232 | draft2/QSA.rotation/TensorMove | 1.0000 | 3.9927 | 3.9927 | 233 |
| 233 | draft2/Aux/IndexPutV2 | 1.0000 | 3.9927 | 3.9927 | 232 |
| 234 | draft2/Aux/Minimum | 2.0000 | 1.9923 | 3.9845 | 234 |
| 235 | draft1/Shared.gate/MatMulV3 | 1.0000 | 3.8923 | 3.8923 | 235 |
| 236 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 3.8474 | 3.8474 | 236 |
| 237 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.5067 | 3.5067 | 237 |
| 238 | draft2/QSA.gate/Mul | 1.0000 | 3.4796 | 3.4796 | 238 |
| 239 | verify/Aux/NotEqual | 1.0000 | 2.9619 | 2.9619 | 239 |
| 240 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.8314 | 2.8314 | 240 |
| 241 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5466 | 2.5466 | 241 |
| 242 | draft2/Aux/MaskedFill | 1.0000 | 2.4733 | 2.4733 | 242 |
| 243 | verify/Aux/Cumsum | 1.0000 | 2.4524 | 2.4524 | 243 |
| 244 | verify/Aux/MaskedFill | 1.0000 | 2.4451 | 2.4451 | 244 |
| 245 | draft2/Aux/Equal | 1.0000 | 2.3594 | 2.3594 | 245 |
| 246 | draft2/Aux/Cumsum | 1.0000 | 2.2804 | 2.2804 | 247 |
| 247 | verify/Aux/Equal | 1.0000 | 2.2792 | 2.2792 | 246 |
| 248 | draft1/Aux/BroadcastTo | 1.0000 | 2.2479 | 2.2479 | 248 |
| 249 | draft1/Aux/Minimum | 1.0000 | 2.1595 | 2.1595 | 249 |
| 250 | draft1/Router.cast/Cast | 1.0000 | 1.9394 | 1.9394 | 250 |
| 251 | draft2/Router.cast/Cast | 1.0000 | 1.8799 | 1.8799 | 251 |
| 252 | draft2/Aux/BroadcastTo | 1.0000 | 1.7800 | 1.7800 | 252 |
| 253 | verify/Aux/_apply_write_kernel | 0.3774 | 3.1298 | 1.1810 | 253 |
| 254 | verify/Aux/_prepare_prefill_inputs_kernel | 0.0377 | 4.4630 | 0.1684 | 254 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 6.6930 | 267.7194 | 25 |
| 18 | verify/Router/MoeGatingTopK | 40.0000 | 6.6422 | 265.6869 | 24 |
| 19 | verify/GDN.projection/MatMulV3 | 60.0000 | 4.3500 | 261.0013 | 10 |
| 20 | verify/QSA.rotation/Cast | 80.0000 | 3.1951 | 255.6114 | 26 |
| 21 | verify/Routed.activation/SwiGlu | 40.0000 | 5.9479 | 237.9150 | 27 |
| 22 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 5.7188 | 228.7507 | 32 |
| 23 | verify/Shared.quant/DynamicMxQuant | 39.9811 | 5.7147 | 228.4820 | 29 |
| 24 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 22.2735 | 222.7351 | 33 |
| 25 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 7.2645 | 217.9356 | 35 |
| 26 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 7.0413 | 211.2400 | 36 |
| 27 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.1338 | 205.3518 | 34 |
| 28 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 9.5670 | 191.3395 | 39 |
| 29 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.6770 | 187.0803 | 38 |
| 30 | verify/HC/MatMulV3.272 | 80.0000 | 2.2324 | 178.5923 | 8 |
| 31 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 4.4449 | 177.7969 | 40 |
| 32 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 17.1409 | 171.4095 | 41 |
| 33 | verify/HC/MatMulV3.8192 | 81.0000 | 2.1052 | 170.5241 | 12 |
| 34 | verify/QSA.projection.quant/DynamicMxQuant | 30.0189 | 5.3223 | 159.7687 | 42 |
| 35 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.1815 | 155.4439 | 43 |
| 36 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 4.8307 | 144.9212 | 44 |
| 37 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 4.7657 | 142.9710 | 21 |
| 38 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 13.6267 | 136.2670 | 46 |
| 39 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 119.6709 | 119.6709 | 19 |
| 40 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 11.7926 | 117.9262 | 47 |
| 41 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 79.5966 | 79.5966 | 50 |
| 42 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 77.6343 | 77.6343 | 49 |
| 43 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 76.7696 | 76.7696 | 58 |
| 44 | commit/GDN.state/compact_dma_kernel | 3.0000 | 24.4494 | 73.3483 | 51 |
| 45 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 7.2672 | 72.6724 | 52 |
| 46 | verify/Sampling/_resample_kernel | 1.0000 | 68.2522 | 68.2522 | 48 |
| 47 | verify/Aux/Cast | 45.0000 | 1.5019 | 67.5845 | 53 |
| 48 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 67.1253 | 67.1253 | 55 |
| 49 | verify/Router.cast/Cast | 40.0000 | 1.6684 | 66.7350 | 54 |
| 50 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 65.8670 | 65.8670 | 56 |
| 51 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 64.9122 | 64.9122 | 57 |
| 52 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 63.4344 | 63.4344 | 17 |
| 53 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.0107 | 60.1068 | 59 |
| 54 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.6411 | 56.4106 | 61 |
| 55 | verify/Aux/Sub | 30.0000 | 1.8488 | 55.4643 | 62 |
| 56 | verify/QSA.gate/Sigmoid | 10.0000 | 5.2891 | 52.8908 | 63 |
| 57 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 5.2698 | 52.6980 | 64 |
| 58 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 49.1163 | 49.1163 | 67 |
| 59 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 4.7935 | 47.9353 | 65 |
| 60 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 45.0562 | 45.0562 | 69 |
| 61 | verify/QSA.rotation/TensorMove | 10.0000 | 4.3055 | 43.0545 | 72 |
| 62 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 42.8142 | 42.8142 | 60 |
| 63 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 42.4932 | 42.4932 | 20 |
| 64 | verify/PLE/_lookup_quantized | 1.0000 | 42.4154 | 42.4154 | 71 |
| 65 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 1.0493 | 41.9731 | 28 |
| 66 | draft2/Aux/SearchSorted | 1.0000 | 41.4410 | 41.4410 | 75 |
| 67 | verify/QSA.gate/Mul | 10.0000 | 4.0954 | 40.9538 | 68 |
| 68 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 40.0137 | 40.0137 | 66 |
| 69 | verify/Aux/SearchSorted | 1.0000 | 39.6526 | 39.6526 | 77 |
| 70 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 38.8093 | 38.8093 | 76 |
| 71 | verify/Aux/Fill | 27.2264 | 1.3829 | 37.6502 | 78 |
| 72 | verify/Aux/Minimum | 17.5472 | 2.0867 | 36.6155 | 79 |
| 73 | draft2/Aux/Cast | 27.0000 | 1.2693 | 34.2713 | 80 |
| 74 | draft1/Aux/TensorMove | 5.0000 | 6.6332 | 33.1659 | 89 |
| 75 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 15.8904 | 31.7809 | 85 |
| 76 | draft1/Aux/Mul | 8.0000 | 3.8927 | 31.1417 | 82 |
| 77 | verify/Aux/GatherV2 | 13.0000 | 2.3649 | 30.7442 | 83 |
| 78 | draft2/Aux/Mul | 10.0000 | 3.0694 | 30.6945 | 84 |
| 79 | draft2/Sampling/ArgMaxV2 | 1.0000 | 30.2131 | 30.2131 | 73 |
| 80 | draft1/Sampling/ArgMaxV2 | 1.0000 | 30.1810 | 30.1810 | 74 |
| 81 | draft2/Aux/Add | 16.0000 | 1.8379 | 29.4068 | 86 |
| 82 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 8.9985 | 26.9955 | 91 |
| 83 | verify/Aux/ClipByValueV2 | 14.0000 | 1.9272 | 26.9811 | 90 |
| 84 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 25.8463 | 25.8463 | 164 |
| 85 | draft2/Aux/TensorMove | 3.0000 | 8.4559 | 25.3678 | 102 |
| 86 | verify/PLE/_ple_gate_kernel | 1.0000 | 24.7452 | 24.7452 | 95 |
| 87 | draft2/Aux/NotEqual | 1.0000 | 23.5120 | 23.5120 | 112 |
| 88 | draft2/Sampling/MaskedFill | 1.0000 | 23.5120 | 23.5120 | 125 |
| 89 | verify/Aux/Index | 7.0000 | 3.3448 | 23.4137 | 96 |
| 90 | draft1/QSA.projection/MatMulV3 | 3.0000 | 7.6128 | 22.8384 | 70 |
| 91 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 22.5148 | 22.5148 | 100 |
| 92 | verify/Aux/Add | 12.2453 | 1.8104 | 22.1683 | 98 |
| 93 | verify/Router/MatMulV3 | 40.0000 | 0.5539 | 22.1568 | 30 |
| 94 | draft1/Aux/NotEqual | 1.0000 | 22.1020 | 22.1020 | 115 |
| 95 | draft1/Sampling/MaskedFill | 1.0000 | 22.1020 | 22.1020 | 131 |
| 96 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 21.8433 | 21.8433 | 31 |
| 97 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.5362 | 21.4479 | 37 |
| 98 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 21.2258 | 21.2258 | 97 |
| 99 | draft1/Aux/Add | 8.0000 | 2.6387 | 21.1095 | 99 |
| 100 | verify/PLE/MatMulV3 | 1.0000 | 21.0109 | 21.0109 | 88 |
| 101 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 9.9347 | 19.8694 | 107 |
| 102 | draft2/Aux/Sub | 12.0000 | 1.6467 | 19.7601 | 104 |
| 103 | draft1/Aux/RmsNorm | 4.0000 | 4.8363 | 19.3453 | 101 |
| 104 | draft1/Aux/Index | 4.0000 | 4.7874 | 19.1495 | 106 |
| 105 | draft2/Aux/GatherV2 | 10.0000 | 1.8179 | 18.1786 | 105 |
| 106 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.0504 | 18.1513 | 110 |
| 107 | draft2/Aux/RmsNorm | 4.0000 | 4.4161 | 17.6643 | 108 |
| 108 | draft2/Aux/Fill | 13.0000 | 1.3457 | 17.4942 | 111 |
| 109 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.8274 | 17.4823 | 109 |
| 110 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 8.4253 | 16.8505 | 118 |
| 111 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.6760 | 16.7599 | 113 |
| 112 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.5858 | 16.7574 | 114 |
| 113 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 16.3553 | 16.3553 | 119 |
| 114 | verify/Aux/BroadcastTo | 7.5472 | 2.1423 | 16.1681 | 120 |
| 115 | verify/Aux/FloorDiv | 9.0000 | 1.6640 | 14.9762 | 117 |
| 116 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 7.4076 | 14.8152 | 123 |
| 117 | draft1/Aux/ConcatD | 4.0000 | 3.6421 | 14.5685 | 124 |
| 118 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 4.7657 | 14.2971 | 81 |
| 119 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 14.1123 | 14.1123 | 126 |
| 120 | draft2/Aux/Index | 5.0000 | 2.8164 | 14.0822 | 121 |
| 121 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.8639 | 13.8639 | 127 |
| 122 | draft2/Aux/ConcatD | 4.0000 | 3.4335 | 13.7341 | 129 |
| 123 | verify/Aux/SelectV2 | 8.0000 | 1.6567 | 13.2533 | 128 |
| 124 | draft2/Aux/FloorDiv | 8.0000 | 1.6364 | 13.0913 | 122 |
| 125 | verify/Aux/Range | 7.2453 | 1.7858 | 12.9387 | 132 |
| 126 | verify/Aux/GreaterEqual | 9.0000 | 1.4262 | 12.8355 | 130 |
| 127 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.3522 | 12.7043 | 134 |
| 128 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 2.6981 | 4.6350 | 12.5056 | 136 |
| 129 | verify/PD/HixlBatchGet | 0.1132 | 109.1718 | 12.3591 | 138 |
| 130 | verify/Aux/LogicalAnd | 10.0000 | 1.2241 | 12.2406 | 137 |
| 131 | verify/Aux/Slice | 4.0000 | 3.0533 | 12.2131 | 140 |
| 132 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 12.2076 | 12.2076 | 141 |
| 133 | draft1/Aux/Slice | 3.0000 | 4.0649 | 12.1946 | 142 |
| 134 | draft2/Aux/LogicalAnd | 10.0000 | 1.1969 | 11.9688 | 143 |
| 135 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 11.9488 | 11.9488 | 144 |
| 136 | draft2/Aux/SelectV2 | 7.0000 | 1.6920 | 11.8438 | 139 |
| 137 | verify/Aux/TensorMove | 3.0000 | 3.9162 | 11.7486 | 146 |
| 138 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7561 | 11.5122 | 147 |
| 139 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 11.4841 | 11.4841 | 133 |
| 140 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 11.4784 | 11.4784 | 148 |
| 141 | draft2/Aux/GreaterEqual | 8.0000 | 1.4094 | 11.2753 | 145 |
| 142 | draft2/Aux/Slice | 3.0000 | 3.5236 | 10.5709 | 151 |
| 143 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 10.4823 | 10.4823 | 135 |
| 144 | draft2/Aux/Less | 6.0000 | 1.7041 | 10.2248 | 149 |
| 145 | verify/Aux/Less | 6.0000 | 1.6816 | 10.0898 | 150 |
| 146 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.0006 | 10.0013 | 153 |
| 147 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.9774 | 9.9549 | 154 |
| 148 | verify/Sampling/_post_update_kernel | 1.0000 | 9.6959 | 9.6959 | 156 |
| 149 | draft2/Aux/AxpyV2 | 2.0000 | 4.8284 | 9.6568 | 155 |
| 150 | draft2/QSA.projection/MatMulV3 | 3.0000 | 3.2097 | 9.6290 | 87 |
| 151 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 9.5121 | 9.5121 | 158 |
| 152 | verify/Aux/AxpyV2 | 2.0000 | 4.7008 | 9.4017 | 157 |
| 153 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 9.0485 | 9.0485 | 159 |
| 154 | verify/Aux/ZerosLike | 2.7358 | 3.3059 | 9.0444 | 160 |
| 155 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.2199 | 8.7978 | 45 |
| 156 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 8.5671 | 8.5671 | 161 |
| 157 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 2.8310 | 8.4931 | 93 |
| 158 | draft1/Aux/Sub | 3.0000 | 2.6974 | 8.0922 | 163 |
| 159 | verify/Aux/_zero_kv_blocks_kernel | 0.6226 | 12.8902 | 8.0260 | 162 |
| 160 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.9297 | 7.9297 | 165 |
| 161 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 3.9472 | 7.8943 | 152 |
| 162 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.7450 | 7.7450 | 166 |
| 163 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 7.3038 | 7.3038 | 171 |
| 164 | draft2/Aux/Range | 4.0000 | 1.8020 | 7.2080 | 169 |
| 165 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 7.0321 | 7.0321 | 172 |
| 166 | draft1/Aux/Cast | 4.0000 | 1.7402 | 6.9608 | 170 |
| 167 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 6.8036 | 6.8036 | 173 |
| 168 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.7379 | 6.7379 | 168 |
| 169 | draft1/Router/MoeGatingTopK | 1.0000 | 6.6708 | 6.6708 | 167 |
| 170 | draft1/HC/MatMulV3.8192 | 3.0000 | 2.1052 | 6.3157 | 94 |
| 171 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.0297 | 6.0890 | 179 |
| 172 | draft1/Routed.activation/SwiGlu | 1.0000 | 6.0124 | 6.0124 | 174 |
| 173 | verify/Aux/Mul | 3.2453 | 1.8273 | 5.9302 | 178 |
| 174 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.8880 | 5.8880 | 183 |
| 175 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 5.8040 | 5.8040 | 188 |
| 176 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 5.7495 | 5.7495 | 190 |
| 177 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.6883 | 5.6883 | 187 |
| 178 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.6767 | 5.6767 | 193 |
| 179 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6478 | 5.6478 | 194 |
| 180 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.6223 | 5.6223 | 189 |
| 181 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.6053 | 5.6053 | 185 |
| 182 | verify/Aux/ViewCopy | 2.0000 | 2.7906 | 5.5812 | 184 |
| 183 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.5602 | 5.5602 | 195 |
| 184 | draft2/Aux/ViewCopy | 2.0000 | 2.7760 | 5.5519 | 186 |
| 185 | verify/Aux/FloorMod | 3.0000 | 1.8435 | 5.5305 | 175 |
| 186 | draft1/Aux/GatherV2 | 1.0000 | 5.4462 | 5.4462 | 200 |
| 187 | draft2/Router/MoeGatingTopK | 1.0000 | 5.4315 | 5.4315 | 182 |
| 188 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.4248 | 5.4248 | 192 |
| 189 | draft1/Aux/Fill | 3.0000 | 1.7510 | 5.2530 | 202 |
| 190 | draft1/QSA.gate/Sigmoid | 1.0000 | 5.2342 | 5.2342 | 197 |
| 191 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.2115 | 5.2115 | 191 |
| 192 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.1964 | 5.1964 | 196 |
| 193 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.1660 | 5.1660 | 206 |
| 194 | draft2/Aux/FloorMod | 3.0000 | 1.7104 | 5.1311 | 180 |
| 195 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.0919 | 5.0919 | 199 |
| 196 | verify/Aux/Tile | 1.0000 | 5.0648 | 5.0648 | 201 |
| 197 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.0324 | 5.0324 | 198 |
| 198 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.0319 | 5.0319 | 204 |
| 199 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.0109 | 5.0109 | 205 |
| 200 | draft2/Aux/DynamicMxQuant | 1.0000 | 4.9519 | 4.9519 | 203 |
| 201 | verify/Aux/Greater | 2.0000 | 2.4361 | 4.8721 | 207 |
| 202 | draft2/Aux/Greater | 2.0000 | 2.4325 | 4.8650 | 208 |
| 203 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.8549 | 4.8549 | 215 |
| 204 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.8354 | 4.8354 | 216 |
| 205 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.8108 | 4.8108 | 210 |
| 206 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.7866 | 4.7866 | 209 |
| 207 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.5909 | 4.5909 | 217 |
| 208 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.5541 | 4.5541 | 221 |
| 209 | verify/HC/_hc_silu_kernel | 1.0000 | 4.5037 | 4.5037 | 222 |
| 210 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 4.4992 | 4.4992 | 223 |
| 211 | draft1/HC/MatMulV3.272 | 2.0000 | 2.2324 | 4.4648 | 92 |
| 212 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 4.4172 | 4.4172 | 220 |
| 213 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.4024 | 4.4024 | 224 |
| 214 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.3550 | 4.3550 | 225 |
| 215 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.4419 | 4.3258 | 116 |
| 216 | draft2/Routed.activation/SwiGlu | 1.0000 | 4.3204 | 4.3204 | 214 |
| 217 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 4.1606 | 4.1606 | 230 |
| 218 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.1360 | 4.1360 | 211 |
| 219 | draft1/QSA.gate/Mul | 1.0000 | 4.1160 | 4.1160 | 218 |
| 220 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.1145 | 4.1145 | 231 |
| 221 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.0921 | 4.0921 | 226 |
| 222 | verify/Aux/Transpose | 1.0000 | 4.0789 | 4.0789 | 219 |
| 223 | draft2/QSA.rotation/TensorMove | 1.0000 | 3.9927 | 3.9927 | 232 |
| 224 | verify/Aux/ReduceSum | 1.0000 | 3.9725 | 3.9725 | 229 |
| 225 | draft1/Aux/ViewCopy | 1.0000 | 3.9552 | 3.9552 | 228 |
| 226 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 3.9259 | 3.9259 | 227 |
| 227 | draft2/Aux/Minimum | 2.0000 | 1.9406 | 3.8812 | 234 |
| 228 | draft2/Aux/IndexPutV2 | 1.0000 | 3.4993 | 3.4993 | 233 |
| 229 | draft2/QSA.gate/Mul | 1.0000 | 3.1503 | 3.1503 | 238 |
| 230 | draft2/HC/MatMulV3.272 | 2.0000 | 1.5127 | 3.0253 | 103 |
| 231 | verify/Aux/NotEqual | 1.0000 | 2.8124 | 2.8124 | 239 |
| 232 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.7155 | 2.7155 | 240 |
| 233 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5466 | 2.5466 | 241 |
| 234 | draft2/Aux/MaskedFill | 1.0000 | 2.4004 | 2.4004 | 242 |
| 235 | verify/Aux/MaskedFill | 1.0000 | 2.3779 | 2.3779 | 244 |
| 236 | verify/Aux/Cumsum | 1.0000 | 2.2582 | 2.2582 | 243 |
| 237 | draft2/Aux/Equal | 1.0000 | 2.2520 | 2.2520 | 245 |
| 238 | draft1/Aux/BroadcastTo | 1.0000 | 2.1978 | 2.1978 | 248 |
| 239 | verify/Aux/Equal | 1.0000 | 2.1654 | 2.1654 | 247 |
| 240 | draft1/Aux/Minimum | 1.0000 | 2.0863 | 2.0863 | 249 |
| 241 | draft2/Aux/Cumsum | 1.0000 | 2.0821 | 2.0821 | 246 |
| 242 | draft1/Router.cast/Cast | 1.0000 | 1.8871 | 1.8871 | 250 |
| 243 | draft2/Router.cast/Cast | 1.0000 | 1.8095 | 1.8095 | 251 |
| 244 | draft2/Aux/BroadcastTo | 1.0000 | 1.7274 | 1.7274 | 252 |
| 245 | verify/Aux/_apply_write_kernel | 0.3774 | 3.0944 | 1.1677 | 253 |
| 246 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 1.0493 | 1.0493 | 176 |
| 247 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.6573 | 0.6573 | 177 |
| 248 | draft1/Router/MatMulV3 | 1.0000 | 0.5539 | 0.5539 | 181 |
| 249 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.5362 | 0.5362 | 212 |
| 250 | draft2/Router/MatMulV3 | 1.0000 | 0.3774 | 0.3774 | 213 |
| 251 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.3768 | 0.3768 | 236 |
| 252 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.2199 | 0.2199 | 235 |
| 253 | verify/Aux/_prepare_prefill_inputs_kernel | 0.0377 | 4.4618 | 0.1684 | 254 |
| 254 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.0787 | 0.0787 | 237 |

</details>

### F3 · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 77.5830 | 3103.3202 | 1 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 96.5739 | 2897.2181 | 2 |
| 3 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 39.9422 | 1597.6894 | 3 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 418.5814 | 1255.7442 | 4 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 115.0904 | 1150.9038 | 6 |
| 6 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 14.4071 | 1138.1640 | 5 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 20.7310 | 829.2392 | 7 |
| 8 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 8.7817 | 711.3172 | 8 |
| 9 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 62.7415 | 627.4148 | 9 |
| 10 | verify/Logits/MatMulV3 | 1.0000 | 475.8450 | 475.8450 | 11 |
| 11 | verify/GDN/CausalConv1d | 30.0000 | 14.8331 | 444.9942 | 10 |
| 12 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 5.4153 | 433.2214 | 12 |
| 13 | verify/QSA.projection/MatMulV3 | 41.0000 | 8.6633 | 355.1943 | 14 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 11.7599 | 352.7962 | 13 |
| 15 | draft1/Logits/MatMulV3 | 1.0000 | 280.6502 | 280.6502 | 16 |
| 16 | draft2/Logits/MatMulV3 | 1.0000 | 280.6502 | 280.6502 | 15 |

T_stage = Top16 + Tail − O + G = 15934.3625 + 8166.7505 − 60.8700 + 104.7451 = **24144.9881 µs**。W=24101.1130，U=24040.2430。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router/MoeGatingTopK | 40.0000 | 6.9591 | 278.3633 | 18 |
| 18 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 6.7227 | 268.9079 | 17 |
| 19 | verify/QSA.rotation/Cast | 80.0000 | 3.1297 | 250.3722 | 20 |
| 20 | verify/GDN.projection/MatMulV3 | 60.0000 | 4.0680 | 244.0817 | 19 |
| 21 | verify/Shared.quant/DynamicMxQuant | 39.8750 | 5.9764 | 238.3101 | 23 |
| 22 | verify/Routed.activation/SwiGlu | 40.0000 | 5.8049 | 232.1952 | 21 |
| 23 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 5.5501 | 222.0042 | 22 |
| 24 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 7.0477 | 211.4304 | 26 |
| 25 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.2507 | 210.0283 | 27 |
| 26 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 20.9486 | 209.4855 | 24 |
| 27 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 6.8810 | 206.4313 | 25 |
| 28 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.0846 | 203.3834 | 29 |
| 29 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 9.0057 | 180.1136 | 28 |
| 30 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 4.3788 | 175.1504 | 31 |
| 31 | verify/HC/MatMulV3.272 | 80.0000 | 2.0849 | 166.7910 | 30 |
| 32 | verify/QSA.projection.quant/DynamicMxQuant | 30.1250 | 5.4640 | 164.6019 | 34 |
| 33 | verify/HC/MatMulV3.8192 | 81.0000 | 1.9897 | 161.1692 | 33 |
| 34 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.3122 | 159.3653 | 35 |
| 35 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 4.9422 | 148.2652 | 36 |
| 36 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 14.8024 | 148.0244 | 32 |
| 37 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 4.4508 | 133.5236 | 37 |
| 38 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 13.1932 | 131.9323 | 38 |
| 39 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 115.0904 | 115.0904 | 39 |
| 40 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 11.4245 | 114.2445 | 40 |
| 41 | verify/PD/HixlBatchGet | 0.7500 | 109.1718 | 81.8789 | 129 |
| 42 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 77.5830 | 77.5830 | 42 |
| 43 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 76.7240 | 76.7240 | 43 |
| 44 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 76.0204 | 76.0204 | 41 |
| 45 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 69.1130 | 69.1130 | 48 |
| 46 | commit/GDN.state/compact_dma_kernel | 3.0000 | 22.9897 | 68.9691 | 44 |
| 47 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 6.8877 | 68.8769 | 45 |
| 48 | verify/Sampling/_resample_kernel | 1.0000 | 67.4553 | 67.4553 | 46 |
| 49 | verify/Aux/Cast | 45.0000 | 1.4630 | 65.8368 | 47 |
| 50 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 65.1351 | 65.1351 | 51 |
| 51 | verify/Router.cast/Cast | 40.0000 | 1.5675 | 62.7015 | 49 |
| 52 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 62.6674 | 62.6674 | 52 |
| 53 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 62.1875 | 62.1875 | 50 |
| 54 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.0484 | 60.4836 | 53 |
| 55 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.6724 | 56.7236 | 54 |
| 56 | verify/QSA.gate/Sigmoid | 10.0000 | 5.3258 | 53.2582 | 56 |
| 57 | verify/Aux/Sub | 30.0000 | 1.7424 | 52.2717 | 55 |
| 58 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 5.1382 | 51.3819 | 57 |
| 59 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 48.8836 | 48.8836 | 58 |
| 60 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 4.7827 | 47.8265 | 59 |
| 61 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 46.4111 | 46.4111 | 60 |
| 62 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 43.3312 | 43.3312 | 62 |
| 63 | verify/QSA.rotation/TensorMove | 10.0000 | 4.2446 | 42.4460 | 61 |
| 64 | verify/PLE/_lookup_quantized | 1.0000 | 41.0215 | 41.0215 | 64 |
| 65 | draft2/Aux/SearchSorted | 1.0000 | 40.9092 | 40.9092 | 66 |
| 66 | verify/QSA.gate/Mul | 10.0000 | 4.0133 | 40.1328 | 67 |
| 67 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 39.9422 | 39.9422 | 68 |
| 68 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 0.9800 | 39.1996 | 65 |
| 69 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 38.7458 | 38.7458 | 70 |
| 70 | verify/Aux/SearchSorted | 1.0000 | 38.5418 | 38.5418 | 69 |
| 71 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 38.4161 | 38.4161 | 63 |
| 72 | draft2/Aux/Mul | 10.0000 | 3.3453 | 33.4533 | 78 |
| 73 | draft2/Aux/Cast | 27.0000 | 1.2310 | 33.2360 | 73 |
| 74 | draft1/Aux/TensorMove | 5.0000 | 6.4980 | 32.4899 | 74 |
| 75 | draft1/Aux/Mul | 8.0000 | 3.9961 | 31.9691 | 76 |
| 76 | verify/Aux/Minimum | 15.0000 | 2.1097 | 31.6452 | 72 |
| 77 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 14.4663 | 28.9326 | 75 |
| 78 | verify/Aux/GatherV2 | 13.0000 | 2.2158 | 28.8060 | 77 |
| 79 | draft2/Aux/Add | 16.0000 | 1.7651 | 28.2422 | 81 |
| 80 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 8.8556 | 26.5668 | 82 |
| 81 | verify/Aux/ClipByValueV2 | 14.0000 | 1.8386 | 25.7402 | 83 |
| 82 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 25.5079 | 25.5079 | 84 |
| 83 | verify/Aux/Fill | 17.0000 | 1.4498 | 24.6462 | 71 |
| 84 | draft2/Aux/TensorMove | 3.0000 | 7.8785 | 23.6354 | 85 |
| 85 | verify/Aux/Index | 7.0000 | 3.3298 | 23.3089 | 89 |
| 86 | verify/PLE/_ple_gate_kernel | 1.0000 | 22.9266 | 22.9266 | 86 |
| 87 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 22.5097 | 22.5097 | 98 |
| 88 | verify/Router/MatMulV3 | 40.0000 | 0.5435 | 21.7382 | 93 |
| 89 | draft1/QSA.projection/MatMulV3 | 3.0000 | 7.2041 | 21.6122 | 90 |
| 90 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 21.5644 | 21.5644 | 96 |
| 91 | draft1/Aux/Add | 8.0000 | 2.6794 | 21.4356 | 99 |
| 92 | verify/Aux/Add | 12.1250 | 1.7574 | 21.3089 | 92 |
| 93 | draft2/Aux/RmsNorm | 4.0000 | 5.3158 | 21.2633 | 107 |
| 94 | draft1/Aux/NotEqual | 1.0000 | 21.2561 | 21.2561 | 94 |
| 95 | draft1/Sampling/MaskedFill | 1.0000 | 21.2561 | 21.2561 | 95 |
| 96 | draft2/Aux/NotEqual | 1.0000 | 21.2561 | 21.2561 | 87 |
| 97 | draft2/Sampling/MaskedFill | 1.0000 | 21.2561 | 21.2561 | 88 |
| 98 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 21.1356 | 21.1356 | 91 |
| 99 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.5267 | 21.0698 | 97 |
| 100 | draft1/Aux/RmsNorm | 4.0000 | 5.1600 | 20.6400 | 103 |
| 101 | draft1/Aux/Index | 4.0000 | 5.0391 | 20.1563 | 104 |
| 102 | verify/PLE/MatMulV3 | 1.0000 | 19.6225 | 19.6225 | 100 |
| 103 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 9.4615 | 18.9230 | 101 |
| 104 | draft1/Sampling/ArgMaxV2 | 1.0000 | 18.7726 | 18.7726 | 80 |
| 105 | draft2/Sampling/ArgMaxV2 | 1.0000 | 18.5531 | 18.5531 | 79 |
| 106 | draft2/Aux/Sub | 12.0000 | 1.5434 | 18.5209 | 102 |
| 107 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.1453 | 18.4359 | 106 |
| 108 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.0562 | 18.1686 | 109 |
| 109 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.8751 | 17.6253 | 112 |
| 110 | draft2/Aux/GatherV2 | 10.0000 | 1.7615 | 17.6155 | 105 |
| 111 | draft2/Aux/Fill | 13.0000 | 1.3473 | 17.5143 | 108 |
| 112 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 8.2244 | 16.4488 | 110 |
| 113 | draft1/Aux/ConcatD | 4.0000 | 4.0055 | 16.0219 | 117 |
| 114 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.5861 | 15.8614 | 111 |
| 115 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 15.6462 | 15.6462 | 113 |
| 116 | verify/Aux/FloorDiv | 9.0000 | 1.6420 | 14.7776 | 115 |
| 117 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 14.5044 | 14.5044 | 119 |
| 118 | draft2/Aux/Index | 5.0000 | 2.8364 | 14.1820 | 120 |
| 119 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 7.0049 | 14.0097 | 116 |
| 120 | draft2/Aux/ConcatD | 4.0000 | 3.4656 | 13.8624 | 122 |
| 121 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.6790 | 13.6790 | 121 |
| 122 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 4.4508 | 13.3524 | 118 |
| 123 | verify/Aux/SelectV2 | 8.0000 | 1.6377 | 13.1016 | 123 |
| 124 | verify/Aux/BroadcastTo | 5.0000 | 2.5390 | 12.6952 | 114 |
| 125 | draft2/Aux/FloorDiv | 8.0000 | 1.5810 | 12.6483 | 124 |
| 126 | draft2/Aux/LogicalAnd | 10.0000 | 1.2514 | 12.5143 | 134 |
| 127 | verify/Aux/GreaterEqual | 9.0000 | 1.3886 | 12.4970 | 126 |
| 128 | draft1/Aux/Slice | 3.0000 | 4.1399 | 12.4196 | 133 |
| 129 | draft2/Aux/Slice | 3.0000 | 4.0865 | 12.2594 | 142 |
| 130 | verify/Aux/Range | 7.1250 | 1.7146 | 12.2167 | 125 |
| 131 | verify/Aux/LogicalAnd | 10.0000 | 1.1912 | 11.9115 | 130 |
| 132 | draft2/Aux/SelectV2 | 7.0000 | 1.6849 | 11.7943 | 136 |
| 133 | verify/Aux/Slice | 4.0000 | 2.9267 | 11.7067 | 131 |
| 134 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 5.8391 | 11.6783 | 127 |
| 135 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7178 | 11.4355 | 138 |
| 136 | verify/Aux/TensorMove | 3.0000 | 3.8116 | 11.4348 | 137 |
| 137 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 11.3975 | 11.3975 | 135 |
| 138 | draft2/Aux/GreaterEqual | 8.0000 | 1.4149 | 11.3191 | 141 |
| 139 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 11.2502 | 11.2502 | 140 |
| 140 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 11.0498 | 11.0498 | 139 |
| 141 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.2316 | 10.4633 | 146 |
| 142 | draft2/Aux/Less | 6.0000 | 1.7430 | 10.4580 | 144 |
| 143 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 10.4504 | 10.4504 | 132 |
| 144 | verify/Aux/Less | 6.0000 | 1.7029 | 10.2175 | 145 |
| 145 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.9490 | 9.8980 | 147 |
| 146 | draft2/Aux/AxpyV2 | 2.0000 | 4.8993 | 9.7986 | 149 |
| 147 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 9.4842 | 9.4842 | 143 |
| 148 | verify/Aux/AxpyV2 | 2.0000 | 4.7176 | 9.4352 | 152 |
| 149 | verify/Sampling/_post_update_kernel | 1.0000 | 9.3305 | 9.3305 | 148 |
| 150 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 9.2471 | 9.2471 | 151 |
| 151 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 9.2370 | 9.2370 | 153 |
| 152 | draft2/QSA.projection/MatMulV3 | 3.0000 | 3.0094 | 9.0281 | 150 |
| 153 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.2116 | 8.4627 | 155 |
| 154 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 2.8115 | 8.4345 | 157 |
| 155 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 8.3246 | 8.3246 | 156 |
| 156 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.7696 | 7.7696 | 160 |
| 157 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.7686 | 7.7686 | 162 |
| 158 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 3.8557 | 7.7114 | 161 |
| 159 | draft1/Aux/Sub | 3.0000 | 2.4360 | 7.3079 | 158 |
| 160 | draft1/Router/MoeGatingTopK | 1.0000 | 7.1171 | 7.1171 | 169 |
| 161 | draft1/Aux/Cast | 4.0000 | 1.7646 | 7.0586 | 166 |
| 162 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 7.0476 | 7.0476 | 168 |
| 163 | draft2/Aux/Range | 4.0000 | 1.7614 | 7.0456 | 164 |
| 164 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 7.0232 | 7.0232 | 165 |
| 165 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.6519 | 6.6519 | 163 |
| 166 | draft2/Router/MoeGatingTopK | 1.0000 | 6.4674 | 6.4674 | 187 |
| 167 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 6.3054 | 6.3054 | 167 |
| 168 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 6.0196 | 6.0196 | 176 |
| 169 | draft1/HC/MatMulV3.8192 | 3.0000 | 1.9897 | 5.9692 | 170 |
| 170 | draft1/Routed.activation/SwiGlu | 1.0000 | 5.9418 | 5.9418 | 172 |
| 171 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.8644 | 5.8644 | 179 |
| 172 | draft1/Aux/GatherV2 | 1.0000 | 5.7744 | 5.7744 | 186 |
| 173 | draft2/Aux/ViewCopy | 2.0000 | 2.8527 | 5.7054 | 184 |
| 174 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.6930 | 5.6930 | 183 |
| 175 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.6457 | 5.6457 | 177 |
| 176 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.6290 | 5.6290 | 174 |
| 177 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 5.6271 | 5.6271 | 175 |
| 178 | verify/Aux/ViewCopy | 2.0000 | 2.8038 | 5.6076 | 182 |
| 179 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 1.8608 | 5.5825 | 171 |
| 180 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.5607 | 5.5607 | 180 |
| 181 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.5517 | 5.5517 | 178 |
| 182 | verify/Aux/Mul | 3.1250 | 1.7637 | 5.5116 | 173 |
| 183 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.4160 | 5.4160 | 188 |
| 184 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.4009 | 5.4009 | 191 |
| 185 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.3846 | 5.3846 | 198 |
| 186 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.3511 | 5.3511 | 181 |
| 187 | verify/Aux/FloorMod | 3.0000 | 1.7782 | 5.3347 | 185 |
| 188 | draft1/QSA.gate/Sigmoid | 1.0000 | 5.3144 | 5.3144 | 190 |
| 189 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.2971 | 5.2971 | 199 |
| 190 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.2466 | 5.2466 | 192 |
| 191 | verify/Aux/Tile | 1.0000 | 5.2407 | 5.2407 | 196 |
| 192 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.2354 | 5.2354 | 205 |
| 193 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.1796 | 5.1796 | 193 |
| 194 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.1743 | 5.1743 | 197 |
| 195 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.1348 | 5.1348 | 200 |
| 196 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.1029 | 5.1029 | 195 |
| 197 | draft1/Aux/Fill | 3.0000 | 1.6979 | 5.0937 | 189 |
| 198 | verify/Aux/ZerosLike | 1.0000 | 4.9845 | 4.9845 | 154 |
| 199 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.9834 | 4.9834 | 221 |
| 200 | verify/Aux/Greater | 2.0000 | 2.4268 | 4.8535 | 201 |
| 201 | draft2/Aux/Greater | 2.0000 | 2.4234 | 4.8469 | 202 |
| 202 | draft2/Aux/FloorMod | 3.0000 | 1.6109 | 4.8327 | 194 |
| 203 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.8297 | 4.8297 | 203 |
| 204 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.7218 | 4.7218 | 204 |
| 205 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.7089 | 4.7089 | 213 |
| 206 | verify/HC/_hc_silu_kernel | 1.0000 | 4.5276 | 4.5276 | 209 |
| 207 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.5167 | 4.5167 | 207 |
| 208 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.5025 | 4.5025 | 206 |
| 209 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 4.4697 | 4.4697 | 212 |
| 210 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.4696 | 4.4696 | 208 |
| 211 | verify/Aux/_zero_kv_blocks_kernel | 0.3750 | 11.6880 | 4.3830 | 159 |
| 212 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 4.3781 | 4.3781 | 210 |
| 213 | draft2/Routed.activation/SwiGlu | 1.0000 | 4.3634 | 4.3634 | 216 |
| 214 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.3042 | 4.3042 | 214 |
| 215 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.4112 | 4.2337 | 215 |
| 216 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.2019 | 4.2019 | 220 |
| 217 | draft1/HC/MatMulV3.272 | 2.0000 | 2.0849 | 4.1698 | 211 |
| 218 | verify/Aux/ReduceSum | 1.0000 | 4.1296 | 4.1296 | 224 |
| 219 | draft1/Aux/ViewCopy | 1.0000 | 4.1050 | 4.1050 | 225 |
| 220 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 4.0587 | 4.0587 | 217 |
| 221 | draft1/QSA.gate/Mul | 1.0000 | 3.9822 | 3.9822 | 219 |
| 222 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 3.9233 | 3.9233 | 218 |
| 223 | draft2/QSA.rotation/TensorMove | 1.0000 | 3.9175 | 3.9175 | 223 |
| 224 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 3.9165 | 3.9165 | 226 |
| 225 | verify/Aux/Transpose | 1.0000 | 3.8454 | 3.8454 | 222 |
| 226 | draft2/Aux/Minimum | 2.0000 | 1.7598 | 3.5197 | 227 |
| 227 | draft2/Aux/IndexPutV2 | 1.0000 | 3.4678 | 3.4678 | 228 |
| 228 | draft2/QSA.gate/Mul | 1.0000 | 3.1637 | 3.1637 | 229 |
| 229 | draft2/HC/MatMulV3.272 | 2.0000 | 1.4819 | 2.9638 | 230 |
| 230 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 1.3750 | 2.0405 | 2.8056 | 128 |
| 231 | verify/Aux/NotEqual | 1.0000 | 2.7725 | 2.7725 | 231 |
| 232 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6255 | 2.6255 | 232 |
| 233 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5164 | 2.5164 | 233 |
| 234 | verify/Aux/MaskedFill | 1.0000 | 2.3773 | 2.3773 | 235 |
| 235 | draft2/Aux/MaskedFill | 1.0000 | 2.2980 | 2.2980 | 234 |
| 236 | draft2/Aux/Cumsum | 1.0000 | 2.2882 | 2.2882 | 241 |
| 237 | verify/Aux/Equal | 1.0000 | 2.2245 | 2.2245 | 239 |
| 238 | draft2/Aux/Equal | 1.0000 | 2.1995 | 2.1995 | 237 |
| 239 | draft1/Aux/BroadcastTo | 1.0000 | 2.1686 | 2.1686 | 238 |
| 240 | verify/Aux/Cumsum | 1.0000 | 2.1595 | 2.1595 | 236 |
| 241 | draft1/Aux/Minimum | 1.0000 | 2.0902 | 2.0902 | 240 |
| 242 | draft2/Router.cast/Cast | 1.0000 | 1.8863 | 1.8863 | 243 |
| 243 | draft1/Router.cast/Cast | 1.0000 | 1.8208 | 1.8208 | 242 |
| 244 | draft2/Aux/BroadcastTo | 1.0000 | 1.7166 | 1.7166 | 244 |
| 245 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.9800 | 0.9800 | 246 |
| 246 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.6497 | 0.6497 | 247 |
| 247 | draft1/Router/MatMulV3 | 1.0000 | 0.5435 | 0.5435 | 248 |
| 248 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.5267 | 0.5267 | 249 |
| 249 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.3684 | 0.3684 | 251 |
| 250 | draft2/Router/MatMulV3 | 1.0000 | 0.3681 | 0.3681 | 250 |
| 251 | verify/Aux/_apply_write_kernel | 0.1250 | 2.7213 | 0.3402 | 245 |
| 252 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.2116 | 0.2116 | 252 |
| 253 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.0713 | 0.0713 | 254 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
