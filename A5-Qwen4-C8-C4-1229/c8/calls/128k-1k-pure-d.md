# c8/128k-1k-pure-d · D 整步（service step）· verify + draft1 + draft2 + 异步提交

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 3。KV 容量 4679417 token，采样峰值 99.7119%。P 命中采样 99.61%，正式全程 99.6101%。
评分窗口 stable，计入 138 条。D 客户端 actual 46.0，MTP 全程代理 77.3054%。总窗 TPS 2962.9864。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 0 | 46 | 184 | 35/9 | 99.63 | 3467.9 | 10.2 | 3818.7773 | 0 | 实测 |
| Braw | 0.0000 | 46 | 184 | 30.6821/11 | 98.8978 | 37160.8597 | 120.4438 | 372.7169 | -90.2399 | SLO |
| Bcal | 0.0000 | 46 | 184 | 31.2658/11 | 98.8978 | 3931.6928 | 12.4942 | 3544.5746 | -7.1804 | 条件可行 |
| V1.5 | 0.0000 | 46 | 184 | 31.2741/11 | 98.8978 | 3773.0839 | 12.0553 | 3666.4699 | -3.9884 | 条件可行 |
| F0-limit | 0.0000 | 46 | 184 | 31.3798/11 | 98.8978 | 2952.2222 | 9.3485 | 4748.5738 | 24.3480 | 条件可行 |
| F3 | 0.0000 | 30 | 120 | 29.4922/0 | 84.7695 | 19.2490 | 7.5401 | 5778.2523 | 51.3116 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 105 | 36 | 35 | 13 | 0.1940 | 0 |
| 105 | 36 | 33 | 23 | 0.3433 | 1 |
| 96 | 32 | 32 | 9 | 0.1343 | 4 |
| 105 | 36 | 34 | 17 | 0.2537 | 6 |
| 96 | 32 | 31 | 4 | 0.0597 | 12 |
| 90 | 32 | 30 | 1 | 0.0149 | 34 |

| 档 | 评分 N | Stable 秒 | Total 秒 | Stable TPS | Total TPS |
|---|---|---|---|---|---|
| B0 | 138 | 37.0045 | 63.5899 | 3818.7773 | 2962.9864 |
| Braw | 137.0000 | 376.3866 | 738.8824 | 372.7169 | 255.0014 |
| Bcal | 137.0000 | 39.5780 | 75.3857 | 3544.5746 | 2499.3591 |
| V1.5 | 136.6667 | 38.1690 | 72.6901 | 3666.4699 | 2592.0438 |
| F0-limit | 138.0000 | 29.7588 | 56.2417 | 4748.5738 | 3350.1135 |
| F3 | 90.0000 | 15.9497 | 31.3664 | 5778.2523 | 3917.5752 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 105 / 36 / 35</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 334.9150 | 3349.1500 |
| 2 | verify/Routed.GMM1/GroupedMatmul | 40 | 76.5080 | 3060.3190 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 78.5149 | 2355.4460 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40 | 50.8224 | 2032.8980 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 176.2809 | 1762.8090 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 306.9217 | 920.7650 |
| 7 | verify/HC/MatMulV3.272 | 80 | 10.5549 | 844.3910 |
| 8 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 10.0802 | 796.3350 |
| 9 | verify/Router/MoeInitRoutingV3 | 40 | 19.6925 | 787.6980 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 10.6856 | 641.1360 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81 | 6.6180 | 536.0600 |
| 12 | verify/GDN/CausalConv1d | 30 | 16.3211 | 489.6320 |
| 13 | verify/HC/MatMulV3.8192 | 81 | 5.9289 | 480.2400 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 13.5792 | 407.3760 |
| 15 | verify/HC/_hc_down_silu_inject_kernel | 80 | 4.7677 | 381.4180 |
| 16 | verify/Logits/MatMulV3 | 1 | 343.6770 | 343.6770 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 340.6970 | 340.6970 |
| 18 | draft2/Logits/MatMulV3 | 1 | 292.0190 | 292.0190 |
| 19 | draft1/Logits/MatMulV3 | 1 | 291.1930 | 291.1930 |
| 20 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.2237 | 288.9460 |
| 21 | verify/Routed.activation/SwigluGroupQuant | 40 | 6.7160 | 268.6410 |
| 22 | verify/Router/MoeGatingTopK | 40 | 6.5468 | 261.8730 |
| 23 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 5.9405 | 237.6220 |
| 24 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 11.6869 | 233.7380 |
| 25 | verify/Shared.quant/DynamicMxQuant | 40 | 5.2431 | 209.7250 |
| 26 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 203.0150 | 203.0150 |
| 27 | verify/Router/MatMulV3 | 40 | 4.9800 | 199.2000 |
| 28 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 4.9110 | 196.4410 |
| 29 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 191.9920 | 191.9920 |
| 30 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.4646 | 178.5830 |
| 31 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 5.8746 | 176.2380 |
| 32 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.3457 | 173.8300 |
| 33 | draft2/QSA/GenericBlockSparseAttention | 1 | 167.6720 | 167.6720 |
| 34 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 5.2827 | 158.4820 |
| 35 | verify/GDN.verify_init/ZerosLike | 30 | 5.0174 | 150.5210 |
| 36 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 143.1970 | 143.1970 |
| 37 | verify/Shared.gate/MatMulV3 | 40 | 3.4890 | 139.5610 |
| 38 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 13.8865 | 138.8650 |
| 39 | verify/Aux/SearchSorted | 2 | 68.7295 | 137.4590 |
| 40 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 4.4992 | 134.9750 |
| 41 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 11.9595 | 119.5950 |
| 42 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 11.4372 | 114.3720 |
| 43 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.3830 | 107.6600 |
| 44 | draft1/Routed.GMM1/GroupedMatmul | 1 | 83.6900 | 83.6900 |
| 45 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 78.3940 | 78.3940 |
| 46 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 74.3630 | 74.3630 |
| 47 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 72.9200 | 72.9200 |
| 48 | verify/Router.cast/Cast | 40 | 1.7724 | 70.8940 |
| 49 | draft2/Aux/SearchSorted | 1 | 70.7030 | 70.7030 |
| 50 | verify/Aux/Cast | 49 | 1.4292 | 70.0310 |
| 51 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 62.5990 | 62.5990 |
| 52 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 6.1466 | 61.4660 |
| 53 | draft2/Routed.GMM1/GroupedMatmul | 1 | 61.2500 | 61.2500 |
| 54 | verify/Aux/DynamicMxQuant | 10 | 5.8549 | 58.5490 |
| 55 | verify/Sampling/_resample_kernel | 1 | 55.2050 | 55.2050 |
| 56 | draft1/Routed.GMM2/GroupedMatmul | 1 | 54.6800 | 54.6800 |
| 57 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 5.4678 | 54.6780 |
| 58 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 5.0851 | 50.8510 |
| 59 | verify/Aux/AscendQuantV2 | 10 | 4.8984 | 48.9840 |
| 60 | verify/QSA.query.quant/DynamicMxQuant | 10 | 4.7863 | 47.8630 |
| 61 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 45.9220 | 45.9220 |
| 62 | commit/GDN.state/compact_dma_kernel | 3 | 14.6613 | 43.9840 |
| 63 | draft2/Routed.GMM2/GroupedMatmul | 1 | 43.2660 | 43.2660 |
| 64 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 4.2121 | 42.1210 |
| 65 | verify/QSA.rotation/TensorMove | 10 | 4.1150 | 41.1500 |
| 66 | verify/Aux/GatherV2 | 17 | 2.4106 | 40.9810 |
| 67 | verify/Aux/ClipByValueV2 | 22 | 1.8338 | 40.3430 |
| 68 | verify/Aux/Sub | 27 | 1.4897 | 40.2210 |
| 69 | verify/PLE/_ple_conv_spec_kernel | 1 | 38.4560 | 38.4560 |
| 70 | verify/Aux/Fill | 24 | 1.5330 | 36.7910 |
| 71 | draft2/Aux/Cast | 27 | 1.3015 | 35.1410 |
| 72 | draft1/QSA.projection/MatMulV3 | 3 | 11.4097 | 34.2290 |
| 73 | verify/Aux/Index | 9 | 3.6421 | 32.7790 |
| 74 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 32.6920 | 32.6920 |
| 75 | draft2/Aux/Mul | 10 | 3.1605 | 31.6050 |
| 76 | draft1/Aux/Mul | 8 | 3.8727 | 30.9820 |
| 77 | verify/Aux/FloorDiv | 16 | 1.9029 | 30.4460 |
| 78 | draft2/Aux/Add | 16 | 1.8201 | 29.1210 |
| 79 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 9.4693 | 28.4080 |
| 80 | verify/Aux/Add | 16 | 1.7185 | 27.4960 |
| 81 | draft2/QSA.projection/MatMulV3 | 3 | 9.0043 | 27.0130 |
| 82 | verify/PLE/_lookup_quantized | 1 | 26.2800 | 26.2800 |
| 83 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.1617 | 24.4850 |
| 84 | verify/PLE/MatMulV3 | 1 | 23.5830 | 23.5830 |
| 85 | draft1/Aux/TensorMove | 5 | 4.6340 | 23.1700 |
| 86 | verify/Aux/SelectV2 | 13 | 1.7078 | 22.2020 |
| 87 | draft1/Aux/Add | 8 | 2.6967 | 21.5740 |
| 88 | draft1/Router/MoeInitRoutingV3 | 1 | 21.4290 | 21.4290 |
| 89 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 10.6905 | 21.3810 |
| 90 | draft1/HC/MatMulV3.272 | 2 | 10.6685 | 21.3370 |
| 91 | draft2/Aux/RmsNorm | 4 | 5.1147 | 20.4590 |
| 92 | draft2/Aux/Sub | 12 | 1.6837 | 20.2050 |
| 93 | draft1/HC/_hc_gate_mix_kernel | 3 | 6.6497 | 19.9490 |
| 94 | verify/Aux/LogicalAnd | 15 | 1.3055 | 19.5820 |
| 95 | draft2/HC/MatMulV3.272 | 2 | 9.4420 | 18.8840 |
| 96 | draft2/Aux/GatherV2 | 10 | 1.8852 | 18.8520 |
| 97 | verify/Aux/GreaterEqual | 13 | 1.4484 | 18.8290 |
| 98 | draft2/Router/MoeInitRoutingV3 | 1 | 18.7290 | 18.7290 |
| 99 | draft1/Aux/RmsNorm | 4 | 4.6662 | 18.6650 |
| 100 | draft1/HC/MatMulV3.8192 | 3 | 6.1987 | 18.5960 |
| 101 | draft2/Aux/Fill | 13 | 1.3835 | 17.9850 |
| 102 | draft2/Aux/Index | 5 | 3.4362 | 17.1810 |
| 103 | draft1/Aux/Index | 4 | 4.2817 | 17.1270 |
| 104 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 5.5857 | 16.7570 |
| 105 | verify/Aux/Less | 10 | 1.6435 | 16.4350 |
| 106 | draft2/HC/_hc_gate_mix_kernel | 3 | 5.4147 | 16.2440 |
| 107 | verify/Aux/Range | 9 | 1.7756 | 15.9800 |
| 108 | draft2/Aux/ClipByValueV2 | 10 | 1.5883 | 15.8830 |
| 109 | draft1/Sampling/ArgMaxV2 | 1 | 15.5080 | 15.5080 |
| 110 | draft2/HC/MatMulV3.8192 | 3 | 5.1287 | 15.3860 |
| 111 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.0920 | 15.2760 |
| 112 | draft2/Sampling/ArgMaxV2 | 1 | 15.1740 | 15.1740 |
| 113 | verify/PLE/_ple_gate_kernel | 1 | 14.9900 | 14.9900 |
| 114 | draft1/Aux/Slice | 4 | 3.7008 | 14.8030 |
| 115 | draft2/Aux/FloorDiv | 8 | 1.8233 | 14.5860 |
| 116 | draft1/Aux/ConcatD | 4 | 3.5373 | 14.1490 |
| 117 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 7.0085 | 14.0170 |
| 118 | verify/Aux/AxpyV2 | 3 | 4.5567 | 13.6700 |
| 119 | draft2/Aux/Slice | 4 | 3.3405 | 13.3620 |
| 120 | draft2/Aux/LogicalAnd | 10 | 1.3076 | 13.0760 |
| 121 | verify/Aux/FloorMod | 6 | 2.1770 | 13.0620 |
| 122 | verify/Aux/BroadcastTo | 5 | 2.5904 | 12.9520 |
| 123 | draft2/Aux/SelectV2 | 7 | 1.8434 | 12.9040 |
| 124 | draft2/Aux/ConcatD | 4 | 3.1932 | 12.7730 |
| 125 | verify/Aux/_token_request_mapping_kernel | 3 | 4.2137 | 12.6410 |
| 126 | verify/Aux/Minimum | 6 | 2.0667 | 12.4000 |
| 127 | draft2/HC/_hc_combine_norm_kernel | 2 | 6.0880 | 12.1760 |
| 128 | draft2/Aux/GreaterEqual | 8 | 1.4692 | 11.7540 |
| 129 | verify/Aux/Slice | 4 | 2.8720 | 11.4880 |
| 130 | draft1/Aux/NotEqual | 1 | 11.4740 | 11.4740 |
| 131 | draft2/Aux/NotEqual | 1 | 11.3700 | 11.3700 |
| 132 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.1680 | 11.1680 |
| 133 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 10.9810 | 10.9810 |
| 134 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 10.9150 | 10.9150 |
| 135 | verify/Sampling/_categorical_finalize_kernel | 1 | 10.9060 | 10.9060 |
| 136 | draft2/Aux/Less | 6 | 1.7520 | 10.5120 |
| 137 | verify/Aux/TensorMove | 3 | 3.4950 | 10.4850 |
| 138 | verify/Aux/ViewCopy | 4 | 2.5593 | 10.2370 |
| 139 | verify/Aux/_compute_slot_mappings_kernel | 1 | 10.0690 | 10.0690 |
| 140 | draft2/Aux/AxpyV2 | 2 | 4.9690 | 9.9380 |
| 141 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 4.9250 | 9.8500 |
| 142 | verify/QSA.projection/MatMulV3 | 1 | 9.4170 | 9.4170 |
| 143 | draft1/Sampling/MaskedFill | 1 | 9.0370 | 9.0370 |
| 144 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.4020 | 8.8040 |
| 145 | draft2/Sampling/MaskedFill | 1 | 8.7530 | 8.7530 |
| 146 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 8.6530 | 8.6530 |
| 147 | draft2/Aux/TensorMove | 1 | 8.6140 | 8.6140 |
| 148 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.3230 | 8.3230 |
| 149 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 4.1220 | 8.2440 |
| 150 | draft2/Aux/Range | 4 | 2.0495 | 8.1980 |
| 151 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 7.9540 | 7.9540 |
| 152 | verify/Sampling/_post_update_kernel | 1 | 7.8670 | 7.8670 |
| 153 | verify/Aux/_gather_block_tables_kernel | 1 | 7.3480 | 7.3480 |
| 154 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 7.2140 | 7.2140 |
| 155 | draft1/Router/MoeGatingTopK | 1 | 7.1480 | 7.1480 |
| 156 | verify/PLE/_ple_ngram_ids_kernel | 1 | 6.9400 | 6.9400 |
| 157 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 6.8630 | 6.8630 |
| 158 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 6.8570 | 6.8570 |
| 159 | verify/Aux/Mul | 4 | 1.7115 | 6.8460 |
| 160 | draft1/Routed.activation/SwigluGroupQuant | 1 | 6.7760 | 6.7760 |
| 161 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 6.6790 | 6.6790 |
| 162 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 6.1520 | 6.1520 |
| 163 | draft2/Aux/ViewCopy | 2 | 3.0445 | 6.0890 |
| 164 | verify/Aux/Greater | 3 | 2.0250 | 6.0750 |
| 165 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 6.0610 | 6.0610 |
| 166 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 6.0350 | 6.0350 |
| 167 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.9350 | 5.9350 |
| 168 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 5.8990 | 5.8990 |
| 169 | draft1/Aux/Cast | 3 | 1.9540 | 5.8620 |
| 170 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.8530 | 5.8530 |
| 171 | draft2/Routed.activation/SwigluGroupQuant | 1 | 5.8390 | 5.8390 |
| 172 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.7310 | 5.7310 |
| 173 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 5.6420 | 5.6420 |
| 174 | draft2/Aux/FloorMod | 3 | 1.8647 | 5.5940 |
| 175 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 5.5490 | 5.5490 |
| 176 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.2900 | 5.2900 |
| 177 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.7573 | 5.2720 |
| 178 | draft1/Aux/Sub | 2 | 2.6245 | 5.2490 |
| 179 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.2470 | 5.2470 |
| 180 | draft2/Aux/DynamicMxQuant | 1 | 5.2160 | 5.2160 |
| 181 | draft1/Aux/GatherV2 | 1 | 5.2110 | 5.2110 |
| 182 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.1580 | 5.1580 |
| 183 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 5.1520 | 5.1520 |
| 184 | draft2/Router/MoeGatingTopK | 1 | 5.1320 | 5.1320 |
| 185 | verify/Aux/Equal | 2 | 2.5530 | 5.1060 |
| 186 | verify/Aux/Tile | 1 | 5.0980 | 5.0980 |
| 187 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 5.0670 | 5.0670 |
| 188 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 5.0550 | 5.0550 |
| 189 | draft1/Aux/DynamicMxQuant | 1 | 5.0020 | 5.0020 |
| 190 | draft1/Router/MatMulV3 | 1 | 4.9830 | 4.9830 |
| 191 | draft1/Shared.quant/DynamicMxQuant | 1 | 4.9510 | 4.9510 |
| 192 | draft2/QSA.gate/Sigmoid | 1 | 4.8920 | 4.8920 |
| 193 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 4.8750 | 4.8750 |
| 194 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.8570 | 4.8570 |
| 195 | verify/Aux/Transpose | 1 | 4.7120 | 4.7120 |
| 196 | draft1/Aux/Fill | 3 | 1.5497 | 4.6490 |
| 197 | draft2/Aux/IndexPutV2 | 1 | 4.6360 | 4.6360 |
| 198 | draft1/Aux/AscendQuantV2 | 1 | 4.6290 | 4.6290 |
| 199 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.6240 | 4.6240 |
| 200 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.6130 | 4.6130 |
| 201 | draft2/Aux/Greater | 2 | 2.3030 | 4.6060 |
| 202 | draft2/Router/MatMulV3 | 1 | 4.5530 | 4.5530 |
| 203 | draft2/Aux/AscendQuantV2 | 1 | 4.5260 | 4.5260 |
| 204 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 4.4960 | 4.4960 |
| 205 | draft2/Shared.quant/DynamicMxQuant | 1 | 4.4670 | 4.4670 |
| 206 | verify/Aux/ZerosLike | 1 | 4.4010 | 4.4010 |
| 207 | draft1/QSA.gate/Sigmoid | 1 | 4.3780 | 4.3780 |
| 208 | verify/Aux/Cumsum | 2 | 2.1740 | 4.3480 |
| 209 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 4.3050 | 4.3050 |
| 210 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.2660 | 4.2660 |
| 211 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 4.2290 | 4.2290 |
| 212 | draft1/HC/_hc_silu_kernel | 1 | 4.1370 | 4.1370 |
| 213 | verify/Aux/ReduceSum | 1 | 4.1130 | 4.1130 |
| 214 | draft1/Aux/ViewCopy | 1 | 4.1080 | 4.1080 |
| 215 | verify/Aux/MaskedFill | 2 | 2.0360 | 4.0720 |
| 216 | draft1/QSA.rotation/TensorMove | 1 | 4.0670 | 4.0670 |
| 217 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 4.0250 | 4.0250 |
| 218 | verify/HC/_hc_silu_kernel | 1 | 4.0220 | 4.0220 |
| 219 | verify/Aux/_expand_idx_mapping_kernel | 1 | 3.9490 | 3.9490 |
| 220 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 3.9290 | 3.9290 |
| 221 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 3.8580 | 3.8580 |
| 222 | verify/Aux/_prepare_rope_positions_kernel | 1 | 3.8190 | 3.8190 |
| 223 | draft1/QSA.gate/Mul | 1 | 3.7570 | 3.7570 |
| 224 | draft1/Shared.gate/MatMulV3 | 1 | 3.7510 | 3.7510 |
| 225 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.6980 | 3.6980 |
| 226 | draft2/Shared.gate/MatMulV3 | 1 | 3.6560 | 3.6560 |
| 227 | draft2/QSA.gate/Mul | 1 | 3.5860 | 3.5860 |
| 228 | draft2/Shared.activation/SwigluGroupQuant | 1 | 3.5830 | 3.5830 |
| 229 | draft2/Aux/Minimum | 2 | 1.7175 | 3.4350 |
| 230 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.2650 | 3.2650 |
| 231 | verify/Aux/NotEqual | 1 | 3.0050 | 3.0050 |
| 232 | draft2/HC/_hc_silu_kernel | 1 | 2.9720 | 2.9720 |
| 233 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 2.8680 | 2.8680 |
| 234 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.7400 | 2.7400 |
| 235 | draft2/Aux/Equal | 1 | 2.6980 | 2.6980 |
| 236 | draft2/Aux/MaskedFill | 1 | 2.5100 | 2.5100 |
| 237 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.4890 | 2.4890 |
| 238 | draft2/Aux/Cumsum | 1 | 2.4320 | 2.4320 |
| 239 | draft1/Aux/BroadcastTo | 1 | 2.2650 | 2.2650 |
| 240 | draft2/Aux/BroadcastTo | 1 | 2.0590 | 2.0590 |
| 241 | draft2/Router.cast/Cast | 1 | 1.9420 | 1.9420 |
| 242 | draft1/Router.cast/Cast | 1 | 1.8670 | 1.8670 |

</details>

<details><summary>代表步 1 · T / T2 / 活跃 105 / 36 / 33</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 325.2311 | 3252.3110 |
| 2 | verify/Routed.GMM1/GroupedMatmul | 40 | 79.7059 | 3188.2370 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 76.2654 | 2287.9610 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40 | 52.7846 | 2111.3820 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 166.0995 | 1660.9950 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 292.9457 | 878.8370 |
| 7 | verify/HC/MatMulV3.272 | 80 | 10.5269 | 842.1530 |
| 8 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 10.1713 | 803.5320 |
| 9 | verify/Router/MoeInitRoutingV3 | 40 | 19.3455 | 773.8190 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 10.7301 | 643.8030 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81 | 6.5702 | 532.1900 |
| 12 | verify/HC/MatMulV3.8192 | 81 | 5.9197 | 479.4920 |
| 13 | verify/GDN/CausalConv1d | 30 | 15.9480 | 478.4390 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 13.6467 | 409.4020 |
| 15 | verify/HC/_hc_down_silu_inject_kernel | 80 | 4.6913 | 375.3040 |
| 16 | verify/Logits/MatMulV3 | 1 | 340.4130 | 340.4130 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 320.3250 | 320.3250 |
| 18 | draft1/Logits/MatMulV3 | 1 | 293.7480 | 293.7480 |
| 19 | draft2/Logits/MatMulV3 | 1 | 291.1070 | 291.1070 |
| 20 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.1827 | 287.3090 |
| 21 | verify/Router/MoeGatingTopK | 40 | 6.6273 | 265.0910 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40 | 6.5982 | 263.9280 |
| 23 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 5.9780 | 239.1210 |
| 24 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 11.6784 | 233.5690 |
| 25 | verify/Shared.quant/DynamicMxQuant | 40 | 5.2618 | 210.4710 |
| 26 | verify/Router/MatMulV3 | 40 | 5.0118 | 200.4710 |
| 27 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 4.9067 | 196.2690 |
| 28 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 194.2600 | 194.2600 |
| 29 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 180.7540 | 180.7540 |
| 30 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 5.9400 | 178.2000 |
| 31 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.4219 | 176.8780 |
| 32 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.3072 | 172.2880 |
| 33 | draft2/QSA/GenericBlockSparseAttention | 1 | 163.2620 | 163.2620 |
| 34 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 5.1627 | 154.8820 |
| 35 | verify/GDN.verify_init/ZerosLike | 30 | 5.0492 | 151.4750 |
| 36 | verify/Shared.gate/MatMulV3 | 40 | 3.5564 | 142.2570 |
| 37 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 13.4956 | 134.9560 |
| 38 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 4.4982 | 134.9450 |
| 39 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 12.1563 | 121.5630 |
| 40 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 11.4288 | 114.2880 |
| 41 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.1920 | 103.8390 |
| 42 | draft1/Routed.GMM1/GroupedMatmul | 1 | 85.2920 | 85.2920 |
| 43 | verify/Aux/Cast | 49 | 1.4333 | 70.2340 |
| 44 | verify/Router.cast/Cast | 40 | 1.7490 | 69.9590 |
| 45 | verify/Aux/SearchSorted | 2 | 32.0255 | 64.0510 |
| 46 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 63.3950 | 63.3950 |
| 47 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 6.1959 | 61.9590 |
| 48 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 58.9460 | 58.9460 |
| 49 | draft2/Routed.GMM1/GroupedMatmul | 1 | 58.4530 | 58.4530 |
| 50 | verify/Aux/DynamicMxQuant | 10 | 5.7088 | 57.0880 |
| 51 | draft1/Routed.GMM2/GroupedMatmul | 1 | 56.6250 | 56.6250 |
| 52 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 5.6469 | 56.4690 |
| 53 | verify/Sampling/_resample_kernel | 1 | 52.9590 | 52.9590 |
| 54 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 51.5680 | 51.5680 |
| 55 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 51.0470 | 51.0470 |
| 56 | verify/Aux/Fill | 37 | 1.3695 | 50.6710 |
| 57 | verify/Aux/AscendQuantV2 | 10 | 5.0566 | 50.5660 |
| 58 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 4.9185 | 49.1850 |
| 59 | verify/QSA.query.quant/DynamicMxQuant | 10 | 4.7685 | 47.6850 |
| 60 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 45.6550 | 45.6550 |
| 61 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 44.7040 | 44.7040 |
| 62 | draft2/Routed.GMM2/GroupedMatmul | 1 | 41.9660 | 41.9660 |
| 63 | commit/GDN.state/compact_dma_kernel | 3 | 13.8530 | 41.5590 |
| 64 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 4.1313 | 41.3130 |
| 65 | draft2/Aux/SearchSorted | 1 | 40.8040 | 40.8040 |
| 66 | verify/QSA.rotation/TensorMove | 10 | 4.0802 | 40.8020 |
| 67 | verify/Aux/ClipByValueV2 | 22 | 1.7373 | 38.2200 |
| 68 | verify/Aux/GatherV2 | 17 | 2.2444 | 38.1540 |
| 69 | verify/PLE/_ple_conv_spec_kernel | 1 | 37.7250 | 37.7250 |
| 70 | verify/Aux/Sub | 27 | 1.3553 | 36.5940 |
| 71 | draft2/Aux/Cast | 27 | 1.3110 | 35.3970 |
| 72 | draft1/QSA.projection/MatMulV3 | 3 | 11.5997 | 34.7990 |
| 73 | verify/Aux/Index | 9 | 3.7022 | 33.3200 |
| 74 | draft2/Aux/Mul | 10 | 3.1876 | 31.8760 |
| 75 | draft1/Aux/Mul | 8 | 3.8981 | 31.1850 |
| 76 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 31.0290 | 31.0290 |
| 77 | verify/Aux/FloorDiv | 16 | 1.8296 | 29.2740 |
| 78 | draft2/Aux/Add | 16 | 1.7821 | 28.5140 |
| 79 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 9.4577 | 28.3730 |
| 80 | draft2/QSA.projection/MatMulV3 | 3 | 8.9633 | 26.8900 |
| 81 | verify/Aux/Add | 16 | 1.6678 | 26.6840 |
| 82 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.4100 | 25.2300 |
| 83 | verify/PLE/_lookup_quantized | 1 | 24.3960 | 24.3960 |
| 84 | verify/PLE/MatMulV3 | 1 | 23.6300 | 23.6300 |
| 85 | draft1/Router/MoeInitRoutingV3 | 1 | 23.1040 | 23.1040 |
| 86 | draft1/Aux/TensorMove | 5 | 4.5468 | 22.7340 |
| 87 | draft1/HC/MatMulV3.272 | 2 | 11.2850 | 22.5700 |
| 88 | draft1/Aux/Add | 8 | 2.7018 | 21.6140 |
| 89 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 10.7475 | 21.4950 |
| 90 | verify/Aux/SelectV2 | 13 | 1.5886 | 20.6520 |
| 91 | draft2/Aux/RmsNorm | 4 | 5.1307 | 20.5230 |
| 92 | draft2/Aux/Sub | 12 | 1.6878 | 20.2540 |
| 93 | draft1/HC/_hc_gate_mix_kernel | 3 | 6.5573 | 19.6720 |
| 94 | draft2/HC/MatMulV3.272 | 2 | 9.4350 | 18.8700 |
| 95 | draft2/Aux/GatherV2 | 10 | 1.8868 | 18.8680 |
| 96 | draft1/HC/MatMulV3.8192 | 3 | 6.2353 | 18.7060 |
| 97 | draft1/Aux/RmsNorm | 4 | 4.6508 | 18.6030 |
| 98 | verify/Aux/LogicalAnd | 15 | 1.2306 | 18.4590 |
| 99 | verify/Aux/GreaterEqual | 13 | 1.4041 | 18.2530 |
| 100 | draft2/Router/MoeInitRoutingV3 | 1 | 18.2270 | 18.2270 |
| 101 | draft2/Aux/Fill | 13 | 1.3888 | 18.0540 |
| 102 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 5.8613 | 17.5840 |
| 103 | draft2/Aux/Index | 5 | 3.4798 | 17.3990 |
| 104 | draft1/Aux/Index | 4 | 4.3445 | 17.3780 |
| 105 | verify/Aux/BroadcastTo | 8 | 2.0863 | 16.6900 |
| 106 | verify/Aux/Minimum | 9 | 1.8338 | 16.5040 |
| 107 | draft2/HC/_hc_gate_mix_kernel | 3 | 5.4377 | 16.3130 |
| 108 | verify/Aux/Range | 9 | 1.7798 | 16.0180 |
| 109 | draft2/Aux/ClipByValueV2 | 10 | 1.5920 | 15.9200 |
| 110 | draft2/Sampling/ArgMaxV2 | 1 | 15.7600 | 15.7600 |
| 111 | verify/PLE/_ple_gate_kernel | 1 | 15.5340 | 15.5340 |
| 112 | verify/Aux/Less | 10 | 1.5407 | 15.4070 |
| 113 | draft1/Sampling/ArgMaxV2 | 1 | 15.1650 | 15.1650 |
| 114 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 4.9503 | 14.8510 |
| 115 | draft2/Aux/FloorDiv | 8 | 1.8555 | 14.8440 |
| 116 | draft2/HC/MatMulV3.8192 | 3 | 4.9440 | 14.8320 |
| 117 | draft1/Aux/Slice | 4 | 3.6353 | 14.5410 |
| 118 | draft1/Aux/ConcatD | 4 | 3.4983 | 13.9930 |
| 119 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 6.9685 | 13.9370 |
| 120 | draft2/Aux/Slice | 4 | 3.3462 | 13.3850 |
| 121 | verify/Aux/AxpyV2 | 3 | 4.4490 | 13.3470 |
| 122 | draft2/Aux/SelectV2 | 7 | 1.9059 | 13.3410 |
| 123 | draft2/Aux/LogicalAnd | 10 | 1.3318 | 13.3180 |
| 124 | draft2/Aux/ConcatD | 4 | 3.1965 | 12.7860 |
| 125 | verify/Aux/_token_request_mapping_kernel | 3 | 4.1777 | 12.5330 |
| 126 | draft2/HC/_hc_combine_norm_kernel | 2 | 6.2135 | 12.4270 |
| 127 | verify/Aux/FloorMod | 6 | 2.0445 | 12.2670 |
| 128 | draft2/Aux/NotEqual | 1 | 12.2000 | 12.2000 |
| 129 | draft1/Aux/NotEqual | 1 | 12.0470 | 12.0470 |
| 130 | verify/Aux/Slice | 4 | 2.9817 | 11.9270 |
| 131 | draft2/Aux/GreaterEqual | 8 | 1.4495 | 11.5960 |
| 132 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.5700 | 11.5700 |
| 133 | verify/Aux/TensorMove | 3 | 3.7790 | 11.3370 |
| 134 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 10.6550 | 10.6550 |
| 135 | draft2/Aux/Less | 6 | 1.7545 | 10.5270 |
| 136 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 5.2515 | 10.5030 |
| 137 | verify/Aux/ViewCopy | 4 | 2.5905 | 10.3620 |
| 138 | verify/Sampling/_categorical_finalize_kernel | 1 | 10.1750 | 10.1750 |
| 139 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 10.0460 | 10.0460 |
| 140 | draft2/Aux/AxpyV2 | 2 | 4.9670 | 9.9340 |
| 141 | verify/Aux/_compute_slot_mappings_kernel | 1 | 9.5180 | 9.5180 |
| 142 | verify/QSA.projection/MatMulV3 | 1 | 9.4620 | 9.4620 |
| 143 | verify/Aux/ZerosLike | 3 | 3.0760 | 9.2280 |
| 144 | draft1/Sampling/MaskedFill | 1 | 9.1590 | 9.1590 |
| 145 | draft2/Sampling/MaskedFill | 1 | 9.1060 | 9.1060 |
| 146 | draft2/Aux/TensorMove | 1 | 8.8800 | 8.8800 |
| 147 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.4340 | 8.8680 |
| 148 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 8.4660 | 8.4660 |
| 149 | draft2/Aux/Range | 4 | 2.0812 | 8.3250 |
| 150 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.0580 | 8.0580 |
| 151 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 4.0000 | 8.0000 |
| 152 | verify/Aux/_gather_block_tables_kernel | 1 | 7.9140 | 7.9140 |
| 153 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 7.6570 | 7.6570 |
| 154 | verify/Sampling/_post_update_kernel | 1 | 7.2790 | 7.2790 |
| 155 | verify/PLE/_ple_ngram_ids_kernel | 1 | 7.2050 | 7.2050 |
| 156 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 7.1070 | 7.1070 |
| 157 | verify/Aux/Mul | 4 | 1.7268 | 6.9070 |
| 158 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 6.8730 | 6.8730 |
| 159 | draft1/Routed.activation/SwigluGroupQuant | 1 | 6.8200 | 6.8200 |
| 160 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 6.6660 | 6.6660 |
| 161 | draft1/Router/MoeGatingTopK | 1 | 6.6560 | 6.6560 |
| 162 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 6.3610 | 6.3610 |
| 163 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 6.1100 | 6.1100 |
| 164 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 6.0070 | 6.0070 |
| 165 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.9670 | 5.9670 |
| 166 | draft2/Aux/ViewCopy | 2 | 2.9670 | 5.9340 |
| 167 | draft2/Routed.activation/SwigluGroupQuant | 1 | 5.9320 | 5.9320 |
| 168 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.9413 | 5.8240 |
| 169 | draft1/Aux/Cast | 3 | 1.9337 | 5.8010 |
| 170 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 5.7600 | 5.7600 |
| 171 | verify/Aux/Greater | 3 | 1.8987 | 5.6960 |
| 172 | draft1/Aux/Sub | 2 | 2.8470 | 5.6940 |
| 173 | draft1/Aux/GatherV2 | 1 | 5.6520 | 5.6520 |
| 174 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.5810 | 5.5810 |
| 175 | draft2/Aux/FloorMod | 3 | 1.8193 | 5.4580 |
| 176 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.4150 | 5.4150 |
| 177 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.3330 | 5.3330 |
| 178 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.2750 | 5.2750 |
| 179 | draft2/Router/MoeGatingTopK | 1 | 5.2250 | 5.2250 |
| 180 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 5.2150 | 5.2150 |
| 181 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 5.1920 | 5.1920 |
| 182 | draft2/Aux/DynamicMxQuant | 1 | 5.1740 | 5.1740 |
| 183 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.1090 | 5.1090 |
| 184 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 5.1080 | 5.1080 |
| 185 | draft1/QSA.gate/Sigmoid | 1 | 5.0800 | 5.0800 |
| 186 | draft1/Aux/DynamicMxQuant | 1 | 5.0010 | 5.0010 |
| 187 | draft1/Router/MatMulV3 | 1 | 4.9360 | 4.9360 |
| 188 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 4.9070 | 4.9070 |
| 189 | verify/Aux/Transpose | 1 | 4.8500 | 4.8500 |
| 190 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 4.8490 | 4.8490 |
| 191 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 4.8170 | 4.8170 |
| 192 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 4.7990 | 4.7990 |
| 193 | draft1/Aux/AscendQuantV2 | 1 | 4.7820 | 4.7820 |
| 194 | verify/Aux/Tile | 1 | 4.7610 | 4.7610 |
| 195 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.7220 | 4.7220 |
| 196 | draft2/Aux/AscendQuantV2 | 1 | 4.7040 | 4.7040 |
| 197 | draft2/QSA.gate/Sigmoid | 1 | 4.6530 | 4.6530 |
| 198 | draft2/Aux/Greater | 2 | 2.3050 | 4.6100 |
| 199 | draft1/Aux/Fill | 3 | 1.5343 | 4.6030 |
| 200 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.5500 | 4.5500 |
| 201 | draft2/Shared.quant/DynamicMxQuant | 1 | 4.5360 | 4.5360 |
| 202 | draft1/HC/_hc_silu_kernel | 1 | 4.4920 | 4.4920 |
| 203 | draft1/Shared.quant/DynamicMxQuant | 1 | 4.4350 | 4.4350 |
| 204 | draft2/Router/MatMulV3 | 1 | 4.4160 | 4.4160 |
| 205 | verify/Aux/Cumsum | 2 | 2.1740 | 4.3480 |
| 206 | verify/HC/_hc_silu_kernel | 1 | 4.3470 | 4.3470 |
| 207 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 4.3360 | 4.3360 |
| 208 | verify/Aux/Equal | 2 | 2.1440 | 4.2880 |
| 209 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.2300 | 4.2300 |
| 210 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 4.2120 | 4.2120 |
| 211 | draft2/Aux/IndexPutV2 | 1 | 4.1800 | 4.1800 |
| 212 | verify/Aux/ReduceSum | 1 | 4.1760 | 4.1760 |
| 213 | draft1/Aux/ViewCopy | 1 | 4.1080 | 4.1080 |
| 214 | verify/Aux/MaskedFill | 2 | 2.0000 | 4.0000 |
| 215 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 3.9670 | 3.9670 |
| 216 | draft1/QSA.rotation/TensorMove | 1 | 3.9270 | 3.9270 |
| 217 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 3.9210 | 3.9210 |
| 218 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 3.9150 | 3.9150 |
| 219 | verify/Aux/_prepare_rope_positions_kernel | 1 | 3.9090 | 3.9090 |
| 220 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 3.8170 | 3.8170 |
| 221 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 3.8080 | 3.8080 |
| 222 | draft1/QSA.gate/Mul | 1 | 3.7940 | 3.7940 |
| 223 | draft1/Shared.gate/MatMulV3 | 1 | 3.7150 | 3.7150 |
| 224 | draft2/Shared.activation/SwigluGroupQuant | 1 | 3.6060 | 3.6060 |
| 225 | verify/Aux/_expand_idx_mapping_kernel | 1 | 3.5950 | 3.5950 |
| 226 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.5760 | 3.5760 |
| 227 | draft2/Shared.gate/MatMulV3 | 1 | 3.5510 | 3.5510 |
| 228 | draft2/Aux/Minimum | 2 | 1.7670 | 3.5340 |
| 229 | draft2/QSA.gate/Mul | 1 | 3.4820 | 3.4820 |
| 230 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.2490 | 3.2490 |
| 231 | draft2/HC/_hc_silu_kernel | 1 | 3.0620 | 3.0620 |
| 232 | verify/Aux/NotEqual | 1 | 2.8080 | 2.8080 |
| 233 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 2.7110 | 2.7110 |
| 234 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.6970 | 2.6970 |
| 235 | draft2/Aux/Equal | 1 | 2.6470 | 2.6470 |
| 236 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.5660 | 2.5660 |
| 237 | draft2/Aux/Cumsum | 1 | 2.4310 | 2.4310 |
| 238 | draft1/Aux/BroadcastTo | 1 | 2.2980 | 2.2980 |
| 239 | draft2/Aux/MaskedFill | 1 | 2.2820 | 2.2820 |
| 240 | draft2/Router.cast/Cast | 1 | 1.9070 | 1.9070 |
| 241 | draft1/Router.cast/Cast | 1 | 1.8420 | 1.8420 |
| 242 | draft2/Aux/BroadcastTo | 1 | 1.6450 | 1.6450 |

</details>

<details><summary>代表步 4 · T / T2 / 活跃 96 / 32 / 32</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/Routed.GMM1/GroupedMatmul | 40 | 75.0074 | 3000.2950 |
| 2 | verify/QSA/GenericBlockSparseAttention | 10 | 294.1467 | 2941.4670 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 72.5931 | 2177.7920 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40 | 50.4836 | 2019.3420 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 164.1610 | 1641.6100 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 283.6183 | 850.8550 |
| 7 | verify/HC/MatMulV3.272 | 80 | 10.4856 | 838.8500 |
| 8 | verify/Router/MoeInitRoutingV3 | 40 | 18.6313 | 745.2510 |
| 9 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 8.9059 | 703.5690 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 10.9307 | 655.8430 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81 | 6.3988 | 518.2990 |
| 12 | verify/HC/MatMulV3.8192 | 81 | 5.7291 | 464.0540 |
| 13 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 12.8761 | 386.2820 |
| 14 | verify/HC/_hc_down_silu_inject_kernel | 80 | 4.7047 | 376.3780 |
| 15 | verify/GDN/CausalConv1d | 30 | 11.3927 | 341.7820 |
| 16 | verify/Logits/MatMulV3 | 1 | 335.0710 | 335.0710 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 303.0220 | 303.0220 |
| 18 | draft1/Logits/MatMulV3 | 1 | 292.2990 | 292.2990 |
| 19 | draft2/Logits/MatMulV3 | 1 | 285.0170 | 285.0170 |
| 20 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.1239 | 284.9570 |
| 21 | verify/Router/MoeGatingTopK | 40 | 6.4100 | 256.3990 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40 | 6.4087 | 256.3490 |
| 23 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 5.8603 | 234.4140 |
| 24 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 11.1552 | 223.1050 |
| 25 | verify/Shared.quant/DynamicMxQuant | 40 | 5.5616 | 222.4650 |
| 26 | verify/Router/MatMulV3 | 40 | 5.3942 | 215.7690 |
| 27 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 188.3910 | 188.3910 |
| 28 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 4.5019 | 180.0770 |
| 29 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 177.6900 | 177.6900 |
| 30 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 5.8589 | 175.7670 |
| 31 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.2246 | 168.9860 |
| 32 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.1551 | 166.2030 |
| 33 | verify/GDN.verify_init/ZerosLike | 30 | 5.1982 | 155.9450 |
| 34 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 5.0219 | 150.6560 |
| 35 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 4.8195 | 144.5850 |
| 36 | verify/Shared.gate/MatMulV3 | 40 | 3.4853 | 139.4120 |
| 37 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 13.5172 | 135.1720 |
| 38 | draft2/QSA/GenericBlockSparseAttention | 1 | 125.8180 | 125.8180 |
| 39 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 12.0662 | 120.6620 |
| 40 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 11.8511 | 118.5110 |
| 41 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.2937 | 105.8740 |
| 42 | draft1/Routed.GMM1/GroupedMatmul | 1 | 79.7310 | 79.7310 |
| 43 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 73.6940 | 73.6940 |
| 44 | verify/Router.cast/Cast | 40 | 1.7271 | 69.0860 |
| 45 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 66.9690 | 66.9690 |
| 46 | verify/Aux/Cast | 49 | 1.3521 | 66.2540 |
| 47 | verify/Aux/SearchSorted | 2 | 32.3100 | 64.6200 |
| 48 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 63.7240 | 63.7240 |
| 49 | verify/Aux/DynamicMxQuant | 10 | 6.3431 | 63.4310 |
| 50 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 5.9491 | 59.4910 |
| 51 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 5.5313 | 55.3130 |
| 52 | draft2/Routed.GMM1/GroupedMatmul | 1 | 55.2100 | 55.2100 |
| 53 | draft1/Routed.GMM2/GroupedMatmul | 1 | 53.5530 | 53.5530 |
| 54 | verify/Sampling/_resample_kernel | 1 | 51.5240 | 51.5240 |
| 55 | verify/Aux/AscendQuantV2 | 10 | 4.9925 | 49.9250 |
| 56 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 4.9446 | 49.4460 |
| 57 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 48.3290 | 48.3290 |
| 58 | verify/QSA.query.quant/DynamicMxQuant | 10 | 4.7721 | 47.7210 |
| 59 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 43.0390 | 43.0390 |
| 60 | draft2/Aux/SearchSorted | 1 | 41.9780 | 41.9780 |
| 61 | commit/GDN.state/compact_dma_kernel | 3 | 13.9757 | 41.9270 |
| 62 | verify/QSA.rotation/TensorMove | 10 | 4.1374 | 41.3740 |
| 63 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 41.2900 | 41.2900 |
| 64 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 3.9881 | 39.8810 |
| 65 | verify/Aux/ClipByValueV2 | 22 | 1.7773 | 39.1010 |
| 66 | verify/Aux/GatherV2 | 17 | 2.2975 | 39.0570 |
| 67 | draft2/Routed.GMM2/GroupedMatmul | 1 | 37.9320 | 37.9320 |
| 68 | verify/Aux/Sub | 27 | 1.3905 | 37.5430 |
| 69 | verify/PLE/_ple_conv_spec_kernel | 1 | 36.4050 | 36.4050 |
| 70 | verify/Aux/Fill | 24 | 1.4704 | 35.2900 |
| 71 | draft2/Aux/Cast | 27 | 1.2621 | 34.0770 |
| 72 | draft1/QSA.projection/MatMulV3 | 3 | 11.3370 | 34.0110 |
| 73 | draft2/Aux/Mul | 10 | 3.1533 | 31.5330 |
| 74 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 31.1750 | 31.1750 |
| 75 | verify/Aux/Index | 9 | 3.3451 | 30.1060 |
| 76 | draft1/Aux/Mul | 8 | 3.7460 | 29.9680 |
| 77 | draft2/Aux/Add | 16 | 1.8689 | 29.9030 |
| 78 | verify/Aux/FloorDiv | 16 | 1.7951 | 28.7220 |
| 79 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 9.1760 | 27.5280 |
| 80 | verify/PLE/MatMulV3 | 1 | 26.6480 | 26.6480 |
| 81 | draft2/QSA.projection/MatMulV3 | 3 | 8.6983 | 26.0950 |
| 82 | verify/Aux/Add | 16 | 1.6182 | 25.8920 |
| 83 | verify/PLE/_lookup_quantized | 1 | 23.9800 | 23.9800 |
| 84 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 7.9397 | 23.8190 |
| 85 | draft1/Aux/TensorMove | 5 | 4.5874 | 22.9370 |
| 86 | draft1/HC/MatMulV3.272 | 2 | 11.1230 | 22.2460 |
| 87 | draft2/Aux/RmsNorm | 4 | 5.5205 | 22.0820 |
| 88 | draft1/Router/MoeInitRoutingV3 | 1 | 21.7140 | 21.7140 |
| 89 | draft1/Aux/Add | 8 | 2.6364 | 21.0910 |
| 90 | verify/Aux/SelectV2 | 13 | 1.5942 | 20.7250 |
| 91 | draft2/Aux/GatherV2 | 10 | 1.9608 | 19.6080 |
| 92 | draft2/Aux/Sub | 12 | 1.6261 | 19.5130 |
| 93 | draft1/HC/_hc_gate_mix_kernel | 3 | 6.3747 | 19.1240 |
| 94 | draft1/Aux/RmsNorm | 4 | 4.7707 | 19.0830 |
| 95 | draft2/Aux/Fill | 13 | 1.4262 | 18.5410 |
| 96 | draft2/HC/MatMulV3.272 | 2 | 9.2520 | 18.5040 |
| 97 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 9.1405 | 18.2810 |
| 98 | verify/Aux/LogicalAnd | 15 | 1.1891 | 17.8360 |
| 99 | verify/Aux/GreaterEqual | 13 | 1.3539 | 17.6010 |
| 100 | draft1/Aux/Index | 4 | 4.3667 | 17.4670 |
| 101 | draft1/HC/MatMulV3.8192 | 3 | 5.7687 | 17.3060 |
| 102 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 5.6620 | 16.9860 |
| 103 | draft2/Aux/Index | 5 | 3.3706 | 16.8530 |
| 104 | draft2/Router/MoeInitRoutingV3 | 1 | 16.3170 | 16.3170 |
| 105 | verify/Aux/Less | 10 | 1.5892 | 15.8920 |
| 106 | draft2/Aux/Slice | 4 | 3.8980 | 15.5920 |
| 107 | draft2/Aux/ClipByValueV2 | 10 | 1.5539 | 15.5390 |
| 108 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.1600 | 15.4800 |
| 109 | verify/Aux/Range | 9 | 1.6327 | 14.6940 |
| 110 | draft2/Aux/FloorDiv | 8 | 1.8339 | 14.6710 |
| 111 | draft2/HC/MatMulV3.8192 | 3 | 4.8217 | 14.4650 |
| 112 | draft2/HC/_hc_gate_mix_kernel | 3 | 4.8133 | 14.4400 |
| 113 | draft2/Sampling/ArgMaxV2 | 1 | 14.0120 | 14.0120 |
| 114 | verify/Aux/AxpyV2 | 3 | 4.6627 | 13.9880 |
| 115 | draft1/Sampling/ArgMaxV2 | 1 | 13.8960 | 13.8960 |
| 116 | draft1/Aux/Slice | 4 | 3.4655 | 13.8620 |
| 117 | verify/PLE/_ple_gate_kernel | 1 | 13.8420 | 13.8420 |
| 118 | draft1/Aux/ConcatD | 4 | 3.4417 | 13.7670 |
| 119 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 6.6750 | 13.3500 |
| 120 | draft2/Aux/SelectV2 | 7 | 1.8281 | 12.7970 |
| 121 | draft2/Aux/LogicalAnd | 10 | 1.2625 | 12.6250 |
| 122 | draft2/Aux/ConcatD | 4 | 3.1345 | 12.5380 |
| 123 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 12.4830 | 12.4830 |
| 124 | verify/Aux/BroadcastTo | 5 | 2.4798 | 12.3990 |
| 125 | verify/Aux/_token_request_mapping_kernel | 3 | 4.1087 | 12.3260 |
| 126 | verify/Aux/FloorMod | 6 | 2.0305 | 12.1830 |
| 127 | draft2/Aux/GreaterEqual | 8 | 1.4457 | 11.5660 |
| 128 | verify/Aux/Slice | 4 | 2.8475 | 11.3900 |
| 129 | verify/Aux/Minimum | 6 | 1.8907 | 11.3440 |
| 130 | draft2/HC/_hc_combine_norm_kernel | 2 | 5.6285 | 11.2570 |
| 131 | verify/Sampling/_categorical_finalize_kernel | 1 | 11.1870 | 11.1870 |
| 132 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.0680 | 11.0680 |
| 133 | draft1/Aux/NotEqual | 1 | 11.0580 | 11.0580 |
| 134 | draft2/Aux/NotEqual | 1 | 10.7170 | 10.7170 |
| 135 | verify/Aux/ViewCopy | 4 | 2.6357 | 10.5430 |
| 136 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 10.2790 | 10.2790 |
| 137 | draft2/Aux/Less | 6 | 1.7115 | 10.2690 |
| 138 | draft2/Aux/AxpyV2 | 2 | 4.7035 | 9.4070 |
| 139 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 4.6815 | 9.3630 |
| 140 | verify/QSA.projection/MatMulV3 | 1 | 9.0830 | 9.0830 |
| 141 | verify/Aux/_compute_slot_mappings_kernel | 1 | 9.0040 | 9.0040 |
| 142 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 8.9500 | 8.9500 |
| 143 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.4405 | 8.8810 |
| 144 | draft2/Sampling/MaskedFill | 1 | 8.6730 | 8.6730 |
| 145 | draft2/Aux/TensorMove | 1 | 8.5650 | 8.5650 |
| 146 | verify/Sampling/_post_update_kernel | 1 | 8.3050 | 8.3050 |
| 147 | draft1/Sampling/MaskedFill | 1 | 8.2240 | 8.2240 |
| 148 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.0870 | 8.0870 |
| 149 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 7.9820 | 7.9820 |
| 150 | draft2/Aux/Range | 4 | 1.8882 | 7.5530 |
| 151 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 3.6500 | 7.3000 |
| 152 | verify/PLE/_ple_ngram_ids_kernel | 1 | 7.0860 | 7.0860 |
| 153 | verify/Aux/_gather_block_tables_kernel | 1 | 7.0620 | 7.0620 |
| 154 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 6.9630 | 6.9630 |
| 155 | draft1/Router/MoeGatingTopK | 1 | 6.8720 | 6.8720 |
| 156 | verify/Aux/Mul | 4 | 1.6945 | 6.7780 |
| 157 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 6.7180 | 6.7180 |
| 158 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 6.6350 | 6.6350 |
| 159 | draft2/Aux/ViewCopy | 2 | 3.3085 | 6.6170 |
| 160 | draft1/Routed.activation/SwigluGroupQuant | 1 | 6.5520 | 6.5520 |
| 161 | draft1/Aux/DynamicMxQuant | 1 | 6.4520 | 6.4520 |
| 162 | draft2/Aux/DynamicMxQuant | 1 | 6.3580 | 6.3580 |
| 163 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 6.1200 | 6.1200 |
| 164 | verify/Aux/Greater | 3 | 2.0280 | 6.0840 |
| 165 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 6.0490 | 6.0490 |
| 166 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 6.0010 | 6.0010 |
| 167 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 5.9420 | 5.9420 |
| 168 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 5.9400 | 5.9400 |
| 169 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.9090 | 5.9090 |
| 170 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.9060 | 5.9060 |
| 171 | draft2/Routed.activation/SwigluGroupQuant | 1 | 5.7420 | 5.7420 |
| 172 | draft1/Aux/Cast | 3 | 1.9017 | 5.7050 |
| 173 | draft1/Aux/GatherV2 | 1 | 5.6030 | 5.6030 |
| 174 | draft1/Router/MatMulV3 | 1 | 5.5250 | 5.5250 |
| 175 | draft2/Shared.quant/DynamicMxQuant | 1 | 5.4900 | 5.4900 |
| 176 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.4880 | 5.4880 |
| 177 | draft2/Aux/FloorMod | 3 | 1.7747 | 5.3240 |
| 178 | draft1/Aux/Sub | 2 | 2.6455 | 5.2910 |
| 179 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 5.1630 | 5.1630 |
| 180 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.1160 | 5.1160 |
| 181 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 5.1090 | 5.1090 |
| 182 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.6733 | 5.0200 |
| 183 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.0190 | 5.0190 |
| 184 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.9390 | 4.9390 |
| 185 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 4.8930 | 4.8930 |
| 186 | verify/Aux/ZerosLike | 1 | 4.8900 | 4.8900 |
| 187 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.8590 | 4.8590 |
| 188 | draft1/Aux/Fill | 3 | 1.6100 | 4.8300 |
| 189 | draft1/QSA.gate/Sigmoid | 1 | 4.7840 | 4.7840 |
| 190 | draft2/Aux/AscendQuantV2 | 1 | 4.7580 | 4.7580 |
| 191 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 4.7320 | 4.7320 |
| 192 | verify/Aux/Transpose | 1 | 4.7310 | 4.7310 |
| 193 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 4.7100 | 4.7100 |
| 194 | draft2/QSA.gate/Sigmoid | 1 | 4.7090 | 4.7090 |
| 195 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 4.6980 | 4.6980 |
| 196 | draft2/Aux/Greater | 2 | 2.3385 | 4.6770 |
| 197 | draft2/Router/MoeGatingTopK | 1 | 4.6580 | 4.6580 |
| 198 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.6020 | 4.6020 |
| 199 | draft1/Shared.quant/DynamicMxQuant | 1 | 4.5800 | 4.5800 |
| 200 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 4.5720 | 4.5720 |
| 201 | verify/Aux/Tile | 1 | 4.5720 | 4.5720 |
| 202 | draft1/Aux/AscendQuantV2 | 1 | 4.4640 | 4.4640 |
| 203 | draft1/HC/_hc_silu_kernel | 1 | 4.3610 | 4.3610 |
| 204 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 4.3250 | 4.3250 |
| 205 | verify/Aux/ReduceSum | 1 | 4.3150 | 4.3150 |
| 206 | draft2/Router/MatMulV3 | 1 | 4.2930 | 4.2930 |
| 207 | verify/Aux/Equal | 2 | 2.1265 | 4.2530 |
| 208 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.1520 | 4.1520 |
| 209 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.1430 | 4.1430 |
| 210 | verify/Aux/MaskedFill | 2 | 2.0520 | 4.1040 |
| 211 | draft1/Aux/ViewCopy | 1 | 4.0890 | 4.0890 |
| 212 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 4.0150 | 4.0150 |
| 213 | verify/HC/_hc_silu_kernel | 1 | 4.0090 | 4.0090 |
| 214 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 4.0000 | 4.0000 |
| 215 | verify/Aux/Cumsum | 2 | 1.9620 | 3.9240 |
| 216 | verify/Aux/_prepare_rope_positions_kernel | 1 | 3.8250 | 3.8250 |
| 217 | verify/Aux/_expand_idx_mapping_kernel | 1 | 3.7850 | 3.7850 |
| 218 | draft1/QSA.gate/Mul | 1 | 3.7500 | 3.7500 |
| 219 | draft1/Shared.gate/MatMulV3 | 1 | 3.7380 | 3.7380 |
| 220 | draft1/QSA.rotation/TensorMove | 1 | 3.7220 | 3.7220 |
| 221 | draft2/Shared.activation/SwigluGroupQuant | 1 | 3.7170 | 3.7170 |
| 222 | draft2/Aux/IndexPutV2 | 1 | 3.6880 | 3.6880 |
| 223 | draft2/Shared.gate/MatMulV3 | 1 | 3.6690 | 3.6690 |
| 224 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 3.6320 | 3.6320 |
| 225 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 3.5780 | 3.5780 |
| 226 | verify/Aux/TensorMove | 1 | 3.5330 | 3.5330 |
| 227 | draft2/Aux/Minimum | 2 | 1.7225 | 3.4450 |
| 228 | draft2/QSA.gate/Mul | 1 | 3.4240 | 3.4240 |
| 229 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.3810 | 3.3810 |
| 230 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.3540 | 3.3540 |
| 231 | draft2/HC/_hc_silu_kernel | 1 | 2.9400 | 2.9400 |
| 232 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 2.8800 | 2.8800 |
| 233 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.8610 | 2.8610 |
| 234 | verify/Aux/NotEqual | 1 | 2.8210 | 2.8210 |
| 235 | draft2/Aux/Equal | 1 | 2.7960 | 2.7960 |
| 236 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.7650 | 2.7650 |
| 237 | draft2/Aux/MaskedFill | 1 | 2.3940 | 2.3940 |
| 238 | draft1/Aux/BroadcastTo | 1 | 2.1440 | 2.1440 |
| 239 | draft2/Aux/BroadcastTo | 1 | 2.1410 | 2.1410 |
| 240 | draft2/Aux/Cumsum | 1 | 2.0950 | 2.0950 |
| 241 | draft1/Router.cast/Cast | 1 | 2.0000 | 2.0000 |
| 242 | draft2/Router.cast/Cast | 1 | 1.8200 | 1.8200 |

</details>

<details><summary>代表步 6 · T / T2 / 活跃 105 / 36 / 34</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 332.3272 | 3323.2720 |
| 2 | verify/Routed.GMM1/GroupedMatmul | 40 | 75.5014 | 3020.0570 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 77.8955 | 2336.8650 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40 | 50.2968 | 2011.8710 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 171.6986 | 1716.9860 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 295.9587 | 887.8760 |
| 7 | verify/HC/MatMulV3.272 | 80 | 10.4908 | 839.2650 |
| 8 | verify/PD/HixlBatchGet | 12 | 69.7708 | 837.2490 |
| 9 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 10.0928 | 797.3340 |
| 10 | verify/Router/MoeInitRoutingV3 | 40 | 19.5775 | 783.0990 |
| 11 | verify/GDN.projection/MatMulV3 | 60 | 10.6885 | 641.3080 |
| 12 | verify/HC/_hc_gate_mix_kernel | 81 | 6.7069 | 543.2610 |
| 13 | verify/GDN/CausalConv1d | 30 | 16.1779 | 485.3370 |
| 14 | verify/HC/MatMulV3.8192 | 81 | 5.9286 | 480.2160 |
| 15 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 13.6332 | 408.9960 |
| 16 | verify/HC/_hc_down_silu_inject_kernel | 80 | 4.8002 | 384.0140 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 341.7260 | 341.7260 |
| 18 | verify/Logits/MatMulV3 | 1 | 339.8190 | 339.8190 |
| 19 | draft1/Logits/MatMulV3 | 1 | 292.8810 | 292.8810 |
| 20 | draft2/Logits/MatMulV3 | 1 | 291.6650 | 291.6650 |
| 21 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.2091 | 288.3640 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40 | 6.6578 | 266.3100 |
| 23 | verify/Router/MoeGatingTopK | 40 | 6.5769 | 263.0740 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 6.0197 | 240.7860 |
| 25 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 11.5732 | 231.4650 |
| 26 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 19.0915 | 210.0070 |
| 27 | verify/Shared.quant/DynamicMxQuant | 40 | 5.2445 | 209.7810 |
| 28 | verify/Router/MatMulV3 | 40 | 4.9581 | 198.3230 |
| 29 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 195.4800 | 195.4800 |
| 30 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 4.8022 | 192.0870 |
| 31 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 185.8620 | 185.8620 |
| 32 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 6.0046 | 180.1370 |
| 33 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.3745 | 174.9780 |
| 34 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.3123 | 172.4920 |
| 35 | draft2/QSA/GenericBlockSparseAttention | 1 | 164.2550 | 164.2550 |
| 36 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 161.2000 | 161.2000 |
| 37 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 5.2823 | 158.4680 |
| 38 | verify/GDN.verify_init/ZerosLike | 30 | 5.1321 | 153.9640 |
| 39 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 13.9666 | 139.6660 |
| 40 | verify/Shared.gate/MatMulV3 | 40 | 3.4792 | 139.1670 |
| 41 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 4.4660 | 133.9790 |
| 42 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 12.1554 | 121.5540 |
| 43 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 11.3621 | 113.6210 |
| 44 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.1880 | 103.7610 |
| 45 | draft1/Routed.GMM1/GroupedMatmul | 1 | 84.4680 | 84.4680 |
| 46 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 76.9260 | 76.9260 |
| 47 | verify/Aux/Cast | 49 | 1.4310 | 70.1190 |
| 48 | verify/Router.cast/Cast | 40 | 1.7360 | 69.4410 |
| 49 | verify/Aux/SearchSorted | 2 | 33.1985 | 66.3970 |
| 50 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 61.5740 | 61.5740 |
| 51 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 5.9979 | 59.9790 |
| 52 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 59.1390 | 59.1390 |
| 53 | verify/Aux/DynamicMxQuant | 10 | 5.8228 | 58.2280 |
| 54 | draft2/Routed.GMM1/GroupedMatmul | 1 | 57.0510 | 57.0510 |
| 55 | draft1/Routed.GMM2/GroupedMatmul | 1 | 55.4020 | 55.4020 |
| 56 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 5.5369 | 55.3690 |
| 57 | draft2/Aux/SearchSorted | 1 | 54.0310 | 54.0310 |
| 58 | verify/Sampling/_resample_kernel | 1 | 53.6570 | 53.6570 |
| 59 | verify/Aux/Fill | 38 | 1.3929 | 52.9320 |
| 60 | verify/Aux/AscendQuantV2 | 10 | 5.0696 | 50.6960 |
| 61 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 50.2240 | 50.2240 |
| 62 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 4.9970 | 49.9700 |
| 63 | verify/QSA.query.quant/DynamicMxQuant | 10 | 4.7989 | 47.9890 |
| 64 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 45.6430 | 45.6430 |
| 65 | commit/GDN.state/compact_dma_kernel | 3 | 14.4013 | 43.2040 |
| 66 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 4.2048 | 42.0480 |
| 67 | verify/QSA.rotation/TensorMove | 10 | 4.0611 | 40.6110 |
| 68 | draft2/Routed.GMM2/GroupedMatmul | 1 | 39.6660 | 39.6660 |
| 69 | verify/Aux/GatherV2 | 17 | 2.3234 | 39.4980 |
| 70 | verify/Aux/ClipByValueV2 | 22 | 1.7550 | 38.6110 |
| 71 | verify/PLE/_ple_conv_spec_kernel | 1 | 38.1780 | 38.1780 |
| 72 | verify/Aux/Sub | 27 | 1.4010 | 37.8270 |
| 73 | draft2/Aux/Cast | 27 | 1.2826 | 34.6300 |
| 74 | draft1/QSA.projection/MatMulV3 | 3 | 11.4957 | 34.4870 |
| 75 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 33.2720 | 33.2720 |
| 76 | draft2/Aux/Mul | 10 | 3.1528 | 31.5280 |
| 77 | verify/Aux/Index | 9 | 3.4084 | 30.6760 |
| 78 | draft1/Aux/Mul | 8 | 3.8225 | 30.5800 |
| 79 | verify/Aux/Add | 17 | 1.7855 | 30.3540 |
| 80 | verify/Aux/FloorDiv | 16 | 1.8445 | 29.5120 |
| 81 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 9.7593 | 29.2780 |
| 82 | draft2/Aux/Add | 16 | 1.8136 | 29.0180 |
| 83 | draft2/QSA.projection/MatMulV3 | 3 | 8.9557 | 26.8670 |
| 84 | verify/PLE/_lookup_quantized | 1 | 26.0890 | 26.0890 |
| 85 | verify/PLE/MatMulV3 | 1 | 24.9440 | 24.9440 |
| 86 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.0957 | 24.2870 |
| 87 | draft1/Aux/TensorMove | 5 | 4.6550 | 23.2750 |
| 88 | draft1/HC/MatMulV3.272 | 2 | 11.2360 | 22.4720 |
| 89 | draft1/Router/MoeInitRoutingV3 | 1 | 22.2320 | 22.2320 |
| 90 | draft1/Aux/Add | 8 | 2.7741 | 22.1930 |
| 91 | verify/Aux/SelectV2 | 13 | 1.6996 | 22.0950 |
| 92 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 10.6745 | 21.3490 |
| 93 | draft2/Aux/RmsNorm | 4 | 5.1237 | 20.4950 |
| 94 | draft2/Aux/Sub | 12 | 1.6915 | 20.2980 |
| 95 | draft2/HC/MatMulV3.272 | 2 | 9.9965 | 19.9930 |
| 96 | draft1/Aux/RmsNorm | 4 | 4.9158 | 19.6630 |
| 97 | draft1/HC/_hc_gate_mix_kernel | 3 | 6.4230 | 19.2690 |
| 98 | draft1/HC/MatMulV3.8192 | 3 | 6.2833 | 18.8500 |
| 99 | draft2/Aux/GatherV2 | 10 | 1.8816 | 18.8160 |
| 100 | verify/Aux/GreaterEqual | 13 | 1.4125 | 18.3630 |
| 101 | draft2/Router/MoeInitRoutingV3 | 1 | 18.3140 | 18.3140 |
| 102 | verify/Aux/LogicalAnd | 15 | 1.2201 | 18.3010 |
| 103 | draft2/Aux/Fill | 13 | 1.3933 | 18.1130 |
| 104 | draft1/Aux/Index | 4 | 4.4497 | 17.7990 |
| 105 | verify/Aux/Less | 10 | 1.7721 | 17.7210 |
| 106 | verify/Aux/Range | 10 | 1.7403 | 17.4030 |
| 107 | draft2/Aux/Index | 5 | 3.3614 | 16.8070 |
| 108 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 5.5400 | 16.6200 |
| 109 | verify/Aux/Minimum | 9 | 1.8442 | 16.5980 |
| 110 | verify/Aux/_apply_write_kernel | 5 | 3.2984 | 16.4920 |
| 111 | draft2/HC/_hc_gate_mix_kernel | 3 | 5.4273 | 16.2820 |
| 112 | draft2/Aux/ClipByValueV2 | 10 | 1.5932 | 15.9320 |
| 113 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.2757 | 15.8270 |
| 114 | draft1/Sampling/ArgMaxV2 | 1 | 15.6660 | 15.6660 |
| 115 | verify/PLE/_ple_gate_kernel | 1 | 15.4540 | 15.4540 |
| 116 | draft2/HC/MatMulV3.8192 | 3 | 5.0900 | 15.2700 |
| 117 | draft2/Sampling/ArgMaxV2 | 1 | 15.2430 | 15.2430 |
| 118 | draft2/Aux/FloorDiv | 8 | 1.8165 | 14.5320 |
| 119 | draft1/Aux/Slice | 4 | 3.6290 | 14.5160 |
| 120 | draft1/Aux/ConcatD | 4 | 3.5760 | 14.3040 |
| 121 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 7.1330 | 14.2660 |
| 122 | draft2/Aux/Slice | 4 | 3.4600 | 13.8400 |
| 123 | verify/Aux/AxpyV2 | 3 | 4.4507 | 13.3520 |
| 124 | draft2/HC/_hc_combine_norm_kernel | 2 | 6.4095 | 12.8190 |
| 125 | draft2/Aux/LogicalAnd | 10 | 1.2782 | 12.7820 |
| 126 | draft2/Aux/SelectV2 | 7 | 1.8237 | 12.7660 |
| 127 | verify/Aux/_token_request_mapping_kernel | 3 | 4.2470 | 12.7410 |
| 128 | verify/Aux/BroadcastTo | 5 | 2.5418 | 12.7090 |
| 129 | verify/Aux/FloorMod | 6 | 2.0937 | 12.5620 |
| 130 | draft2/Aux/ConcatD | 4 | 3.1300 | 12.5200 |
| 131 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.8540 | 11.8540 |
| 132 | draft2/Aux/GreaterEqual | 8 | 1.4621 | 11.6970 |
| 133 | verify/Aux/Slice | 4 | 2.8478 | 11.3910 |
| 134 | draft2/Aux/NotEqual | 1 | 11.3600 | 11.3600 |
| 135 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 11.3280 | 11.3280 |
| 136 | verify/Aux/ZerosLike | 4 | 2.7218 | 10.8870 |
| 137 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 10.8200 | 10.8200 |
| 138 | draft1/Aux/NotEqual | 1 | 10.7840 | 10.7840 |
| 139 | verify/Aux/ViewCopy | 4 | 2.6787 | 10.7150 |
| 140 | verify/Sampling/_categorical_finalize_kernel | 1 | 10.6020 | 10.6020 |
| 141 | verify/Aux/TensorMove | 3 | 3.5063 | 10.5190 |
| 142 | draft2/Aux/Less | 6 | 1.6818 | 10.0910 |
| 143 | verify/Aux/_compute_slot_mappings_kernel | 1 | 10.0640 | 10.0640 |
| 144 | draft2/Aux/AxpyV2 | 2 | 4.9375 | 9.8750 |
| 145 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 4.8180 | 9.6360 |
| 146 | verify/Aux/Mul | 5 | 1.8640 | 9.3200 |
| 147 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 9.1950 | 9.1950 |
| 148 | verify/QSA.projection/MatMulV3 | 1 | 9.1310 | 9.1310 |
| 149 | draft2/Aux/TensorMove | 1 | 9.0280 | 9.0280 |
| 150 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.5080 | 9.0160 |
| 151 | draft2/Sampling/MaskedFill | 1 | 8.7580 | 8.7580 |
| 152 | draft1/Sampling/MaskedFill | 1 | 8.5380 | 8.5380 |
| 153 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.3480 | 8.3480 |
| 154 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 4.1690 | 8.3380 |
| 155 | draft2/Aux/Range | 4 | 2.0830 | 8.3320 |
| 156 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 8.0060 | 8.0060 |
| 157 | verify/Sampling/_post_update_kernel | 1 | 7.6350 | 7.6350 |
| 158 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 7.5140 | 7.5140 |
| 159 | verify/PLE/_ple_ngram_ids_kernel | 1 | 7.1760 | 7.1760 |
| 160 | verify/Aux/_gather_block_tables_kernel | 1 | 7.0980 | 7.0980 |
| 161 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 6.9420 | 6.9420 |
| 162 | draft1/Router/MoeGatingTopK | 1 | 6.8390 | 6.8390 |
| 163 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 6.7970 | 6.7970 |
| 164 | draft1/Routed.activation/SwigluGroupQuant | 1 | 6.5680 | 6.5680 |
| 165 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 6.1360 | 6.1360 |
| 166 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 6.0250 | 6.0250 |
| 167 | verify/Aux/Greater | 3 | 1.9913 | 5.9740 |
| 168 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.9080 | 5.9080 |
| 169 | draft1/Aux/Cast | 3 | 1.9630 | 5.8890 |
| 170 | draft2/Aux/ViewCopy | 2 | 2.8970 | 5.7940 |
| 171 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 5.7920 | 5.7920 |
| 172 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 5.7160 | 5.7160 |
| 173 | draft2/Routed.activation/SwigluGroupQuant | 1 | 5.6900 | 5.6900 |
| 174 | draft1/Aux/GatherV2 | 1 | 5.6190 | 5.6190 |
| 175 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.6000 | 5.6000 |
| 176 | draft1/Aux/DynamicMxQuant | 1 | 5.5560 | 5.5560 |
| 177 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.5310 | 5.5310 |
| 178 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 5.5290 | 5.5290 |
| 179 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.8147 | 5.4440 |
| 180 | draft2/Aux/FloorMod | 3 | 1.7920 | 5.3760 |
| 181 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 5.2220 | 5.2220 |
| 182 | draft1/Aux/Sub | 2 | 2.5900 | 5.1800 |
| 183 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 5.1770 | 5.1770 |
| 184 | draft2/Aux/DynamicMxQuant | 1 | 5.1500 | 5.1500 |
| 185 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.1420 | 5.1420 |
| 186 | draft2/Router/MoeGatingTopK | 1 | 5.1400 | 5.1400 |
| 187 | draft1/Router/MatMulV3 | 1 | 5.1340 | 5.1340 |
| 188 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.1050 | 5.1050 |
| 189 | draft1/Aux/Fill | 3 | 1.6920 | 5.0760 |
| 190 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.9420 | 4.9420 |
| 191 | verify/Aux/_prepare_rope_positions_kernel | 1 | 4.9380 | 4.9380 |
| 192 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 4.9290 | 4.9290 |
| 193 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.8240 | 4.8240 |
| 194 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 4.8120 | 4.8120 |
| 195 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 4.7940 | 4.7940 |
| 196 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.7580 | 4.7580 |
| 197 | verify/Aux/Tile | 1 | 4.7360 | 4.7360 |
| 198 | draft1/Aux/AscendQuantV2 | 1 | 4.6980 | 4.6980 |
| 199 | draft2/Aux/AscendQuantV2 | 1 | 4.6810 | 4.6810 |
| 200 | draft1/Shared.quant/DynamicMxQuant | 1 | 4.6090 | 4.6090 |
| 201 | draft2/QSA.gate/Sigmoid | 1 | 4.5570 | 4.5570 |
| 202 | draft2/Router/MatMulV3 | 1 | 4.5490 | 4.5490 |
| 203 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.5280 | 4.5280 |
| 204 | draft1/QSA.gate/Sigmoid | 1 | 4.4980 | 4.4980 |
| 205 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 4.4860 | 4.4860 |
| 206 | draft2/Aux/Greater | 2 | 2.2140 | 4.4280 |
| 207 | draft2/Shared.quant/DynamicMxQuant | 1 | 4.3980 | 4.3980 |
| 208 | verify/Aux/ReduceSum | 1 | 4.3810 | 4.3810 |
| 209 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 4.3790 | 4.3790 |
| 210 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 4.3280 | 4.3280 |
| 211 | verify/Aux/MaskedFill | 2 | 2.1455 | 4.2910 |
| 212 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.2380 | 4.2380 |
| 213 | verify/Aux/Transpose | 1 | 4.2240 | 4.2240 |
| 214 | draft2/Aux/IndexPutV2 | 1 | 4.2110 | 4.2110 |
| 215 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 4.1310 | 4.1310 |
| 216 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.0450 | 4.0450 |
| 217 | draft1/QSA.rotation/TensorMove | 1 | 4.0270 | 4.0270 |
| 218 | draft1/Aux/ViewCopy | 1 | 4.0020 | 4.0020 |
| 219 | verify/Aux/Equal | 2 | 1.9715 | 3.9430 |
| 220 | verify/Aux/Cumsum | 2 | 1.9650 | 3.9300 |
| 221 | verify/HC/_hc_silu_kernel | 1 | 3.8890 | 3.8890 |
| 222 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 3.8620 | 3.8620 |
| 223 | draft1/Shared.gate/MatMulV3 | 1 | 3.8290 | 3.8290 |
| 224 | draft1/HC/_hc_silu_kernel | 1 | 3.7960 | 3.7960 |
| 225 | draft1/QSA.gate/Mul | 1 | 3.7940 | 3.7940 |
| 226 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 3.7810 | 3.7810 |
| 227 | draft2/Shared.activation/SwigluGroupQuant | 1 | 3.7770 | 3.7770 |
| 228 | draft2/Shared.gate/MatMulV3 | 1 | 3.5330 | 3.5330 |
| 229 | draft2/Aux/Minimum | 2 | 1.7580 | 3.5160 |
| 230 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.4430 | 3.4430 |
| 231 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.4180 | 3.4180 |
| 232 | verify/Aux/_expand_idx_mapping_kernel | 1 | 3.3800 | 3.3800 |
| 233 | draft2/QSA.gate/Mul | 1 | 3.3570 | 3.3570 |
| 234 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 2.9760 | 2.9760 |
| 235 | verify/Aux/_prepare_prefill_inputs_kernel | 1 | 2.9440 | 2.9440 |
| 236 | verify/Aux/NotEqual | 1 | 2.8760 | 2.8760 |
| 237 | draft2/HC/_hc_silu_kernel | 1 | 2.7690 | 2.7690 |
| 238 | draft2/Aux/Equal | 1 | 2.7040 | 2.7040 |
| 239 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.6400 | 2.6400 |
| 240 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.5500 | 2.5500 |
| 241 | draft2/Aux/Cumsum | 1 | 2.4540 | 2.4540 |
| 242 | draft2/Aux/BroadcastTo | 1 | 2.3650 | 2.3650 |
| 243 | draft2/Aux/MaskedFill | 1 | 2.3620 | 2.3620 |
| 244 | draft1/Aux/BroadcastTo | 1 | 2.3170 | 2.3170 |
| 245 | draft1/Router.cast/Cast | 1 | 2.0040 | 2.0040 |
| 246 | draft2/Router.cast/Cast | 1 | 1.7910 | 1.7910 |

</details>

<details><summary>代表步 12 · T / T2 / 活跃 96 / 32 / 31</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/Routed.GMM1/GroupedMatmul | 40 | 76.1865 | 3047.4580 |
| 2 | verify/QSA/GenericBlockSparseAttention | 10 | 292.0154 | 2920.1540 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 70.7553 | 2122.6600 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40 | 49.2634 | 1970.5360 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 158.0296 | 1580.2960 |
| 6 | verify/PD/HixlBatchGet | 15 | 89.0235 | 1335.3530 |
| 7 | verify/HC/MatMulV3.272 | 80 | 10.4438 | 835.5060 |
| 8 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 271.4943 | 814.4830 |
| 9 | verify/Router/MoeInitRoutingV3 | 40 | 18.6461 | 745.8450 |
| 10 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 8.9307 | 705.5250 |
| 11 | verify/GDN.projection/MatMulV3 | 60 | 10.9231 | 655.3850 |
| 12 | verify/HC/_hc_gate_mix_kernel | 81 | 6.3533 | 514.6160 |
| 13 | verify/HC/MatMulV3.8192 | 81 | 5.7406 | 464.9860 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 13.3376 | 400.1290 |
| 15 | verify/HC/_hc_down_silu_inject_kernel | 80 | 4.7357 | 378.8540 |
| 16 | verify/Logits/MatMulV3 | 1 | 367.2900 | 367.2900 |
| 17 | verify/GDN/CausalConv1d | 30 | 11.3325 | 339.9760 |
| 18 | draft1/Logits/MatMulV3 | 1 | 337.0260 | 337.0260 |
| 19 | draft2/Logits/MatMulV3 | 1 | 336.7220 | 336.7220 |
| 20 | draft1/QSA/GenericBlockSparseAttention | 1 | 292.5510 | 292.5510 |
| 21 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.1406 | 285.6220 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40 | 6.5371 | 261.4860 |
| 23 | verify/Router/MoeGatingTopK | 40 | 6.2672 | 250.6900 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 5.9026 | 236.1050 |
| 25 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 11.3587 | 227.1730 |
| 26 | verify/Router/MatMulV3 | 40 | 5.4048 | 216.1940 |
| 27 | verify/Shared.quant/DynamicMxQuant | 39 | 5.5198 | 215.2730 |
| 28 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 183.8360 | 183.8360 |
| 29 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 4.4741 | 178.9630 |
| 30 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 5.8445 | 175.3350 |
| 31 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 171.8470 | 171.8470 |
| 32 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.2316 | 169.2640 |
| 33 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.1683 | 166.7310 |
| 34 | verify/GDN.verify_init/ZerosLike | 29 | 5.2553 | 152.4030 |
| 35 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 5.0754 | 152.2630 |
| 36 | verify/GDN.projection.quant/DynamicMxQuant | 31 | 4.9034 | 152.0060 |
| 37 | verify/Shared.gate/MatMulV3 | 40 | 3.5038 | 140.1520 |
| 38 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 13.5172 | 135.1720 |
| 39 | draft2/QSA/GenericBlockSparseAttention | 1 | 125.2170 | 125.2170 |
| 40 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 12.0626 | 120.6260 |
| 41 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 11.8453 | 118.4530 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.3334 | 106.6670 |
| 43 | draft1/Routed.GMM1/GroupedMatmul | 1 | 89.8830 | 89.8830 |
| 44 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 77.8100 | 77.8100 |
| 45 | verify/Aux/Cast | 51 | 1.3971 | 71.2540 |
| 46 | verify/Aux/SearchSorted | 2 | 35.1710 | 70.3420 |
| 47 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 67.9060 | 67.9060 |
| 48 | verify/Router.cast/Cast | 38 | 1.7864 | 67.8830 |
| 49 | verify/Aux/DynamicMxQuant | 10 | 6.4733 | 64.7330 |
| 50 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 6.1001 | 61.0010 |
| 51 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 58.3170 | 58.3170 |
| 52 | draft2/Routed.GMM1/GroupedMatmul | 1 | 57.8390 | 57.8390 |
| 53 | draft1/Routed.GMM2/GroupedMatmul | 1 | 56.1890 | 56.1890 |
| 54 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 5.3430 | 53.4300 |
| 55 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 53.3900 | 53.3900 |
| 56 | verify/Aux/Fill | 37 | 1.4277 | 52.8240 |
| 57 | verify/Aux/AscendQuantV2 | 10 | 5.1587 | 51.5870 |
| 58 | verify/Sampling/_resample_kernel | 1 | 49.4740 | 49.4740 |
| 59 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 4.8427 | 48.4270 |
| 60 | verify/QSA.query.quant/DynamicMxQuant | 10 | 4.7529 | 47.5290 |
| 61 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 45.7230 | 45.7230 |
| 62 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 41.5680 | 41.5680 |
| 63 | draft2/Aux/SearchSorted | 1 | 41.0970 | 41.0970 |
| 64 | commit/GDN.state/compact_dma_kernel | 3 | 13.5627 | 40.6880 |
| 65 | verify/Aux/GatherV2 | 17 | 2.3656 | 40.2160 |
| 66 | verify/Aux/ClipByValueV2 | 22 | 1.7949 | 39.4870 |
| 67 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 3.9258 | 39.2580 |
| 68 | draft2/Routed.GMM2/GroupedMatmul | 1 | 39.2410 | 39.2410 |
| 69 | verify/QSA.rotation/TensorMove | 9 | 4.1381 | 37.2430 |
| 70 | verify/Aux/Sub | 27 | 1.3750 | 37.1240 |
| 71 | verify/PLE/_ple_conv_spec_kernel | 1 | 35.5930 | 35.5930 |
| 72 | draft2/Aux/Cast | 27 | 1.2700 | 34.2900 |
| 73 | draft1/QSA.projection/MatMulV3 | 3 | 11.3023 | 33.9070 |
| 74 | draft2/Aux/Mul | 10 | 3.1672 | 31.6720 |
| 75 | verify/Aux/Index | 9 | 3.4803 | 31.3230 |
| 76 | draft2/Aux/Add | 16 | 1.9067 | 30.5070 |
| 77 | draft1/Aux/Mul | 8 | 3.7231 | 29.7850 |
| 78 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 29.7830 | 29.7830 |
| 79 | verify/Aux/FloorDiv | 16 | 1.8066 | 28.9050 |
| 80 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 9.3193 | 27.9580 |
| 81 | verify/Aux/Add | 16 | 1.7336 | 27.7380 |
| 82 | verify/PLE/MatMulV3 | 1 | 27.3890 | 27.3890 |
| 83 | draft2/QSA.projection/MatMulV3 | 3 | 8.4580 | 25.3740 |
| 84 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.1517 | 24.4550 |
| 85 | verify/PLE/_lookup_quantized | 1 | 23.7740 | 23.7740 |
| 86 | draft1/Aux/TensorMove | 5 | 4.5460 | 22.7300 |
| 87 | draft2/Aux/RmsNorm | 4 | 5.5610 | 22.2440 |
| 88 | draft1/Aux/Add | 8 | 2.6940 | 21.5520 |
| 89 | draft1/HC/MatMulV3.272 | 2 | 10.7160 | 21.4320 |
| 90 | verify/Aux/SelectV2 | 13 | 1.6472 | 21.4140 |
| 91 | draft1/Aux/RmsNorm | 4 | 5.0410 | 20.1640 |
| 92 | draft2/Aux/GatherV2 | 10 | 2.0061 | 20.0610 |
| 93 | draft1/Router/MoeInitRoutingV3 | 1 | 19.8130 | 19.8130 |
| 94 | draft2/Aux/Sub | 12 | 1.6442 | 19.7300 |
| 95 | verify/Aux/LogicalAnd | 15 | 1.2720 | 19.0800 |
| 96 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 9.5050 | 19.0100 |
| 97 | draft2/HC/MatMulV3.272 | 2 | 9.4905 | 18.9810 |
| 98 | draft1/HC/_hc_gate_mix_kernel | 3 | 6.2823 | 18.8470 |
| 99 | draft2/Aux/Fill | 13 | 1.4326 | 18.6240 |
| 100 | verify/Aux/GreaterEqual | 13 | 1.3942 | 18.1250 |
| 101 | draft1/HC/MatMulV3.8192 | 3 | 6.0397 | 18.1190 |
| 102 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 5.9163 | 17.7490 |
| 103 | draft2/Router/MoeInitRoutingV3 | 1 | 17.6760 | 17.6760 |
| 104 | verify/Aux/Range | 9 | 1.8616 | 16.7540 |
| 105 | draft1/Aux/Index | 4 | 4.1815 | 16.7260 |
| 106 | verify/Aux/Minimum | 9 | 1.8566 | 16.7090 |
| 107 | draft2/Aux/Index | 5 | 3.2530 | 16.2650 |
| 108 | draft2/Aux/ClipByValueV2 | 10 | 1.5655 | 15.6550 |
| 109 | verify/Aux/Less | 10 | 1.5650 | 15.6500 |
| 110 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.1623 | 15.4870 |
| 111 | verify/Aux/ZerosLike | 4 | 3.8575 | 15.4300 |
| 112 | draft2/Aux/Slice | 4 | 3.8065 | 15.2260 |
| 113 | draft2/HC/MatMulV3.8192 | 3 | 5.0133 | 15.0400 |
| 114 | draft2/Aux/FloorDiv | 8 | 1.8175 | 14.5400 |
| 115 | draft1/Aux/Slice | 4 | 3.5605 | 14.2420 |
| 116 | draft2/HC/_hc_gate_mix_kernel | 3 | 4.7373 | 14.2120 |
| 117 | draft1/Sampling/ArgMaxV2 | 1 | 13.9620 | 13.9620 |
| 118 | draft1/Aux/ConcatD | 4 | 3.4820 | 13.9280 |
| 119 | verify/PLE/_ple_gate_kernel | 1 | 13.7680 | 13.7680 |
| 120 | draft2/Sampling/ArgMaxV2 | 1 | 13.6670 | 13.6670 |
| 121 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 6.6120 | 13.2240 |
| 122 | verify/Aux/AxpyV2 | 3 | 4.3830 | 13.1490 |
| 123 | verify/Aux/BroadcastTo | 5 | 2.6240 | 13.1200 |
| 124 | draft2/Aux/SelectV2 | 7 | 1.8441 | 12.9090 |
| 125 | draft2/Aux/LogicalAnd | 10 | 1.2555 | 12.5550 |
| 126 | verify/Aux/_token_request_mapping_kernel | 3 | 4.1440 | 12.4320 |
| 127 | draft2/Aux/ConcatD | 4 | 3.0200 | 12.0800 |
| 128 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.7390 | 11.7390 |
| 129 | verify/Aux/FloorMod | 6 | 1.9353 | 11.6120 |
| 130 | draft2/Aux/GreaterEqual | 8 | 1.4507 | 11.6060 |
| 131 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 11.5290 | 11.5290 |
| 132 | draft2/HC/_hc_combine_norm_kernel | 2 | 5.7240 | 11.4480 |
| 133 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.2000 | 11.2000 |
| 134 | draft1/Aux/NotEqual | 1 | 10.9320 | 10.9320 |
| 135 | draft2/Aux/NotEqual | 1 | 10.9070 | 10.9070 |
| 136 | verify/Aux/Slice | 4 | 2.7260 | 10.9040 |
| 137 | verify/Sampling/_categorical_finalize_kernel | 1 | 10.4030 | 10.4030 |
| 138 | verify/Aux/ViewCopy | 4 | 2.5677 | 10.2710 |
| 139 | draft2/Aux/Less | 6 | 1.7078 | 10.2470 |
| 140 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 5.1130 | 10.2260 |
| 141 | draft2/Aux/AxpyV2 | 2 | 4.7075 | 9.4150 |
| 142 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.5160 | 9.0320 |
| 143 | verify/QSA.projection/MatMulV3 | 1 | 8.9590 | 8.9590 |
| 144 | verify/Aux/_compute_slot_mappings_kernel | 1 | 8.7770 | 8.7770 |
| 145 | draft2/Aux/TensorMove | 1 | 8.6170 | 8.6170 |
| 146 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.2980 | 8.2980 |
| 147 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 8.2880 | 8.2880 |
| 148 | draft1/Sampling/MaskedFill | 1 | 8.2780 | 8.2780 |
| 149 | draft2/Sampling/MaskedFill | 1 | 8.0730 | 8.0730 |
| 150 | verify/Aux/_gather_block_tables_kernel | 1 | 7.8790 | 7.8790 |
| 151 | draft2/Aux/Range | 4 | 1.9275 | 7.7100 |
| 152 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 7.5890 | 7.5890 |
| 153 | verify/Sampling/_post_update_kernel | 1 | 7.5420 | 7.5420 |
| 154 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 3.7035 | 7.4070 |
| 155 | verify/Aux/TensorMove | 2 | 3.6750 | 7.3500 |
| 156 | verify/PLE/_ple_ngram_ids_kernel | 1 | 7.0840 | 7.0840 |
| 157 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 7.0220 | 7.0220 |
| 158 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 6.9240 | 6.9240 |
| 159 | verify/Aux/Mul | 4 | 1.7012 | 6.8050 |
| 160 | draft1/Router/MoeGatingTopK | 1 | 6.7110 | 6.7110 |
| 161 | draft1/Aux/DynamicMxQuant | 1 | 6.5900 | 6.5900 |
| 162 | draft1/Routed.activation/SwigluGroupQuant | 1 | 6.4990 | 6.4990 |
| 163 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 6.4300 | 6.4300 |
| 164 | draft2/Routed.activation/SwigluGroupQuant | 1 | 6.2440 | 6.2440 |
| 165 | draft2/Aux/ViewCopy | 2 | 3.0470 | 6.0940 |
| 166 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 6.0650 | 6.0650 |
| 167 | draft1/Aux/GatherV2 | 1 | 6.0480 | 6.0480 |
| 168 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 6.0420 | 6.0420 |
| 169 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 6.0410 | 6.0410 |
| 170 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 6.0180 | 6.0180 |
| 171 | draft1/Shared.quant/DynamicMxQuant | 1 | 5.8990 | 5.8990 |
| 172 | verify/Aux/Greater | 3 | 1.9477 | 5.8430 |
| 173 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 5.7490 | 5.7490 |
| 174 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.6830 | 5.6830 |
| 175 | draft1/Aux/Cast | 3 | 1.8780 | 5.6340 |
| 176 | draft1/Router/MatMulV3 | 1 | 5.5950 | 5.5950 |
| 177 | draft2/Aux/DynamicMxQuant | 1 | 5.5770 | 5.5770 |
| 178 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 5.4720 | 5.4720 |
| 179 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.3950 | 5.3950 |
| 180 | draft1/Aux/Sub | 2 | 2.6685 | 5.3370 |
| 181 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.7773 | 5.3320 |
| 182 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.3170 | 5.3170 |
| 183 | draft2/Aux/FloorMod | 3 | 1.7717 | 5.3150 |
| 184 | draft2/Aux/AscendQuantV2 | 1 | 5.0910 | 5.0910 |
| 185 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.0560 | 5.0560 |
| 186 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.0260 | 5.0260 |
| 187 | draft1/QSA.gate/Sigmoid | 1 | 4.9780 | 4.9780 |
| 188 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 4.9700 | 4.9700 |
| 189 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.9680 | 4.9680 |
| 190 | draft2/Aux/Greater | 2 | 2.4445 | 4.8890 |
| 191 | draft2/Shared.quant/DynamicMxQuant | 1 | 4.8540 | 4.8540 |
| 192 | draft2/QSA.gate/Sigmoid | 1 | 4.8230 | 4.8230 |
| 193 | draft1/Aux/Fill | 3 | 1.6063 | 4.8190 |
| 194 | draft1/QSA.rotation/TensorMove | 1 | 4.8110 | 4.8110 |
| 195 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 4.7610 | 4.7610 |
| 196 | draft2/Router/MoeGatingTopK | 1 | 4.7360 | 4.7360 |
| 197 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 4.6970 | 4.6970 |
| 198 | verify/Aux/Transpose | 1 | 4.6670 | 4.6670 |
| 199 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 4.6200 | 4.6200 |
| 200 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.6040 | 4.6040 |
| 201 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.5770 | 4.5770 |
| 202 | draft1/HC/_hc_silu_kernel | 1 | 4.5650 | 4.5650 |
| 203 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 4.5150 | 4.5150 |
| 204 | draft1/Aux/AscendQuantV2 | 1 | 4.4690 | 4.4690 |
| 205 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 4.4490 | 4.4490 |
| 206 | verify/Aux/Cumsum | 2 | 2.2010 | 4.4020 |
| 207 | verify/Aux/Tile | 1 | 4.4000 | 4.4000 |
| 208 | verify/HC/_hc_silu_kernel | 1 | 4.3670 | 4.3670 |
| 209 | draft2/Router/MatMulV3 | 1 | 4.3600 | 4.3600 |
| 210 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.3320 | 4.3320 |
| 211 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 4.1950 | 4.1950 |
| 212 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 4.1470 | 4.1470 |
| 213 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.1410 | 4.1410 |
| 214 | draft1/Aux/ViewCopy | 1 | 4.1160 | 4.1160 |
| 215 | verify/Aux/MaskedFill | 2 | 2.0520 | 4.1040 |
| 216 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 4.0580 | 4.0580 |
| 217 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 4.0380 | 4.0380 |
| 218 | draft2/Shared.activation/SwigluGroupQuant | 1 | 3.9700 | 3.9700 |
| 219 | verify/Aux/Equal | 2 | 1.9720 | 3.9440 |
| 220 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 3.9400 | 3.9400 |
| 221 | verify/Aux/ReduceSum | 1 | 3.9230 | 3.9230 |
| 222 | verify/Aux/_prepare_rope_positions_kernel | 1 | 3.8930 | 3.8930 |
| 223 | draft2/Aux/IndexPutV2 | 1 | 3.7780 | 3.7780 |
| 224 | draft1/QSA.gate/Mul | 1 | 3.6930 | 3.6930 |
| 225 | draft2/Aux/Minimum | 2 | 1.8400 | 3.6800 |
| 226 | draft1/Shared.gate/MatMulV3 | 1 | 3.5920 | 3.5920 |
| 227 | draft2/Shared.gate/MatMulV3 | 1 | 3.5480 | 3.5480 |
| 228 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.5200 | 3.5200 |
| 229 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.2980 | 3.2980 |
| 230 | draft2/QSA.gate/Mul | 1 | 3.2900 | 3.2900 |
| 231 | verify/Aux/NotEqual | 1 | 3.1390 | 3.1390 |
| 232 | verify/Aux/_expand_idx_mapping_kernel | 1 | 3.1050 | 3.1050 |
| 233 | draft2/Aux/Equal | 1 | 3.0700 | 3.0700 |
| 234 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 2.9970 | 2.9970 |
| 235 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.9340 | 2.9340 |
| 236 | draft2/HC/_hc_silu_kernel | 1 | 2.7970 | 2.7970 |
| 237 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.6960 | 2.6960 |
| 238 | draft2/Aux/MaskedFill | 1 | 2.4590 | 2.4590 |
| 239 | draft2/Aux/BroadcastTo | 1 | 2.3840 | 2.3840 |
| 240 | draft1/Aux/BroadcastTo | 1 | 2.2760 | 2.2760 |
| 241 | draft2/Aux/Cumsum | 1 | 2.0590 | 2.0590 |
| 242 | draft1/Router.cast/Cast | 1 | 1.9670 | 1.9670 |
| 243 | draft2/Router.cast/Cast | 1 | 1.8480 | 1.8480 |

</details>

<details><summary>代表步 34 · T / T2 / 活跃 90 / 32 / 30</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 307.0458 | 3070.4580 |
| 2 | verify/Routed.GMM1/GroupedMatmul | 40 | 72.8906 | 2915.6240 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 69.0083 | 2070.2500 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40 | 47.6169 | 1904.6760 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 153.3947 | 1533.9470 |
| 6 | verify/HC/MatMulV3.272 | 80 | 10.2793 | 822.3400 |
| 7 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 258.2223 | 774.6670 |
| 8 | verify/Router/MoeInitRoutingV3 | 40 | 18.3786 | 735.1450 |
| 9 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79 | 8.8227 | 696.9960 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 10.4620 | 627.7220 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81 | 6.3332 | 512.9920 |
| 12 | verify/HC/MatMulV3.8192 | 81 | 5.7428 | 465.1630 |
| 13 | verify/GDN/CausalConv1d | 30 | 13.7526 | 412.5780 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 13.2844 | 398.5310 |
| 15 | verify/HC/_hc_down_silu_inject_kernel | 80 | 4.8095 | 384.7620 |
| 16 | verify/Logits/MatMulV3 | 1 | 369.7490 | 369.7490 |
| 17 | draft1/Logits/MatMulV3 | 1 | 340.5120 | 340.5120 |
| 18 | draft2/Logits/MatMulV3 | 1 | 337.3370 | 337.3370 |
| 19 | verify/PD/HixlBatchGet | 4 | 77.7583 | 311.0330 |
| 20 | draft1/QSA/GenericBlockSparseAttention | 1 | 308.6500 | 308.6500 |
| 21 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.0274 | 281.0970 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40 | 6.4900 | 259.6020 |
| 23 | verify/Router/MoeGatingTopK | 40 | 6.0740 | 242.9590 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 5.7262 | 229.0470 |
| 25 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 11.2110 | 224.2190 |
| 26 | verify/Shared.quant/DynamicMxQuant | 40 | 5.4062 | 216.2460 |
| 27 | verify/Router/MatMulV3 | 40 | 5.4039 | 216.1570 |
| 28 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 4.4251 | 177.0050 |
| 29 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 176.9530 | 176.9530 |
| 30 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 5.6081 | 168.2440 |
| 31 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 166.6000 | 166.6000 |
| 32 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 4.1343 | 165.3730 |
| 33 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.0620 | 162.4780 |
| 34 | verify/GDN.verify_init/ZerosLike | 30 | 5.0440 | 151.3200 |
| 35 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 4.9174 | 147.5220 |
| 36 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 4.7375 | 142.1240 |
| 37 | verify/Shared.gate/MatMulV3 | 40 | 3.4467 | 137.8670 |
| 38 | draft2/QSA/GenericBlockSparseAttention | 1 | 131.0970 | 131.0970 |
| 39 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 13.0812 | 130.8120 |
| 40 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 11.8404 | 118.4040 |
| 41 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 10.9504 | 109.5040 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.2573 | 105.1460 |
| 43 | draft1/Routed.GMM1/GroupedMatmul | 1 | 88.8610 | 88.8610 |
| 44 | verify/Router.cast/Cast | 39 | 1.7684 | 68.9670 |
| 45 | verify/Aux/Cast | 50 | 1.3696 | 68.4820 |
| 46 | draft2/Routed.GMM1/GroupedMatmul | 1 | 63.3560 | 63.3560 |
| 47 | verify/Aux/DynamicMxQuant | 10 | 6.3144 | 63.1440 |
| 48 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 61.8000 | 61.8000 |
| 49 | verify/Aux/SearchSorted | 2 | 29.3695 | 58.7390 |
| 50 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 5.8435 | 58.4350 |
| 51 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 58.0750 | 58.0750 |
| 52 | draft1/Routed.GMM2/GroupedMatmul | 1 | 56.6680 | 56.6680 |
| 53 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 5.6259 | 56.2590 |
| 54 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 52.7760 | 52.7760 |
| 55 | verify/Aux/AscendQuantV2 | 10 | 4.9199 | 49.1990 |
| 56 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 4.8338 | 48.3380 |
| 57 | verify/QSA.query.quant/DynamicMxQuant | 10 | 4.8202 | 48.2020 |
| 58 | verify/Sampling/_resample_kernel | 1 | 47.3320 | 47.3320 |
| 59 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 43.3000 | 43.3000 |
| 60 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 42.6970 | 42.6970 |
| 61 | draft2/Routed.GMM2/GroupedMatmul | 1 | 41.9050 | 41.9050 |
| 62 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 41.7760 | 41.7760 |
| 63 | verify/QSA.rotation/TensorMove | 10 | 4.0129 | 40.1290 |
| 64 | draft2/Aux/SearchSorted | 1 | 39.3630 | 39.3630 |
| 65 | commit/GDN.state/compact_dma_kernel | 3 | 12.9430 | 38.8290 |
| 66 | verify/Aux/GatherV2 | 17 | 2.2576 | 38.3800 |
| 67 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 3.8292 | 38.2920 |
| 68 | verify/Aux/ClipByValueV2 | 22 | 1.7088 | 37.5930 |
| 69 | verify/Aux/Sub | 27 | 1.3277 | 35.8490 |
| 70 | draft2/Aux/Cast | 27 | 1.2973 | 35.0280 |
| 71 | verify/Aux/Fill | 24 | 1.4427 | 34.6250 |
| 72 | verify/PLE/_ple_conv_spec_kernel | 1 | 34.2160 | 34.2160 |
| 73 | draft1/QSA.projection/MatMulV3 | 3 | 11.2470 | 33.7410 |
| 74 | verify/Aux/Index | 9 | 3.4441 | 30.9970 |
| 75 | draft2/Aux/Mul | 10 | 3.0885 | 30.8850 |
| 76 | draft2/Aux/Add | 16 | 1.8942 | 30.3080 |
| 77 | verify/Aux/FloorDiv | 16 | 1.8669 | 29.8710 |
| 78 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 29.3760 | 29.3760 |
| 79 | draft1/Aux/Mul | 8 | 3.6569 | 29.2550 |
| 80 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 9.2310 | 27.6930 |
| 81 | verify/Aux/Add | 16 | 1.6177 | 25.8830 |
| 82 | verify/PLE/MatMulV3 | 1 | 25.7280 | 25.7280 |
| 83 | draft2/QSA.projection/MatMulV3 | 3 | 8.5653 | 25.6960 |
| 84 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 8.3530 | 25.0590 |
| 85 | verify/PLE/_lookup_quantized | 1 | 22.9350 | 22.9350 |
| 86 | draft2/Aux/RmsNorm | 4 | 5.5088 | 22.0350 |
| 87 | draft1/Aux/Add | 8 | 2.7345 | 21.8760 |
| 88 | draft1/Aux/TensorMove | 5 | 4.3618 | 21.8090 |
| 89 | draft1/HC/MatMulV3.272 | 2 | 10.3780 | 20.7560 |
| 90 | verify/Aux/SelectV2 | 13 | 1.5344 | 19.9470 |
| 91 | draft2/Aux/Sub | 12 | 1.6257 | 19.5080 |
| 92 | draft1/HC/_hc_gate_mix_kernel | 3 | 6.4347 | 19.3040 |
| 93 | draft1/Router/MoeInitRoutingV3 | 1 | 19.2260 | 19.2260 |
| 94 | verify/Aux/LogicalAnd | 15 | 1.2801 | 19.2010 |
| 95 | draft2/Aux/GatherV2 | 10 | 1.9123 | 19.1230 |
| 96 | draft1/Aux/RmsNorm | 4 | 4.7497 | 18.9990 |
| 97 | draft1/Aux/Index | 4 | 4.7233 | 18.8930 |
| 98 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2 | 9.4290 | 18.8580 |
| 99 | draft2/HC/MatMulV3.272 | 2 | 9.3155 | 18.6310 |
| 100 | draft2/Aux/Fill | 13 | 1.4178 | 18.4320 |
| 101 | draft2/Router/MoeInitRoutingV3 | 1 | 18.0700 | 18.0700 |
| 102 | verify/Aux/GreaterEqual | 13 | 1.3508 | 17.5600 |
| 103 | draft1/HC/MatMulV3.8192 | 3 | 5.7927 | 17.3780 |
| 104 | draft2/Aux/Index | 5 | 3.4206 | 17.1030 |
| 105 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 5.6590 | 16.9770 |
| 106 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.2877 | 15.8630 |
| 107 | draft2/Aux/ClipByValueV2 | 10 | 1.5590 | 15.5900 |
| 108 | verify/Aux/Range | 9 | 1.7276 | 15.5480 |
| 109 | verify/Aux/Less | 10 | 1.5518 | 15.5180 |
| 110 | draft2/Aux/Slice | 4 | 3.7465 | 14.9860 |
| 111 | draft2/HC/MatMulV3.8192 | 3 | 4.9357 | 14.8070 |
| 112 | draft2/HC/_hc_gate_mix_kernel | 3 | 4.7677 | 14.3030 |
| 113 | draft1/Sampling/ArgMaxV2 | 1 | 14.1130 | 14.1130 |
| 114 | draft2/Aux/FloorDiv | 8 | 1.7563 | 14.0500 |
| 115 | verify/PLE/_ple_gate_kernel | 1 | 14.0410 | 14.0410 |
| 116 | draft1/Aux/Slice | 4 | 3.4640 | 13.8560 |
| 117 | draft2/Sampling/ArgMaxV2 | 1 | 13.5860 | 13.5860 |
| 118 | draft1/Aux/ConcatD | 4 | 3.3505 | 13.4020 |
| 119 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2 | 6.6450 | 13.2900 |
| 120 | verify/Aux/AxpyV2 | 3 | 4.4270 | 13.2810 |
| 121 | verify/Aux/BroadcastTo | 5 | 2.6190 | 13.0950 |
| 122 | draft2/Aux/ConcatD | 4 | 3.2643 | 13.0570 |
| 123 | draft2/Aux/SelectV2 | 7 | 1.8144 | 12.7010 |
| 124 | draft2/Aux/LogicalAnd | 10 | 1.2698 | 12.6980 |
| 125 | verify/Aux/FloorMod | 6 | 2.0222 | 12.1330 |
| 126 | draft2/Aux/GreaterEqual | 8 | 1.4395 | 11.5160 |
| 127 | verify/Aux/Minimum | 6 | 1.8922 | 11.3530 |
| 128 | verify/Aux/Slice | 4 | 2.8225 | 11.2900 |
| 129 | draft2/HC/_hc_combine_norm_kernel | 2 | 5.6240 | 11.2480 |
| 130 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 11.0700 | 11.0700 |
| 131 | verify/Aux/_token_request_mapping_kernel | 3 | 3.6470 | 10.9410 |
| 132 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 10.8580 | 10.8580 |
| 133 | draft2/Aux/NotEqual | 1 | 10.8230 | 10.8230 |
| 134 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 10.8080 | 10.8080 |
| 135 | draft1/Aux/NotEqual | 1 | 10.6490 | 10.6490 |
| 136 | draft2/Aux/Less | 6 | 1.7103 | 10.2620 |
| 137 | draft1/HC/_hc_down_silu_inject_kernel | 2 | 5.0710 | 10.1420 |
| 138 | verify/Aux/ViewCopy | 4 | 2.5072 | 10.0290 |
| 139 | verify/Sampling/_categorical_finalize_kernel | 1 | 9.9140 | 9.9140 |
| 140 | verify/QSA.projection/MatMulV3 | 1 | 9.5720 | 9.5720 |
| 141 | draft2/Aux/AxpyV2 | 2 | 4.6550 | 9.3100 |
| 142 | draft2/Aux/_token_request_mapping_kernel | 2 | 4.4610 | 8.9220 |
| 143 | verify/Aux/_compute_slot_mappings_kernel | 1 | 8.8430 | 8.8430 |
| 144 | draft2/Aux/TensorMove | 1 | 8.7770 | 8.7770 |
| 145 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.3470 | 8.3470 |
| 146 | draft1/Sampling/MaskedFill | 1 | 8.2270 | 8.2270 |
| 147 | draft2/Sampling/MaskedFill | 1 | 8.1970 | 8.1970 |
| 148 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 8.1650 | 8.1650 |
| 149 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 3.9360 | 7.8720 |
| 150 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 7.5400 | 7.5400 |
| 151 | draft2/Aux/Range | 4 | 1.8733 | 7.4930 |
| 152 | draft1/Router/MoeGatingTopK | 1 | 7.3970 | 7.3970 |
| 153 | verify/Sampling/_post_update_kernel | 1 | 7.2000 | 7.2000 |
| 154 | verify/Aux/_gather_block_tables_kernel | 1 | 7.0450 | 7.0450 |
| 155 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 6.9480 | 6.9480 |
| 156 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 6.7590 | 6.7590 |
| 157 | verify/PLE/_ple_ngram_ids_kernel | 1 | 6.6460 | 6.6460 |
| 158 | draft2/Routed.activation/SwigluGroupQuant | 1 | 6.6310 | 6.6310 |
| 159 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 6.4510 | 6.4510 |
| 160 | verify/Aux/Mul | 4 | 1.6030 | 6.4120 |
| 161 | draft1/Routed.activation/SwigluGroupQuant | 1 | 6.2810 | 6.2810 |
| 162 | draft2/Aux/DynamicMxQuant | 1 | 6.2580 | 6.2580 |
| 163 | draft2/Aux/ViewCopy | 2 | 3.1265 | 6.2530 |
| 164 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 6.0150 | 6.0150 |
| 165 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 5.9760 | 5.9760 |
| 166 | draft1/Aux/Cast | 3 | 1.9543 | 5.8630 |
| 167 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 5.8450 | 5.8450 |
| 168 | draft1/Aux/DynamicMxQuant | 1 | 5.8370 | 5.8370 |
| 169 | verify/HC/_hc_combine_final_rowpair_kernel | 1 | 5.7800 | 5.7800 |
| 170 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 5.7310 | 5.7310 |
| 171 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 5.7210 | 5.7210 |
| 172 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 5.6720 | 5.6720 |
| 173 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 5.6070 | 5.6070 |
| 174 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 5.5860 | 5.5860 |
| 175 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.5840 | 5.5840 |
| 176 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 1.8537 | 5.5610 |
| 177 | draft2/Aux/FloorMod | 3 | 1.8523 | 5.5570 |
| 178 | verify/Aux/Greater | 3 | 1.8423 | 5.5270 |
| 179 | draft1/Aux/Sub | 2 | 2.7275 | 5.4550 |
| 180 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 5.3840 | 5.3840 |
| 181 | draft1/Router/MatMulV3 | 1 | 5.3830 | 5.3830 |
| 182 | draft1/Aux/GatherV2 | 1 | 5.3590 | 5.3590 |
| 183 | verify/Aux/ZerosLike | 1 | 5.2710 | 5.2710 |
| 184 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 5.1440 | 5.1440 |
| 185 | verify/Aux/Transpose | 1 | 5.1370 | 5.1370 |
| 186 | draft2/Aux/AscendQuantV2 | 1 | 5.1360 | 5.1360 |
| 187 | draft1/Shared.quant/DynamicMxQuant | 1 | 4.9220 | 4.9220 |
| 188 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 4.9150 | 4.9150 |
| 189 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 4.8980 | 4.8980 |
| 190 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 4.8300 | 4.8300 |
| 191 | draft2/Router/MoeGatingTopK | 1 | 4.7850 | 4.7850 |
| 192 | draft2/QSA.gate/Sigmoid | 1 | 4.7690 | 4.7690 |
| 193 | draft1/QSA.rotation/TensorMove | 1 | 4.7360 | 4.7360 |
| 194 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 4.7080 | 4.7080 |
| 195 | draft2/Shared.quant/DynamicMxQuant | 1 | 4.6440 | 4.6440 |
| 196 | draft1/Aux/Fill | 3 | 1.5477 | 4.6430 |
| 197 | verify/Aux/Cumsum | 2 | 2.3150 | 4.6300 |
| 198 | verify/Aux/Tile | 1 | 4.6260 | 4.6260 |
| 199 | draft1/Aux/AscendQuantV2 | 1 | 4.5980 | 4.5980 |
| 200 | draft2/Aux/Greater | 2 | 2.2780 | 4.5560 |
| 201 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.4900 | 4.4900 |
| 202 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 4.4600 | 4.4600 |
| 203 | draft1/HC/_hc_silu_kernel | 1 | 4.4580 | 4.4580 |
| 204 | draft1/QSA.gate/Sigmoid | 1 | 4.4160 | 4.4160 |
| 205 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.3900 | 4.3900 |
| 206 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 4.3680 | 4.3680 |
| 207 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 4.3160 | 4.3160 |
| 208 | draft2/Router/MatMulV3 | 1 | 4.2100 | 4.2100 |
| 209 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.1960 | 4.1960 |
| 210 | verify/Aux/MaskedFill | 2 | 2.0830 | 4.1660 |
| 211 | verify/HC/_hc_silu_kernel | 1 | 4.0830 | 4.0830 |
| 212 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 4.0490 | 4.0490 |
| 213 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 4.0200 | 4.0200 |
| 214 | verify/Aux/_prepare_rope_positions_kernel | 1 | 3.9670 | 3.9670 |
| 215 | verify/Aux/Equal | 2 | 1.9710 | 3.9420 |
| 216 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 3.9370 | 3.9370 |
| 217 | draft1/Aux/ViewCopy | 1 | 3.9100 | 3.9100 |
| 218 | draft1/Shared.gate/MatMulV3 | 1 | 3.8760 | 3.8760 |
| 219 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 3.8570 | 3.8570 |
| 220 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 3.8280 | 3.8280 |
| 221 | draft2/Shared.activation/SwigluGroupQuant | 1 | 3.7640 | 3.7640 |
| 222 | draft2/Aux/IndexPutV2 | 1 | 3.6960 | 3.6960 |
| 223 | draft2/Aux/Minimum | 2 | 1.7745 | 3.5490 |
| 224 | verify/Aux/ReduceSum | 1 | 3.5470 | 3.5470 |
| 225 | draft1/QSA.gate/Mul | 1 | 3.5280 | 3.5280 |
| 226 | verify/Aux/TensorMove | 1 | 3.4800 | 3.4800 |
| 227 | verify/Aux/_expand_idx_mapping_kernel | 1 | 3.4460 | 3.4460 |
| 228 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 3.4210 | 3.4210 |
| 229 | draft2/Shared.gate/MatMulV3 | 1 | 3.3600 | 3.3600 |
| 230 | draft2/QSA.gate/Mul | 1 | 3.3540 | 3.3540 |
| 231 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.2320 | 3.2320 |
| 232 | draft2/HC/_hc_silu_kernel | 1 | 2.9350 | 2.9350 |
| 233 | draft2/Aux/Equal | 1 | 2.8960 | 2.8960 |
| 234 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 2.7240 | 2.7240 |
| 235 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.7110 | 2.7110 |
| 236 | verify/Aux/NotEqual | 1 | 2.6650 | 2.6650 |
| 237 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.5780 | 2.5780 |
| 238 | draft2/Aux/MaskedFill | 1 | 2.4730 | 2.4730 |
| 239 | draft1/Aux/BroadcastTo | 1 | 2.2130 | 2.2130 |
| 240 | draft2/Aux/Cumsum | 1 | 2.2020 | 2.2020 |
| 241 | draft1/Router.cast/Cast | 1 | 2.1820 | 2.1820 |
| 242 | draft2/Aux/BroadcastTo | 1 | 2.1310 | 2.1310 |
| 243 | draft2/Router.cast/Cast | 1 | 2.0570 | 2.0570 |

</details>

### observed · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 331.4734 | 3314.7337 | 新 |
| 2 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 75.0905 | 3003.6204 | 新 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 76.2888 | 2288.6649 | 新 |
| 4 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 49.3878 | 1975.5116 | 新 |
| 5 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 168.5462 | 1685.4625 | 新 |
| 6 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 288.2573 | 864.7718 | 新 |
| 7 | verify/HC/MatMulV3.272 | 80.0000 | 10.5216 | 841.7247 | 新 |
| 8 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 9.8301 | 776.5764 | 新 |
| 9 | verify/Router/MoeInitRoutingV3 | 40.0000 | 19.2654 | 770.6148 | 新 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 10.7366 | 644.1972 | 新 |
| 11 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 6.6389 | 537.7527 | 新 |
| 12 | verify/HC/MatMulV3.8192 | 81.0000 | 5.8863 | 476.7866 | 新 |
| 13 | verify/GDN/CausalConv1d | 30.0000 | 15.1317 | 453.9503 | 新 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 13.6248 | 408.7443 | 新 |
| 15 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 4.8070 | 384.5593 | 新 |
| 16 | verify/Logits/MatMulV3 | 1.0000 | 351.8215 | 351.8215 | 新 |

T_stage = Top16 + Tail − O + G = 18779.4926 + 8634.2225 − 407.3768 + 3479.0058 = **30485.3442 µs**。W=27413.7151，U=27006.3384。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 337.0660 | 337.0660 | 新 |
| 18 | verify/PD/HixlBatchGet | 3.7463 | 83.8057 | 313.9588 | 新 |
| 19 | draft1/Logits/MatMulV3 | 1.0000 | 308.0157 | 308.0157 | 新 |
| 20 | draft2/Logits/MatMulV3 | 1.0000 | 306.3228 | 306.3228 | 新 |
| 21 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 7.1978 | 287.9113 | 新 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 6.5901 | 263.6024 | 新 |
| 23 | verify/Router/MoeGatingTopK | 40.0000 | 6.5408 | 261.6303 | 新 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 5.9300 | 237.1984 | 新 |
| 25 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 11.6003 | 232.0067 | 新 |
| 26 | verify/Shared.quant/DynamicMxQuant | 39.8806 | 5.3069 | 211.6404 | 新 |
| 27 | verify/Router/MatMulV3 | 40.0000 | 5.0738 | 202.9519 | 新 |
| 28 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 193.6484 | 193.6484 | 新 |
| 29 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 4.7930 | 191.7192 | 新 |
| 30 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 183.0053 | 183.0053 | 新 |
| 31 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 5.9107 | 177.3200 | 新 |
| 32 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.3791 | 175.1627 | 新 |
| 33 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 4.2944 | 171.7772 | 新 |
| 34 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 159.0670 | 159.0670 | 新 |
| 35 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 5.2238 | 156.7137 | 新 |
| 36 | verify/GDN.verify_init/ZerosLike | 29.9254 | 5.0978 | 152.5529 | 新 |
| 37 | verify/Shared.gate/MatMulV3 | 40.0000 | 3.4825 | 139.2994 | 新 |
| 38 | verify/GDN.projection.quant/DynamicMxQuant | 30.0896 | 4.5735 | 137.6154 | 新 |
| 39 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 13.3139 | 133.1394 | 新 |
| 40 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 12.1265 | 121.2651 | 新 |
| 41 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 11.5090 | 115.0896 | 新 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 20.0299 | 5.2558 | 105.2720 | 新 |
| 43 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 83.6601 | 83.6601 | 新 |
| 44 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 3.2836 | 21.4945 | 70.5790 | 新 |
| 45 | verify/Router.cast/Cast | 39.6866 | 1.7519 | 69.5277 | 新 |
| 46 | verify/Aux/Cast | 49.3134 | 1.3888 | 68.4858 | 新 |
| 47 | verify/Aux/SearchSorted | 2.0000 | 31.0816 | 62.1631 | 新 |
| 48 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 6.1155 | 61.1551 | 新 |
| 49 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 60.8786 | 60.8786 | 新 |
| 50 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 59.8189 | 59.8189 | 新 |
| 51 | verify/Aux/DynamicMxQuant | 10.0149 | 5.9279 | 59.3676 | 新 |
| 52 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 57.3196 | 57.3196 | 新 |
| 53 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 5.5167 | 55.1666 | 新 |
| 54 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 54.5796 | 54.5796 | 新 |
| 55 | verify/Sampling/_resample_kernel | 1.0000 | 52.7305 | 52.7305 | 新 |
| 56 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 51.2452 | 51.2452 | 新 |
| 57 | verify/Aux/AscendQuantV2 | 10.0000 | 5.0221 | 50.2210 | 新 |
| 58 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 5.0076 | 50.0757 | 新 |
| 59 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 48.3341 | 48.3341 | 新 |
| 60 | verify/QSA.query.quant/DynamicMxQuant | 9.9851 | 4.8127 | 48.0556 | 新 |
| 61 | verify/Aux/Fill | 32.8806 | 1.3945 | 45.8515 | 新 |
| 62 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 44.6635 | 44.6635 | 新 |
| 63 | commit/GDN.state/compact_dma_kernel | 3.0000 | 14.0505 | 42.1516 | 新 |
| 64 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 42.1089 | 42.1089 | 新 |
| 65 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 41.2070 | 41.2070 | 新 |
| 66 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.1043 | 41.0432 | 新 |
| 67 | verify/QSA.rotation/TensorMove | 9.8358 | 4.1110 | 40.4354 | 新 |
| 68 | draft2/Aux/SearchSorted | 1.0000 | 39.5404 | 39.5404 | 新 |
| 69 | verify/Aux/GatherV2 | 17.0000 | 2.3079 | 39.2339 | 新 |
| 70 | verify/Aux/ClipByValueV2 | 22.0000 | 1.7349 | 38.1688 | 新 |
| 71 | verify/Aux/Sub | 27.0000 | 1.3957 | 37.6844 | 新 |
| 72 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 37.6491 | 37.6491 | 新 |
| 73 | draft2/Aux/Cast | 27.0000 | 1.2907 | 34.8484 | 新 |
| 74 | draft1/QSA.projection/MatMulV3 | 3.0000 | 11.5337 | 34.6010 | 新 |
| 75 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 32.0230 | 32.0230 | 新 |
| 76 | draft2/Aux/Mul | 10.0000 | 3.1790 | 31.7905 | 新 |
| 77 | verify/Aux/Index | 9.0000 | 3.4937 | 31.4431 | 新 |
| 78 | draft1/Aux/Mul | 8.0000 | 3.8232 | 30.5856 | 新 |
| 79 | draft2/Aux/Add | 16.0000 | 1.8293 | 29.2686 | 新 |
| 80 | verify/Aux/FloorDiv | 16.0000 | 1.8241 | 29.1857 | 新 |
| 81 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 9.4704 | 28.4113 | 新 |
| 82 | verify/Aux/Add | 16.2985 | 1.6983 | 27.6794 | 新 |
| 83 | draft2/QSA.projection/MatMulV3 | 3.0000 | 8.7099 | 26.1296 | 新 |
| 84 | verify/PLE/MatMulV3 | 1.0000 | 24.9568 | 24.9568 | 新 |
| 85 | verify/PLE/_lookup_quantized | 1.0000 | 24.6343 | 24.6343 | 新 |
| 86 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.1906 | 24.5718 | 新 |
| 87 | draft1/Aux/TensorMove | 5.0149 | 4.6412 | 23.2753 | 新 |
| 88 | draft1/HC/MatMulV3.272 | 2.0000 | 11.0325 | 22.0649 | 新 |
| 89 | draft1/Aux/Add | 8.0000 | 2.7217 | 21.7735 | 新 |
| 90 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 21.5472 | 21.5472 | 新 |
| 91 | draft2/Aux/RmsNorm | 4.0000 | 5.2332 | 20.9328 | 新 |
| 92 | verify/Aux/SelectV2 | 13.0000 | 1.6101 | 20.9313 | 新 |
| 93 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.4232 | 20.8464 | 新 |
| 94 | draft2/Aux/Sub | 12.0000 | 1.6710 | 20.0521 | 新 |
| 95 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 6.5823 | 19.7469 | 新 |
| 96 | draft1/Aux/RmsNorm | 4.0000 | 4.8734 | 19.4936 | 新 |
| 97 | draft2/HC/MatMulV3.272 | 2.0000 | 9.5901 | 19.1802 | 新 |
| 98 | draft2/Aux/GatherV2 | 10.0000 | 1.8816 | 18.8163 | 新 |
| 99 | draft1/HC/MatMulV3.8192 | 3.0000 | 6.1143 | 18.3429 | 新 |
| 100 | verify/Aux/LogicalAnd | 15.0000 | 1.2202 | 18.3031 | 新 |
| 101 | draft2/Aux/Fill | 13.0000 | 1.3964 | 18.1531 | 新 |
| 102 | verify/Aux/GreaterEqual | 13.0000 | 1.3832 | 17.9820 | 新 |
| 103 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 17.8749 | 17.8749 | 新 |
| 104 | draft1/Aux/Index | 4.0000 | 4.4140 | 17.6558 | 新 |
| 105 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.6478 | 16.9435 | 新 |
| 106 | draft2/Aux/Index | 5.0000 | 3.3789 | 16.8944 | 新 |
| 107 | verify/Aux/Range | 9.2985 | 1.7121 | 15.9197 | 新 |
| 108 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.5858 | 15.8580 | 新 |
| 109 | verify/Aux/Less | 10.0000 | 1.5854 | 15.8535 | 新 |
| 110 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 5.1746 | 15.5237 | 新 |
| 111 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.1271 | 15.3814 | 新 |
| 112 | draft1/Sampling/ArgMaxV2 | 1.0000 | 15.1239 | 15.1239 | 新 |
| 113 | draft2/Sampling/ArgMaxV2 | 1.0000 | 15.1062 | 15.1062 | 新 |
| 114 | draft2/HC/MatMulV3.8192 | 3.0000 | 5.0334 | 15.1003 | 新 |
| 115 | verify/PLE/_ple_gate_kernel | 1.0000 | 14.9282 | 14.9282 | 新 |
| 116 | draft2/Aux/FloorDiv | 8.0000 | 1.8390 | 14.7123 | 新 |
| 117 | verify/Aux/Minimum | 7.9701 | 1.8161 | 14.4744 | 新 |
| 118 | draft1/Aux/Slice | 4.0000 | 3.6018 | 14.4072 | 新 |
| 119 | verify/Aux/BroadcastTo | 6.0299 | 2.3607 | 14.2347 | 新 |
| 120 | draft1/Aux/ConcatD | 4.0000 | 3.5126 | 14.0505 | 新 |
| 121 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 6.9642 | 13.9285 | 新 |
| 122 | draft2/Aux/Slice | 4.0000 | 3.4757 | 13.9026 | 新 |
| 123 | verify/Aux/AxpyV2 | 3.0000 | 4.5167 | 13.5502 | 新 |
| 124 | draft2/Aux/LogicalAnd | 10.0000 | 1.2827 | 12.8275 | 新 |
| 125 | draft2/Aux/SelectV2 | 7.0000 | 1.8225 | 12.7573 | 新 |
| 126 | draft2/Aux/ConcatD | 4.0000 | 3.1722 | 12.6889 | 新 |
| 127 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 4.1631 | 12.4892 | 新 |
| 128 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 6.0870 | 12.1741 | 新 |
| 129 | verify/Aux/FloorMod | 6.0000 | 1.9888 | 11.9330 | 新 |
| 130 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 11.7975 | 11.7975 | 新 |
| 131 | verify/Aux/Slice | 4.0000 | 2.9225 | 11.6900 | 新 |
| 132 | draft2/Aux/GreaterEqual | 8.0000 | 1.4536 | 11.6290 | 新 |
| 133 | draft2/Aux/NotEqual | 1.0000 | 11.4249 | 11.4249 | 新 |
| 134 | draft1/Aux/NotEqual | 1.0000 | 11.2071 | 11.2071 | 新 |
| 135 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 10.9159 | 10.9159 | 新 |
| 136 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 10.6942 | 10.6942 | 新 |
| 137 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 10.4706 | 10.4706 | 新 |
| 138 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.1939 | 10.3879 | 新 |
| 139 | draft2/Aux/Less | 6.0000 | 1.7302 | 10.3812 | 新 |
| 140 | verify/Aux/ViewCopy | 4.0000 | 2.5675 | 10.2699 | 新 |
| 141 | verify/Aux/TensorMove | 2.7463 | 3.6608 | 10.0534 | 新 |
| 142 | draft2/Aux/AxpyV2 | 2.0000 | 4.8911 | 9.7822 | 新 |
| 143 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 9.6427 | 9.6427 | 新 |
| 144 | verify/QSA.projection/MatMulV3 | 1.0000 | 9.3141 | 9.3141 | 新 |
| 145 | verify/Aux/ZerosLike | 2.7313 | 3.3218 | 9.0729 | 新 |
| 146 | draft2/Aux/TensorMove | 1.0000 | 8.8922 | 8.8922 | 新 |
| 147 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.4409 | 8.8819 | 新 |
| 148 | draft1/Sampling/MaskedFill | 1.0000 | 8.8463 | 8.8463 | 新 |
| 149 | draft2/Sampling/MaskedFill | 1.0000 | 8.8453 | 8.8453 | 新 |
| 150 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.3597 | 8.3597 | 新 |
| 151 | draft2/Aux/Range | 4.0000 | 2.0423 | 8.1694 | 新 |
| 152 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.0306 | 8.0306 | 新 |
| 153 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 3.9899 | 7.9797 | 新 |
| 154 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 7.7744 | 7.7744 | 新 |
| 155 | verify/Sampling/_post_update_kernel | 1.0000 | 7.6296 | 7.6296 | 新 |
| 156 | verify/Aux/Mul | 4.2985 | 1.7156 | 7.3745 | 新 |
| 157 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 7.3366 | 7.3366 | 新 |
| 158 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 7.2171 | 7.2171 | 新 |
| 159 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.1604 | 7.1604 | 新 |
| 160 | draft1/Router/MoeGatingTopK | 1.0000 | 6.8011 | 6.8011 | 新 |
| 161 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 6.7661 | 6.7661 | 新 |
| 162 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 6.7514 | 6.7514 | 新 |
| 163 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 6.7049 | 6.7049 | 新 |
| 164 | draft1/PD/HixlBatchGet | 0.0746 | 88.5662 | 6.6094 | 新 |
| 165 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.3071 | 6.3071 | 新 |
| 166 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.0795 | 6.0795 | 新 |
| 167 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 6.0673 | 6.0673 | 新 |
| 168 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 6.0050 | 6.0050 | 新 |
| 169 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.0037 | 6.0037 | 新 |
| 170 | verify/Aux/Greater | 3.0000 | 1.9964 | 5.9891 | 新 |
| 171 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 5.9696 | 5.9696 | 新 |
| 172 | draft2/Aux/ViewCopy | 2.0000 | 2.9766 | 5.9533 | 新 |
| 173 | draft1/Aux/Cast | 3.0149 | 1.9605 | 5.9108 | 新 |
| 174 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.6477 | 5.6477 | 新 |
| 175 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 1.8814 | 5.6442 | 新 |
| 176 | draft1/Aux/DynamicMxQuant | 1.0000 | 5.5955 | 5.5955 | 新 |
| 177 | draft1/Aux/GatherV2 | 1.0000 | 5.5690 | 5.5690 | 新 |
| 178 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.5686 | 5.5686 | 新 |
| 179 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.5101 | 5.5101 | 新 |
| 180 | draft2/Aux/FloorMod | 3.0000 | 1.8131 | 5.4394 | 新 |
| 181 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.4337 | 5.4337 | 新 |
| 182 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 5.4245 | 5.4245 | 新 |
| 183 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.4104 | 5.4104 | 新 |
| 184 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.3661 | 5.3661 | 新 |
| 185 | draft1/Aux/Sub | 2.0000 | 2.6769 | 5.3537 | 新 |
| 186 | verify/Aux/_apply_write_kernel | 1.4925 | 3.5635 | 5.3187 | 新 |
| 187 | draft1/Router/MatMulV3 | 1.0000 | 5.1439 | 5.1439 | 新 |
| 188 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.1120 | 5.1120 | 新 |
| 189 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.0961 | 5.0961 | 新 |
| 190 | verify/Aux/Tile | 1.0000 | 4.9736 | 4.9736 | 新 |
| 191 | draft2/Router/MoeGatingTopK | 1.0000 | 4.9462 | 4.9462 | 新 |
| 192 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 4.9447 | 4.9447 | 新 |
| 193 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.9253 | 4.9253 | 新 |
| 194 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 4.8525 | 4.8525 | 新 |
| 195 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.8484 | 4.8484 | 新 |
| 196 | draft1/QSA.gate/Sigmoid | 1.0000 | 4.7706 | 4.7706 | 新 |
| 197 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.7673 | 4.7673 | 新 |
| 198 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.7527 | 4.7527 | 新 |
| 199 | draft1/Aux/Fill | 3.0000 | 1.5816 | 4.7448 | 新 |
| 200 | draft1/Aux/AscendQuantV2 | 1.0000 | 4.7381 | 4.7381 | 新 |
| 201 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 4.7199 | 4.7199 | 新 |
| 202 | verify/Aux/Transpose | 1.0000 | 4.6804 | 4.6804 | 新 |
| 203 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.6657 | 4.6657 | 新 |
| 204 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 4.6646 | 4.6646 | 新 |
| 205 | draft2/Aux/Greater | 2.0000 | 2.3257 | 4.6514 | 新 |
| 206 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 4.5438 | 4.5438 | 新 |
| 207 | draft2/Router/MatMulV3 | 1.0000 | 4.4451 | 4.4451 | 新 |
| 208 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 4.4397 | 4.4397 | 新 |
| 209 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.4234 | 4.4234 | 新 |
| 210 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.3347 | 4.3347 | 新 |
| 211 | verify/Aux/Cumsum | 2.0000 | 2.1415 | 4.2830 | 新 |
| 212 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.2203 | 4.2203 | 新 |
| 213 | verify/HC/_hc_silu_kernel | 1.0000 | 4.2070 | 4.2070 | 新 |
| 214 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.1819 | 4.1819 | 新 |
| 215 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.1725 | 4.1725 | 新 |
| 216 | verify/Aux/Equal | 2.0000 | 2.0829 | 4.1657 | 新 |
| 217 | verify/Aux/MaskedFill | 2.0000 | 2.0424 | 4.0847 | 新 |
| 218 | draft1/QSA.rotation/TensorMove | 0.9851 | 4.1407 | 4.0789 | 新 |
| 219 | verify/Aux/ReduceSum | 1.0000 | 4.0736 | 4.0736 | 新 |
| 220 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.0681 | 4.0681 | 新 |
| 221 | draft1/Aux/ViewCopy | 1.0000 | 4.0638 | 4.0638 | 新 |
| 222 | draft2/Aux/IndexPutV2 | 1.0000 | 4.0310 | 4.0310 | 新 |
| 223 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 3.9817 | 3.9817 | 新 |
| 224 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 3.9653 | 3.9653 | 新 |
| 225 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 3.8967 | 3.8967 | 新 |
| 226 | draft1/QSA.gate/Mul | 1.0000 | 3.7311 | 3.7311 | 新 |
| 227 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 3.7038 | 3.7038 | 新 |
| 228 | draft1/Shared.gate/MatMulV3 | 1.0000 | 3.6464 | 3.6464 | 新 |
| 229 | draft2/Aux/Minimum | 2.0000 | 1.7763 | 3.5526 | 新 |
| 230 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 3.4702 | 3.4702 | 新 |
| 231 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.4693 | 3.4693 | 新 |
| 232 | draft2/QSA.gate/Mul | 1.0000 | 3.4554 | 3.4554 | 新 |
| 233 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 3.4474 | 3.4474 | 新 |
| 234 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.3669 | 3.3669 | 新 |
| 235 | draft2/HC/_hc_silu_kernel | 1.0000 | 2.9216 | 2.9216 | 新 |
| 236 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 2.8742 | 2.8742 | 新 |
| 237 | verify/Aux/NotEqual | 1.0000 | 2.8304 | 2.8304 | 新 |
| 238 | draft2/Aux/Equal | 1.0000 | 2.7799 | 2.7799 | 新 |
| 239 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.7224 | 2.7224 | 新 |
| 240 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5811 | 2.5811 | 新 |
| 241 | draft2/Aux/Cumsum | 1.0000 | 2.4043 | 2.4043 | 新 |
| 242 | draft2/Aux/MaskedFill | 1.0000 | 2.3559 | 2.3559 | 新 |
| 243 | draft1/Aux/BroadcastTo | 1.0000 | 2.3249 | 2.3249 | 新 |
| 244 | draft2/Aux/BroadcastTo | 1.0000 | 1.9762 | 1.9762 | 新 |
| 245 | draft1/Router.cast/Cast | 0.9851 | 1.8881 | 1.8599 | 新 |
| 246 | draft2/Router.cast/Cast | 1.0000 | 1.8436 | 1.8436 | 新 |
| 247 | verify/Aux/_prepare_prefill_inputs_kernel | 0.2985 | 3.0043 | 0.8968 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 333.9893 | 333.9893 | 17 |
| 18 | verify/PD/HixlBatchGet | 3.7463 | 83.5088 | 312.8463 | 18 |
| 19 | draft1/Logits/MatMulV3 | 1.0000 | 308.6589 | 308.6589 | 19 |
| 20 | draft2/Logits/MatMulV3 | 1.0000 | 307.0554 | 307.0554 | 20 |
| 21 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 7.1958 | 287.8320 | 21 |
| 22 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 6.5864 | 263.4577 | 22 |
| 23 | verify/Router/MoeGatingTopK | 40.0000 | 6.5510 | 262.0418 | 23 |
| 24 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 5.9421 | 237.6847 | 24 |
| 25 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 11.6027 | 232.0534 | 25 |
| 26 | verify/Shared.quant/DynamicMxQuant | 39.8806 | 5.2908 | 211.0012 | 26 |
| 27 | verify/Router/MatMulV3 | 40.0000 | 5.0724 | 202.8976 | 27 |
| 28 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 193.7051 | 193.7051 | 28 |
| 29 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 4.7892 | 191.5679 | 29 |
| 30 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 183.0683 | 183.0683 | 30 |
| 31 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 5.9181 | 177.5419 | 31 |
| 32 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.3813 | 175.2513 | 32 |
| 33 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 4.2939 | 171.7572 | 33 |
| 34 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 157.3298 | 157.3298 | 34 |
| 35 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 5.2076 | 156.2284 | 35 |
| 36 | verify/GDN.verify_init/ZerosLike | 29.9254 | 5.0903 | 152.3279 | 36 |
| 37 | verify/Shared.gate/MatMulV3 | 40.0000 | 3.4855 | 139.4202 | 37 |
| 38 | verify/GDN.projection.quant/DynamicMxQuant | 30.0896 | 4.5766 | 137.7066 | 38 |
| 39 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 13.4742 | 134.7421 | 39 |
| 40 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 12.1242 | 121.2425 | 40 |
| 41 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 11.5198 | 115.1982 | 41 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 20.0299 | 5.2457 | 105.0709 | 42 |
| 43 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 84.2203 | 84.2203 | 43 |
| 44 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 3.2836 | 21.4956 | 70.5824 | 44 |
| 45 | verify/Router.cast/Cast | 39.6866 | 1.7546 | 69.6342 | 45 |
| 46 | verify/Aux/Cast | 49.3134 | 1.3974 | 68.9119 | 46 |
| 47 | verify/Aux/SearchSorted | 2.0000 | 31.8088 | 63.6175 | 47 |
| 48 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 62.6488 | 62.6488 | 49 |
| 49 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 6.1212 | 61.2118 | 48 |
| 50 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 59.8899 | 59.8899 | 50 |
| 51 | verify/Aux/DynamicMxQuant | 10.0149 | 5.9586 | 59.6752 | 51 |
| 52 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 59.0799 | 59.0799 | 52 |
| 53 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 5.5242 | 55.2425 | 53 |
| 54 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 54.8223 | 54.8223 | 54 |
| 55 | verify/Sampling/_resample_kernel | 1.0000 | 52.8192 | 52.8192 | 55 |
| 56 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 52.1298 | 52.1298 | 56 |
| 57 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 50.4459 | 50.4459 | 59 |
| 58 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 5.0100 | 50.1000 | 58 |
| 59 | verify/Aux/AscendQuantV2 | 10.0000 | 4.9995 | 49.9946 | 57 |
| 60 | verify/QSA.query.quant/DynamicMxQuant | 9.9851 | 4.8150 | 48.0781 | 60 |
| 61 | verify/Aux/Fill | 32.8806 | 1.3958 | 45.8935 | 61 |
| 62 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 44.6661 | 44.6661 | 62 |
| 63 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 43.5695 | 43.5695 | 64 |
| 64 | commit/GDN.state/compact_dma_kernel | 3.0000 | 14.0390 | 42.1170 | 63 |
| 65 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 41.2998 | 41.2998 | 65 |
| 66 | draft2/Aux/SearchSorted | 1.0000 | 41.1372 | 41.1372 | 68 |
| 67 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.1052 | 41.0524 | 66 |
| 68 | verify/QSA.rotation/TensorMove | 9.8358 | 4.1196 | 40.5200 | 67 |
| 69 | verify/Aux/GatherV2 | 17.0000 | 2.3040 | 39.1688 | 69 |
| 70 | verify/Aux/ClipByValueV2 | 22.0000 | 1.7420 | 38.3249 | 70 |
| 71 | verify/Aux/Sub | 27.0000 | 1.3972 | 37.7243 | 71 |
| 72 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 37.7140 | 37.7140 | 72 |
| 73 | draft2/Aux/Cast | 27.0000 | 1.2924 | 34.8949 | 73 |
| 74 | draft1/QSA.projection/MatMulV3 | 3.0000 | 11.5198 | 34.5593 | 74 |
| 75 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 31.9988 | 31.9988 | 75 |
| 76 | draft2/Aux/Mul | 10.0000 | 3.1795 | 31.7951 | 76 |
| 77 | verify/Aux/Index | 9.0000 | 3.4931 | 31.4378 | 77 |
| 78 | draft1/Aux/Mul | 8.0000 | 3.8313 | 30.6504 | 78 |
| 79 | draft2/Aux/Add | 16.0000 | 1.8300 | 29.2802 | 79 |
| 80 | verify/Aux/FloorDiv | 16.0000 | 1.8215 | 29.1447 | 80 |
| 81 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 9.4787 | 28.4361 | 81 |
| 82 | verify/Aux/Add | 16.2985 | 1.6976 | 27.6683 | 82 |
| 83 | draft2/QSA.projection/MatMulV3 | 3.0000 | 8.7063 | 26.1190 | 83 |
| 84 | verify/PLE/MatMulV3 | 1.0000 | 24.9426 | 24.9426 | 84 |
| 85 | verify/PLE/_lookup_quantized | 1.0000 | 24.7882 | 24.7882 | 85 |
| 86 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.2006 | 24.6019 | 86 |
| 87 | draft1/Aux/TensorMove | 5.0149 | 4.6270 | 23.2040 | 87 |
| 88 | draft1/HC/MatMulV3.272 | 2.0000 | 11.0026 | 22.0051 | 88 |
| 89 | draft1/Aux/Add | 8.0000 | 2.7246 | 21.7966 | 89 |
| 90 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 21.4976 | 21.4976 | 90 |
| 91 | verify/Aux/SelectV2 | 13.0000 | 1.6194 | 21.0519 | 92 |
| 92 | draft2/Aux/RmsNorm | 4.0000 | 5.2247 | 20.8986 | 91 |
| 93 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.3845 | 20.7690 | 93 |
| 94 | draft2/Aux/Sub | 12.0000 | 1.6712 | 20.0542 | 94 |
| 95 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 6.5614 | 19.6842 | 95 |
| 96 | draft1/Aux/RmsNorm | 4.0000 | 4.8458 | 19.3831 | 96 |
| 97 | draft2/HC/MatMulV3.272 | 2.0000 | 9.6302 | 19.2603 | 97 |
| 98 | draft2/Aux/GatherV2 | 10.0000 | 1.8798 | 18.7975 | 98 |
| 99 | draft1/HC/MatMulV3.8192 | 3.0000 | 6.1283 | 18.3848 | 99 |
| 100 | verify/Aux/LogicalAnd | 15.0000 | 1.2217 | 18.3262 | 100 |
| 101 | draft2/Aux/Fill | 13.0000 | 1.3991 | 18.1880 | 101 |
| 102 | verify/Aux/GreaterEqual | 13.0000 | 1.3879 | 18.0421 | 102 |
| 103 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 17.8167 | 17.8167 | 103 |
| 104 | draft1/Aux/Index | 4.0000 | 4.4027 | 17.6107 | 104 |
| 105 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.6433 | 16.9299 | 105 |
| 106 | draft2/Aux/Index | 5.0000 | 3.3706 | 16.8529 | 106 |
| 107 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.5869 | 15.8687 | 108 |
| 108 | verify/Aux/Range | 9.2985 | 1.7053 | 15.8569 | 107 |
| 109 | verify/Aux/Less | 10.0000 | 1.5853 | 15.8529 | 109 |
| 110 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 5.1865 | 15.5596 | 110 |
| 111 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.1106 | 15.3317 | 111 |
| 112 | draft1/Sampling/ArgMaxV2 | 1.0000 | 15.0927 | 15.0927 | 112 |
| 113 | draft2/HC/MatMulV3.8192 | 3.0000 | 5.0303 | 15.0909 | 114 |
| 114 | draft2/Sampling/ArgMaxV2 | 1.0000 | 15.0641 | 15.0641 | 113 |
| 115 | verify/PLE/_ple_gate_kernel | 1.0000 | 14.9269 | 14.9269 | 115 |
| 116 | draft2/Aux/FloorDiv | 8.0000 | 1.8369 | 14.6948 | 116 |
| 117 | verify/Aux/Minimum | 7.9701 | 1.8130 | 14.4499 | 117 |
| 118 | draft1/Aux/Slice | 4.0000 | 3.6013 | 14.4051 | 118 |
| 119 | verify/Aux/BroadcastTo | 6.0299 | 2.3617 | 14.2405 | 119 |
| 120 | draft1/Aux/ConcatD | 4.0000 | 3.5106 | 14.0423 | 120 |
| 121 | draft2/Aux/Slice | 4.0000 | 3.4945 | 13.9778 | 122 |
| 122 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 6.9733 | 13.9465 | 121 |
| 123 | verify/Aux/AxpyV2 | 3.0000 | 4.5110 | 13.5329 | 123 |
| 124 | draft2/Aux/LogicalAnd | 10.0000 | 1.2811 | 12.8113 | 124 |
| 125 | draft2/Aux/SelectV2 | 7.0000 | 1.8220 | 12.7539 | 125 |
| 126 | draft2/Aux/ConcatD | 4.0000 | 3.1669 | 12.6675 | 126 |
| 127 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 4.1682 | 12.5046 | 127 |
| 128 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 6.0974 | 12.1948 | 128 |
| 129 | verify/Aux/FloorMod | 6.0000 | 1.9970 | 11.9821 | 129 |
| 130 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 11.7699 | 11.7699 | 130 |
| 131 | verify/Aux/Slice | 4.0000 | 2.9253 | 11.7011 | 131 |
| 132 | draft2/Aux/GreaterEqual | 8.0000 | 1.4529 | 11.6231 | 132 |
| 133 | draft2/Aux/NotEqual | 1.0000 | 11.4644 | 11.4644 | 133 |
| 134 | draft1/Aux/NotEqual | 1.0000 | 11.1938 | 11.1938 | 134 |
| 135 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 10.9505 | 10.9505 | 135 |
| 136 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 10.6674 | 10.6674 | 136 |
| 137 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 10.5349 | 10.5349 | 137 |
| 138 | draft2/Aux/Less | 6.0000 | 1.7323 | 10.3937 | 139 |
| 139 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.1896 | 10.3792 | 138 |
| 140 | verify/Aux/ViewCopy | 4.0000 | 2.5700 | 10.2800 | 140 |
| 141 | verify/Aux/TensorMove | 2.7463 | 3.6526 | 10.0310 | 141 |
| 142 | draft2/Aux/AxpyV2 | 2.0000 | 4.8977 | 9.7953 | 142 |
| 143 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 9.5916 | 9.5916 | 143 |
| 144 | verify/QSA.projection/MatMulV3 | 1.0000 | 9.3155 | 9.3155 | 144 |
| 145 | verify/Aux/ZerosLike | 2.7313 | 3.3143 | 9.0526 | 145 |
| 146 | draft2/Aux/TensorMove | 1.0000 | 8.8898 | 8.8898 | 146 |
| 147 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.4395 | 8.8790 | 147 |
| 148 | draft1/Sampling/MaskedFill | 1.0000 | 8.8496 | 8.8496 | 148 |
| 149 | draft2/Sampling/MaskedFill | 1.0000 | 8.8444 | 8.8444 | 149 |
| 150 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.3965 | 8.3965 | 150 |
| 151 | draft2/Aux/Range | 4.0000 | 2.0377 | 8.1509 | 151 |
| 152 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.0893 | 8.0893 | 152 |
| 153 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 4.0206 | 8.0413 | 153 |
| 154 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 7.7625 | 7.7625 | 154 |
| 155 | verify/Sampling/_post_update_kernel | 1.0000 | 7.5494 | 7.5494 | 155 |
| 156 | verify/Aux/Mul | 4.2985 | 1.7226 | 7.4044 | 156 |
| 157 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 7.3552 | 7.3552 | 157 |
| 158 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 7.2209 | 7.2209 | 158 |
| 159 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.1623 | 7.1623 | 159 |
| 160 | draft1/Router/MoeGatingTopK | 1.0000 | 6.8414 | 6.8414 | 160 |
| 161 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 6.7956 | 6.7956 | 161 |
| 162 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 6.7653 | 6.7653 | 162 |
| 163 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 6.6570 | 6.6570 | 163 |
| 164 | draft1/PD/HixlBatchGet | 0.0746 | 88.5662 | 6.6094 | 164 |
| 165 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.2738 | 6.2738 | 165 |
| 166 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.0580 | 6.0580 | 166 |
| 167 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 6.0281 | 6.0281 | 167 |
| 168 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 6.0075 | 6.0075 | 168 |
| 169 | verify/Aux/Greater | 3.0000 | 2.0021 | 6.0064 | 170 |
| 170 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.9823 | 5.9823 | 169 |
| 171 | draft2/Aux/ViewCopy | 2.0000 | 2.9857 | 5.9713 | 172 |
| 172 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 5.9540 | 5.9540 | 171 |
| 173 | draft1/Aux/Cast | 3.0149 | 1.9653 | 5.9252 | 173 |
| 174 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.6447 | 5.6447 | 174 |
| 175 | draft1/Aux/DynamicMxQuant | 1.0000 | 5.5817 | 5.5817 | 176 |
| 176 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 1.8572 | 5.5717 | 175 |
| 177 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.5711 | 5.5711 | 178 |
| 178 | draft1/Aux/GatherV2 | 1.0000 | 5.5607 | 5.5607 | 177 |
| 179 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.5261 | 5.5261 | 179 |
| 180 | draft2/Aux/FloorMod | 3.0000 | 1.8138 | 5.4413 | 180 |
| 181 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 5.4365 | 5.4365 | 182 |
| 182 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.4235 | 5.4235 | 181 |
| 183 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.3875 | 5.3875 | 184 |
| 184 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.3740 | 5.3740 | 183 |
| 185 | draft1/Aux/Sub | 2.0000 | 2.6719 | 5.3439 | 185 |
| 186 | verify/Aux/_apply_write_kernel | 1.4925 | 3.5357 | 5.2772 | 186 |
| 187 | draft1/Router/MatMulV3 | 1.0000 | 5.1259 | 5.1259 | 187 |
| 188 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.0776 | 5.0776 | 188 |
| 189 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.0508 | 5.0508 | 189 |
| 190 | verify/Aux/Tile | 1.0000 | 4.9927 | 4.9927 | 190 |
| 191 | draft2/Router/MoeGatingTopK | 1.0000 | 4.9401 | 4.9401 | 191 |
| 192 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.9324 | 4.9324 | 193 |
| 193 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 4.9241 | 4.9241 | 192 |
| 194 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 4.8641 | 4.8641 | 194 |
| 195 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.8609 | 4.8609 | 195 |
| 196 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.7703 | 4.7703 | 197 |
| 197 | draft1/QSA.gate/Sigmoid | 1.0000 | 4.7686 | 4.7686 | 196 |
| 198 | draft1/Aux/AscendQuantV2 | 1.0000 | 4.7432 | 4.7432 | 200 |
| 199 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.7424 | 4.7424 | 198 |
| 200 | draft1/Aux/Fill | 3.0000 | 1.5758 | 4.7273 | 199 |
| 201 | verify/Aux/Transpose | 1.0000 | 4.7135 | 4.7135 | 202 |
| 202 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 4.6846 | 4.6846 | 201 |
| 203 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 4.6713 | 4.6713 | 204 |
| 204 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.6613 | 4.6613 | 203 |
| 205 | draft2/Aux/Greater | 2.0000 | 2.3246 | 4.6493 | 205 |
| 206 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 4.5273 | 4.5273 | 206 |
| 207 | draft2/Router/MatMulV3 | 1.0000 | 4.4431 | 4.4431 | 207 |
| 208 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 4.4369 | 4.4369 | 208 |
| 209 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.3982 | 4.3982 | 209 |
| 210 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.3257 | 4.3257 | 210 |
| 211 | verify/Aux/Cumsum | 2.0000 | 2.1366 | 4.2733 | 211 |
| 212 | verify/HC/_hc_silu_kernel | 1.0000 | 4.2318 | 4.2318 | 213 |
| 213 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.2226 | 4.2226 | 215 |
| 214 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.2084 | 4.2084 | 212 |
| 215 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.1953 | 4.1953 | 214 |
| 216 | verify/Aux/Equal | 2.0000 | 2.0951 | 4.1902 | 216 |
| 217 | verify/Aux/ReduceSum | 1.0000 | 4.1539 | 4.1539 | 219 |
| 218 | draft1/QSA.rotation/TensorMove | 0.9851 | 4.1453 | 4.0835 | 218 |
| 219 | verify/Aux/MaskedFill | 2.0000 | 2.0404 | 4.0808 | 217 |
| 220 | draft1/Aux/ViewCopy | 1.0000 | 4.0775 | 4.0775 | 221 |
| 221 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.0613 | 4.0613 | 220 |
| 222 | draft2/Aux/IndexPutV2 | 1.0000 | 4.0293 | 4.0293 | 222 |
| 223 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 3.9599 | 3.9599 | 224 |
| 224 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 3.9583 | 3.9583 | 223 |
| 225 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 3.8887 | 3.8888 | 225 |
| 226 | draft1/QSA.gate/Mul | 1.0000 | 3.7089 | 3.7089 | 226 |
| 227 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 3.7079 | 3.7079 | 227 |
| 228 | draft1/Shared.gate/MatMulV3 | 1.0000 | 3.6547 | 3.6547 | 228 |
| 229 | draft2/Aux/Minimum | 2.0000 | 1.7730 | 3.5459 | 229 |
| 230 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 3.4788 | 3.4788 | 230 |
| 231 | draft2/QSA.gate/Mul | 1.0000 | 3.4710 | 3.4710 | 232 |
| 232 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.4660 | 3.4660 | 231 |
| 233 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 3.4534 | 3.4534 | 233 |
| 234 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.3862 | 3.3862 | 234 |
| 235 | draft2/HC/_hc_silu_kernel | 1.0000 | 2.9052 | 2.9052 | 235 |
| 236 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 2.8770 | 2.8770 | 236 |
| 237 | verify/Aux/NotEqual | 1.0000 | 2.8359 | 2.8359 | 237 |
| 238 | draft2/Aux/Equal | 1.0000 | 2.7891 | 2.7891 | 238 |
| 239 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.7189 | 2.7189 | 239 |
| 240 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5768 | 2.5768 | 240 |
| 241 | draft2/Aux/Cumsum | 1.0000 | 2.4017 | 2.4017 | 241 |
| 242 | draft2/Aux/MaskedFill | 1.0000 | 2.3655 | 2.3655 | 242 |
| 243 | draft1/Aux/BroadcastTo | 1.0000 | 2.3049 | 2.3049 | 243 |
| 244 | draft2/Aux/BroadcastTo | 1.0000 | 1.9429 | 1.9429 | 244 |
| 245 | draft2/Router.cast/Cast | 1.0000 | 1.8661 | 1.8661 | 246 |
| 246 | draft1/Router.cast/Cast | 0.9851 | 1.8852 | 1.8571 | 245 |
| 247 | verify/Aux/_prepare_prefill_inputs_kernel | 0.2985 | 2.9658 | 0.8853 | 247 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router/MoeGatingTopK | 40.0000 | 5.9292 | 237.1684 | 23 |
| 18 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 232.2303 | 232.2303 | 28 |
| 19 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 7.6777 | 230.3315 | 14 |
| 20 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 5.4507 | 218.0294 | 24 |
| 21 | verify/Shared.quant/DynamicMxQuant | 39.8806 | 5.0553 | 201.6082 | 26 |
| 22 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 4.7892 | 191.5679 | 29 |
| 23 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 5.9181 | 177.5419 | 31 |
| 24 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.2650 | 170.5988 | 32 |
| 25 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 5.2076 | 156.2284 | 35 |
| 26 | verify/GDN.projection/MatMulV3 | 60.0000 | 2.5065 | 150.3923 | 10 |
| 27 | verify/GDN.verify_init/ZerosLike | 29.9254 | 4.9337 | 147.6416 | 36 |
| 28 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 13.4742 | 134.7421 | 39 |
| 29 | verify/GDN.projection.quant/DynamicMxQuant | 30.0896 | 4.4758 | 134.6754 | 38 |
| 30 | verify/HC/MatMulV3.272 | 80.0000 | 1.6586 | 132.6907 | 7 |
| 31 | verify/HC/MatMulV3.8192 | 81.0000 | 1.5876 | 128.5980 | 12 |
| 32 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 12.1242 | 121.2425 | 40 |
| 33 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 11.5198 | 115.1982 | 41 |
| 34 | verify/QSA.projection.quant/DynamicMxQuant | 20.0299 | 5.0461 | 101.0733 | 42 |
| 35 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 4.3565 | 87.1305 | 25 |
| 36 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 79.2893 | 79.2893 | 30 |
| 37 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 77.2117 | 77.2117 | 43 |
| 38 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 76.6075 | 76.6075 | 50 |
| 39 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 3.2836 | 21.4956 | 70.5824 | 44 |
| 40 | verify/Router.cast/Cast | 39.6866 | 1.7119 | 67.9385 | 45 |
| 41 | verify/Aux/Cast | 49.3134 | 1.3642 | 67.2737 | 46 |
| 42 | verify/Aux/SearchSorted | 2.0000 | 31.8088 | 63.6175 | 47 |
| 43 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 62.6488 | 62.6488 | 48 |
| 44 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 6.1212 | 61.2118 | 49 |
| 45 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 60.1021 | 60.1021 | 17 |
| 46 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 59.0799 | 59.0799 | 52 |
| 47 | verify/Aux/DynamicMxQuant | 10.0149 | 5.7123 | 57.2084 | 51 |
| 48 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 5.5242 | 55.2425 | 53 |
| 49 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 52.1298 | 52.1298 | 56 |
| 50 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 50.4459 | 50.4459 | 57 |
| 51 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 5.0100 | 50.1000 | 58 |
| 52 | verify/Aux/AscendQuantV2 | 10.0000 | 4.9344 | 49.3440 | 59 |
| 53 | verify/QSA.query.quant/DynamicMxQuant | 9.9851 | 4.6768 | 46.6984 | 60 |
| 54 | verify/Aux/Fill | 32.8806 | 1.3611 | 44.7538 | 61 |
| 55 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 44.6661 | 44.6661 | 62 |
| 56 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 43.5695 | 43.5695 | 63 |
| 57 | commit/GDN.state/compact_dma_kernel | 3.0000 | 14.0390 | 42.1170 | 64 |
| 58 | draft2/Aux/SearchSorted | 1.0000 | 41.1372 | 41.1372 | 66 |
| 59 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.1052 | 41.0524 | 67 |
| 60 | verify/QSA.rotation/TensorMove | 9.8358 | 4.1196 | 40.5200 | 68 |
| 61 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 39.1670 | 39.1670 | 54 |
| 62 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 38.4955 | 38.4955 | 65 |
| 63 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 37.7140 | 37.7140 | 72 |
| 64 | verify/Sampling/_resample_kernel | 1.0000 | 37.6097 | 37.6097 | 55 |
| 65 | verify/Aux/GatherV2 | 17.0000 | 2.1966 | 37.3423 | 69 |
| 66 | verify/Aux/Sub | 27.0000 | 1.3721 | 37.0459 | 71 |
| 67 | verify/Aux/ClipByValueV2 | 22.0000 | 1.6647 | 36.6232 | 70 |
| 68 | draft2/Aux/Cast | 27.0000 | 1.2590 | 33.9918 | 73 |
| 69 | verify/Aux/Index | 9.0000 | 3.4316 | 30.8843 | 77 |
| 70 | draft2/Aux/Mul | 10.0000 | 3.0168 | 30.1684 | 76 |
| 71 | draft1/Aux/Mul | 8.0000 | 3.6241 | 28.9928 | 78 |
| 72 | draft2/Aux/Add | 16.0000 | 1.7616 | 28.1851 | 79 |
| 73 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 0.6932 | 27.7267 | 21 |
| 74 | verify/Aux/Add | 16.2985 | 1.6421 | 26.7645 | 82 |
| 75 | verify/Aux/FloorDiv | 16.0000 | 1.6045 | 25.6722 | 80 |
| 76 | verify/PLE/_lookup_quantized | 1.0000 | 23.9787 | 23.9787 | 85 |
| 77 | draft1/Aux/TensorMove | 5.0149 | 4.7513 | 23.8273 | 87 |
| 78 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 23.1401 | 23.1401 | 75 |
| 79 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 21.2484 | 21.2484 | 90 |
| 80 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.3845 | 20.7690 | 93 |
| 81 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 20.5418 | 20.5418 | 34 |
| 82 | draft1/Aux/Add | 8.0000 | 2.5641 | 20.5131 | 89 |
| 83 | verify/Aux/SelectV2 | 13.0000 | 1.5639 | 20.3303 | 91 |
| 84 | draft2/Aux/RmsNorm | 4.0000 | 4.9396 | 19.7585 | 92 |
| 85 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 6.5614 | 19.6842 | 95 |
| 86 | draft2/Aux/Sub | 12.0000 | 1.6206 | 19.4470 | 94 |
| 87 | verify/Aux/LogicalAnd | 15.0000 | 1.2018 | 18.0274 | 100 |
| 88 | draft1/Aux/RmsNorm | 4.0000 | 4.4757 | 17.9028 | 96 |
| 89 | draft2/Aux/Fill | 13.0000 | 1.3576 | 17.6490 | 101 |
| 90 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 17.6394 | 17.6394 | 103 |
| 91 | verify/Aux/GreaterEqual | 13.0000 | 1.3176 | 17.1290 | 102 |
| 92 | draft2/Aux/GatherV2 | 10.0000 | 1.7000 | 17.0001 | 98 |
| 93 | draft1/Aux/Index | 4.0000 | 4.2187 | 16.8750 | 104 |
| 94 | verify/Router/MatMulV3 | 40.0000 | 0.4216 | 16.8641 | 27 |
| 95 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.4167 | 16.6679 | 33 |
| 96 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.3594 | 16.0781 | 105 |
| 97 | draft2/Aux/Index | 5.0000 | 3.1969 | 15.9846 | 106 |
| 98 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 5.1865 | 15.5596 | 110 |
| 99 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.5339 | 15.3388 | 107 |
| 100 | verify/Aux/Range | 9.2985 | 1.6340 | 15.1939 | 108 |
| 101 | verify/Aux/Less | 10.0000 | 1.5096 | 15.0961 | 109 |
| 102 | verify/PLE/_ple_gate_kernel | 1.0000 | 14.9269 | 14.9269 | 115 |
| 103 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 4.9276 | 14.7828 | 111 |
| 104 | draft1/Aux/Slice | 4.0000 | 3.6013 | 14.4051 | 118 |
| 105 | verify/Aux/BroadcastTo | 6.0299 | 2.3483 | 14.1598 | 119 |
| 106 | draft1/Aux/ConcatD | 4.0000 | 3.5106 | 14.0423 | 120 |
| 107 | verify/Aux/Minimum | 7.9701 | 1.7609 | 14.0344 | 117 |
| 108 | draft2/Aux/Slice | 4.0000 | 3.4945 | 13.9778 | 121 |
| 109 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 6.9733 | 13.9465 | 122 |
| 110 | verify/Aux/AxpyV2 | 3.0000 | 4.4484 | 13.3451 | 123 |
| 111 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 13.2893 | 13.2893 | 154 |
| 112 | draft2/Aux/FloorDiv | 8.0000 | 1.6603 | 13.2825 | 116 |
| 113 | draft1/QSA.projection/MatMulV3 | 3.0000 | 4.2259 | 12.6776 | 74 |
| 114 | draft2/Aux/ConcatD | 4.0000 | 3.1669 | 12.6675 | 126 |
| 115 | draft2/Aux/LogicalAnd | 10.0000 | 1.2603 | 12.6029 | 124 |
| 116 | draft2/Aux/SelectV2 | 7.0000 | 1.7654 | 12.3579 | 125 |
| 117 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 6.0974 | 12.1948 | 128 |
| 118 | verify/PLE/MatMulV3 | 1.0000 | 11.8970 | 11.8970 | 84 |
| 119 | draft1/Sampling/ArgMaxV2 | 1.0000 | 11.8790 | 11.8790 | 112 |
| 120 | draft2/Sampling/ArgMaxV2 | 1.0000 | 11.7931 | 11.7931 | 114 |
| 121 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 11.7699 | 11.7699 | 130 |
| 122 | verify/Aux/Slice | 4.0000 | 2.9253 | 11.7011 | 131 |
| 123 | draft2/Aux/NotEqual | 1.0000 | 11.6789 | 11.6789 | 133 |
| 124 | draft2/Sampling/MaskedFill | 1.0000 | 11.6789 | 11.6789 | 149 |
| 125 | draft1/Aux/NotEqual | 1.0000 | 11.4063 | 11.4063 | 134 |
| 126 | draft1/Sampling/MaskedFill | 1.0000 | 11.4063 | 11.4063 | 148 |
| 127 | draft2/Aux/GreaterEqual | 8.0000 | 1.3858 | 11.0867 | 132 |
| 128 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 10.9505 | 10.9505 | 135 |
| 129 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 10.6674 | 10.6674 | 136 |
| 130 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.1896 | 10.3792 | 139 |
| 131 | verify/Aux/FloorMod | 6.0000 | 1.6896 | 10.1378 | 129 |
| 132 | verify/Aux/TensorMove | 2.7463 | 3.6526 | 10.0310 | 141 |
| 133 | draft2/Aux/Less | 6.0000 | 1.6524 | 9.9147 | 138 |
| 134 | verify/Aux/ViewCopy | 4.0000 | 2.4384 | 9.7534 | 140 |
| 135 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 3.2408 | 9.7225 | 127 |
| 136 | draft2/Aux/AxpyV2 | 2.0000 | 4.8348 | 9.6697 | 142 |
| 137 | draft2/Aux/TensorMove | 1.0000 | 9.3567 | 9.3567 | 146 |
| 138 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.4395 | 8.8790 | 147 |
| 139 | verify/Aux/ZerosLike | 2.7313 | 3.2241 | 8.8062 | 145 |
| 140 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 2.9238 | 8.7713 | 81 |
| 141 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 8.7151 | 8.7151 | 137 |
| 142 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.6592 | 8.6592 | 143 |
| 143 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.3965 | 8.3965 | 150 |
| 144 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 2.7286 | 8.1857 | 86 |
| 145 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 4.0206 | 8.0413 | 153 |
| 146 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.0086 | 8.0086 | 152 |
| 147 | draft2/Aux/Range | 4.0000 | 1.9527 | 7.8110 | 151 |
| 148 | verify/Sampling/_post_update_kernel | 1.0000 | 7.5494 | 7.5494 | 155 |
| 149 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 7.1942 | 7.1942 | 157 |
| 150 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 7.1623 | 7.1623 | 159 |
| 151 | verify/Aux/Mul | 4.2985 | 1.6272 | 6.9947 | 156 |
| 152 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 6.7956 | 6.7956 | 161 |
| 153 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 6.7607 | 6.7607 | 162 |
| 154 | draft1/PD/HixlBatchGet | 0.0746 | 88.5662 | 6.6094 | 164 |
| 155 | draft2/QSA.projection/MatMulV3 | 3.0000 | 2.1590 | 6.4769 | 83 |
| 156 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.2738 | 6.2738 | 165 |
| 157 | draft1/Router/MoeGatingTopK | 1.0000 | 6.2354 | 6.2354 | 160 |
| 158 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 6.0681 | 6.0681 | 163 |
| 159 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 6.0281 | 6.0281 | 167 |
| 160 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.9823 | 5.9823 | 170 |
| 161 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 5.9540 | 5.9540 | 172 |
| 162 | verify/Aux/Greater | 3.0000 | 1.9098 | 5.7294 | 169 |
| 163 | draft2/Aux/ViewCopy | 2.0000 | 2.8562 | 5.7124 | 171 |
| 164 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.6447 | 5.6447 | 174 |
| 165 | draft1/Aux/Cast | 3.0149 | 1.8664 | 5.6270 | 173 |
| 166 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 1.8572 | 5.5717 | 176 |
| 167 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 5.5671 | 5.5671 | 168 |
| 168 | draft1/Aux/GatherV2 | 1.0000 | 5.5605 | 5.5605 | 178 |
| 169 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.5488 | 5.5488 | 166 |
| 170 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.5261 | 5.5261 | 179 |
| 171 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.4330 | 5.4330 | 177 |
| 172 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.4235 | 5.4235 | 182 |
| 173 | draft1/Aux/DynamicMxQuant | 1.0000 | 5.3404 | 5.3404 | 175 |
| 174 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.2918 | 5.2918 | 184 |
| 175 | verify/Aux/_apply_write_kernel | 1.4925 | 3.5068 | 5.2340 | 186 |
| 176 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.1703 | 5.1703 | 183 |
| 177 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.0776 | 5.0776 | 188 |
| 178 | draft1/Aux/Sub | 2.0000 | 2.5013 | 5.0025 | 185 |
| 179 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.9324 | 4.9324 | 192 |
| 180 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 4.8641 | 4.8641 | 194 |
| 181 | verify/Aux/Tile | 1.0000 | 4.8285 | 4.8285 | 190 |
| 182 | draft2/Aux/FloorMod | 3.0000 | 1.5985 | 4.7956 | 180 |
| 183 | draft1/HC/MatMulV3.8192 | 3.0000 | 1.5876 | 4.7629 | 99 |
| 184 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.7240 | 4.7240 | 195 |
| 185 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.6911 | 4.6911 | 196 |
| 186 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.6793 | 4.6793 | 199 |
| 187 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 4.6713 | 4.6713 | 203 |
| 188 | draft1/Aux/AscendQuantV2 | 1.0000 | 4.6566 | 4.6566 | 198 |
| 189 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 4.6244 | 4.6244 | 193 |
| 190 | draft1/Aux/Fill | 3.0000 | 1.5256 | 4.5767 | 200 |
| 191 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.1140 | 4.5615 | 37 |
| 192 | draft2/Router/MoeGatingTopK | 1.0000 | 4.5546 | 4.5546 | 191 |
| 193 | draft1/QSA.gate/Sigmoid | 1.0000 | 4.5323 | 4.5323 | 197 |
| 194 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 4.5032 | 4.5032 | 202 |
| 195 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.4768 | 4.4768 | 204 |
| 196 | draft2/Aux/Greater | 2.0000 | 2.2185 | 4.4370 | 205 |
| 197 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 4.4369 | 4.4369 | 208 |
| 198 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 4.4276 | 4.4276 | 206 |
| 199 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.3982 | 4.3982 | 209 |
| 200 | verify/HC/_hc_silu_kernel | 1.0000 | 4.2318 | 4.2318 | 212 |
| 201 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.2098 | 4.2098 | 210 |
| 202 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.2084 | 4.2084 | 214 |
| 203 | verify/Aux/Transpose | 1.0000 | 4.1667 | 4.1667 | 201 |
| 204 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.1564 | 4.1564 | 189 |
| 205 | draft1/QSA.rotation/TensorMove | 0.9851 | 4.1453 | 4.0835 | 218 |
| 206 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.0613 | 4.0613 | 221 |
| 207 | verify/Aux/Cumsum | 2.0000 | 2.0084 | 4.0167 | 211 |
| 208 | verify/Aux/Equal | 2.0000 | 1.9882 | 3.9765 | 216 |
| 209 | verify/Aux/ReduceSum | 1.0000 | 3.9668 | 3.9668 | 217 |
| 210 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 3.9599 | 3.9599 | 223 |
| 211 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 3.9583 | 3.9583 | 224 |
| 212 | verify/Aux/MaskedFill | 2.0000 | 1.9740 | 3.9480 | 219 |
| 213 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 3.9043 | 3.9043 | 213 |
| 214 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 3.8887 | 3.8888 | 225 |
| 215 | draft1/Aux/ViewCopy | 1.0000 | 3.8506 | 3.8506 | 220 |
| 216 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.2809 | 3.8427 | 113 |
| 217 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 3.6185 | 3.6185 | 227 |
| 218 | draft2/Aux/IndexPutV2 | 1.0000 | 3.5375 | 3.5375 | 222 |
| 219 | draft2/Aux/Minimum | 2.0000 | 1.7407 | 3.4814 | 229 |
| 220 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.3862 | 3.3862 | 234 |
| 221 | draft1/QSA.gate/Mul | 1.0000 | 3.3558 | 3.3558 | 226 |
| 222 | draft1/HC/MatMulV3.272 | 2.0000 | 1.6586 | 3.3173 | 88 |
| 223 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 3.2838 | 3.2838 | 233 |
| 224 | draft2/QSA.gate/Mul | 1.0000 | 3.1695 | 3.1695 | 231 |
| 225 | draft2/HC/_hc_silu_kernel | 1.0000 | 2.9052 | 2.9052 | 235 |
| 226 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 2.8770 | 2.8770 | 236 |
| 227 | verify/Aux/NotEqual | 1.0000 | 2.7273 | 2.7273 | 237 |
| 228 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.7189 | 2.7189 | 239 |
| 229 | draft2/HC/MatMulV3.272 | 2.0000 | 1.3513 | 2.7026 | 97 |
| 230 | draft2/Aux/Equal | 1.0000 | 2.6417 | 2.6417 | 238 |
| 231 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5061 | 2.5061 | 240 |
| 232 | draft1/Aux/BroadcastTo | 1.0000 | 2.2547 | 2.2547 | 243 |
| 233 | draft2/Aux/MaskedFill | 1.0000 | 2.2484 | 2.2484 | 242 |
| 234 | draft2/Aux/Cumsum | 1.0000 | 2.2290 | 2.2290 | 241 |
| 235 | draft2/Aux/BroadcastTo | 1.0000 | 1.8908 | 1.8908 | 244 |
| 236 | draft1/Router.cast/Cast | 0.9851 | 1.8549 | 1.8272 | 246 |
| 237 | draft2/Router.cast/Cast | 1.0000 | 1.7883 | 1.7883 | 245 |
| 238 | verify/QSA.projection/MatMulV3 | 1.0000 | 1.5876 | 1.5876 | 144 |
| 239 | verify/Aux/_prepare_prefill_inputs_kernel | 0.2985 | 2.9610 | 0.8839 | 247 |
| 240 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.6932 | 0.6932 | 158 |
| 241 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.6176 | 0.6176 | 181 |
| 242 | draft1/Router/MatMulV3 | 1.0000 | 0.4216 | 0.4216 | 187 |
| 243 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.4167 | 0.4167 | 215 |
| 244 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.3328 | 0.3328 | 230 |
| 245 | draft2/Router/MatMulV3 | 1.0000 | 0.3287 | 0.3287 | 207 |
| 246 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.1140 | 0.1140 | 228 |
| 247 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.0396 | 0.0396 | 232 |

</details>

### F3 · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 77.0957 | 3083.8282 | 1 |
| 2 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 39.0381 | 1561.5239 | 3 |
| 3 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 48.3242 | 1449.7271 | 2 |
| 4 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 104.6423 | 1046.4231 | 4 |
| 5 | verify/Router/MoeInitRoutingV3 | 40.0000 | 18.1766 | 727.0649 | 6 |
| 6 | verify/HC/_hc_combine_final_norm_segmented_kernel | 79.0000 | 8.8227 | 696.9960 | 5 |
| 7 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 200.4718 | 601.4153 | 7 |
| 8 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 52.5013 | 525.0130 | 8 |
| 9 | verify/HC/_hc_gate_mix_kernel | 81.0000 | 6.3332 | 512.9920 | 9 |
| 10 | verify/HC/_hc_down_silu_inject_kernel | 80.0000 | 4.8095 | 384.7620 | 11 |
| 11 | verify/GDN/CausalConv1d | 30.0000 | 12.2070 | 366.2103 | 10 |
| 12 | verify/PD/HixlBatchGet | 4.0000 | 77.7583 | 311.0330 | 12 |
| 13 | verify/Logits/MatMulV3 | 1.0000 | 284.1328 | 284.1328 | 13 |
| 14 | draft2/Logits/MatMulV3 | 1.0000 | 276.3639 | 276.3639 | 14 |
| 15 | draft1/Logits/MatMulV3 | 1.0000 | 276.0961 | 276.0961 | 15 |
| 16 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 5.9522 | 238.0869 | 16 |

T_stage = Top16 + Tail − O + G = 12341.6685 + 6069.2280 − 274.5072 + 1041.6190 = **19178.0083 µs**。W=18410.8965，U=18136.3893。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 7.5847 | 227.5409 | 19 |
| 18 | verify/Router/MoeGatingTopK | 40.0000 | 5.4852 | 219.4083 | 17 |
| 19 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 5.2354 | 209.4176 | 20 |
| 20 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 5.1924 | 207.6980 | 21 |
| 21 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 202.8611 | 202.8611 | 18 |
| 22 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 4.4251 | 177.0050 | 22 |
| 23 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 5.6081 | 168.2440 | 23 |
| 24 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 3.9489 | 157.9548 | 24 |
| 25 | verify/GDN.projection/MatMulV3 | 60.0000 | 2.4778 | 148.6658 | 26 |
| 26 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 4.9174 | 147.5220 | 25 |
| 27 | verify/GDN.verify_init/ZerosLike | 30.0000 | 4.8913 | 146.7395 | 27 |
| 28 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 4.6452 | 139.3562 | 29 |
| 29 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 13.0812 | 130.8120 | 28 |
| 30 | verify/HC/MatMulV3.272 | 80.0000 | 1.5996 | 127.9706 | 30 |
| 31 | verify/HC/MatMulV3.8192 | 81.0000 | 1.5287 | 123.8278 | 31 |
| 32 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 11.8404 | 118.4040 | 32 |
| 33 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 10.9504 | 109.5040 | 33 |
| 34 | verify/QSA.projection.quant/DynamicMxQuant | 20.0000 | 5.0683 | 101.3653 | 34 |
| 35 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 4.3040 | 86.0799 | 35 |
| 36 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 77.0957 | 77.0957 | 37 |
| 37 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 76.5794 | 76.5794 | 38 |
| 38 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 72.1547 | 72.1547 | 36 |
| 39 | verify/Router.cast/Cast | 39.0000 | 1.7431 | 67.9802 | 40 |
| 40 | verify/Aux/Cast | 50.0000 | 1.3361 | 66.8036 | 41 |
| 41 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 66.7611 | 66.7611 | 43 |
| 42 | verify/Aux/DynamicMxQuant | 10.0000 | 5.9899 | 59.8994 | 47 |
| 43 | verify/Aux/SearchSorted | 2.0000 | 29.3695 | 58.7390 | 42 |
| 44 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 5.8435 | 58.4350 | 44 |
| 45 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 58.0750 | 58.0750 | 46 |
| 46 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 5.6259 | 56.2590 | 48 |
| 47 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 52.7760 | 52.7760 | 49 |
| 48 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 52.5013 | 52.5013 | 45 |
| 49 | verify/Aux/AscendQuantV2 | 10.0000 | 4.8485 | 48.4845 | 52 |
| 50 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 4.8338 | 48.3380 | 51 |
| 51 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 4.6939 | 46.9394 | 53 |
| 52 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 43.3185 | 43.3185 | 56 |
| 53 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 43.3000 | 43.3000 | 50 |
| 54 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 41.7760 | 41.7760 | 55 |
| 55 | verify/QSA.rotation/TensorMove | 10.0000 | 4.0129 | 40.1290 | 60 |
| 56 | draft2/Aux/SearchSorted | 1.0000 | 39.3177 | 39.3177 | 58 |
| 57 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 39.0381 | 39.0381 | 61 |
| 58 | commit/GDN.state/compact_dma_kernel | 3.0000 | 12.9430 | 38.8290 | 57 |
| 59 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 38.4642 | 38.4642 | 62 |
| 60 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 3.8292 | 38.2920 | 59 |
| 61 | verify/Aux/GatherV2 | 17.0000 | 2.1464 | 36.4895 | 65 |
| 62 | verify/Aux/ClipByValueV2 | 22.0000 | 1.6328 | 35.9213 | 67 |
| 63 | verify/Aux/Sub | 27.0000 | 1.3028 | 35.1766 | 66 |
| 64 | verify/Sampling/_resample_kernel | 1.0000 | 34.3743 | 34.3743 | 64 |
| 65 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 34.2160 | 34.2160 | 63 |
| 66 | verify/Aux/Fill | 24.0000 | 1.4032 | 33.6757 | 54 |
| 67 | draft2/Aux/Cast | 27.0000 | 1.2447 | 33.6077 | 68 |
| 68 | verify/Aux/Index | 9.0000 | 3.3853 | 30.4676 | 69 |
| 69 | draft2/Aux/Mul | 10.0000 | 2.9796 | 29.7959 | 70 |
| 70 | draft2/Aux/Add | 16.0000 | 1.8263 | 29.2212 | 72 |
| 71 | draft1/Aux/Mul | 8.0000 | 3.4575 | 27.6600 | 71 |
| 72 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 0.6787 | 27.1467 | 73 |
| 73 | verify/Aux/FloorDiv | 16.0000 | 1.6493 | 26.3882 | 75 |
| 74 | verify/Aux/Add | 16.0000 | 1.5624 | 24.9991 | 74 |
| 75 | verify/PLE/_lookup_quantized | 1.0000 | 22.1190 | 22.1190 | 76 |
| 76 | draft1/Aux/TensorMove | 5.0000 | 4.3878 | 21.9390 | 77 |
| 77 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 21.2553 | 21.2553 | 78 |
| 78 | draft2/Aux/RmsNorm | 4.0000 | 5.2488 | 20.9952 | 84 |
| 79 | draft1/Aux/Add | 8.0000 | 2.5875 | 20.7003 | 82 |
| 80 | draft1/HC/_hc_gate_mix_kernel | 3.0000 | 6.4347 | 19.3040 | 85 |
| 81 | verify/Aux/SelectV2 | 13.0000 | 1.4791 | 19.2285 | 83 |
| 82 | draft2/Aux/Sub | 12.0000 | 1.6008 | 19.2091 | 86 |
| 83 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 19.0243 | 19.0243 | 79 |
| 84 | verify/Aux/LogicalAnd | 15.0000 | 1.2603 | 18.9052 | 87 |
| 85 | draft1/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 9.4290 | 18.8580 | 80 |
| 86 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 18.6935 | 18.6935 | 81 |
| 87 | draft2/Aux/Fill | 13.0000 | 1.3874 | 18.0358 | 89 |
| 88 | draft2/Aux/GatherV2 | 10.0000 | 1.7740 | 17.7398 | 92 |
| 89 | draft1/Aux/RmsNorm | 4.0000 | 4.3897 | 17.5587 | 88 |
| 90 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 17.5168 | 17.5168 | 90 |
| 91 | draft1/Aux/Index | 4.0000 | 4.2159 | 16.8637 | 93 |
| 92 | verify/Aux/GreaterEqual | 13.0000 | 1.2800 | 16.6398 | 91 |
| 93 | verify/Router/MatMulV3 | 40.0000 | 0.4038 | 16.1502 | 94 |
| 94 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.3693 | 16.1078 | 96 |
| 95 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.4006 | 16.0232 | 95 |
| 96 | draft2/Aux/Index | 5.0000 | 3.1376 | 15.6878 | 97 |
| 97 | draft2/Aux/Slice | 4.0000 | 3.8016 | 15.2066 | 108 |
| 98 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.0523 | 15.1568 | 103 |
| 99 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.5031 | 15.0309 | 99 |
| 100 | verify/Aux/Range | 9.0000 | 1.6580 | 14.9216 | 100 |
| 101 | verify/Aux/Less | 10.0000 | 1.4773 | 14.7728 | 101 |
| 102 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 4.8019 | 14.4056 | 98 |
| 103 | verify/PLE/_ple_gate_kernel | 1.0000 | 14.0410 | 14.0410 | 102 |
| 104 | draft1/Aux/Slice | 4.0000 | 3.4640 | 13.8560 | 104 |
| 105 | draft1/Aux/ConcatD | 4.0000 | 3.3505 | 13.4020 | 106 |
| 106 | verify/Aux/_grouped_gemma_rmsnorm_kernel | 2.0000 | 6.6450 | 13.2900 | 109 |
| 107 | draft2/Aux/FloorDiv | 8.0000 | 1.6490 | 13.1922 | 112 |
| 108 | verify/Aux/AxpyV2 | 3.0000 | 4.3661 | 13.0984 | 110 |
| 109 | verify/Aux/BroadcastTo | 5.0000 | 2.6083 | 13.0413 | 105 |
| 110 | draft2/Aux/ConcatD | 4.0000 | 3.1471 | 12.5885 | 114 |
| 111 | draft2/Aux/SelectV2 | 7.0000 | 1.7628 | 12.3396 | 116 |
| 112 | draft2/Aux/LogicalAnd | 10.0000 | 1.2337 | 12.3370 | 115 |
| 113 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 11.9568 | 11.9568 | 111 |
| 114 | verify/PLE/MatMulV3 | 1.0000 | 11.8114 | 11.8114 | 118 |
| 115 | draft1/QSA.projection/MatMulV3 | 3.0000 | 3.8306 | 11.4918 | 113 |
| 116 | draft2/HC/_hc_combine_norm_kernel | 2.0000 | 5.6546 | 11.3091 | 117 |
| 117 | verify/Aux/Slice | 4.0000 | 2.8225 | 11.2900 | 122 |
| 118 | draft1/Sampling/ArgMaxV2 | 1.0000 | 11.2823 | 11.2823 | 119 |
| 119 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 11.1263 | 11.1263 | 128 |
| 120 | verify/Aux/Minimum | 6.0000 | 1.8355 | 11.0128 | 107 |
| 121 | draft2/Aux/GreaterEqual | 8.0000 | 1.3637 | 10.9099 | 127 |
| 122 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 10.8580 | 10.8580 | 121 |
| 123 | draft2/Sampling/ArgMaxV2 | 1.0000 | 10.8293 | 10.8293 | 120 |
| 124 | draft2/Aux/NotEqual | 1.0000 | 10.6280 | 10.6280 | 123 |
| 125 | draft2/Sampling/MaskedFill | 1.0000 | 10.6280 | 10.6280 | 124 |
| 126 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 10.6080 | 10.6080 | 129 |
| 127 | verify/Aux/FloorMod | 6.0000 | 1.7184 | 10.3105 | 131 |
| 128 | draft1/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.0710 | 10.1420 | 130 |
| 129 | draft1/Aux/NotEqual | 1.0000 | 9.9638 | 9.9638 | 125 |
| 130 | draft1/Sampling/MaskedFill | 1.0000 | 9.9638 | 9.9638 | 126 |
| 131 | draft2/Aux/Less | 6.0000 | 1.6331 | 9.7987 | 133 |
| 132 | verify/Aux/ViewCopy | 4.0000 | 2.3812 | 9.5249 | 134 |
| 133 | draft2/Aux/AxpyV2 | 2.0000 | 4.6514 | 9.3028 | 136 |
| 134 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 4.4606 | 8.9212 | 138 |
| 135 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 2.8863 | 8.6588 | 140 |
| 136 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 2.8654 | 8.5962 | 135 |
| 137 | draft2/Aux/TensorMove | 1.0000 | 8.5675 | 8.5675 | 137 |
| 138 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.2740 | 8.2740 | 146 |
| 139 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 8.1687 | 8.1687 | 141 |
| 140 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.1650 | 8.1650 | 143 |
| 141 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 2.7195 | 8.1584 | 144 |
| 142 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.0600 | 8.0600 | 142 |
| 143 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 3.7117 | 7.4234 | 145 |
| 144 | draft2/Aux/Range | 4.0000 | 1.8235 | 7.2940 | 147 |
| 145 | verify/Sampling/_post_update_kernel | 1.0000 | 7.2000 | 7.2000 | 148 |
| 146 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 6.9440 | 6.9440 | 153 |
| 147 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 6.8997 | 6.8997 | 149 |
| 148 | draft1/Router/MoeGatingTopK | 1.0000 | 6.7977 | 6.7977 | 157 |
| 149 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 6.6460 | 6.6460 | 150 |
| 150 | draft1/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 6.4510 | 6.4510 | 152 |
| 151 | draft2/QSA.projection/MatMulV3 | 3.0000 | 2.0657 | 6.1970 | 155 |
| 152 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.0150 | 6.0150 | 160 |
| 153 | verify/Aux/Mul | 4.0000 | 1.5020 | 6.0079 | 151 |
| 154 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 5.9688 | 5.9688 | 161 |
| 155 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 5.8940 | 5.8940 | 174 |
| 156 | draft2/Aux/ViewCopy | 2.0000 | 2.9412 | 5.8823 | 163 |
| 157 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 5.8450 | 5.8450 | 164 |
| 158 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.8247 | 5.8247 | 176 |
| 159 | verify/HC/_hc_combine_final_rowpair_kernel | 1.0000 | 5.7800 | 5.7800 | 159 |
| 160 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 5.7500 | 5.7500 | 158 |
| 161 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 5.7356 | 5.7356 | 167 |
| 162 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 5.7310 | 5.7310 | 156 |
| 163 | draft1/Aux/DynamicMxQuant | 1.0000 | 5.6563 | 5.6563 | 173 |
| 164 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6070 | 5.6070 | 172 |
| 165 | draft1/Aux/Cast | 3.0000 | 1.8553 | 5.5658 | 165 |
| 166 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 1.8537 | 5.5610 | 166 |
| 167 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 5.4817 | 5.4817 | 171 |
| 168 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.3840 | 5.3840 | 170 |
| 169 | draft1/Aux/GatherV2 | 1.0000 | 5.3587 | 5.3587 | 168 |
| 170 | verify/Aux/Greater | 3.0000 | 1.7496 | 5.2487 | 162 |
| 171 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.2167 | 5.2167 | 169 |
| 172 | verify/Aux/ZerosLike | 1.0000 | 5.1677 | 5.1677 | 139 |
| 173 | draft1/Aux/Sub | 2.0000 | 2.5813 | 5.1627 | 178 |
| 174 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.8836 | 4.8836 | 186 |
| 175 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 4.8300 | 4.8300 | 177 |
| 176 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 4.7980 | 4.7980 | 194 |
| 177 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.7750 | 4.7750 | 184 |
| 178 | draft2/Aux/FloorMod | 3.0000 | 1.5906 | 4.7717 | 182 |
| 179 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 4.7415 | 4.7415 | 198 |
| 180 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.7360 | 4.7360 | 205 |
| 181 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 4.6596 | 4.6596 | 180 |
| 182 | draft1/HC/MatMulV3.8192 | 3.0000 | 1.5287 | 4.5862 | 183 |
| 183 | draft1/Aux/AscendQuantV2 | 1.0000 | 4.5473 | 4.5473 | 188 |
| 184 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 4.5318 | 4.5318 | 187 |
| 185 | verify/Aux/Tile | 1.0000 | 4.5217 | 4.5217 | 181 |
| 186 | verify/Aux/Transpose | 1.0000 | 4.4970 | 4.4970 | 203 |
| 187 | draft1/Aux/Fill | 3.0000 | 1.4969 | 4.4906 | 190 |
| 188 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.4900 | 4.4900 | 179 |
| 189 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.4755 | 4.4755 | 195 |
| 190 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 4.4692 | 4.4692 | 189 |
| 191 | draft2/Aux/Greater | 2.0000 | 2.2290 | 4.4581 | 196 |
| 192 | draft1/HC/_hc_silu_kernel | 1.0000 | 4.4580 | 4.4580 | 202 |
| 193 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 4.4446 | 4.4446 | 199 |
| 194 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.4068 | 4.4068 | 185 |
| 195 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 4.3726 | 4.3726 | 197 |
| 196 | draft2/Router/MoeGatingTopK | 1.0000 | 4.3641 | 4.3641 | 192 |
| 197 | verify/Aux/Cumsum | 2.0000 | 2.1577 | 4.3154 | 207 |
| 198 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.2760 | 4.2760 | 201 |
| 199 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.2680 | 4.2680 | 204 |
| 200 | draft1/QSA.gate/Sigmoid | 1.0000 | 4.2047 | 4.2047 | 193 |
| 201 | verify/HC/_hc_silu_kernel | 1.0000 | 4.0830 | 4.0830 | 200 |
| 202 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 4.0490 | 4.0490 | 206 |
| 203 | verify/Aux/MaskedFill | 2.0000 | 2.0195 | 4.0391 | 212 |
| 204 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.0998 | 3.9902 | 191 |
| 205 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 3.9506 | 3.9506 | 210 |
| 206 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 3.9165 | 3.9165 | 211 |
| 207 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 3.8528 | 3.8528 | 214 |
| 208 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.2666 | 3.7998 | 216 |
| 209 | verify/Aux/Equal | 2.0000 | 1.8596 | 3.7192 | 208 |
| 210 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 3.6867 | 3.6867 | 213 |
| 211 | draft1/Aux/ViewCopy | 1.0000 | 3.6763 | 3.6763 | 215 |
| 212 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 3.6144 | 3.6144 | 217 |
| 213 | draft2/Aux/Minimum | 2.0000 | 1.7463 | 3.4926 | 219 |
| 214 | verify/Aux/TensorMove | 1.0000 | 3.4800 | 3.4800 | 132 |
| 215 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.3878 | 3.3878 | 220 |
| 216 | verify/Aux/ReduceSum | 1.0000 | 3.3647 | 3.3647 | 209 |
| 217 | draft1/QSA.gate/Mul | 1.0000 | 3.2370 | 3.2370 | 221 |
| 218 | draft2/Aux/IndexPutV2 | 1.0000 | 3.2243 | 3.2243 | 218 |
| 219 | draft1/HC/MatMulV3.272 | 2.0000 | 1.5996 | 3.1993 | 222 |
| 220 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 3.1970 | 3.1970 | 223 |
| 221 | draft2/QSA.gate/Mul | 1.0000 | 3.1881 | 3.1881 | 224 |
| 222 | draft2/HC/_hc_silu_kernel | 1.0000 | 2.8551 | 2.8551 | 225 |
| 223 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.8205 | 2.8205 | 228 |
| 224 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 2.7240 | 2.7240 | 226 |
| 225 | draft2/Aux/Equal | 1.0000 | 2.7061 | 2.7061 | 230 |
| 226 | draft2/HC/MatMulV3.272 | 2.0000 | 1.3370 | 2.6740 | 229 |
| 227 | verify/Aux/NotEqual | 1.0000 | 2.5613 | 2.5613 | 227 |
| 228 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5077 | 2.5077 | 231 |
| 229 | draft2/Aux/MaskedFill | 1.0000 | 2.2720 | 2.2720 | 233 |
| 230 | draft1/Aux/BroadcastTo | 1.0000 | 2.1623 | 2.1623 | 232 |
| 231 | draft1/Router.cast/Cast | 1.0000 | 2.1210 | 2.1210 | 236 |
| 232 | draft2/Aux/BroadcastTo | 1.0000 | 2.0937 | 2.0937 | 235 |
| 233 | draft2/Aux/Cumsum | 1.0000 | 1.9446 | 1.9446 | 234 |
| 234 | draft2/Router.cast/Cast | 1.0000 | 1.7970 | 1.7970 | 237 |
| 235 | verify/QSA.projection/MatMulV3 | 1.0000 | 1.5287 | 1.5287 | 238 |
| 236 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.6787 | 0.6787 | 240 |
| 237 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.6141 | 0.6141 | 241 |
| 238 | draft1/Router/MatMulV3 | 1.0000 | 0.4038 | 0.4038 | 242 |
| 239 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.4006 | 0.4006 | 243 |
| 240 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.3288 | 0.3288 | 244 |
| 241 | draft2/Router/MatMulV3 | 1.0000 | 0.3243 | 0.3243 | 245 |
| 242 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.0998 | 0.0998 | 246 |
| 243 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.0362 | 0.0362 | 247 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
