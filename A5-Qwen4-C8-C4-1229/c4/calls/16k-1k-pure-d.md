# c4/16k-1k-pure-d · D 整步（service step）· verify + draft1 + draft2 + 异步提交

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 1。KV 容量 8698578 token，采样峰值 40.3394%。P 命中采样 98.444%，正式全程 98.4435%。
评分窗口 stable，计入 384 条。D 客户端 actual 128.0，MTP 全程代理 88.4070%。总窗 TPS 6861.4735。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 0 | 128 | 512 | 128/0 | 40.34 | 988.1 | 17.2 | 9460.7703 | 0 | 实测 |
| Braw | 0.0000 | 128 | 512 | 126.3361/0 | 25.8043 | 310.5630 | 112.3259 | 1653.6565 | -82.5209 | SLO |
| Bcal | 0.0000 | 128 | 512 | 125.5541/0 | 25.8043 | 50.3987 | 18.2286 | 10093.4230 | 6.6871 | 条件可行 |
| V1.5 | 0.0000 | 128 | 512 | 125.4431/0 | 25.8043 | 45.8220 | 16.5734 | 11077.5313 | 17.0891 | 条件可行 |
| F0-limit | 0.0000 | 128 | 512 | 125.0840/0 | 25.8043 | 35.3307 | 12.7788 | 14293.1679 | 51.0783 | 条件可行 |
| F3 | 0.0000 | 128 | 512 | 125.0840/0 | 25.8043 | 35.3307 | 12.7788 | 14293.1679 | 51.0783 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 384 | 128 | 128 | 41 | 1.0000 | 0 |

| 档 | 评分 N | Stable 秒 | Total 秒 | Stable TPS | Total TPS |
|---|---|---|---|---|---|
| B0 | 384 | 41.5628 | 76.4104 | 9460.7703 | 6861.4735 |
| Braw | 383.3333 | 237.3737 | 465.6379 | 1653.6565 | 1125.9573 |
| Bcal | 384.0000 | 38.9582 | 76.0352 | 10093.4230 | 6895.3363 |
| V1.5 | 383.6667 | 35.4663 | 69.1916 | 11077.5313 | 7577.3356 |
| F0-limit | 383.6667 | 27.4873 | 53.5028 | 14293.1679 | 9799.2578 |
| F3 | 383.6667 | 27.4873 | 53.5028 | 14293.1679 | 9799.2578 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 384 / 128 / 128</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 891.2697 | 8912.6970 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 281.9883 | 8459.6490 |
| 3 | verify/HC/TextGatedResidual | 81 | 64.1125 | 5193.1090 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 1093.3977 | 3280.1930 |
| 5 | verify/Routed.GMM1/GroupedMatmul | 40 | 60.3428 | 2413.7130 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40 | 37.1320 | 1485.2780 |
| 7 | verify/Router/MoeInitRoutingV3 | 40 | 26.9404 | 1077.6170 |
| 8 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 103.9900 | 1039.9000 |
| 9 | verify/Logits/MatMulV3 | 1 | 1018.8490 | 1018.8490 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 16.6374 | 998.2470 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1 | 917.1070 | 917.1070 |
| 12 | verify/QSA.projection/MatMulV3 | 40 | 22.0456 | 881.8250 |
| 13 | verify/GDN/CausalConv1d | 30 | 29.3393 | 880.1780 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 28.7127 | 861.3800 |
| 15 | verify/HC/_hc_combine_final_rowpair_kernel | 80 | 10.3930 | 831.4380 |
| 16 | verify/QSA.projection/QuantBatchMatmulV3 | 30 | 14.2676 | 428.0280 |
| 17 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 9.7028 | 388.1110 |
| 18 | verify/Router/MoeGatingTopK | 40 | 9.6276 | 385.1060 |
| 19 | draft2/QSA/GenericBlockSparseAttention | 1 | 370.7000 | 370.7000 |
| 20 | draft2/Logits/MatMulV3 | 1 | 354.6430 | 354.6430 |
| 21 | draft1/Logits/MatMulV3 | 1 | 350.0270 | 350.0270 |
| 22 | verify/QSA/_store_mxfp4_kv_kernel | 10 | 34.9126 | 349.1260 |
| 23 | verify/Routed.activation/SwiGlu | 40 | 8.0941 | 323.7630 |
| 24 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.7565 | 310.2610 |
| 25 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 10.3237 | 309.7110 |
| 26 | verify/QSA.rotation/Cast | 80 | 3.8604 | 308.8340 |
| 27 | verify/Router/MatMulV3 | 40 | 7.1896 | 287.5830 |
| 28 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 13.1979 | 263.9580 |
| 29 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 8.6271 | 258.8140 |
| 30 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 6.2112 | 248.4470 |
| 31 | verify/Shared.quant/DynamicMxQuant | 40 | 5.8930 | 235.7190 |
| 32 | verify/Router.prequant/DynamicMxQuant | 40 | 5.8021 | 232.0830 |
| 33 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 22.7224 | 227.2240 |
| 34 | verify/Shared.activation/SwigluGroupQuant | 40 | 5.4899 | 219.5970 |
| 35 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 5.3341 | 213.3650 |
| 36 | verify/Routed.quant/DynamicMxQuant | 40 | 5.1071 | 204.2820 |
| 37 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 18.7117 | 187.1170 |
| 38 | verify/Sampling/_resample_kernel | 1 | 186.6740 | 186.6740 |
| 39 | draft1/HC/TextGatedResidual | 3 | 61.1830 | 183.5490 |
| 40 | verify/QSA.projection.quant/DynamicMxQuant | 30 | 6.0363 | 181.0890 |
| 41 | verify/QSA/_compress_qsa_groups_kernel | 10 | 17.4669 | 174.6690 |
| 42 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 5.8132 | 174.3970 |
| 43 | verify/GDN.verify_init/ZerosLike | 30 | 5.6996 | 170.9880 |
| 44 | verify/Shared.gate/MatMulV3 | 40 | 4.0975 | 163.8990 |
| 45 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 149.6540 | 149.6540 |
| 46 | commit/GDN.state/compact_dma_kernel | 3 | 42.2260 | 126.6780 |
| 47 | verify/PLE/_ple_conv_spec_kernel | 1 | 117.1620 | 117.1620 |
| 48 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 114.8490 | 114.8490 |
| 49 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1 | 106.5760 | 106.5760 |
| 50 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 103.6770 | 103.6770 |
| 51 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 103.0390 | 103.0390 |
| 52 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 90.4920 | 90.4920 |
| 53 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 8.8794 | 88.7940 |
| 54 | verify/PLE/_lookup_quantized | 1 | 75.5470 | 75.5470 |
| 55 | verify/Aux/Cast | 45 | 1.6524 | 74.3590 |
| 56 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 72.9690 | 72.9690 |
| 57 | verify/Router.cast/Cast | 40 | 1.7942 | 71.7700 |
| 58 | draft1/Routed.GMM1/GroupedMatmul | 1 | 68.2180 | 68.2180 |
| 59 | verify/QSA.Indexer/_store_indexer_keys | 10 | 6.7502 | 67.5020 |
| 60 | verify/Aux/SearchSorted | 1 | 66.2870 | 66.2870 |
| 61 | verify/QSA.gate/Sigmoid | 10 | 6.3666 | 63.6660 |
| 62 | verify/QSA/_store_qsa_key_position_rows_kernel | 10 | 6.3441 | 63.4410 |
| 63 | verify/Aux/Sub | 30 | 1.9928 | 59.7840 |
| 64 | verify/QSA.query.quant/DynamicMxQuant | 10 | 5.7749 | 57.7490 |
| 65 | verify/QSA.Indexer.quant/DynamicMxQuant | 10 | 5.4774 | 54.7740 |
| 66 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 53.0660 | 53.0660 |
| 67 | draft2/Routed.GMM1/GroupedMatmul | 1 | 52.3580 | 52.3580 |
| 68 | verify/QSA.gate/Mul | 10 | 5.1281 | 51.2810 |
| 69 | draft1/QSA.projection/MatMulV3 | 2 | 25.0835 | 50.1670 |
| 70 | verify/QSA.rotation/TensorMove | 10 | 4.8382 | 48.3820 |
| 71 | draft1/Aux/TensorMove | 5 | 9.5370 | 47.6850 |
| 72 | draft1/Sampling/ArgMaxV2 | 1 | 46.8070 | 46.8070 |
| 73 | draft2/Sampling/ArgMaxV2 | 1 | 46.6130 | 46.6130 |
| 74 | verify/PLE/MatMulV3 | 1 | 46.5750 | 46.5750 |
| 75 | draft2/Aux/SearchSorted | 1 | 44.3190 | 44.3190 |
| 76 | verify/PLE/_ple_gate_kernel | 1 | 43.0730 | 43.0730 |
| 77 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 14.2167 | 42.6500 |
| 78 | draft1/Routed.GMM2/GroupedMatmul | 1 | 41.3090 | 41.3090 |
| 79 | draft1/Aux/Mul | 8 | 4.6171 | 36.9370 |
| 80 | draft2/QSA.projection/MatMulV3 | 3 | 12.0897 | 36.2690 |
| 81 | draft2/Aux/Mul | 10 | 3.6055 | 36.0550 |
| 82 | draft2/Aux/TensorMove | 3 | 12.0003 | 36.0010 |
| 83 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 35.2200 | 35.2200 |
| 84 | draft2/Aux/Cast | 27 | 1.2893 | 34.8110 |
| 85 | draft2/Routed.GMM2/GroupedMatmul | 1 | 34.4360 | 34.4360 |
| 86 | verify/Aux/GatherV2 | 13 | 2.5784 | 33.5190 |
| 87 | draft2/Aux/Add | 16 | 2.0372 | 32.5950 |
| 88 | verify/Aux/Minimum | 15 | 2.1650 | 32.4750 |
| 89 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 10.3040 | 30.9120 |
| 90 | draft1/Aux/NotEqual | 1 | 30.7570 | 30.7570 |
| 91 | draft2/Aux/NotEqual | 1 | 29.8280 | 29.8280 |
| 92 | verify/Aux/ClipByValueV2 | 14 | 2.0693 | 28.9700 |
| 93 | draft2/Sampling/MaskedFill | 1 | 27.9760 | 27.9760 |
| 94 | draft1/Sampling/MaskedFill | 1 | 27.3460 | 27.3460 |
| 95 | draft1/Router/MoeInitRoutingV3 | 1 | 26.5000 | 26.5000 |
| 96 | verify/Aux/Index | 7 | 3.6429 | 25.5000 |
| 97 | draft1/Aux/Add | 8 | 3.1689 | 25.3510 |
| 98 | draft2/HC/MatMulV3.272 | 2 | 12.5535 | 25.1070 |
| 99 | draft1/Aux/RmsNorm | 4 | 6.2698 | 25.0790 |
| 100 | verify/Aux/Add | 12 | 2.0547 | 24.6570 |
| 101 | verify/Aux/Fill | 16 | 1.5128 | 24.2040 |
| 102 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 11.1640 | 22.3280 |
| 103 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 22.1510 | 22.1510 |
| 104 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2 | 10.9565 | 21.9130 |
| 105 | draft2/HC/_hc_gate_mix_kernel | 3 | 6.9587 | 20.8760 |
| 106 | draft2/Aux/RmsNorm | 4 | 5.2097 | 20.8390 |
| 107 | draft1/Aux/Index | 4 | 5.1578 | 20.6310 |
| 108 | draft2/Aux/GatherV2 | 10 | 2.0434 | 20.4340 |
| 109 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 6.7550 | 20.2650 |
| 110 | draft2/Aux/Sub | 12 | 1.6773 | 20.1280 |
| 111 | verify/Aux/_compute_slot_mappings_kernel | 1 | 19.7870 | 19.7870 |
| 112 | draft2/HC/MatMulV3.8192 | 3 | 6.5823 | 19.7470 |
| 113 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 9.8220 | 19.6440 |
| 114 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 6.3340 | 19.0020 |
| 115 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 18.9160 | 18.9160 |
| 116 | draft2/Router/MoeInitRoutingV3 | 1 | 18.8740 | 18.8740 |
| 117 | verify/Aux/FloorDiv | 9 | 2.0538 | 18.4840 |
| 118 | draft2/Aux/Fill | 13 | 1.4195 | 18.4530 |
| 119 | draft2/Aux/ClipByValueV2 | 10 | 1.8281 | 18.2810 |
| 120 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 16.2580 | 16.2580 |
| 121 | draft2/Aux/ConcatD | 4 | 3.9940 | 15.9760 |
| 122 | verify/Sampling/_categorical_finalize_kernel | 1 | 15.8590 | 15.8590 |
| 123 | draft1/Aux/ConcatD | 4 | 3.9290 | 15.7160 |
| 124 | draft2/Aux/Index | 5 | 3.1196 | 15.5980 |
| 125 | draft2/QSA/_store_mxfp4_kv_kernel | 1 | 15.4470 | 15.4470 |
| 126 | verify/Aux/SelectV2 | 8 | 1.8898 | 15.1180 |
| 127 | draft2/Aux/FloorDiv | 8 | 1.8689 | 14.9510 |
| 128 | verify/Aux/GreaterEqual | 9 | 1.6229 | 14.6060 |
| 129 | verify/Aux/LogicalAnd | 10 | 1.3765 | 13.7650 |
| 130 | verify/Aux/TensorMove | 3 | 4.5800 | 13.7400 |
| 131 | verify/Aux/Range | 7 | 1.9451 | 13.6160 |
| 132 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 6.7955 | 13.5910 |
| 133 | draft1/Aux/Slice | 3 | 4.4213 | 13.2640 |
| 134 | verify/Aux/BroadcastTo | 5 | 2.6418 | 13.2090 |
| 135 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 13.1280 | 13.1280 |
| 136 | draft2/Aux/Slice | 3 | 4.2123 | 12.6370 |
| 137 | verify/Aux/Slice | 4 | 3.1253 | 12.5010 |
| 138 | draft2/Aux/SelectV2 | 7 | 1.7851 | 12.4960 |
| 139 | draft2/Aux/LogicalAnd | 10 | 1.1908 | 11.9080 |
| 140 | verify/Aux/_gather_block_tables_kernel | 1 | 11.6060 | 11.6060 |
| 141 | draft2/Aux/GreaterEqual | 8 | 1.4438 | 11.5500 |
| 142 | verify/Aux/Less | 6 | 1.8995 | 11.3970 |
| 143 | verify/Sampling/_post_update_kernel | 1 | 11.1210 | 11.1210 |
| 144 | draft2/Aux/Less | 6 | 1.8453 | 11.0720 |
| 145 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 5.5320 | 11.0640 |
| 146 | verify/Aux/_token_request_mapping_kernel | 2 | 5.4340 | 10.8680 |
| 147 | verify/Aux/AxpyV2 | 2 | 5.3885 | 10.7770 |
| 148 | draft2/Aux/_token_request_mapping_kernel | 2 | 5.2870 | 10.5740 |
| 149 | draft2/Aux/AxpyV2 | 2 | 5.2475 | 10.4950 |
| 150 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 9.7500 | 9.7500 |
| 151 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 9.6660 | 9.6660 |
| 152 | draft1/Router/MoeGatingTopK | 1 | 9.5550 | 9.5550 |
| 153 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 9.3820 | 9.3820 |
| 154 | verify/PLE/_ple_ngram_ids_kernel | 1 | 9.2040 | 9.2040 |
| 155 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 8.7280 | 8.7280 |
| 156 | draft2/QSA/_compress_qsa_groups_kernel | 1 | 8.5520 | 8.5520 |
| 157 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 8.4030 | 8.4030 |
| 158 | draft1/Aux/Sub | 3 | 2.7307 | 8.1920 |
| 159 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 8.0370 | 8.0370 |
| 160 | draft1/Routed.activation/SwiGlu | 1 | 7.9000 | 7.9000 |
| 161 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 7.8480 | 7.8480 |
| 162 | draft2/Aux/Range | 4 | 1.8965 | 7.5860 |
| 163 | draft2/Router/MoeGatingTopK | 1 | 7.4680 | 7.4680 |
| 164 | draft1/Router/MatMulV3 | 1 | 7.3210 | 7.3210 |
| 165 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 7.1870 | 7.1870 |
| 166 | verify/Aux/FloorMod | 3 | 2.3930 | 7.1790 |
| 167 | draft1/Aux/Cast | 4 | 1.7768 | 7.1070 |
| 168 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 6.9090 | 6.9090 |
| 169 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 6.7850 | 6.7850 |
| 170 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 6.7260 | 6.7260 |
| 171 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 6.6150 | 6.6150 |
| 172 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 2.1787 | 6.5360 |
| 173 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 6.4070 | 6.4070 |
| 174 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 6.3570 | 6.3570 |
| 175 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 6.3100 | 6.3100 |
| 176 | draft2/Aux/FloorMod | 3 | 2.0780 | 6.2340 |
| 177 | draft1/Router.prequant/DynamicMxQuant | 1 | 6.1470 | 6.1470 |
| 178 | verify/Aux/ViewCopy | 2 | 3.0665 | 6.1330 |
| 179 | draft1/QSA.gate/Sigmoid | 1 | 5.9670 | 5.9670 |
| 180 | verify/Aux/Cumsum | 1 | 5.9100 | 5.9100 |
| 181 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 5.8650 | 5.8650 |
| 182 | draft1/Aux/GatherV2 | 1 | 5.8430 | 5.8430 |
| 183 | draft2/Aux/DynamicMxQuant | 1 | 5.8330 | 5.8330 |
| 184 | draft2/Aux/ViewCopy | 2 | 2.9120 | 5.8240 |
| 185 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 5.8180 | 5.8180 |
| 186 | verify/Aux/Tile | 1 | 5.7970 | 5.7970 |
| 187 | verify/Aux/Mul | 3 | 1.9230 | 5.7690 |
| 188 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 5.7530 | 5.7530 |
| 189 | draft2/Shared.activation/SwigluGroupQuant | 1 | 5.6820 | 5.6820 |
| 190 | draft2/Routed.activation/SwiGlu | 1 | 5.6650 | 5.6650 |
| 191 | verify/Aux/ZerosLike | 1 | 5.5880 | 5.5880 |
| 192 | draft2/Aux/Cumsum | 1 | 5.5770 | 5.5770 |
| 193 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 5.5740 | 5.5740 |
| 194 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 5.5310 | 5.5310 |
| 195 | draft1/Shared.quant/DynamicMxQuant | 1 | 5.4960 | 5.4960 |
| 196 | verify/Aux/_prepare_rope_positions_kernel | 1 | 5.4920 | 5.4920 |
| 197 | verify/Aux/Greater | 2 | 2.7455 | 5.4910 |
| 198 | draft1/Shared.activation/SwigluGroupQuant | 1 | 5.3640 | 5.3640 |
| 199 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 5.3620 | 5.3620 |
| 200 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 5.2270 | 5.2270 |
| 201 | draft1/QSA.gate/Mul | 1 | 5.1860 | 5.1860 |
| 202 | draft2/Router.prequant/DynamicMxQuant | 1 | 5.1830 | 5.1830 |
| 203 | draft2/Shared.quant/DynamicMxQuant | 1 | 5.1710 | 5.1710 |
| 204 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.1490 | 5.1490 |
| 205 | draft2/QSA.Indexer/_store_indexer_keys | 1 | 5.1040 | 5.1040 |
| 206 | draft1/QSA.rotation/TensorMove | 1 | 5.0060 | 5.0060 |
| 207 | draft2/Router/MatMulV3 | 1 | 4.9710 | 4.9710 |
| 208 | draft2/Aux/Greater | 2 | 2.4805 | 4.9610 |
| 209 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 4.9440 | 4.9440 |
| 210 | draft2/QSA.gate/Sigmoid | 1 | 4.8980 | 4.8980 |
| 211 | draft1/Routed.quant/DynamicMxQuant | 1 | 4.8260 | 4.8260 |
| 212 | verify/Aux/Transpose | 1 | 4.7380 | 4.7380 |
| 213 | verify/Aux/_expand_idx_mapping_kernel | 1 | 4.6900 | 4.6900 |
| 214 | draft2/Routed.quant/DynamicMxQuant | 1 | 4.6250 | 4.6250 |
| 215 | draft2/HC/_hc_silu_kernel | 1 | 4.5070 | 4.5070 |
| 216 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 4.3520 | 4.3520 |
| 217 | draft1/Aux/ViewCopy | 1 | 4.2230 | 4.2230 |
| 218 | draft1/Shared.gate/MatMulV3 | 1 | 4.1670 | 4.1670 |
| 219 | verify/Aux/ReduceSum | 1 | 3.9710 | 3.9710 |
| 220 | draft2/Aux/IndexPutV2 | 1 | 3.8970 | 3.8970 |
| 221 | draft2/QSA.rotation/TensorMove | 1 | 3.8480 | 3.8480 |
| 222 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 3.8440 | 3.8440 |
| 223 | draft2/QSA.gate/Mul | 1 | 3.8330 | 3.8330 |
| 224 | draft2/Aux/Minimum | 2 | 1.8750 | 3.7500 |
| 225 | draft2/Shared.gate/MatMulV3 | 1 | 3.5950 | 3.5950 |
| 226 | verify/Aux/NotEqual | 1 | 2.8970 | 2.8970 |
| 227 | draft1/Aux/Fill | 2 | 1.4000 | 2.8000 |
| 228 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.7490 | 2.7490 |
| 229 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.6470 | 2.6470 |
| 230 | verify/Aux/Equal | 1 | 2.5230 | 2.5230 |
| 231 | verify/Aux/MaskedFill | 1 | 2.4950 | 2.4950 |
| 232 | draft2/Aux/MaskedFill | 1 | 2.4220 | 2.4220 |
| 233 | draft1/Aux/Minimum | 1 | 2.2230 | 2.2230 |
| 234 | draft2/Aux/Equal | 1 | 2.2200 | 2.2200 |
| 235 | draft1/Aux/BroadcastTo | 1 | 2.1520 | 2.1520 |
| 236 | draft1/Router.cast/Cast | 1 | 1.8990 | 1.8990 |
| 237 | draft2/Aux/BroadcastTo | 1 | 1.8680 | 1.8680 |
| 238 | draft2/Router.cast/Cast | 1 | 1.8250 | 1.8250 |

</details>

### observed · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 873.8999 | 8738.9989 | 新 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 282.1730 | 8465.1886 | 新 |
| 3 | verify/HC/TextGatedResidual | 81.0000 | 64.0953 | 5191.7170 | 新 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 1099.5760 | 3298.7281 | 新 |
| 5 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 60.1290 | 2405.1591 | 新 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 36.9739 | 1478.9560 | 新 |
| 7 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 108.2692 | 1082.6924 | 新 |
| 8 | verify/Router/MoeInitRoutingV3 | 40.0000 | 27.0166 | 1080.6632 | 新 |
| 9 | verify/Logits/MatMulV3 | 1.0000 | 1018.6260 | 1018.6260 | 新 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 16.6893 | 1001.3600 | 新 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 906.9845 | 906.9845 | 新 |
| 12 | verify/QSA.projection/MatMulV3 | 40.0000 | 22.0141 | 880.5626 | 新 |
| 13 | verify/GDN/CausalConv1d | 30.0000 | 29.2404 | 877.2115 | 新 |
| 14 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 28.6210 | 858.6305 | 新 |
| 15 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4427 | 835.4152 | 新 |
| 16 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 14.2739 | 428.2162 | 新 |

T_stage = Top16 + Tail − O + G = 38549.1098 + 11506.1482 − 175.6191 + 381.6677 = **50261.3066 µs**。W=50055.2580，U=49879.6389。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 9.6537 | 386.1460 | 新 |
| 18 | verify/Router/MoeGatingTopK | 40.0000 | 9.5767 | 383.0697 | 新 |
| 19 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 364.9782 | 364.9782 | 新 |
| 20 | draft2/Logits/MatMulV3 | 1.0000 | 353.3465 | 353.3465 | 新 |
| 21 | draft1/Logits/MatMulV3 | 1.0000 | 349.1605 | 349.1605 | 新 |
| 22 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 34.8850 | 348.8500 | 新 |
| 23 | verify/Routed.activation/SwiGlu | 40.0000 | 8.0960 | 323.8405 | 新 |
| 24 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 7.7783 | 311.1305 | 新 |
| 25 | verify/QSA.rotation/Cast | 80.0000 | 3.8712 | 309.6936 | 新 |
| 26 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2414 | 307.2420 | 新 |
| 27 | verify/Router/MatMulV3 | 40.0000 | 7.1671 | 286.6834 | 新 |
| 28 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 13.2487 | 264.9740 | 新 |
| 29 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.6347 | 259.0404 | 新 |
| 30 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2580 | 250.3191 | 新 |
| 31 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 5.9406 | 237.6227 | 新 |
| 32 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.8002 | 232.0096 | 新 |
| 33 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 22.9510 | 229.5099 | 新 |
| 34 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.4803 | 219.2102 | 新 |
| 35 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 5.3420 | 213.6798 | 新 |
| 36 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 5.1470 | 205.8792 | 新 |
| 37 | verify/Sampling/_resample_kernel | 1.0000 | 187.0176 | 187.0176 | 新 |
| 38 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 18.6942 | 186.9419 | 新 |
| 39 | draft1/HC/TextGatedResidual | 3.0000 | 61.2923 | 183.8768 | 新 |
| 40 | verify/QSA.projection.quant/DynamicMxQuant | 30.0000 | 6.0586 | 181.7570 | 新 |
| 41 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.8266 | 174.7968 | 新 |
| 42 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.8165 | 174.4942 | 新 |
| 43 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 17.3022 | 173.0225 | 新 |
| 44 | verify/Shared.gate/MatMulV3 | 40.0000 | 4.0862 | 163.4475 | 新 |
| 45 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 149.1733 | 149.1733 | 新 |
| 46 | commit/GDN.state/compact_dma_kernel | 3.0000 | 42.0725 | 126.2174 | 新 |
| 47 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 116.2444 | 116.2444 | 新 |
| 48 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 114.3814 | 114.3814 | 新 |
| 49 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 108.3420 | 108.3420 | 新 |
| 50 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 107.7664 | 107.7664 | 新 |
| 51 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8341 | 88.3406 | 新 |
| 52 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 84.6073 | 84.6073 | 新 |
| 53 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 82.2463 | 82.2463 | 新 |
| 54 | verify/PLE/_lookup_quantized | 1.0000 | 74.0145 | 74.0145 | 新 |
| 55 | verify/Router.cast/Cast | 40.0000 | 1.7853 | 71.4132 | 新 |
| 56 | verify/Aux/Cast | 45.0000 | 1.5721 | 70.7429 | 新 |
| 57 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.7202 | 67.2016 | 新 |
| 58 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 65.8231 | 65.8231 | 新 |
| 59 | verify/QSA.gate/Sigmoid | 10.0000 | 6.4108 | 64.1083 | 新 |
| 60 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 6.2801 | 62.8012 | 新 |
| 61 | verify/Aux/Sub | 30.0000 | 1.9493 | 58.4784 | 新 |
| 62 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.7309 | 57.3092 | 新 |
| 63 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 5.6470 | 56.4702 | 新 |
| 64 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 55.6338 | 55.6338 | 新 |
| 65 | draft1/QSA.projection/MatMulV3 | 2.0000 | 25.3256 | 50.6512 | 新 |
| 66 | verify/QSA.gate/Mul | 10.0000 | 5.0349 | 50.3487 | 新 |
| 67 | verify/QSA.rotation/TensorMove | 10.0000 | 4.8067 | 48.0669 | 新 |
| 68 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 47.4909 | 47.4909 | 新 |
| 69 | draft1/Sampling/ArgMaxV2 | 1.0000 | 46.8312 | 46.8312 | 新 |
| 70 | draft2/Sampling/ArgMaxV2 | 1.0000 | 46.7853 | 46.7853 | 新 |
| 71 | verify/PLE/MatMulV3 | 1.0000 | 46.7763 | 46.7763 | 新 |
| 72 | draft1/Aux/TensorMove | 5.0000 | 9.1847 | 45.9235 | 新 |
| 73 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 45.8718 | 45.8718 | 新 |
| 74 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 14.3368 | 43.0105 | 新 |
| 75 | verify/PLE/_ple_gate_kernel | 1.0000 | 42.0595 | 42.0595 | 新 |
| 76 | draft2/Aux/SearchSorted | 1.0000 | 41.5714 | 41.5714 | 新 |
| 77 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 40.2282 | 40.2282 | 新 |
| 78 | verify/Aux/SearchSorted | 1.0000 | 37.8441 | 37.8441 | 新 |
| 79 | draft1/Aux/Mul | 8.0000 | 4.6913 | 37.5306 | 新 |
| 80 | draft2/QSA.projection/MatMulV3 | 3.0000 | 12.1791 | 36.5373 | 新 |
| 81 | draft2/Aux/Mul | 10.0000 | 3.6479 | 36.4786 | 新 |
| 82 | draft2/Aux/Cast | 27.0000 | 1.3082 | 35.3213 | 新 |
| 83 | draft2/Aux/TensorMove | 3.0000 | 11.7232 | 35.1697 | 新 |
| 84 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 35.0384 | 35.0384 | 新 |
| 85 | verify/Aux/GatherV2 | 13.0000 | 2.5467 | 33.1069 | 新 |
| 86 | draft2/Aux/Add | 16.0000 | 2.0142 | 32.2274 | 新 |
| 87 | verify/Aux/Minimum | 15.0000 | 2.1396 | 32.0939 | 新 |
| 88 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 31.7813 | 31.7813 | 新 |
| 89 | draft1/Aux/NotEqual | 1.0000 | 31.0787 | 31.0787 | 新 |
| 90 | draft2/Aux/NotEqual | 1.0000 | 30.9063 | 30.9063 | 新 |
| 91 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 10.2244 | 30.6733 | 新 |
| 92 | verify/Aux/ClipByValueV2 | 14.0000 | 2.0746 | 29.0439 | 新 |
| 93 | draft1/Sampling/MaskedFill | 1.0000 | 27.3632 | 27.3632 | 新 |
| 94 | draft2/Sampling/MaskedFill | 1.0000 | 27.1440 | 27.1440 | 新 |
| 95 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 27.0168 | 27.0168 | 新 |
| 96 | verify/Aux/Index | 7.0000 | 3.5406 | 24.7842 | 新 |
| 97 | draft1/Aux/RmsNorm | 4.0000 | 6.1795 | 24.7181 | 新 |
| 98 | draft2/HC/MatMulV3.272 | 2.0000 | 12.3003 | 24.6006 | 新 |
| 99 | draft1/Aux/Add | 8.0000 | 3.0398 | 24.3181 | 新 |
| 100 | verify/Aux/Fill | 16.0000 | 1.4931 | 23.8890 | 新 |
| 101 | verify/Aux/Add | 12.0000 | 1.8964 | 22.7568 | 新 |
| 102 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 11.2304 | 22.4607 | 新 |
| 103 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.8763 | 21.7526 | 新 |
| 104 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.6617 | 21.6617 | 新 |
| 105 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 7.0595 | 21.1785 | 新 |
| 106 | draft1/Aux/Index | 4.0000 | 5.1758 | 20.7030 | 新 |
| 107 | draft2/Aux/Sub | 12.0000 | 1.6910 | 20.2920 | 新 |
| 108 | draft2/Aux/GatherV2 | 10.0000 | 2.0289 | 20.2892 | 新 |
| 109 | draft2/Aux/RmsNorm | 4.0000 | 5.0424 | 20.1697 | 新 |
| 110 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.0237 | 20.0474 | 新 |
| 111 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.6185 | 19.8556 | 新 |
| 112 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 19.6322 | 19.6322 | 新 |
| 113 | draft2/HC/MatMulV3.8192 | 3.0000 | 6.5392 | 19.6176 | 新 |
| 114 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 18.7691 | 18.7691 | 新 |
| 115 | draft2/Aux/Fill | 13.0000 | 1.4137 | 18.3785 | 新 |
| 116 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.8274 | 18.2736 | 新 |
| 117 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 18.0074 | 18.0074 | 新 |
| 118 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.9840 | 17.9519 | 新 |
| 119 | verify/Aux/FloorDiv | 9.0000 | 1.9726 | 17.7532 | 新 |
| 120 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 16.6968 | 16.6968 | 新 |
| 121 | draft1/Aux/ConcatD | 4.0000 | 3.9214 | 15.6857 | 新 |
| 122 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 15.6804 | 15.6804 | 新 |
| 123 | draft2/Aux/Index | 5.0000 | 3.1270 | 15.6350 | 新 |
| 124 | draft2/Aux/ConcatD | 4.0000 | 3.8931 | 15.5726 | 新 |
| 125 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 15.4052 | 15.4052 | 新 |
| 126 | draft2/Aux/FloorDiv | 8.0000 | 1.8643 | 14.9147 | 新 |
| 127 | verify/Aux/SelectV2 | 8.0000 | 1.7761 | 14.2085 | 新 |
| 128 | verify/Aux/TensorMove | 3.0000 | 4.6317 | 13.8951 | 新 |
| 129 | verify/Aux/GreaterEqual | 9.0000 | 1.5385 | 13.8469 | 新 |
| 130 | draft1/Aux/Slice | 3.0000 | 4.6086 | 13.8258 | 新 |
| 131 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.8908 | 13.7815 | 新 |
| 132 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.3926 | 13.3926 | 新 |
| 133 | verify/Aux/Range | 7.0000 | 1.8492 | 12.9442 | 新 |
| 134 | verify/Aux/BroadcastTo | 5.0000 | 2.5587 | 12.7933 | 新 |
| 135 | draft2/Aux/SelectV2 | 7.0000 | 1.7653 | 12.3568 | 新 |
| 136 | draft2/Aux/Slice | 3.0000 | 4.1089 | 12.3268 | 新 |
| 137 | verify/Aux/LogicalAnd | 10.0000 | 1.2308 | 12.3081 | 新 |
| 138 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 12.1724 | 12.1724 | 新 |
| 139 | draft2/Aux/LogicalAnd | 10.0000 | 1.2103 | 12.1030 | 新 |
| 140 | verify/Aux/Slice | 4.0000 | 2.9054 | 11.6214 | 新 |
| 141 | draft2/Aux/GreaterEqual | 8.0000 | 1.4522 | 11.6178 | 新 |
| 142 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7300 | 11.4600 | 新 |
| 143 | verify/Sampling/_post_update_kernel | 1.0000 | 11.3830 | 11.3830 | 新 |
| 144 | verify/Aux/Less | 6.0000 | 1.8088 | 10.8528 | 新 |
| 145 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 5.4209 | 10.8418 | 新 |
| 146 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3268 | 10.6536 | 新 |
| 147 | draft2/Aux/Less | 6.0000 | 1.7602 | 10.5613 | 新 |
| 148 | draft2/Aux/AxpyV2 | 2.0000 | 5.2006 | 10.4012 | 新 |
| 149 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 10.3528 | 10.3528 | 新 |
| 150 | verify/Aux/AxpyV2 | 2.0000 | 5.0785 | 10.1570 | 新 |
| 151 | draft1/Router/MoeGatingTopK | 1.0000 | 9.7951 | 9.7951 | 新 |
| 152 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.7556 | 9.7556 | 新 |
| 153 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 9.6715 | 9.6715 | 新 |
| 154 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 8.9619 | 8.9619 | 新 |
| 155 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.9543 | 8.9543 | 新 |
| 156 | draft1/Aux/Sub | 3.0000 | 2.8489 | 8.5466 | 新 |
| 157 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 8.4859 | 8.4859 | 新 |
| 158 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 8.0821 | 8.0821 | 新 |
| 159 | draft1/Routed.activation/SwiGlu | 1.0000 | 8.0336 | 8.0336 | 新 |
| 160 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0125 | 8.0125 | 新 |
| 161 | draft2/Aux/Range | 4.0000 | 1.8874 | 7.5496 | 新 |
| 162 | draft1/Router/MatMulV3 | 1.0000 | 7.5465 | 7.5465 | 新 |
| 163 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4571 | 7.4571 | 新 |
| 164 | draft1/Aux/Cast | 4.0000 | 1.8265 | 7.3058 | 新 |
| 165 | draft2/Router/MoeGatingTopK | 1.0000 | 7.2907 | 7.2907 | 新 |
| 166 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.1813 | 7.1813 | 新 |
| 167 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.9012 | 6.9012 | 新 |
| 168 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.8020 | 6.8020 | 新 |
| 169 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.6621 | 6.6621 | 新 |
| 170 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 6.6300 | 6.6300 | 新 |
| 171 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1874 | 6.5623 | 新 |
| 172 | verify/Aux/FloorMod | 3.0000 | 2.1791 | 6.5373 | 新 |
| 173 | draft1/QSA.gate/Sigmoid | 1.0000 | 6.4869 | 6.4869 | 新 |
| 174 | verify/Aux/Tile | 1.0000 | 6.4844 | 6.4844 | 新 |
| 175 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.4287 | 6.4287 | 新 |
| 176 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 6.3274 | 6.3274 | 新 |
| 177 | draft2/Aux/FloorMod | 3.0000 | 2.0741 | 6.2224 | 新 |
| 178 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.1928 | 6.1928 | 新 |
| 179 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.9916 | 5.9916 | 新 |
| 180 | verify/Aux/ViewCopy | 2.0000 | 2.9519 | 5.9038 | 新 |
| 181 | verify/Aux/Cumsum | 1.0000 | 5.8707 | 5.8707 | 新 |
| 182 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.8521 | 5.8521 | 新 |
| 183 | draft2/Aux/ViewCopy | 2.0000 | 2.9033 | 5.8066 | 新 |
| 184 | draft1/Aux/GatherV2 | 1.0000 | 5.7769 | 5.7769 | 新 |
| 185 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.7632 | 5.7632 | 新 |
| 186 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.7540 | 5.7540 | 新 |
| 187 | verify/Aux/Mul | 3.0000 | 1.8979 | 5.6938 | 新 |
| 188 | draft2/Routed.activation/SwiGlu | 1.0000 | 5.6770 | 5.6770 | 新 |
| 189 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.6485 | 5.6485 | 新 |
| 190 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.6247 | 5.6247 | 新 |
| 191 | draft2/Aux/Cumsum | 1.0000 | 5.5835 | 5.5835 | 新 |
| 192 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.5610 | 5.5610 | 新 |
| 193 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.5387 | 5.5387 | 新 |
| 194 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.5112 | 5.5112 | 新 |
| 195 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.4907 | 5.4907 | 新 |
| 196 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.4534 | 5.4534 | 新 |
| 197 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.4446 | 5.4446 | 新 |
| 198 | verify/Aux/ZerosLike | 1.0000 | 5.3823 | 5.3823 | 新 |
| 199 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.3540 | 5.3540 | 新 |
| 200 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 5.3523 | 5.3523 | 新 |
| 201 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 5.3120 | 5.3120 | 新 |
| 202 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 5.2665 | 5.2665 | 新 |
| 203 | verify/Aux/Greater | 2.0000 | 2.6246 | 5.2492 | 新 |
| 204 | draft2/Aux/Greater | 2.0000 | 2.5565 | 5.1130 | 新 |
| 205 | draft2/QSA.gate/Sigmoid | 1.0000 | 5.0993 | 5.0993 | 新 |
| 206 | draft2/Router/MatMulV3 | 1.0000 | 5.0929 | 5.0929 | 新 |
| 207 | draft1/QSA.gate/Mul | 1.0000 | 5.0908 | 5.0908 | 新 |
| 208 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.0382 | 5.0382 | 新 |
| 209 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 5.0345 | 5.0345 | 新 |
| 210 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.9743 | 4.9743 | 新 |
| 211 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.9212 | 4.9212 | 新 |
| 212 | verify/Aux/Transpose | 1.0000 | 4.4584 | 4.4584 | 新 |
| 213 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.4434 | 4.4434 | 新 |
| 214 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.3936 | 4.3936 | 新 |
| 215 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.3773 | 4.3773 | 新 |
| 216 | draft1/Aux/ViewCopy | 1.0000 | 4.2589 | 4.2589 | 新 |
| 217 | draft1/Shared.gate/MatMulV3 | 1.0000 | 4.1572 | 4.1572 | 新 |
| 218 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.0862 | 4.0862 | 新 |
| 219 | verify/Aux/ReduceSum | 1.0000 | 4.0860 | 4.0860 | 新 |
| 220 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.0168 | 4.0168 | 新 |
| 221 | draft2/Aux/IndexPutV2 | 1.0000 | 3.9925 | 3.9925 | 新 |
| 222 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9401 | 3.9401 | 新 |
| 223 | draft2/QSA.gate/Mul | 1.0000 | 3.9177 | 3.9177 | 新 |
| 224 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.8238 | 3.8238 | 新 |
| 225 | draft2/Aux/Minimum | 2.0000 | 1.8680 | 3.7360 | 新 |
| 226 | verify/Aux/NotEqual | 1.0000 | 2.9660 | 2.9660 | 新 |
| 227 | draft1/Aux/Fill | 2.0000 | 1.4258 | 2.8517 | 新 |
| 228 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.7214 | 2.7214 | 新 |
| 229 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6658 | 2.6658 | 新 |
| 230 | draft2/Aux/MaskedFill | 1.0000 | 2.5013 | 2.5013 | 新 |
| 231 | verify/Aux/MaskedFill | 1.0000 | 2.4906 | 2.4906 | 新 |
| 232 | verify/Aux/Equal | 1.0000 | 2.3573 | 2.3573 | 新 |
| 233 | draft2/Aux/Equal | 1.0000 | 2.3395 | 2.3395 | 新 |
| 234 | draft1/Aux/Minimum | 1.0000 | 2.2308 | 2.2308 | 新 |
| 235 | draft1/Aux/BroadcastTo | 1.0000 | 2.1539 | 2.1539 | 新 |
| 236 | draft1/Router.cast/Cast | 1.0000 | 1.9559 | 1.9559 | 新 |
| 237 | draft2/Aux/BroadcastTo | 1.0000 | 1.9483 | 1.9483 | 新 |
| 238 | draft2/Router.cast/Cast | 1.0000 | 1.8479 | 1.8479 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 9.6604 | 386.4160 | 17 |
| 18 | verify/Router/MoeGatingTopK | 40.0000 | 9.5708 | 382.8308 | 18 |
| 19 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 366.5385 | 366.5385 | 19 |
| 20 | draft2/Logits/MatMulV3 | 1.0000 | 353.0827 | 353.0827 | 20 |
| 21 | draft1/Logits/MatMulV3 | 1.0000 | 349.0057 | 349.0057 | 21 |
| 22 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 34.8765 | 348.7646 | 22 |
| 23 | verify/Routed.activation/SwiGlu | 40.0000 | 8.0958 | 323.8320 | 23 |
| 24 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 7.7741 | 310.9633 | 24 |
| 25 | verify/QSA.rotation/Cast | 80.0000 | 3.8732 | 309.8592 | 25 |
| 26 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2418 | 307.2532 | 26 |
| 27 | verify/Router/MatMulV3 | 40.0000 | 7.1686 | 286.7444 | 27 |
| 28 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 13.2473 | 264.9452 | 28 |
| 29 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.6446 | 259.3385 | 29 |
| 30 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2596 | 250.3844 | 30 |
| 31 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 5.9369 | 237.4771 | 31 |
| 32 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.8020 | 232.0804 | 32 |
| 33 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 22.9175 | 229.1749 | 33 |
| 34 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.4759 | 219.0348 | 34 |
| 35 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 5.3413 | 213.6516 | 35 |
| 36 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 5.1363 | 205.4516 | 36 |
| 37 | verify/Sampling/_resample_kernel | 1.0000 | 187.0586 | 187.0586 | 37 |
| 38 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 18.6717 | 186.7168 | 38 |
| 39 | draft1/HC/TextGatedResidual | 3.0000 | 61.3529 | 184.0588 | 39 |
| 40 | verify/QSA.projection.quant/DynamicMxQuant | 30.0000 | 6.0478 | 181.4349 | 40 |
| 41 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.8274 | 174.8211 | 41 |
| 42 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.8149 | 174.4462 | 42 |
| 43 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 17.3160 | 173.1596 | 43 |
| 44 | verify/Shared.gate/MatMulV3 | 40.0000 | 4.0859 | 163.4378 | 44 |
| 45 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 149.1047 | 149.1047 | 45 |
| 46 | commit/GDN.state/compact_dma_kernel | 3.0000 | 42.0965 | 126.2894 | 46 |
| 47 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 116.2892 | 116.2892 | 47 |
| 48 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 114.3297 | 114.3297 | 48 |
| 49 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 108.2357 | 108.2357 | 49 |
| 50 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 107.8244 | 107.8244 | 50 |
| 51 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8284 | 88.2839 | 51 |
| 52 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 85.1276 | 85.1276 | 52 |
| 53 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 83.3220 | 83.3220 | 53 |
| 54 | verify/PLE/_lookup_quantized | 1.0000 | 73.8506 | 73.8506 | 54 |
| 55 | verify/Router.cast/Cast | 40.0000 | 1.7863 | 71.4503 | 55 |
| 56 | verify/Aux/Cast | 45.0000 | 1.5740 | 70.8285 | 56 |
| 57 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.7240 | 67.2400 | 57 |
| 58 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 65.5476 | 65.5476 | 58 |
| 59 | verify/QSA.gate/Sigmoid | 10.0000 | 6.4282 | 64.2824 | 59 |
| 60 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 6.2666 | 62.6659 | 60 |
| 61 | verify/Aux/Sub | 30.0000 | 1.9547 | 58.6406 | 61 |
| 62 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.7493 | 57.4930 | 62 |
| 63 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 5.6558 | 56.5579 | 63 |
| 64 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 55.7809 | 55.7809 | 64 |
| 65 | draft1/QSA.projection/MatMulV3 | 2.0000 | 25.3286 | 50.6572 | 65 |
| 66 | verify/QSA.gate/Mul | 10.0000 | 5.0429 | 50.4288 | 66 |
| 67 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7893 | 47.8931 | 67 |
| 68 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 47.7246 | 47.7246 | 68 |
| 69 | draft1/Sampling/ArgMaxV2 | 1.0000 | 46.8154 | 46.8154 | 69 |
| 70 | draft2/Sampling/ArgMaxV2 | 1.0000 | 46.7717 | 46.7717 | 70 |
| 71 | verify/PLE/MatMulV3 | 1.0000 | 46.7543 | 46.7543 | 71 |
| 72 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 46.6215 | 46.6215 | 73 |
| 73 | draft1/Aux/TensorMove | 5.0000 | 9.1906 | 45.9530 | 72 |
| 74 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 14.3405 | 43.0214 | 74 |
| 75 | draft2/Aux/SearchSorted | 1.0000 | 42.7334 | 42.7334 | 76 |
| 76 | verify/PLE/_ple_gate_kernel | 1.0000 | 42.0679 | 42.0679 | 75 |
| 77 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 40.0983 | 40.0983 | 77 |
| 78 | verify/Aux/SearchSorted | 1.0000 | 38.9873 | 38.9873 | 78 |
| 79 | draft1/Aux/Mul | 8.0000 | 4.6871 | 37.4970 | 79 |
| 80 | draft2/QSA.projection/MatMulV3 | 3.0000 | 12.1864 | 36.5592 | 80 |
| 81 | draft2/Aux/Mul | 10.0000 | 3.6526 | 36.5257 | 81 |
| 82 | draft2/Aux/Cast | 27.0000 | 1.3113 | 35.4046 | 82 |
| 83 | draft2/Aux/TensorMove | 3.0000 | 11.7085 | 35.1256 | 83 |
| 84 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 35.0479 | 35.0479 | 84 |
| 85 | verify/Aux/GatherV2 | 13.0000 | 2.5489 | 33.1361 | 85 |
| 86 | draft2/Aux/Add | 16.0000 | 2.0137 | 32.2193 | 86 |
| 87 | verify/Aux/Minimum | 15.0000 | 2.1370 | 32.0553 | 87 |
| 88 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 31.8935 | 31.8935 | 88 |
| 89 | draft2/Aux/NotEqual | 1.0000 | 30.9567 | 30.9567 | 90 |
| 90 | draft1/Aux/NotEqual | 1.0000 | 30.8958 | 30.8958 | 89 |
| 91 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 10.2252 | 30.6757 | 91 |
| 92 | verify/Aux/ClipByValueV2 | 14.0000 | 2.0766 | 29.0720 | 92 |
| 93 | draft1/Sampling/MaskedFill | 1.0000 | 27.3663 | 27.3663 | 93 |
| 94 | draft2/Sampling/MaskedFill | 1.0000 | 27.1963 | 27.1963 | 94 |
| 95 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 27.1410 | 27.1410 | 95 |
| 96 | verify/Aux/Index | 7.0000 | 3.5361 | 24.7524 | 96 |
| 97 | draft1/Aux/RmsNorm | 4.0000 | 6.1737 | 24.6949 | 97 |
| 98 | draft2/HC/MatMulV3.272 | 2.0000 | 12.3225 | 24.6450 | 98 |
| 99 | draft1/Aux/Add | 8.0000 | 3.0422 | 24.3373 | 99 |
| 100 | verify/Aux/Fill | 16.0000 | 1.4954 | 23.9265 | 100 |
| 101 | verify/Aux/Add | 12.0000 | 1.8978 | 22.7740 | 101 |
| 102 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 11.2209 | 22.4417 | 102 |
| 103 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.8945 | 21.7889 | 103 |
| 104 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.6502 | 21.6502 | 104 |
| 105 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 7.0080 | 21.0239 | 105 |
| 106 | draft1/Aux/Index | 4.0000 | 5.1628 | 20.6514 | 106 |
| 107 | draft2/Aux/GatherV2 | 10.0000 | 2.0295 | 20.2951 | 108 |
| 108 | draft2/Aux/RmsNorm | 4.0000 | 5.0683 | 20.2731 | 109 |
| 109 | draft2/Aux/Sub | 12.0000 | 1.6889 | 20.2669 | 107 |
| 110 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.0181 | 20.0361 | 110 |
| 111 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.5855 | 19.7566 | 111 |
| 112 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 19.6956 | 19.6956 | 112 |
| 113 | draft2/HC/MatMulV3.8192 | 3.0000 | 6.5140 | 19.5419 | 113 |
| 114 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 18.8088 | 18.8088 | 114 |
| 115 | draft2/Aux/Fill | 13.0000 | 1.4132 | 18.3719 | 115 |
| 116 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.8303 | 18.3034 | 116 |
| 117 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 18.1878 | 18.1878 | 117 |
| 118 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.0153 | 18.0458 | 118 |
| 119 | verify/Aux/FloorDiv | 9.0000 | 1.9752 | 17.7764 | 119 |
| 120 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 16.6985 | 16.6985 | 120 |
| 121 | draft1/Aux/ConcatD | 4.0000 | 3.9302 | 15.7209 | 121 |
| 122 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 15.6603 | 15.6603 | 122 |
| 123 | draft2/Aux/ConcatD | 4.0000 | 3.9088 | 15.6351 | 124 |
| 124 | draft2/Aux/Index | 5.0000 | 3.1270 | 15.6349 | 123 |
| 125 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 15.3968 | 15.3968 | 125 |
| 126 | draft2/Aux/FloorDiv | 8.0000 | 1.8622 | 14.8974 | 126 |
| 127 | verify/Aux/SelectV2 | 8.0000 | 1.7699 | 14.1589 | 127 |
| 128 | verify/Aux/TensorMove | 3.0000 | 4.6400 | 13.9200 | 128 |
| 129 | verify/Aux/GreaterEqual | 9.0000 | 1.5426 | 13.8833 | 129 |
| 130 | draft1/Aux/Slice | 3.0000 | 4.5977 | 13.7931 | 130 |
| 131 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.8871 | 13.7742 | 131 |
| 132 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.4099 | 13.4099 | 132 |
| 133 | verify/Aux/Range | 7.0000 | 1.8514 | 12.9600 | 133 |
| 134 | verify/Aux/BroadcastTo | 5.0000 | 2.5718 | 12.8589 | 134 |
| 135 | draft2/Aux/Slice | 3.0000 | 4.1209 | 12.3627 | 136 |
| 136 | draft2/Aux/SelectV2 | 7.0000 | 1.7644 | 12.3506 | 135 |
| 137 | verify/Aux/LogicalAnd | 10.0000 | 1.2334 | 12.3343 | 137 |
| 138 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 12.1976 | 12.1976 | 138 |
| 139 | draft2/Aux/LogicalAnd | 10.0000 | 1.2103 | 12.1030 | 139 |
| 140 | draft2/Aux/GreaterEqual | 8.0000 | 1.4536 | 11.6289 | 141 |
| 141 | verify/Aux/Slice | 4.0000 | 2.9027 | 11.6106 | 140 |
| 142 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7186 | 11.4372 | 142 |
| 143 | verify/Sampling/_post_update_kernel | 1.0000 | 11.3250 | 11.3250 | 143 |
| 144 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 5.4392 | 10.8783 | 145 |
| 145 | verify/Aux/Less | 6.0000 | 1.8021 | 10.8123 | 144 |
| 146 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3144 | 10.6288 | 146 |
| 147 | draft2/Aux/Less | 6.0000 | 1.7589 | 10.5532 | 147 |
| 148 | draft2/Aux/AxpyV2 | 2.0000 | 5.2084 | 10.4167 | 148 |
| 149 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 10.3246 | 10.3246 | 149 |
| 150 | verify/Aux/AxpyV2 | 2.0000 | 5.0966 | 10.1931 | 150 |
| 151 | draft1/Router/MoeGatingTopK | 1.0000 | 9.8294 | 9.8294 | 151 |
| 152 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.7418 | 9.7418 | 152 |
| 153 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 9.6983 | 9.6983 | 153 |
| 154 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.9671 | 8.9671 | 155 |
| 155 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 8.9372 | 8.9372 | 154 |
| 156 | draft1/Aux/Sub | 3.0000 | 2.8316 | 8.4948 | 156 |
| 157 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 8.4664 | 8.4664 | 157 |
| 158 | draft1/Routed.activation/SwiGlu | 1.0000 | 8.1436 | 8.1436 | 159 |
| 159 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 8.0934 | 8.0934 | 158 |
| 160 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0411 | 8.0411 | 160 |
| 161 | draft2/Aux/Range | 4.0000 | 1.8933 | 7.5731 | 161 |
| 162 | draft1/Router/MatMulV3 | 1.0000 | 7.5107 | 7.5107 | 162 |
| 163 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4544 | 7.4544 | 163 |
| 164 | draft1/Aux/Cast | 4.0000 | 1.8312 | 7.3247 | 164 |
| 165 | draft2/Router/MoeGatingTopK | 1.0000 | 7.3065 | 7.3065 | 165 |
| 166 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.2092 | 7.2092 | 166 |
| 167 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.8499 | 6.8499 | 167 |
| 168 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.7739 | 6.7739 | 168 |
| 169 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.6729 | 6.6729 | 169 |
| 170 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 6.6611 | 6.6611 | 170 |
| 171 | verify/Aux/FloorMod | 3.0000 | 2.1813 | 6.5440 | 172 |
| 172 | draft1/QSA.gate/Sigmoid | 1.0000 | 6.5310 | 6.5310 | 173 |
| 173 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1698 | 6.5095 | 171 |
| 174 | verify/Aux/Tile | 1.0000 | 6.4135 | 6.4135 | 174 |
| 175 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.4032 | 6.4032 | 175 |
| 176 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 6.2953 | 6.2953 | 176 |
| 177 | draft2/Aux/FloorMod | 3.0000 | 2.0719 | 6.2156 | 177 |
| 178 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.1730 | 6.1730 | 178 |
| 179 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.9676 | 5.9676 | 179 |
| 180 | verify/Aux/ViewCopy | 2.0000 | 2.9445 | 5.8890 | 180 |
| 181 | verify/Aux/Cumsum | 1.0000 | 5.8638 | 5.8638 | 181 |
| 182 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.8463 | 5.8463 | 182 |
| 183 | draft1/Aux/GatherV2 | 1.0000 | 5.8459 | 5.8459 | 184 |
| 184 | draft2/Aux/ViewCopy | 2.0000 | 2.9127 | 5.8255 | 183 |
| 185 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.7745 | 5.7745 | 186 |
| 186 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.7439 | 5.7439 | 185 |
| 187 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7370 | 5.7370 | 189 |
| 188 | verify/Aux/Mul | 3.0000 | 1.9045 | 5.7136 | 187 |
| 189 | draft2/Routed.activation/SwiGlu | 1.0000 | 5.6843 | 5.6843 | 188 |
| 190 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.6311 | 5.6311 | 190 |
| 191 | draft2/Aux/Cumsum | 1.0000 | 5.5877 | 5.5877 | 191 |
| 192 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.5808 | 5.5808 | 192 |
| 193 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.5759 | 5.5759 | 194 |
| 194 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.5397 | 5.5398 | 193 |
| 195 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.4618 | 5.4618 | 195 |
| 196 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.4477 | 5.4477 | 197 |
| 197 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.4445 | 5.4445 | 196 |
| 198 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.3538 | 5.3538 | 199 |
| 199 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 5.3441 | 5.3441 | 200 |
| 200 | verify/Aux/ZerosLike | 1.0000 | 5.3129 | 5.3129 | 198 |
| 201 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 5.2906 | 5.2906 | 202 |
| 202 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 5.2641 | 5.2641 | 201 |
| 203 | verify/Aux/Greater | 2.0000 | 2.6206 | 5.2411 | 203 |
| 204 | draft1/QSA.gate/Mul | 1.0000 | 5.1435 | 5.1435 | 207 |
| 205 | draft2/Aux/Greater | 2.0000 | 2.5499 | 5.0999 | 204 |
| 206 | draft2/QSA.gate/Sigmoid | 1.0000 | 5.0942 | 5.0942 | 205 |
| 207 | draft2/Router/MatMulV3 | 1.0000 | 5.0802 | 5.0802 | 206 |
| 208 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 5.0285 | 5.0285 | 209 |
| 209 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.0183 | 5.0183 | 208 |
| 210 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.9856 | 4.9856 | 210 |
| 211 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8873 | 4.8873 | 211 |
| 212 | verify/Aux/Transpose | 1.0000 | 4.4540 | 4.4540 | 212 |
| 213 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.4374 | 4.4374 | 213 |
| 214 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.3879 | 4.3879 | 215 |
| 215 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.3853 | 4.3853 | 214 |
| 216 | draft1/Aux/ViewCopy | 1.0000 | 4.2589 | 4.2589 | 216 |
| 217 | draft1/Shared.gate/MatMulV3 | 1.0000 | 4.1690 | 4.1690 | 217 |
| 218 | verify/Aux/ReduceSum | 1.0000 | 4.0880 | 4.0880 | 219 |
| 219 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.0829 | 4.0829 | 218 |
| 220 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.0390 | 4.0390 | 220 |
| 221 | draft2/Aux/IndexPutV2 | 1.0000 | 3.9724 | 3.9724 | 221 |
| 222 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9460 | 3.9460 | 222 |
| 223 | draft2/QSA.gate/Mul | 1.0000 | 3.9131 | 3.9131 | 223 |
| 224 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.8154 | 3.8154 | 224 |
| 225 | draft2/Aux/Minimum | 2.0000 | 1.8546 | 3.7093 | 225 |
| 226 | verify/Aux/NotEqual | 1.0000 | 2.9418 | 2.9418 | 226 |
| 227 | draft1/Aux/Fill | 2.0000 | 1.4266 | 2.8533 | 227 |
| 228 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.7147 | 2.7147 | 228 |
| 229 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6748 | 2.6748 | 229 |
| 230 | draft2/Aux/MaskedFill | 1.0000 | 2.4979 | 2.4979 | 230 |
| 231 | verify/Aux/MaskedFill | 1.0000 | 2.4845 | 2.4845 | 231 |
| 232 | verify/Aux/Equal | 1.0000 | 2.3554 | 2.3554 | 232 |
| 233 | draft2/Aux/Equal | 1.0000 | 2.3415 | 2.3415 | 233 |
| 234 | draft1/Aux/Minimum | 1.0000 | 2.2568 | 2.2568 | 234 |
| 235 | draft1/Aux/BroadcastTo | 1.0000 | 2.1519 | 2.1519 | 235 |
| 236 | draft2/Aux/BroadcastTo | 1.0000 | 1.9731 | 1.9731 | 237 |
| 237 | draft1/Router.cast/Cast | 1.0000 | 1.9485 | 1.9485 | 236 |
| 238 | draft2/Router.cast/Cast | 1.0000 | 1.8494 | 1.8494 | 238 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 21 |
| 18 | draft2/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 20 |
| 19 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2418 | 307.2532 | 26 |
| 20 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 29.9081 | 299.0806 | 7 |
| 21 | verify/QSA.rotation/Cast | 80.0000 | 3.6653 | 293.2226 | 25 |
| 22 | verify/Routed.activation/SwiGlu | 40.0000 | 6.8991 | 275.9651 | 23 |
| 23 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 8.9016 | 267.0471 | 16 |
| 24 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 13.2473 | 264.9452 | 28 |
| 25 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.6446 | 259.3385 | 29 |
| 26 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2596 | 250.3844 | 30 |
| 27 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 22.9175 | 229.1749 | 33 |
| 28 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 5.5114 | 220.4575 | 31 |
| 29 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.3521 | 214.0829 | 32 |
| 30 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.1677 | 206.7068 | 34 |
| 31 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 4.8868 | 195.4721 | 36 |
| 32 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 18.6717 | 186.7168 | 38 |
| 33 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 17.3160 | 173.1596 | 43 |
| 34 | verify/QSA.projection.quant/DynamicMxQuant | 30.0000 | 5.6189 | 168.5658 | 40 |
| 35 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.6137 | 168.4121 | 41 |
| 36 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.5783 | 167.3487 | 42 |
| 37 | draft1/HC/TextGatedResidual | 3.0000 | 54.9877 | 164.9631 | 39 |
| 38 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 149.1047 | 149.1047 | 45 |
| 39 | verify/Sampling/_resample_kernel | 1.0000 | 127.3957 | 127.3957 | 37 |
| 40 | commit/GDN.state/compact_dma_kernel | 3.0000 | 42.0965 | 126.2894 | 46 |
| 41 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 125.3409 | 125.3409 | 11 |
| 42 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 116.2892 | 116.2892 | 47 |
| 43 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8284 | 88.2839 | 51 |
| 44 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 85.1276 | 85.1276 | 52 |
| 45 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 83.3220 | 83.3220 | 53 |
| 46 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 82.1955 | 82.1955 | 48 |
| 47 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 78.8715 | 78.8715 | 58 |
| 48 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 1.9600 | 78.3992 | 24 |
| 49 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 77.1535 | 77.1535 | 68 |
| 50 | verify/PLE/_lookup_quantized | 1.0000 | 71.5058 | 71.5058 | 54 |
| 51 | verify/Router.cast/Cast | 40.0000 | 1.7322 | 69.2892 | 55 |
| 52 | verify/Aux/Cast | 45.0000 | 1.5126 | 68.0648 | 56 |
| 53 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.7240 | 67.2400 | 57 |
| 54 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 6.2666 | 62.6659 | 60 |
| 55 | verify/QSA.gate/Sigmoid | 10.0000 | 5.9262 | 59.2622 | 59 |
| 56 | verify/Aux/Sub | 30.0000 | 1.9262 | 57.7857 | 61 |
| 57 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 55.7809 | 55.7809 | 64 |
| 58 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.4344 | 54.3436 | 62 |
| 59 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 5.3506 | 53.5056 | 63 |
| 60 | draft1/Aux/TensorMove | 5.0000 | 10.5185 | 52.5924 | 73 |
| 61 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 51.0158 | 51.0158 | 149 |
| 62 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7893 | 47.8931 | 67 |
| 63 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 46.6215 | 46.6215 | 72 |
| 64 | verify/QSA.gate/Mul | 10.0000 | 4.3459 | 43.4595 | 66 |
| 65 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 42.9616 | 42.9616 | 19 |
| 66 | draft2/Aux/SearchSorted | 1.0000 | 42.7334 | 42.7334 | 75 |
| 67 | draft1/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 90 |
| 68 | draft1/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 93 |
| 69 | draft2/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 89 |
| 70 | draft2/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 94 |
| 71 | verify/PLE/_ple_gate_kernel | 1.0000 | 42.0679 | 42.0679 | 76 |
| 72 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 41.7369 | 41.7369 | 77 |
| 73 | draft2/Aux/TensorMove | 3.0000 | 13.5760 | 40.7279 | 83 |
| 74 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 39.3440 | 39.3440 | 88 |
| 75 | draft1/QSA.projection/MatMulV3 | 2.0000 | 19.6225 | 39.2449 | 65 |
| 76 | verify/Router/MatMulV3 | 40.0000 | 0.9811 | 39.2449 | 27 |
| 77 | verify/PLE/MatMulV3 | 1.0000 | 39.2449 | 39.2449 | 71 |
| 78 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.9800 | 39.1996 | 35 |
| 79 | verify/Aux/SearchSorted | 1.0000 | 38.9873 | 38.9873 | 78 |
| 80 | draft1/Aux/Mul | 8.0000 | 4.4440 | 35.5518 | 79 |
| 81 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 35.0479 | 35.0479 | 84 |
| 82 | draft2/Aux/Mul | 10.0000 | 3.4575 | 34.5747 | 81 |
| 83 | draft2/Aux/Cast | 27.0000 | 1.2742 | 34.4035 | 82 |
| 84 | draft1/Sampling/ArgMaxV2 | 1.0000 | 32.4774 | 32.4774 | 69 |
| 85 | draft2/Sampling/ArgMaxV2 | 1.0000 | 32.4676 | 32.4676 | 70 |
| 86 | verify/Aux/GatherV2 | 13.0000 | 2.3927 | 31.1047 | 85 |
| 87 | verify/Aux/Minimum | 15.0000 | 2.0693 | 31.0399 | 87 |
| 88 | draft2/Aux/Add | 16.0000 | 1.9146 | 30.6332 | 86 |
| 89 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 29.9081 | 29.9081 | 50 |
| 90 | verify/Aux/ClipByValueV2 | 14.0000 | 1.9805 | 27.7274 | 92 |
| 91 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.9016 | 26.7047 | 74 |
| 92 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 25.3368 | 25.3368 | 95 |
| 93 | verify/Aux/Index | 7.0000 | 3.4041 | 23.8284 | 96 |
| 94 | verify/Aux/Fill | 16.0000 | 1.4492 | 23.1871 | 100 |
| 95 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 11.2209 | 22.4417 | 102 |
| 96 | draft1/Aux/Add | 8.0000 | 2.7719 | 22.1755 | 99 |
| 97 | verify/Aux/Add | 12.0000 | 1.8392 | 22.0705 | 101 |
| 98 | draft1/Aux/RmsNorm | 4.0000 | 5.4658 | 21.8633 | 97 |
| 99 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.8945 | 21.7889 | 103 |
| 100 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.6502 | 21.6502 | 104 |
| 101 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 7.0080 | 21.0239 | 105 |
| 102 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.0181 | 20.0361 | 110 |
| 103 | draft1/Aux/Index | 4.0000 | 4.9546 | 19.8186 | 106 |
| 104 | draft2/Aux/Sub | 12.0000 | 1.6304 | 19.5644 | 109 |
| 105 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 18.8088 | 18.8088 | 114 |
| 106 | draft2/Aux/RmsNorm | 4.0000 | 4.6841 | 18.7363 | 108 |
| 107 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.1262 | 18.3786 | 111 |
| 108 | draft2/Aux/GatherV2 | 10.0000 | 1.8341 | 18.3407 | 107 |
| 109 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 18.1521 | 18.1521 | 117 |
| 110 | draft2/Aux/Fill | 13.0000 | 1.3662 | 17.7605 | 115 |
| 111 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.7330 | 17.3303 | 116 |
| 112 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.6761 | 17.0283 | 118 |
| 113 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.4220 | 16.8816 | 44 |
| 114 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 16.7245 | 16.7245 | 112 |
| 115 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 16.6985 | 16.6985 | 120 |
| 116 | draft1/Aux/ConcatD | 4.0000 | 3.9302 | 15.7209 | 121 |
| 117 | draft2/Aux/ConcatD | 4.0000 | 3.9088 | 15.6351 | 123 |
| 118 | verify/Aux/FloorDiv | 9.0000 | 1.7326 | 15.5938 | 119 |
| 119 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 15.3968 | 15.3968 | 125 |
| 120 | draft2/QSA.projection/MatMulV3 | 3.0000 | 4.9274 | 14.7821 | 80 |
| 121 | draft2/Aux/Index | 5.0000 | 2.8706 | 14.3529 | 124 |
| 122 | verify/Aux/TensorMove | 3.0000 | 4.6400 | 13.9200 | 128 |
| 123 | draft1/Aux/Slice | 3.0000 | 4.5977 | 13.7931 | 130 |
| 124 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.8871 | 13.7742 | 131 |
| 125 | verify/Aux/SelectV2 | 8.0000 | 1.7016 | 13.6130 | 127 |
| 126 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.4099 | 13.4099 | 132 |
| 127 | verify/Aux/GreaterEqual | 9.0000 | 1.4579 | 13.1209 | 129 |
| 128 | draft2/Aux/FloorDiv | 8.0000 | 1.6248 | 12.9982 | 126 |
| 129 | verify/Aux/BroadcastTo | 5.0000 | 2.5610 | 12.8052 | 134 |
| 130 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 12.6872 | 12.6872 | 122 |
| 131 | verify/Aux/Range | 7.0000 | 1.7685 | 12.3793 | 133 |
| 132 | draft2/Aux/Slice | 3.0000 | 4.1209 | 12.3627 | 135 |
| 133 | verify/Aux/LogicalAnd | 10.0000 | 1.2158 | 12.1578 | 137 |
| 134 | draft2/Aux/LogicalAnd | 10.0000 | 1.1911 | 11.9109 | 139 |
| 135 | draft2/Aux/SelectV2 | 7.0000 | 1.6979 | 11.8852 | 136 |
| 136 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 11.8579 | 11.8579 | 138 |
| 137 | verify/Aux/Slice | 4.0000 | 2.9027 | 11.6106 | 141 |
| 138 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7186 | 11.4372 | 142 |
| 139 | verify/Sampling/_post_update_kernel | 1.0000 | 11.3250 | 11.3250 | 143 |
| 140 | draft2/Aux/GreaterEqual | 8.0000 | 1.3746 | 10.9969 | 140 |
| 141 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3144 | 10.6288 | 146 |
| 142 | draft2/Aux/AxpyV2 | 2.0000 | 5.1456 | 10.2912 | 148 |
| 143 | verify/Aux/Less | 6.0000 | 1.7104 | 10.2621 | 145 |
| 144 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 10.0739 | 10.0739 | 49 |
| 145 | verify/Aux/AxpyV2 | 2.0000 | 5.0303 | 10.0606 | 150 |
| 146 | draft2/Aux/Less | 6.0000 | 1.6716 | 10.0295 | 147 |
| 147 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.5845 | 9.5845 | 152 |
| 148 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 3.0004 | 9.0011 | 91 |
| 149 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.9671 | 8.9671 | 154 |
| 150 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 8.9372 | 8.9372 | 155 |
| 151 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 8.4664 | 8.4664 | 157 |
| 152 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 4.2287 | 8.4574 | 144 |
| 153 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 8.3353 | 8.3353 | 153 |
| 154 | draft1/Router/MoeGatingTopK | 1.0000 | 8.1839 | 8.1839 | 151 |
| 155 | draft1/Aux/Sub | 3.0000 | 2.6931 | 8.0794 | 156 |
| 156 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0397 | 8.0397 | 160 |
| 157 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4544 | 7.4544 | 163 |
| 158 | draft2/Aux/Range | 4.0000 | 1.8068 | 7.2272 | 161 |
| 159 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.2092 | 7.2092 | 166 |
| 160 | draft1/Routed.activation/SwiGlu | 1.0000 | 6.9795 | 6.9795 | 158 |
| 161 | draft1/Aux/Cast | 4.0000 | 1.7274 | 6.9097 | 164 |
| 162 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.7739 | 6.7739 | 168 |
| 163 | draft2/Router/MoeGatingTopK | 1.0000 | 6.6769 | 6.6769 | 165 |
| 164 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 6.6611 | 6.6611 | 170 |
| 165 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.6441 | 6.6441 | 167 |
| 166 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1698 | 6.5095 | 173 |
| 167 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.3625 | 6.3625 | 169 |
| 168 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.1730 | 6.1730 | 178 |
| 169 | draft1/QSA.gate/Sigmoid | 1.0000 | 6.0512 | 6.0512 | 172 |
| 170 | verify/Aux/Tile | 1.0000 | 5.9924 | 5.9924 | 174 |
| 171 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.9676 | 5.9676 | 179 |
| 172 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.8920 | 5.8920 | 175 |
| 173 | draft1/Aux/GatherV2 | 1.0000 | 5.8015 | 5.8015 | 183 |
| 174 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.7439 | 5.7439 | 186 |
| 175 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7370 | 5.7370 | 187 |
| 176 | verify/Aux/ViewCopy | 2.0000 | 2.7885 | 5.5770 | 180 |
| 177 | draft2/Aux/ViewCopy | 2.0000 | 2.7711 | 5.5423 | 184 |
| 178 | verify/Aux/FloorMod | 3.0000 | 1.8335 | 5.5006 | 171 |
| 179 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.4445 | 5.4445 | 197 |
| 180 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.3958 | 5.3958 | 185 |
| 181 | verify/Aux/Mul | 3.0000 | 1.7948 | 5.3845 | 188 |
| 182 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.3536 | 5.3536 | 182 |
| 183 | draft2/Aux/FloorMod | 3.0000 | 1.7589 | 5.2767 | 177 |
| 184 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.2471 | 5.2471 | 194 |
| 185 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.2353 | 5.2353 | 193 |
| 186 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.2250 | 5.2250 | 196 |
| 187 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.2249 | 5.2249 | 190 |
| 188 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.1495 | 5.1495 | 195 |
| 189 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.1271 | 5.1271 | 192 |
| 190 | verify/Aux/ZerosLike | 1.0000 | 5.1161 | 5.1161 | 200 |
| 191 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.7005 | 5.1015 | 113 |
| 192 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 5.0854 | 5.0854 | 201 |
| 193 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.0247 | 5.0247 | 198 |
| 194 | draft2/Routed.activation/SwiGlu | 1.0000 | 4.9978 | 4.9978 | 189 |
| 195 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.9856 | 4.9856 | 210 |
| 196 | verify/Aux/Greater | 2.0000 | 2.4856 | 4.9713 | 203 |
| 197 | verify/Aux/Cumsum | 1.0000 | 4.9706 | 4.9706 | 181 |
| 198 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.8961 | 4.8961 | 206 |
| 199 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.8885 | 4.8885 | 202 |
| 200 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8873 | 4.8873 | 211 |
| 201 | draft2/Aux/Greater | 2.0000 | 2.4190 | 4.8380 | 205 |
| 202 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 4.7838 | 4.7838 | 208 |
| 203 | draft2/Aux/Cumsum | 1.0000 | 4.6345 | 4.6345 | 191 |
| 204 | draft1/QSA.gate/Mul | 1.0000 | 4.4252 | 4.4252 | 204 |
| 205 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.2739 | 4.2739 | 215 |
| 206 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.1589 | 4.1589 | 209 |
| 207 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.0829 | 4.0829 | 219 |
| 208 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.0807 | 4.0807 | 214 |
| 209 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.0390 | 4.0390 | 220 |
| 210 | draft1/Aux/ViewCopy | 1.0000 | 4.0379 | 4.0379 | 216 |
| 211 | verify/Aux/Transpose | 1.0000 | 3.9461 | 3.9461 | 212 |
| 212 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9460 | 3.9460 | 222 |
| 213 | verify/Aux/ReduceSum | 1.0000 | 3.8886 | 3.8886 | 218 |
| 214 | draft2/Aux/Minimum | 2.0000 | 1.8014 | 3.6028 | 225 |
| 215 | draft2/HC/MatMulV3.272 | 2.0000 | 1.7717 | 3.5434 | 98 |
| 216 | draft2/QSA.gate/Mul | 1.0000 | 3.5123 | 3.5123 | 223 |
| 217 | draft2/Aux/IndexPutV2 | 1.0000 | 3.4485 | 3.4485 | 221 |
| 218 | draft1/Aux/Fill | 2.0000 | 1.4045 | 2.8089 | 227 |
| 219 | verify/Aux/NotEqual | 1.0000 | 2.7947 | 2.7947 | 226 |
| 220 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6748 | 2.6748 | 229 |
| 221 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5924 | 2.5924 | 228 |
| 222 | draft2/Aux/MaskedFill | 1.0000 | 2.4280 | 2.4280 | 230 |
| 223 | verify/Aux/MaskedFill | 1.0000 | 2.4123 | 2.4123 | 231 |
| 224 | verify/Aux/Equal | 1.0000 | 2.2384 | 2.2384 | 232 |
| 225 | draft2/Aux/Equal | 1.0000 | 2.2340 | 2.2340 | 233 |
| 226 | draft1/Aux/Minimum | 1.0000 | 2.1782 | 2.1782 | 234 |
| 227 | draft1/Aux/BroadcastTo | 1.0000 | 2.1014 | 2.1014 | 235 |
| 228 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 1.9600 | 1.9600 | 159 |
| 229 | draft2/Aux/BroadcastTo | 1.0000 | 1.9205 | 1.9205 | 236 |
| 230 | draft1/Router.cast/Cast | 1.0000 | 1.8874 | 1.8874 | 237 |
| 231 | draft2/Router.cast/Cast | 1.0000 | 1.7800 | 1.7800 | 238 |
| 232 | draft1/Router/MatMulV3 | 1.0000 | 0.9811 | 0.9811 | 162 |
| 233 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.9800 | 0.9800 | 199 |
| 234 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.7210 | 0.7210 | 176 |
| 235 | draft2/Router/MatMulV3 | 1.0000 | 0.4558 | 0.4558 | 207 |
| 236 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.4476 | 0.4476 | 213 |
| 237 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.4220 | 0.4220 | 217 |
| 238 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.1414 | 0.1414 | 224 |

</details>

### F3 · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 193.4233 | 5802.6984 | 1 |
| 2 | verify/HC/TextGatedResidual | 81.0000 | 57.7727 | 4679.5920 | 2 |
| 3 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 78.8715 | 3154.8607 | 3 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 831.2092 | 2493.6277 | 4 |
| 5 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 41.7369 | 1669.4779 | 5 |
| 6 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 125.3397 | 1253.3969 | 6 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 25.4890 | 1019.5608 | 7 |
| 8 | verify/Logits/MatMulV3 | 1.0000 | 951.6900 | 951.6900 | 8 |
| 9 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4398 | 835.1868 | 9 |
| 10 | verify/GDN/CausalConv1d | 30.0000 | 24.6076 | 738.2281 | 10 |
| 11 | verify/QSA.projection/MatMulV3 | 40.0000 | 17.6602 | 706.4091 | 11 |
| 12 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 23.5197 | 705.5924 | 12 |
| 13 | verify/GDN.projection/MatMulV3 | 60.0000 | 8.1010 | 486.0597 | 13 |
| 14 | verify/QSA/_store_mxfp4_kv_kernel | 10.0000 | 34.8765 | 348.7646 | 14 |
| 15 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 8.3127 | 332.5081 | 15 |
| 16 | verify/Router/MoeGatingTopK | 40.0000 | 7.9692 | 318.7669 | 16 |

T_stage = Top16 + Tail − O + G = 25496.4203 + 9337.0672 − 12.9902 + 510.2360 = **35330.7333 µs**。W=34833.4875，U=34820.4973。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 17 |
| 18 | draft2/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 18 |
| 19 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2418 | 307.2532 | 19 |
| 20 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 29.9081 | 299.0806 | 20 |
| 21 | verify/QSA.rotation/Cast | 80.0000 | 3.6653 | 293.2226 | 21 |
| 22 | verify/Routed.activation/SwiGlu | 40.0000 | 6.8991 | 275.9651 | 22 |
| 23 | verify/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 8.9016 | 267.0471 | 23 |
| 24 | verify/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 13.2473 | 264.9453 | 24 |
| 25 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.6446 | 259.3385 | 25 |
| 26 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2596 | 250.3844 | 26 |
| 27 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 22.9175 | 229.1749 | 27 |
| 28 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 5.5114 | 220.4575 | 28 |
| 29 | verify/Router.prequant/DynamicMxQuant | 40.0000 | 5.3521 | 214.0829 | 29 |
| 30 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.1677 | 206.7068 | 30 |
| 31 | verify/Routed.quant/DynamicMxQuant | 40.0000 | 4.8868 | 195.4721 | 31 |
| 32 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 18.6717 | 186.7168 | 32 |
| 33 | verify/QSA/_compress_qsa_groups_kernel | 10.0000 | 17.3160 | 173.1596 | 33 |
| 34 | verify/QSA.projection.quant/DynamicMxQuant | 30.0000 | 5.6189 | 168.5658 | 34 |
| 35 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.6137 | 168.4121 | 35 |
| 36 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.5783 | 167.3487 | 36 |
| 37 | draft1/HC/TextGatedResidual | 3.0000 | 54.9877 | 164.9631 | 37 |
| 38 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 149.1047 | 149.1047 | 38 |
| 39 | verify/Sampling/_resample_kernel | 1.0000 | 127.3957 | 127.3957 | 39 |
| 40 | commit/GDN.state/compact_dma_kernel | 3.0000 | 42.0965 | 126.2894 | 40 |
| 41 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 125.3409 | 125.3409 | 41 |
| 42 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 116.2892 | 116.2892 | 42 |
| 43 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8284 | 88.2839 | 43 |
| 44 | draft2/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 85.1276 | 85.1276 | 44 |
| 45 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 83.3220 | 83.3220 | 45 |
| 46 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 82.1955 | 82.1955 | 46 |
| 47 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 78.8715 | 78.8715 | 47 |
| 48 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 1.9600 | 78.3992 | 48 |
| 49 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 77.1535 | 77.1535 | 49 |
| 50 | verify/PLE/_lookup_quantized | 1.0000 | 71.5058 | 71.5058 | 50 |
| 51 | verify/Router.cast/Cast | 40.0000 | 1.7322 | 69.2892 | 51 |
| 52 | verify/Aux/Cast | 45.0000 | 1.5126 | 68.0648 | 52 |
| 53 | verify/QSA.Indexer/_store_indexer_keys | 10.0000 | 6.7240 | 67.2400 | 53 |
| 54 | verify/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 6.2666 | 62.6659 | 54 |
| 55 | verify/QSA.gate/Sigmoid | 10.0000 | 5.9262 | 59.2622 | 55 |
| 56 | verify/Aux/Sub | 30.0000 | 1.9262 | 57.7857 | 56 |
| 57 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 55.7809 | 55.7809 | 57 |
| 58 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.4344 | 54.3436 | 58 |
| 59 | verify/QSA.Indexer.quant/DynamicMxQuant | 10.0000 | 5.3506 | 53.5056 | 59 |
| 60 | draft1/Aux/TensorMove | 5.0000 | 10.5185 | 52.5924 | 60 |
| 61 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 51.0158 | 51.0158 | 61 |
| 62 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7893 | 47.8931 | 62 |
| 63 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 46.6215 | 46.6215 | 63 |
| 64 | verify/QSA.gate/Mul | 10.0000 | 4.3459 | 43.4595 | 64 |
| 65 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 42.9616 | 42.9616 | 65 |
| 66 | draft2/Aux/SearchSorted | 1.0000 | 42.7334 | 42.7334 | 66 |
| 67 | draft1/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 67 |
| 68 | draft1/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 68 |
| 69 | draft2/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 69 |
| 70 | draft2/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 70 |
| 71 | verify/PLE/_ple_gate_kernel | 1.0000 | 42.0679 | 42.0679 | 71 |
| 72 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 41.7369 | 41.7369 | 72 |
| 73 | draft2/Aux/TensorMove | 3.0000 | 13.5760 | 40.7279 | 73 |
| 74 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 39.3440 | 39.3440 | 74 |
| 75 | draft1/QSA.projection/MatMulV3 | 2.0000 | 19.6225 | 39.2449 | 75 |
| 76 | verify/PLE/MatMulV3 | 1.0000 | 39.2449 | 39.2449 | 77 |
| 77 | verify/Router/MatMulV3 | 40.0000 | 0.9811 | 39.2449 | 76 |
| 78 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.9800 | 39.1996 | 78 |
| 79 | verify/Aux/SearchSorted | 1.0000 | 38.9873 | 38.9873 | 79 |
| 80 | draft1/Aux/Mul | 8.0000 | 4.4440 | 35.5518 | 80 |
| 81 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 35.0479 | 35.0479 | 81 |
| 82 | draft2/Aux/Mul | 10.0000 | 3.4575 | 34.5747 | 82 |
| 83 | draft2/Aux/Cast | 27.0000 | 1.2742 | 34.4035 | 83 |
| 84 | draft1/Sampling/ArgMaxV2 | 1.0000 | 32.4774 | 32.4774 | 84 |
| 85 | draft2/Sampling/ArgMaxV2 | 1.0000 | 32.4676 | 32.4676 | 85 |
| 86 | verify/Aux/GatherV2 | 13.0000 | 2.3927 | 31.1047 | 86 |
| 87 | verify/Aux/Minimum | 15.0000 | 2.0693 | 31.0399 | 87 |
| 88 | draft2/Aux/Add | 16.0000 | 1.9146 | 30.6332 | 88 |
| 89 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 29.9081 | 29.9081 | 89 |
| 90 | verify/Aux/ClipByValueV2 | 14.0000 | 1.9805 | 27.7274 | 90 |
| 91 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.9016 | 26.7047 | 91 |
| 92 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 25.3368 | 25.3368 | 92 |
| 93 | verify/Aux/Index | 7.0000 | 3.4041 | 23.8284 | 93 |
| 94 | verify/Aux/Fill | 16.0000 | 1.4492 | 23.1871 | 94 |
| 95 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 11.2209 | 22.4417 | 95 |
| 96 | draft1/Aux/Add | 8.0000 | 2.7719 | 22.1755 | 96 |
| 97 | verify/Aux/Add | 12.0000 | 1.8392 | 22.0705 | 97 |
| 98 | draft1/Aux/RmsNorm | 4.0000 | 5.4658 | 21.8633 | 98 |
| 99 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 10.8945 | 21.7889 | 99 |
| 100 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.6502 | 21.6502 | 100 |
| 101 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 7.0080 | 21.0239 | 101 |
| 102 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.0181 | 20.0361 | 102 |
| 103 | draft1/Aux/Index | 4.0000 | 4.9546 | 19.8186 | 103 |
| 104 | draft2/Aux/Sub | 12.0000 | 1.6304 | 19.5644 | 104 |
| 105 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 18.8088 | 18.8088 | 105 |
| 106 | draft2/Aux/RmsNorm | 4.0000 | 4.6841 | 18.7363 | 106 |
| 107 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.1262 | 18.3786 | 107 |
| 108 | draft2/Aux/GatherV2 | 10.0000 | 1.8341 | 18.3407 | 108 |
| 109 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 18.1521 | 18.1521 | 109 |
| 110 | draft2/Aux/Fill | 13.0000 | 1.3662 | 17.7605 | 110 |
| 111 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.7330 | 17.3303 | 111 |
| 112 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.6761 | 17.0283 | 112 |
| 113 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.4220 | 16.8816 | 113 |
| 114 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 16.7245 | 16.7245 | 114 |
| 115 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 16.6985 | 16.6985 | 115 |
| 116 | draft1/Aux/ConcatD | 4.0000 | 3.9302 | 15.7209 | 116 |
| 117 | draft2/Aux/ConcatD | 4.0000 | 3.9088 | 15.6351 | 117 |
| 118 | verify/Aux/FloorDiv | 9.0000 | 1.7326 | 15.5938 | 118 |
| 119 | draft2/QSA/_store_mxfp4_kv_kernel | 1.0000 | 15.3968 | 15.3968 | 119 |
| 120 | draft2/QSA.projection/MatMulV3 | 3.0000 | 4.9274 | 14.7821 | 120 |
| 121 | draft2/Aux/Index | 5.0000 | 2.8706 | 14.3529 | 121 |
| 122 | verify/Aux/TensorMove | 3.0000 | 4.6400 | 13.9200 | 122 |
| 123 | draft1/Aux/Slice | 3.0000 | 4.5977 | 13.7931 | 123 |
| 124 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 6.8871 | 13.7742 | 124 |
| 125 | verify/Aux/SelectV2 | 8.0000 | 1.7016 | 13.6130 | 125 |
| 126 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.4099 | 13.4099 | 126 |
| 127 | verify/Aux/GreaterEqual | 9.0000 | 1.4579 | 13.1209 | 127 |
| 128 | draft2/Aux/FloorDiv | 8.0000 | 1.6248 | 12.9982 | 128 |
| 129 | verify/Aux/BroadcastTo | 5.0000 | 2.5610 | 12.8052 | 129 |
| 130 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 12.6872 | 12.6872 | 130 |
| 131 | verify/Aux/Range | 7.0000 | 1.7685 | 12.3793 | 131 |
| 132 | draft2/Aux/Slice | 3.0000 | 4.1209 | 12.3627 | 132 |
| 133 | verify/Aux/LogicalAnd | 10.0000 | 1.2158 | 12.1578 | 133 |
| 134 | draft2/Aux/LogicalAnd | 10.0000 | 1.1911 | 11.9109 | 134 |
| 135 | draft2/Aux/SelectV2 | 7.0000 | 1.6979 | 11.8852 | 135 |
| 136 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 11.8579 | 11.8579 | 136 |
| 137 | verify/Aux/Slice | 4.0000 | 2.9027 | 11.6106 | 137 |
| 138 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.7186 | 11.4372 | 138 |
| 139 | verify/Sampling/_post_update_kernel | 1.0000 | 11.3250 | 11.3250 | 139 |
| 140 | draft2/Aux/GreaterEqual | 8.0000 | 1.3746 | 10.9969 | 140 |
| 141 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3144 | 10.6288 | 141 |
| 142 | draft2/Aux/AxpyV2 | 2.0000 | 5.1456 | 10.2912 | 142 |
| 143 | verify/Aux/Less | 6.0000 | 1.7104 | 10.2621 | 143 |
| 144 | draft2/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 10.0739 | 10.0739 | 144 |
| 145 | verify/Aux/AxpyV2 | 2.0000 | 5.0303 | 10.0606 | 145 |
| 146 | draft2/Aux/Less | 6.0000 | 1.6716 | 10.0295 | 146 |
| 147 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.5845 | 9.5845 | 147 |
| 148 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 3.0004 | 9.0011 | 148 |
| 149 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.9671 | 8.9671 | 149 |
| 150 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 8.9372 | 8.9372 | 150 |
| 151 | draft2/QSA/_compress_qsa_groups_kernel | 1.0000 | 8.4664 | 8.4664 | 151 |
| 152 | verify/Aux/_token_request_mapping_kernel | 2.0000 | 4.2287 | 8.4574 | 152 |
| 153 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 8.3353 | 8.3353 | 153 |
| 154 | draft1/Router/MoeGatingTopK | 1.0000 | 8.1839 | 8.1839 | 154 |
| 155 | draft1/Aux/Sub | 3.0000 | 2.6931 | 8.0794 | 155 |
| 156 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0397 | 8.0397 | 156 |
| 157 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4544 | 7.4544 | 157 |
| 158 | draft2/Aux/Range | 4.0000 | 1.8068 | 7.2272 | 158 |
| 159 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.2092 | 7.2092 | 159 |
| 160 | draft1/Routed.activation/SwiGlu | 1.0000 | 6.9795 | 6.9795 | 160 |
| 161 | draft1/Aux/Cast | 4.0000 | 1.7274 | 6.9097 | 161 |
| 162 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.7739 | 6.7739 | 162 |
| 163 | draft2/Router/MoeGatingTopK | 1.0000 | 6.6769 | 6.6769 | 163 |
| 164 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 6.6611 | 6.6611 | 164 |
| 165 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.6441 | 6.6441 | 165 |
| 166 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1698 | 6.5095 | 166 |
| 167 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.3625 | 6.3625 | 167 |
| 168 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.1730 | 6.1730 | 168 |
| 169 | draft1/QSA.gate/Sigmoid | 1.0000 | 6.0512 | 6.0512 | 169 |
| 170 | verify/Aux/Tile | 1.0000 | 5.9924 | 5.9924 | 170 |
| 171 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 5.9676 | 5.9676 | 171 |
| 172 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 5.8920 | 5.8920 | 172 |
| 173 | draft1/Aux/GatherV2 | 1.0000 | 5.8015 | 5.8015 | 173 |
| 174 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.7439 | 5.7439 | 174 |
| 175 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7370 | 5.7370 | 175 |
| 176 | verify/Aux/ViewCopy | 2.0000 | 2.7885 | 5.5770 | 176 |
| 177 | draft2/Aux/ViewCopy | 2.0000 | 2.7711 | 5.5423 | 177 |
| 178 | verify/Aux/FloorMod | 3.0000 | 1.8335 | 5.5006 | 178 |
| 179 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.4445 | 5.4445 | 179 |
| 180 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 5.3958 | 5.3958 | 180 |
| 181 | verify/Aux/Mul | 3.0000 | 1.7948 | 5.3845 | 181 |
| 182 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 5.3536 | 5.3536 | 182 |
| 183 | draft2/Aux/FloorMod | 3.0000 | 1.7589 | 5.2767 | 183 |
| 184 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.2471 | 5.2471 | 184 |
| 185 | draft2/Router.prequant/DynamicMxQuant | 1.0000 | 5.2353 | 5.2353 | 185 |
| 186 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.2250 | 5.2250 | 186 |
| 187 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.2249 | 5.2249 | 187 |
| 188 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.1495 | 5.1495 | 188 |
| 189 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.1271 | 5.1271 | 189 |
| 190 | verify/Aux/ZerosLike | 1.0000 | 5.1161 | 5.1161 | 190 |
| 191 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.7005 | 5.1015 | 191 |
| 192 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 5.0854 | 5.0854 | 192 |
| 193 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.0247 | 5.0247 | 193 |
| 194 | draft2/Routed.activation/SwiGlu | 1.0000 | 4.9978 | 4.9978 | 194 |
| 195 | draft2/QSA.Indexer/_store_indexer_keys | 1.0000 | 4.9856 | 4.9856 | 195 |
| 196 | verify/Aux/Greater | 2.0000 | 2.4856 | 4.9713 | 196 |
| 197 | verify/Aux/Cumsum | 1.0000 | 4.9706 | 4.9706 | 197 |
| 198 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.8961 | 4.8961 | 198 |
| 199 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.8885 | 4.8885 | 199 |
| 200 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8873 | 4.8873 | 200 |
| 201 | draft2/Aux/Greater | 2.0000 | 2.4190 | 4.8380 | 201 |
| 202 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 4.7838 | 4.7838 | 202 |
| 203 | draft2/Aux/Cumsum | 1.0000 | 4.6345 | 4.6345 | 203 |
| 204 | draft1/QSA.gate/Mul | 1.0000 | 4.4252 | 4.4252 | 204 |
| 205 | draft2/Routed.quant/DynamicMxQuant | 1.0000 | 4.2739 | 4.2739 | 205 |
| 206 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.1589 | 4.1589 | 206 |
| 207 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.0829 | 4.0829 | 207 |
| 208 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.0807 | 4.0807 | 208 |
| 209 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.0390 | 4.0390 | 209 |
| 210 | draft1/Aux/ViewCopy | 1.0000 | 4.0379 | 4.0379 | 210 |
| 211 | verify/Aux/Transpose | 1.0000 | 3.9461 | 3.9461 | 211 |
| 212 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9460 | 3.9460 | 212 |
| 213 | verify/Aux/ReduceSum | 1.0000 | 3.8886 | 3.8886 | 213 |
| 214 | draft2/Aux/Minimum | 2.0000 | 1.8014 | 3.6028 | 214 |
| 215 | draft2/HC/MatMulV3.272 | 2.0000 | 1.7717 | 3.5434 | 215 |
| 216 | draft2/QSA.gate/Mul | 1.0000 | 3.5123 | 3.5123 | 216 |
| 217 | draft2/Aux/IndexPutV2 | 1.0000 | 3.4485 | 3.4485 | 217 |
| 218 | draft1/Aux/Fill | 2.0000 | 1.4045 | 2.8089 | 218 |
| 219 | verify/Aux/NotEqual | 1.0000 | 2.7947 | 2.7947 | 219 |
| 220 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6748 | 2.6748 | 220 |
| 221 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5924 | 2.5924 | 221 |
| 222 | draft2/Aux/MaskedFill | 1.0000 | 2.4280 | 2.4280 | 222 |
| 223 | verify/Aux/MaskedFill | 1.0000 | 2.4123 | 2.4123 | 223 |
| 224 | verify/Aux/Equal | 1.0000 | 2.2384 | 2.2384 | 224 |
| 225 | draft2/Aux/Equal | 1.0000 | 2.2340 | 2.2340 | 225 |
| 226 | draft1/Aux/Minimum | 1.0000 | 2.1782 | 2.1782 | 226 |
| 227 | draft1/Aux/BroadcastTo | 1.0000 | 2.1014 | 2.1014 | 227 |
| 228 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 1.9600 | 1.9600 | 228 |
| 229 | draft2/Aux/BroadcastTo | 1.0000 | 1.9205 | 1.9205 | 229 |
| 230 | draft1/Router.cast/Cast | 1.0000 | 1.8874 | 1.8874 | 230 |
| 231 | draft2/Router.cast/Cast | 1.0000 | 1.7800 | 1.7800 | 231 |
| 232 | draft1/Router/MatMulV3 | 1.0000 | 0.9811 | 0.9811 | 232 |
| 233 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.9800 | 0.9800 | 233 |
| 234 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.7210 | 0.7210 | 234 |
| 235 | draft2/Router/MatMulV3 | 1.0000 | 0.4558 | 0.4558 | 235 |
| 236 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.4476 | 0.4476 | 236 |
| 237 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.4220 | 0.4220 | 237 |
| 238 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.1414 | 0.1414 | 238 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
