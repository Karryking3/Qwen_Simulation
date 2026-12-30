# c8/16k-1k-pure-d · D 整步（service step）· verify + draft1 + draft2 + 异步提交

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 3。KV 容量 4679417 token，采样峰值 63.6983%。P 命中采样 93.756%，正式全程 93.7557%。
评分窗口 stable，计入 384 条。D 客户端 actual 128.0，MTP 全程代理 83.8749%。总窗 TPS 6526.1816。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 0 | 128 | 512 | 128/0 | 61.16 | 778.8 | 18.1 | 8607.1201 | 0 | 实测 |
| Braw | 0.0000 | 128 | 512 | 126.0336/0 | 47.9677 | 311.1863 | 116.3196 | 1590.7793 | -81.5179 | SLO |
| Bcal | 0.0000 | 128 | 512 | 125.3068/0 | 47.9677 | 50.9108 | 19.0302 | 9626.4977 | 11.8434 | 条件可行 |
| V1.5 | 0.0000 | 128 | 512 | 125.1999/0 | 47.9677 | 46.3409 | 17.3220 | 10558.2346 | 22.6686 | 条件可行 |
| F0-limit | 0.0000 | 128 | 512 | 124.8536/0 | 47.9677 | 35.3816 | 13.2254 | 13760.1316 | 59.8692 | 条件可行 |
| F3 | 0.0000 | 128 | 512 | 124.8536/0 | 47.9677 | 35.3816 | 13.2254 | 13760.1316 | 59.8692 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 384 | 128 | 128 | 41 | 1.0000 | 0 |

| 档 | 评分 N | Stable 秒 | Total 秒 | Stable TPS | Total TPS |
|---|---|---|---|---|---|
| B0 | 384 | 45.6850 | 80.3361 | 8607.1201 | 6526.1816 |
| Braw | 384.0000 | 247.1856 | 483.3766 | 1590.7793 | 1084.6374 |
| Bcal | 384.0000 | 40.8474 | 79.5402 | 9626.4977 | 6591.4865 |
| V1.5 | 384.0000 | 37.2427 | 72.4624 | 10558.2346 | 7235.3157 |
| F0-limit | 384.0000 | 28.5765 | 55.4789 | 13760.1316 | 9450.2270 |
| F3 | 384.0000 | 28.5765 | 55.4789 | 13760.1316 | 9450.2270 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 384 / 128 / 128</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10 | 1040.2781 | 10402.7810 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30 | 284.3003 | 8529.0090 |
| 3 | verify/HC/TextGatedResidual | 81 | 64.6989 | 5240.6130 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3 | 1087.2417 | 3261.7250 |
| 5 | verify/Routed.GMM1/GroupedMatmul | 40 | 69.0445 | 2761.7810 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40 | 41.8007 | 1672.0290 |
| 7 | verify/Router/MoeInitRoutingV3 | 40 | 31.0621 | 1242.4850 |
| 8 | draft1/QSA/GenericBlockSparseAttention | 1 | 1072.8790 | 1072.8790 |
| 9 | verify/Logits/MatMulV3 | 1 | 1017.3810 | 1017.3810 |
| 10 | verify/GDN.projection/MatMulV3 | 60 | 16.8810 | 1012.8620 |
| 11 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10 | 89.0056 | 890.0560 |
| 12 | verify/GDN/CausalConv1d | 30 | 29.4618 | 883.8550 |
| 13 | verify/GDN.projection/QuantBatchMatmulV3 | 30 | 28.7968 | 863.9050 |
| 14 | verify/HC/_hc_combine_final_rowpair_kernel | 80 | 10.4470 | 835.7590 |
| 15 | draft2/QSA/GenericBlockSparseAttention | 1 | 431.2050 | 431.2050 |
| 16 | verify/Routed.activation/SwigluGroupQuant | 40 | 9.9886 | 399.5460 |
| 17 | verify/Router/MoeGatingTopK | 40 | 9.6067 | 384.2690 |
| 18 | verify/QSA.projection/QuantBatchMatmulV3 | 20 | 19.1271 | 382.5410 |
| 19 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40 | 9.4835 | 379.3410 |
| 20 | draft2/Logits/MatMulV3 | 1 | 352.8790 | 352.8790 |
| 21 | draft1/Logits/MatMulV3 | 1 | 347.5270 | 347.5270 |
| 22 | verify/Shared.projection/QuantBatchMatmulV3 | 40 | 7.9398 | 317.5940 |
| 23 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 10.2011 | 306.0330 |
| 24 | verify/Router/MatMulV3 | 40 | 7.2583 | 290.3320 |
| 25 | verify/Shared.quant/DynamicMxQuant | 40 | 6.6710 | 266.8400 |
| 26 | verify/GDN/fused_gdn_projection_prepare_kernel | 30 | 8.7295 | 261.8860 |
| 27 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40 | 6.2340 | 249.3580 |
| 28 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 24.4700 | 244.7000 |
| 29 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10 | 24.2399 | 242.3990 |
| 30 | verify/Shared.down/QuantBatchMatmulV3 | 40 | 5.3190 | 212.7580 |
| 31 | verify/Shared.activation/SwigluGroupQuant | 40 | 4.9602 | 198.4070 |
| 32 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10 | 19.7208 | 197.2080 |
| 33 | verify/Sampling/_resample_kernel | 1 | 187.0930 | 187.0930 |
| 34 | draft1/HC/TextGatedResidual | 3 | 61.6293 | 184.8880 |
| 35 | verify/GDN.verify_init/ZerosLike | 30 | 5.8040 | 174.1210 |
| 36 | verify/GDN.projection.quant/DynamicMxQuant | 30 | 5.7724 | 173.1720 |
| 37 | verify/Shared.gate/MatMulV3 | 40 | 4.2059 | 168.2350 |
| 38 | verify/PLE/_ple_conv_spec_writeback_kernel | 1 | 160.9110 | 160.9110 |
| 39 | commit/GDN.state/compact_dma_kernel | 3 | 41.9973 | 125.9920 |
| 40 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 125.3710 | 125.3710 |
| 41 | verify/PLE/_ple_conv_spec_kernel | 1 | 117.4520 | 117.4520 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 20 | 5.7805 | 115.6110 |
| 43 | verify/Sampling/_compute_local_logits_stats_kernel | 1 | 114.3870 | 114.3870 |
| 44 | draft2/QSA.Indexer/LightningIndexerV2 | 1 | 104.8210 | 104.8210 |
| 45 | verify/Aux/SearchSorted | 2 | 51.5510 | 103.1020 |
| 46 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 100.6360 | 100.6360 |
| 47 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1 | 90.9520 | 90.9520 |
| 48 | verify/QSA/_pack_qsa_group_indices_kernel | 10 | 8.9062 | 89.0620 |
| 49 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1 | 88.4410 | 88.4410 |
| 50 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 8.7383 | 87.3830 |
| 51 | verify/QSA/GenericBlockSparseAttentionMetadata | 1 | 85.3030 | 85.3030 |
| 52 | verify/Router.cast/Cast | 40 | 1.9362 | 77.4470 |
| 53 | draft1/Routed.GMM1/GroupedMatmul | 1 | 73.6710 | 73.6710 |
| 54 | verify/Aux/Cast | 49 | 1.5029 | 73.6410 |
| 55 | verify/QSA/_qsa_sigmoid_mul_kernel | 10 | 7.0867 | 70.8670 |
| 56 | verify/PLE/_lookup_quantized | 1 | 67.9120 | 67.9120 |
| 57 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1 | 56.9030 | 56.9030 |
| 58 | verify/QSA.query.quant/DynamicMxQuant | 10 | 5.6441 | 56.4410 |
| 59 | verify/Aux/DynamicMxQuant | 10 | 5.5160 | 55.1600 |
| 60 | verify/Aux/AscendQuantV2 | 10 | 5.3267 | 53.2670 |
| 61 | draft2/Aux/SearchSorted | 1 | 51.0840 | 51.0840 |
| 62 | draft1/QSA.projection/MatMulV3 | 2 | 25.2230 | 50.4460 |
| 63 | draft2/Routed.GMM1/GroupedMatmul | 1 | 48.7950 | 48.7950 |
| 64 | draft1/Sampling/ArgMaxV2 | 1 | 47.9490 | 47.9490 |
| 65 | verify/QSA.rotation/TensorMove | 10 | 4.7571 | 47.5710 |
| 66 | verify/PLE/MatMulV3 | 1 | 47.1390 | 47.1390 |
| 67 | draft1/Aux/TensorMove | 5 | 9.4252 | 47.1260 |
| 68 | draft2/Sampling/ArgMaxV2 | 1 | 46.4770 | 46.4770 |
| 69 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10 | 4.5603 | 45.6030 |
| 70 | verify/Aux/ClipByValueV2 | 22 | 1.9669 | 43.2720 |
| 71 | verify/Aux/Sub | 27 | 1.5806 | 42.6760 |
| 72 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 14.2033 | 42.6100 |
| 73 | draft1/Routed.GMM2/GroupedMatmul | 1 | 42.3130 | 42.3130 |
| 74 | verify/PLE/_ple_gate_kernel | 1 | 41.9460 | 41.9460 |
| 75 | verify/Aux/GatherV2 | 17 | 2.4201 | 41.1410 |
| 76 | draft2/Aux/Mul | 10 | 3.6955 | 36.9550 |
| 77 | draft1/Aux/Mul | 8 | 4.6173 | 36.9380 |
| 78 | draft2/QSA.projection/MatMulV3 | 3 | 12.2837 | 36.8510 |
| 79 | draft2/Aux/Cast | 27 | 1.3135 | 35.4650 |
| 80 | draft2/Aux/TensorMove | 3 | 11.6050 | 34.8150 |
| 81 | verify/Aux/Fill | 23 | 1.4720 | 33.8570 |
| 82 | draft2/Aux/Add | 16 | 2.0890 | 33.4240 |
| 83 | draft1/Router/MoeInitRoutingV3 | 1 | 32.1440 | 32.1440 |
| 84 | verify/Aux/FloorDiv | 16 | 1.9934 | 31.8950 |
| 85 | draft2/Aux/NotEqual | 1 | 31.7650 | 31.7650 |
| 86 | draft2/Routed.GMM2/GroupedMatmul | 1 | 31.7100 | 31.7100 |
| 87 | draft1/Aux/NotEqual | 1 | 31.4580 | 31.4580 |
| 88 | verify/Aux/Add | 16 | 1.9364 | 30.9830 |
| 89 | verify/Aux/Index | 9 | 3.3829 | 30.4460 |
| 90 | draft2/QSA.projection/QuantBatchMatmulV3 | 3 | 10.0243 | 30.0730 |
| 91 | draft2/Sampling/MaskedFill | 1 | 27.6570 | 27.6570 |
| 92 | draft1/Sampling/MaskedFill | 1 | 27.4140 | 27.4140 |
| 93 | draft1/Aux/Add | 8 | 3.1990 | 25.5920 |
| 94 | draft2/HC/MatMulV3.272 | 2 | 12.3075 | 24.6150 |
| 95 | draft1/Aux/RmsNorm | 4 | 6.1137 | 24.4550 |
| 96 | verify/Aux/SelectV2 | 13 | 1.8477 | 24.0200 |
| 97 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2 | 11.0385 | 22.0770 |
| 98 | draft2/Aux/_compute_slot_mappings_kernel | 1 | 22.0270 | 22.0270 |
| 99 | draft2/Router/MoeInitRoutingV3 | 1 | 21.6150 | 21.6150 |
| 100 | draft2/Aux/GatherV2 | 10 | 2.0958 | 20.9580 |
| 101 | draft2/Aux/Sub | 12 | 1.7407 | 20.8880 |
| 102 | verify/Aux/GreaterEqual | 13 | 1.5952 | 20.7380 |
| 103 | draft2/Aux/RmsNorm | 4 | 5.1255 | 20.5020 |
| 104 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 10.1670 | 20.3340 |
| 105 | draft2/HC/MatMulV3.8192 | 3 | 6.6727 | 20.0180 |
| 106 | draft1/Aux/Index | 4 | 4.9665 | 19.8660 |
| 107 | verify/Aux/_compute_slot_mappings_kernel | 1 | 19.8380 | 19.8380 |
| 108 | draft2/HC/_hc_gate_mix_kernel | 3 | 6.5917 | 19.7750 |
| 109 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 6.4700 | 19.4100 |
| 110 | verify/Aux/LogicalAnd | 15 | 1.2921 | 19.3810 |
| 111 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 19.2350 | 19.2350 |
| 112 | draft2/Aux/ClipByValueV2 | 10 | 1.8724 | 18.7240 |
| 113 | verify/Aux/Less | 10 | 1.8576 | 18.5760 |
| 114 | draft2/Aux/Fill | 13 | 1.3985 | 18.1800 |
| 115 | draft1/Aux/Slice | 4 | 4.3130 | 17.2520 |
| 116 | verify/Aux/Range | 9 | 1.9066 | 17.1590 |
| 117 | draft2/QSA.projection.quant/DynamicMxQuant | 3 | 5.6497 | 16.9490 |
| 118 | draft2/Aux/Index | 5 | 3.2430 | 16.2150 |
| 119 | verify/Aux/_token_request_mapping_kernel | 3 | 5.3910 | 16.1730 |
| 120 | draft1/Aux/ConcatD | 4 | 4.0070 | 16.0280 |
| 121 | draft2/Aux/FloorDiv | 8 | 1.9378 | 15.5020 |
| 122 | draft2/Aux/ConcatD | 4 | 3.8173 | 15.2690 |
| 123 | verify/Sampling/_categorical_finalize_kernel | 1 | 15.1150 | 15.1150 |
| 124 | draft2/Aux/Slice | 4 | 3.7250 | 14.9000 |
| 125 | verify/Aux/TensorMove | 3 | 4.9337 | 14.8010 |
| 126 | verify/Aux/AxpyV2 | 3 | 4.8087 | 14.4260 |
| 127 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1 | 14.0770 | 14.0770 |
| 128 | verify/Aux/FloorMod | 6 | 2.2925 | 13.7550 |
| 129 | draft2/Aux/SelectV2 | 7 | 1.8869 | 13.2080 |
| 130 | verify/Aux/Minimum | 6 | 2.1963 | 13.1780 |
| 131 | verify/Aux/BroadcastTo | 5 | 2.6310 | 13.1550 |
| 132 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 13.0090 | 13.0090 |
| 133 | verify/Aux/_gather_block_tables_kernel | 1 | 12.4120 | 12.4120 |
| 134 | draft2/Aux/LogicalAnd | 10 | 1.2354 | 12.3540 |
| 135 | verify/Aux/Slice | 4 | 3.0343 | 12.1370 |
| 136 | verify/Sampling/_post_update_kernel | 1 | 11.6950 | 11.6950 |
| 137 | draft2/Aux/GreaterEqual | 8 | 1.4350 | 11.4800 |
| 138 | draft2/Aux/_token_request_mapping_kernel | 2 | 5.4290 | 10.8580 |
| 139 | verify/Sampling/_probabilistic_rejection_kernel | 1 | 10.7760 | 10.7760 |
| 140 | draft2/Aux/Less | 6 | 1.7477 | 10.4860 |
| 141 | verify/Aux/ViewCopy | 4 | 2.6088 | 10.4350 |
| 142 | draft2/HC/_hc_down_silu_inject_kernel | 2 | 5.2080 | 10.4160 |
| 143 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 10.2320 | 10.2320 |
| 144 | draft2/Aux/AxpyV2 | 2 | 4.9595 | 9.9190 |
| 145 | verify/Aux/Cumsum | 2 | 4.8755 | 9.7510 |
| 146 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 9.5170 | 9.5170 |
| 147 | verify/PLE/_ple_ngram_ids_kernel | 1 | 9.4370 | 9.4370 |
| 148 | draft1/Routed.activation/SwigluGroupQuant | 1 | 9.4160 | 9.4160 |
| 149 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 9.2860 | 9.2860 |
| 150 | draft1/Router/MoeGatingTopK | 1 | 9.2390 | 9.2390 |
| 151 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 9.1660 | 9.1660 |
| 152 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 8.5760 | 8.5760 |
| 153 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 8.3970 | 8.3970 |
| 154 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1 | 8.2170 | 8.2170 |
| 155 | draft2/Aux/Range | 4 | 2.0358 | 8.1430 |
| 156 | draft2/Router/MoeGatingTopK | 1 | 7.6800 | 7.6800 |
| 157 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 7.6360 | 7.6360 |
| 158 | draft2/Aux/_prepare_decode_inputs_kernel | 1 | 7.5760 | 7.5760 |
| 159 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1 | 7.5490 | 7.5490 |
| 160 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 7.4880 | 7.4880 |
| 161 | verify/Aux/Tile | 1 | 7.3290 | 7.3290 |
| 162 | verify/Aux/Mul | 4 | 1.8045 | 7.2180 |
| 163 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 7.2070 | 7.2070 |
| 164 | draft1/Router/MatMulV3 | 1 | 6.9630 | 6.9630 |
| 165 | draft2/Routed.activation/SwigluGroupQuant | 1 | 6.8690 | 6.8690 |
| 166 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 6.8680 | 6.8680 |
| 167 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1 | 6.6640 | 6.6640 |
| 168 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 6.6060 | 6.6060 |
| 169 | verify/Aux/_prepare_pos_seq_lens_kernel | 1 | 6.5830 | 6.5830 |
| 170 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 6.5280 | 6.5280 |
| 171 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1 | 6.4490 | 6.4490 |
| 172 | draft1/Shared.quant/DynamicMxQuant | 1 | 6.4320 | 6.4320 |
| 173 | draft1/QSA.gate/Sigmoid | 1 | 6.3700 | 6.3700 |
| 174 | draft2/Shared.quant/DynamicMxQuant | 1 | 6.3540 | 6.3540 |
| 175 | verify/Aux/Greater | 3 | 2.0867 | 6.2600 |
| 176 | draft2/Aux/ViewCopy | 2 | 3.1175 | 6.2350 |
| 177 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 6.1900 | 6.1900 |
| 178 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3 | 2.0507 | 6.1520 |
| 179 | draft1/Aux/DynamicMxQuant | 1 | 6.1260 | 6.1260 |
| 180 | draft2/Aux/FloorMod | 3 | 2.0297 | 6.0890 |
| 181 | draft1/Aux/Sub | 2 | 3.0290 | 6.0580 |
| 182 | draft2/Aux/AscendQuantV2 | 1 | 5.9080 | 5.9080 |
| 183 | verify/Aux/_prepare_rope_positions_kernel | 1 | 5.8800 | 5.8800 |
| 184 | draft2/Shared.projection/QuantBatchMatmulV3 | 1 | 5.7710 | 5.7710 |
| 185 | draft1/QSA.query.quant/DynamicMxQuant | 1 | 5.7460 | 5.7460 |
| 186 | verify/Aux/ZerosLike | 1 | 5.7390 | 5.7390 |
| 187 | draft1/Aux/Cast | 3 | 1.8940 | 5.6820 |
| 188 | draft2/QSA/_pack_qsa_group_indices_kernel | 1 | 5.6560 | 5.6560 |
| 189 | draft1/Aux/GatherV2 | 1 | 5.5180 | 5.5180 |
| 190 | draft2/Aux/Cumsum | 1 | 5.5030 | 5.5030 |
| 191 | verify/Sampling/_gather_draft_sampled_kernel | 1 | 5.4910 | 5.4910 |
| 192 | draft2/Shared.activation/SwigluGroupQuant | 1 | 5.4650 | 5.4650 |
| 193 | draft2/Aux/DynamicMxQuant | 1 | 5.3690 | 5.3690 |
| 194 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 5.3590 | 5.3590 |
| 195 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 5.2980 | 5.2980 |
| 196 | draft1/QSA.gate/Mul | 1 | 5.2710 | 5.2710 |
| 197 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1 | 5.1870 | 5.1870 |
| 198 | draft1/Aux/AscendQuantV2 | 1 | 5.0290 | 5.0290 |
| 199 | draft2/QSA.gate/Sigmoid | 1 | 5.0030 | 5.0030 |
| 200 | draft2/Router/MatMulV3 | 1 | 4.9860 | 4.9860 |
| 201 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1 | 4.9660 | 4.9660 |
| 202 | verify/Aux/_expand_idx_mapping_kernel | 1 | 4.9360 | 4.9360 |
| 203 | draft1/QSA.rotation/TensorMove | 1 | 4.8940 | 4.8940 |
| 204 | draft1/Shared.activation/SwigluGroupQuant | 1 | 4.8640 | 4.8640 |
| 205 | draft2/QSA.query.quant/DynamicMxQuant | 1 | 4.7980 | 4.7980 |
| 206 | draft2/Shared.down/QuantBatchMatmulV3 | 1 | 4.7850 | 4.7850 |
| 207 | draft1/Aux/ViewCopy | 1 | 4.5610 | 4.5610 |
| 208 | draft2/Aux/Greater | 2 | 2.2360 | 4.4720 |
| 209 | verify/Aux/MaskedFill | 2 | 2.2065 | 4.4130 |
| 210 | verify/Aux/ReduceSum | 1 | 4.4030 | 4.4030 |
| 211 | verify/Aux/Transpose | 1 | 4.2940 | 4.2940 |
| 212 | draft2/QSA.rotation/TensorMove | 1 | 4.2260 | 4.2260 |
| 213 | verify/Aux/Equal | 2 | 2.0930 | 4.1860 |
| 214 | draft2/Aux/IndexPutV2 | 1 | 4.0540 | 4.0540 |
| 215 | draft2/Sampling/_update_draft_inputs_kernel | 1 | 4.0450 | 4.0450 |
| 216 | draft2/HC/_hc_silu_kernel | 1 | 3.9700 | 3.9700 |
| 217 | draft1/Shared.gate/MatMulV3 | 1 | 3.8900 | 3.8900 |
| 218 | draft2/Shared.gate/MatMulV3 | 1 | 3.8860 | 3.8860 |
| 219 | draft2/QSA.gate/Mul | 1 | 3.8800 | 3.8800 |
| 220 | draft2/Aux/Minimum | 2 | 1.8500 | 3.7000 |
| 221 | draft1/Aux/Fill | 2 | 1.6765 | 3.3530 |
| 222 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 3.2850 | 3.2850 |
| 223 | draft2/QSA/_prepare_qsa_lengths_kernel | 1 | 2.8550 | 2.8550 |
| 224 | draft2/Aux/Equal | 1 | 2.8060 | 2.8060 |
| 225 | verify/Aux/NotEqual | 1 | 2.7350 | 2.7350 |
| 226 | draft2/Aux/MaskedFill | 1 | 2.4280 | 2.4280 |
| 227 | verify/QSA/_prepare_qsa_lengths_kernel | 1 | 2.3860 | 2.3860 |
| 228 | draft1/Aux/BroadcastTo | 1 | 2.2380 | 2.2380 |
| 229 | draft1/Router.cast/Cast | 1 | 1.8610 | 1.8610 |
| 230 | draft2/Router.cast/Cast | 1 | 1.7990 | 1.7990 |
| 231 | draft2/Aux/BroadcastTo | 1 | 1.7700 | 1.7700 |

</details>

### observed · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 1031.9190 | 10319.1901 | 新 |
| 2 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 283.9305 | 8517.9160 | 新 |
| 3 | verify/HC/TextGatedResidual | 81.0000 | 64.5993 | 5232.5428 | 新 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 1094.2675 | 3282.8026 | 新 |
| 5 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 69.8906 | 2795.6233 | 新 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 42.3725 | 1694.8991 | 新 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 31.0118 | 1240.4730 | 新 |
| 8 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 1056.3009 | 1056.3009 | 新 |
| 9 | verify/Logits/MatMulV3 | 1.0000 | 1018.1323 | 1018.1323 | 新 |
| 10 | verify/GDN.projection/MatMulV3 | 60.0000 | 16.8281 | 1009.6889 | 新 |
| 11 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 89.4752 | 894.7523 | 新 |
| 12 | verify/GDN/CausalConv1d | 30.0000 | 29.4060 | 882.1786 | 新 |
| 13 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 28.6052 | 858.1572 | 新 |
| 14 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4467 | 835.7331 | 新 |
| 15 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 420.3668 | 420.3668 | 新 |
| 16 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 9.9925 | 399.6995 | 新 |

T_stage = Top16 + Tail − O + G = 40458.4566 + 10071.5906 − 173.3181 + 386.3046 = **50743.0338 µs**。W=50530.0472，U=50356.7291。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router/MoeGatingTopK | 40.0000 | 9.6539 | 386.1554 | 新 |
| 18 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 19.1191 | 382.3830 | 新 |
| 19 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 9.4293 | 377.1737 | 新 |
| 20 | draft2/Logits/MatMulV3 | 1.0000 | 351.3810 | 351.3810 | 新 |
| 21 | draft1/Logits/MatMulV3 | 1.0000 | 348.9127 | 348.9127 | 新 |
| 22 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 7.8224 | 312.8951 | 新 |
| 23 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2906 | 308.7167 | 新 |
| 24 | verify/Router/MatMulV3 | 40.0000 | 7.2671 | 290.6827 | 新 |
| 25 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 6.6900 | 267.5984 | 新 |
| 26 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.7213 | 261.6378 | 新 |
| 27 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 25.4327 | 254.3272 | 新 |
| 28 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2391 | 249.5633 | 新 |
| 29 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 24.4697 | 244.6970 | 新 |
| 30 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 5.3186 | 212.7450 | 新 |
| 31 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.0243 | 200.9702 | 新 |
| 32 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 19.6056 | 196.0559 | 新 |
| 33 | verify/Sampling/_resample_kernel | 1.0000 | 186.9389 | 186.9389 | 新 |
| 34 | draft1/HC/TextGatedResidual | 3.0000 | 62.1283 | 186.3849 | 新 |
| 35 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.8008 | 174.0237 | 新 |
| 36 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.7850 | 173.5494 | 新 |
| 37 | verify/Shared.gate/MatMulV3 | 40.0000 | 4.1643 | 166.5736 | 新 |
| 38 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 159.0733 | 159.0733 | 新 |
| 39 | commit/GDN.state/compact_dma_kernel | 3.0000 | 41.8765 | 125.6294 | 新 |
| 40 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 117.6040 | 117.6040 | 新 |
| 41 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 114.6978 | 114.6978 | 新 |
| 42 | verify/QSA.projection.quant/DynamicMxQuant | 20.0000 | 5.7316 | 114.6314 | 新 |
| 43 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 105.8985 | 105.8985 | 新 |
| 44 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 100.3290 | 100.3290 | 新 |
| 45 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8466 | 88.4657 | 新 |
| 46 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 8.8336 | 88.3363 | 新 |
| 47 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 81.9999 | 81.9999 | 新 |
| 48 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 80.6172 | 80.6172 | 新 |
| 49 | verify/Router.cast/Cast | 40.0000 | 1.9523 | 78.0911 | 新 |
| 50 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 74.1982 | 74.1982 | 新 |
| 51 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 70.7730 | 70.7730 | 新 |
| 52 | verify/Aux/Cast | 49.0000 | 1.4406 | 70.5911 | 新 |
| 53 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 6.9252 | 69.2524 | 新 |
| 54 | verify/PLE/_lookup_quantized | 1.0000 | 69.0194 | 69.0194 | 新 |
| 55 | verify/Aux/SearchSorted | 2.0000 | 32.4480 | 64.8961 | 新 |
| 56 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 58.8769 | 58.8769 | 新 |
| 57 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.7371 | 57.3714 | 新 |
| 58 | verify/Aux/DynamicMxQuant | 10.0000 | 5.6216 | 56.2162 | 新 |
| 59 | verify/Aux/AscendQuantV2 | 10.0000 | 5.2985 | 52.9848 | 新 |
| 60 | draft1/QSA.projection/MatMulV3 | 2.0000 | 25.3379 | 50.6759 | 新 |
| 61 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 48.1975 | 48.1975 | 新 |
| 62 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7825 | 47.8246 | 新 |
| 63 | draft1/Aux/TensorMove | 5.0000 | 9.4592 | 47.2958 | 新 |
| 64 | verify/PLE/MatMulV3 | 1.0000 | 47.1086 | 47.1086 | 新 |
| 65 | draft1/Sampling/ArgMaxV2 | 1.0000 | 46.9398 | 46.9398 | 新 |
| 66 | draft2/Sampling/ArgMaxV2 | 1.0000 | 46.3749 | 46.3749 | 新 |
| 67 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 45.3481 | 45.3481 | 新 |
| 68 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.4772 | 44.7719 | 新 |
| 69 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 43.2412 | 43.2412 | 新 |
| 70 | verify/Aux/ClipByValueV2 | 22.0000 | 1.9500 | 42.8990 | 新 |
| 71 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 14.1790 | 42.5371 | 新 |
| 72 | verify/PLE/_ple_gate_kernel | 1.0000 | 41.6387 | 41.6387 | 新 |
| 73 | verify/Aux/Sub | 27.0000 | 1.5372 | 41.5036 | 新 |
| 74 | draft2/Aux/SearchSorted | 1.0000 | 41.2618 | 41.2618 | 新 |
| 75 | verify/Aux/GatherV2 | 17.0000 | 2.4103 | 40.9759 | 新 |
| 76 | draft1/Aux/Mul | 8.0000 | 4.6455 | 37.1642 | 新 |
| 77 | draft2/Aux/Mul | 10.0000 | 3.6928 | 36.9278 | 新 |
| 78 | draft2/QSA.projection/MatMulV3 | 3.0000 | 12.2298 | 36.6895 | 新 |
| 79 | draft2/Aux/TensorMove | 3.0000 | 11.8337 | 35.5011 | 新 |
| 80 | draft2/Aux/Cast | 27.0000 | 1.3119 | 35.4212 | 新 |
| 81 | draft2/Aux/Add | 16.0000 | 2.1150 | 33.8408 | 新 |
| 82 | verify/Aux/Fill | 23.0000 | 1.4346 | 32.9948 | 新 |
| 83 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 32.6847 | 32.6847 | 新 |
| 84 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 31.8051 | 31.8051 | 新 |
| 85 | draft1/Aux/NotEqual | 1.0000 | 31.0565 | 31.0565 | 新 |
| 86 | draft2/Aux/NotEqual | 1.0000 | 31.0059 | 31.0059 | 新 |
| 87 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 10.1095 | 30.3284 | 新 |
| 88 | verify/Aux/FloorDiv | 16.0000 | 1.8942 | 30.3077 | 新 |
| 89 | verify/Aux/Add | 16.3659 | 1.8265 | 29.8926 | 新 |
| 90 | verify/Aux/Index | 9.0000 | 3.2523 | 29.2707 | 新 |
| 91 | draft2/Sampling/MaskedFill | 1.0000 | 27.6448 | 27.6448 | 新 |
| 92 | draft1/Sampling/MaskedFill | 1.0000 | 27.3380 | 27.3380 | 新 |
| 93 | draft1/Aux/Add | 8.0000 | 3.1643 | 25.3146 | 新 |
| 94 | draft1/Aux/RmsNorm | 4.0000 | 6.2295 | 24.9179 | 新 |
| 95 | draft2/HC/MatMulV3.272 | 2.0000 | 11.8955 | 23.7910 | 新 |
| 96 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 11.1860 | 22.3720 | 新 |
| 97 | verify/Aux/SelectV2 | 13.0000 | 1.6885 | 21.9502 | 新 |
| 98 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.9029 | 21.9029 | 新 |
| 99 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.4634 | 20.9268 | 新 |
| 100 | draft2/Aux/Sub | 12.0000 | 1.7214 | 20.6567 | 新 |
| 101 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 20.5533 | 20.5533 | 新 |
| 102 | draft2/Aux/RmsNorm | 4.0000 | 5.1226 | 20.4904 | 新 |
| 103 | draft2/Aux/GatherV2 | 10.0000 | 2.0259 | 20.2591 | 新 |
| 104 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.6550 | 19.9650 | 新 |
| 105 | draft1/Aux/Index | 4.0000 | 4.9782 | 19.9127 | 新 |
| 106 | draft2/HC/MatMulV3.8192 | 3.0000 | 6.6108 | 19.8325 | 新 |
| 107 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 19.8245 | 19.8245 | 新 |
| 108 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 19.4216 | 19.4216 | 新 |
| 109 | verify/Aux/GreaterEqual | 13.0000 | 1.4846 | 19.2992 | 新 |
| 110 | verify/Aux/_zero_kv_blocks_kernel | 1.0976 | 17.1422 | 18.8147 | 新 |
| 111 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.2647 | 18.7942 | 新 |
| 112 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.8401 | 18.4012 | 新 |
| 113 | draft2/Aux/Fill | 13.0000 | 1.4068 | 18.2879 | 新 |
| 114 | verify/Aux/LogicalAnd | 15.0000 | 1.1909 | 17.8640 | 新 |
| 115 | draft1/Aux/Slice | 4.0000 | 4.3729 | 17.4916 | 新 |
| 116 | verify/Aux/Range | 9.3659 | 1.8598 | 17.4189 | 新 |
| 117 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.6889 | 17.0667 | 新 |
| 118 | draft1/Aux/ConcatD | 4.0000 | 4.0201 | 16.0803 | 新 |
| 119 | verify/Aux/Less | 10.0000 | 1.6032 | 16.0318 | 新 |
| 120 | draft2/Aux/Index | 5.0000 | 3.1997 | 15.9986 | 新 |
| 121 | draft2/Aux/FloorDiv | 8.0000 | 1.9557 | 15.6456 | 新 |
| 122 | draft2/Aux/ConcatD | 4.0000 | 3.9102 | 15.6410 | 新 |
| 123 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 5.1772 | 15.5315 | 新 |
| 124 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 15.4145 | 15.4145 | 新 |
| 125 | draft2/Aux/Slice | 4.0000 | 3.7746 | 15.0984 | 新 |
| 126 | verify/Aux/AxpyV2 | 3.0000 | 4.8256 | 14.4767 | 新 |
| 127 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.9386 | 13.9386 | 新 |
| 128 | verify/Aux/TensorMove | 3.0000 | 4.5503 | 13.6510 | 新 |
| 129 | verify/Aux/FloorMod | 6.0000 | 2.2034 | 13.2203 | 新 |
| 130 | verify/Aux/BroadcastTo | 5.0000 | 2.6199 | 13.0995 | 新 |
| 131 | draft2/Aux/SelectV2 | 7.0000 | 1.8528 | 12.9695 | 新 |
| 132 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 12.9241 | 12.9241 | 新 |
| 133 | draft2/Aux/LogicalAnd | 10.0000 | 1.2373 | 12.3727 | 新 |
| 134 | verify/Aux/Minimum | 6.0000 | 2.0575 | 12.3448 | 新 |
| 135 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 12.2650 | 12.2650 | 新 |
| 136 | verify/Aux/Slice | 4.0000 | 2.9335 | 11.7340 | 新 |
| 137 | verify/Sampling/_post_update_kernel | 1.0000 | 11.6357 | 11.6357 | 新 |
| 138 | draft2/Aux/GreaterEqual | 8.0000 | 1.4430 | 11.5439 | 新 |
| 139 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.5547 | 11.1094 | 新 |
| 140 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3662 | 10.7325 | 新 |
| 141 | verify/Aux/ViewCopy | 4.0000 | 2.6219 | 10.4874 | 新 |
| 142 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 10.3799 | 10.3799 | 新 |
| 143 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 10.3039 | 10.3039 | 新 |
| 144 | draft2/Aux/Less | 6.0000 | 1.7104 | 10.2622 | 新 |
| 145 | draft2/Aux/AxpyV2 | 2.0000 | 5.0495 | 10.0989 | 新 |
| 146 | verify/Aux/Cumsum | 2.0000 | 5.0238 | 10.0476 | 新 |
| 147 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.8938 | 9.8938 | 新 |
| 148 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 9.8262 | 9.8262 | 新 |
| 149 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 9.3620 | 9.3620 | 新 |
| 150 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 9.2998 | 9.2998 | 新 |
| 151 | draft1/Router/MoeGatingTopK | 1.0000 | 9.2369 | 9.2369 | 新 |
| 152 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.8703 | 8.8703 | 新 |
| 153 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 8.7829 | 8.7829 | 新 |
| 154 | verify/Aux/Mul | 4.3659 | 1.9307 | 8.4291 | 新 |
| 155 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 4.0244 | 2.0890 | 8.4068 | 新 |
| 156 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.1457 | 8.1457 | 新 |
| 157 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0417 | 8.0417 | 新 |
| 158 | draft2/Aux/Range | 4.0000 | 2.0067 | 8.0268 | 新 |
| 159 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 7.7603 | 7.7603 | 新 |
| 160 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.6829 | 7.6829 | 新 |
| 161 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4982 | 7.4982 | 新 |
| 162 | draft2/Router/MoeGatingTopK | 1.0000 | 7.4537 | 7.4537 | 新 |
| 163 | draft1/Router/MatMulV3 | 1.0000 | 7.1219 | 7.1219 | 新 |
| 164 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 7.0366 | 7.0366 | 新 |
| 165 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.9665 | 6.9665 | 新 |
| 166 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 6.9471 | 6.9471 | 新 |
| 167 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.9117 | 6.9117 | 新 |
| 168 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.7127 | 6.7127 | 新 |
| 169 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.6613 | 6.6613 | 新 |
| 170 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.5553 | 6.5553 | 新 |
| 171 | draft2/Aux/ViewCopy | 2.0000 | 3.1991 | 6.3982 | 新 |
| 172 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1116 | 6.3348 | 新 |
| 173 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.3270 | 6.3270 | 新 |
| 174 | draft1/Aux/Sub | 2.0000 | 3.1296 | 6.2592 | 新 |
| 175 | draft1/Aux/DynamicMxQuant | 1.0000 | 6.2320 | 6.2320 | 新 |
| 176 | verify/Aux/Tile | 1.0000 | 6.1932 | 6.1932 | 新 |
| 177 | draft1/QSA.gate/Sigmoid | 1.0000 | 6.1730 | 6.1730 | 新 |
| 178 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.1142 | 6.1142 | 新 |
| 179 | verify/Aux/Greater | 3.0000 | 2.0311 | 6.0933 | 新 |
| 180 | draft2/Aux/FloorMod | 3.0000 | 2.0210 | 6.0629 | 新 |
| 181 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 6.0279 | 6.0279 | 新 |
| 182 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 5.9419 | 5.9419 | 新 |
| 183 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.8434 | 5.8434 | 新 |
| 184 | draft1/Aux/Cast | 3.0000 | 1.9462 | 5.8387 | 新 |
| 185 | draft1/Aux/GatherV2 | 1.0000 | 5.7818 | 5.7818 | 新 |
| 186 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7698 | 5.7698 | 新 |
| 187 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.7169 | 5.7169 | 新 |
| 188 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 5.5326 | 5.5326 | 新 |
| 189 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.5045 | 5.5045 | 新 |
| 190 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.4991 | 5.4991 | 新 |
| 191 | verify/Aux/ZerosLike | 1.0000 | 5.4743 | 5.4743 | 新 |
| 192 | draft2/Aux/Cumsum | 1.0000 | 5.4445 | 5.4445 | 新 |
| 193 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 5.4276 | 5.4276 | 新 |
| 194 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.4186 | 5.4186 | 新 |
| 195 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.3552 | 5.3552 | 新 |
| 196 | draft1/Aux/AscendQuantV2 | 1.0000 | 5.2567 | 5.2567 | 新 |
| 197 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 5.2247 | 5.2247 | 新 |
| 198 | draft1/QSA.gate/Mul | 1.0000 | 5.1095 | 5.1095 | 新 |
| 199 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.0952 | 5.0952 | 新 |
| 200 | draft2/Aux/AscendQuantV2 | 1.0000 | 5.0599 | 5.0599 | 新 |
| 201 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 5.0241 | 5.0241 | 新 |
| 202 | draft2/Router/MatMulV3 | 1.0000 | 5.0214 | 5.0214 | 新 |
| 203 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8599 | 4.8599 | 新 |
| 204 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.8485 | 4.8485 | 新 |
| 205 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.8414 | 4.8414 | 新 |
| 206 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.7864 | 4.7864 | 新 |
| 207 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.6707 | 4.6707 | 新 |
| 208 | draft2/Aux/Greater | 2.0000 | 2.3104 | 4.6209 | 新 |
| 209 | verify/Aux/Transpose | 1.0000 | 4.4824 | 4.4824 | 新 |
| 210 | draft2/Aux/IndexPutV2 | 1.0000 | 4.4378 | 4.4378 | 新 |
| 211 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.3815 | 4.3815 | 新 |
| 212 | verify/Aux/ReduceSum | 1.0000 | 4.3460 | 4.3460 | 新 |
| 213 | verify/Aux/MaskedFill | 2.0000 | 2.1589 | 4.3178 | 新 |
| 214 | draft1/Aux/ViewCopy | 1.0000 | 4.3049 | 4.3049 | 新 |
| 215 | verify/Aux/Equal | 2.0000 | 2.1178 | 4.2356 | 新 |
| 216 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.2078 | 4.2078 | 新 |
| 217 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.1147 | 4.1147 | 新 |
| 218 | draft1/Shared.gate/MatMulV3 | 1.0000 | 4.0857 | 4.0857 | 新 |
| 219 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 4.0078 | 4.0078 | 新 |
| 220 | draft2/QSA.gate/Mul | 1.0000 | 3.9857 | 3.9857 | 新 |
| 221 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.8700 | 3.8700 | 新 |
| 222 | draft2/Aux/Minimum | 2.0000 | 1.8397 | 3.6794 | 新 |
| 223 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 3.0751 | 3.0751 | 新 |
| 224 | draft1/Aux/Fill | 2.0000 | 1.4619 | 2.9238 | 新 |
| 225 | verify/Aux/NotEqual | 1.0000 | 2.8365 | 2.8365 | 新 |
| 226 | draft2/Aux/Equal | 1.0000 | 2.8237 | 2.8237 | 新 |
| 227 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6608 | 2.6608 | 新 |
| 228 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5356 | 2.5356 | 新 |
| 229 | draft2/Aux/MaskedFill | 1.0000 | 2.4561 | 2.4561 | 新 |
| 230 | draft1/Aux/BroadcastTo | 1.0000 | 2.2564 | 2.2564 | 新 |
| 231 | draft2/Aux/BroadcastTo | 1.0000 | 2.0033 | 2.0033 | 新 |
| 232 | draft1/Router.cast/Cast | 1.0000 | 1.8660 | 1.8660 | 新 |
| 233 | draft2/Router.cast/Cast | 1.0000 | 1.8630 | 1.8630 | 新 |
| 234 | verify/Aux/_apply_write_kernel | 0.3659 | 2.9075 | 1.0637 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | verify/Router/MoeGatingTopK | 40.0000 | 9.6644 | 386.5748 | 17 |
| 18 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 19.1267 | 382.5335 | 18 |
| 19 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 9.4295 | 377.1787 | 19 |
| 20 | draft2/Logits/MatMulV3 | 1.0000 | 351.2470 | 351.2470 | 20 |
| 21 | draft1/Logits/MatMulV3 | 1.0000 | 349.0241 | 349.0241 | 21 |
| 22 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 7.8260 | 313.0417 | 22 |
| 23 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2885 | 308.6560 | 23 |
| 24 | verify/Router/MatMulV3 | 40.0000 | 7.2670 | 290.6816 | 24 |
| 25 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 6.6911 | 267.6442 | 25 |
| 26 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.7234 | 261.7023 | 26 |
| 27 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 25.9456 | 259.4555 | 27 |
| 28 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2354 | 249.4156 | 28 |
| 29 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 24.4576 | 244.5761 | 29 |
| 30 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 5.3172 | 212.6891 | 30 |
| 31 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 5.0302 | 201.2083 | 31 |
| 32 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 19.6177 | 196.1769 | 32 |
| 33 | verify/Sampling/_resample_kernel | 1.0000 | 186.9428 | 186.9428 | 33 |
| 34 | draft1/HC/TextGatedResidual | 3.0000 | 62.1111 | 186.3332 | 34 |
| 35 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.7994 | 173.9817 | 35 |
| 36 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.7907 | 173.7204 | 36 |
| 37 | verify/Shared.gate/MatMulV3 | 40.0000 | 4.1627 | 166.5091 | 37 |
| 38 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 159.0489 | 159.0489 | 38 |
| 39 | commit/GDN.state/compact_dma_kernel | 3.0000 | 41.8779 | 125.6336 | 39 |
| 40 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 117.6425 | 117.6425 | 40 |
| 41 | verify/QSA.projection.quant/DynamicMxQuant | 20.0000 | 5.7422 | 114.8434 | 42 |
| 42 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 114.7223 | 114.7223 | 41 |
| 43 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 105.6565 | 105.6565 | 43 |
| 44 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 100.2697 | 100.2697 | 44 |
| 45 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8585 | 88.5855 | 45 |
| 46 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 8.8364 | 88.3642 | 46 |
| 47 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 82.1081 | 82.1081 | 47 |
| 48 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 80.1329 | 80.1329 | 48 |
| 49 | verify/Router.cast/Cast | 40.0000 | 1.9550 | 78.1981 | 49 |
| 50 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 74.1214 | 74.1214 | 50 |
| 51 | verify/Aux/Cast | 49.0000 | 1.4400 | 70.5610 | 52 |
| 52 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 70.3402 | 70.3402 | 51 |
| 53 | verify/PLE/_lookup_quantized | 1.0000 | 69.1933 | 69.1933 | 54 |
| 54 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 6.9039 | 69.0385 | 53 |
| 55 | verify/Aux/SearchSorted | 2.0000 | 32.5842 | 65.1684 | 55 |
| 56 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 58.4725 | 58.4725 | 56 |
| 57 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.7192 | 57.1925 | 57 |
| 58 | verify/Aux/DynamicMxQuant | 10.0000 | 5.6290 | 56.2896 | 58 |
| 59 | verify/Aux/AscendQuantV2 | 10.0000 | 5.2772 | 52.7720 | 59 |
| 60 | draft1/QSA.projection/MatMulV3 | 2.0000 | 25.3525 | 50.7050 | 60 |
| 61 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 47.8133 | 47.8133 | 61 |
| 62 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7732 | 47.7323 | 62 |
| 63 | draft1/Aux/TensorMove | 5.0000 | 9.4879 | 47.4397 | 63 |
| 64 | verify/PLE/MatMulV3 | 1.0000 | 47.1041 | 47.1041 | 64 |
| 65 | draft1/Sampling/ArgMaxV2 | 1.0000 | 46.9906 | 46.9906 | 65 |
| 66 | draft2/Sampling/ArgMaxV2 | 1.0000 | 46.4257 | 46.4257 | 66 |
| 67 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 44.8387 | 44.8387 | 67 |
| 68 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.4687 | 44.6870 | 68 |
| 69 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 43.0403 | 43.0403 | 69 |
| 70 | verify/Aux/ClipByValueV2 | 22.0000 | 1.9529 | 42.9636 | 70 |
| 71 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 14.1664 | 42.4993 | 71 |
| 72 | verify/PLE/_ple_gate_kernel | 1.0000 | 41.6177 | 41.6177 | 72 |
| 73 | verify/Aux/Sub | 27.0000 | 1.5379 | 41.5221 | 73 |
| 74 | verify/Aux/GatherV2 | 17.0000 | 2.4149 | 41.0532 | 75 |
| 75 | draft2/Aux/SearchSorted | 1.0000 | 40.8545 | 40.8545 | 74 |
| 76 | draft1/Aux/Mul | 8.0000 | 4.6466 | 37.1730 | 76 |
| 77 | draft2/Aux/Mul | 10.0000 | 3.6856 | 36.8564 | 77 |
| 78 | draft2/QSA.projection/MatMulV3 | 3.0000 | 12.2282 | 36.6847 | 78 |
| 79 | draft2/Aux/Cast | 27.0000 | 1.3118 | 35.4196 | 80 |
| 80 | draft2/Aux/TensorMove | 3.0000 | 11.7979 | 35.3937 | 79 |
| 81 | draft2/Aux/Add | 16.0000 | 2.1136 | 33.8178 | 81 |
| 82 | verify/Aux/Fill | 23.0000 | 1.4343 | 32.9883 | 82 |
| 83 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 32.4028 | 32.4028 | 83 |
| 84 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 31.6136 | 31.6136 | 84 |
| 85 | draft1/Aux/NotEqual | 1.0000 | 31.0708 | 31.0708 | 85 |
| 86 | draft2/Aux/NotEqual | 1.0000 | 31.0311 | 31.0311 | 86 |
| 87 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 10.1101 | 30.3303 | 87 |
| 88 | verify/Aux/FloorDiv | 16.0000 | 1.8948 | 30.3171 | 88 |
| 89 | verify/Aux/Add | 16.3659 | 1.8190 | 29.7701 | 89 |
| 90 | verify/Aux/Index | 9.0000 | 3.2545 | 29.2904 | 90 |
| 91 | draft2/Sampling/MaskedFill | 1.0000 | 27.6116 | 27.6116 | 91 |
| 92 | draft1/Sampling/MaskedFill | 1.0000 | 27.3359 | 27.3359 | 92 |
| 93 | draft1/Aux/Add | 8.0000 | 3.1635 | 25.3081 | 93 |
| 94 | draft1/Aux/RmsNorm | 4.0000 | 6.2457 | 24.9826 | 94 |
| 95 | draft2/HC/MatMulV3.272 | 2.0000 | 11.8867 | 23.7734 | 95 |
| 96 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 11.1847 | 22.3693 | 96 |
| 97 | verify/Aux/SelectV2 | 13.0000 | 1.6852 | 21.9074 | 97 |
| 98 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.8804 | 21.8804 | 98 |
| 99 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.5015 | 21.0030 | 99 |
| 100 | draft2/Aux/Sub | 12.0000 | 1.7223 | 20.6674 | 100 |
| 101 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 20.5897 | 20.5897 | 101 |
| 102 | draft2/Aux/RmsNorm | 4.0000 | 5.1042 | 20.4167 | 102 |
| 103 | draft2/Aux/GatherV2 | 10.0000 | 2.0223 | 20.2226 | 103 |
| 104 | draft1/Aux/Index | 4.0000 | 5.0023 | 20.0090 | 105 |
| 105 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.6449 | 19.9346 | 104 |
| 106 | draft2/HC/MatMulV3.8192 | 3.0000 | 6.6275 | 19.8825 | 106 |
| 107 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 19.7507 | 19.7507 | 107 |
| 108 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 19.4092 | 19.4093 | 108 |
| 109 | verify/Aux/GreaterEqual | 13.0000 | 1.4834 | 19.2840 | 109 |
| 110 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 6.2838 | 18.8513 | 111 |
| 111 | verify/Aux/_zero_kv_blocks_kernel | 1.0976 | 17.1053 | 18.7741 | 110 |
| 112 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.8414 | 18.4144 | 112 |
| 113 | draft2/Aux/Fill | 13.0000 | 1.4058 | 18.2758 | 113 |
| 114 | verify/Aux/LogicalAnd | 15.0000 | 1.1910 | 17.8656 | 114 |
| 115 | draft1/Aux/Slice | 4.0000 | 4.3670 | 17.4682 | 115 |
| 116 | verify/Aux/Range | 9.3659 | 1.8515 | 17.3405 | 116 |
| 117 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.7080 | 17.1241 | 117 |
| 118 | draft1/Aux/ConcatD | 4.0000 | 4.0261 | 16.1044 | 118 |
| 119 | verify/Aux/Less | 10.0000 | 1.6075 | 16.0746 | 119 |
| 120 | draft2/Aux/Index | 5.0000 | 3.1979 | 15.9894 | 120 |
| 121 | draft2/Aux/ConcatD | 4.0000 | 3.9102 | 15.6406 | 122 |
| 122 | draft2/Aux/FloorDiv | 8.0000 | 1.9531 | 15.6246 | 121 |
| 123 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 15.5096 | 15.5096 | 124 |
| 124 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 5.1593 | 15.4780 | 123 |
| 125 | draft2/Aux/Slice | 4.0000 | 3.7703 | 15.0813 | 125 |
| 126 | verify/Aux/AxpyV2 | 3.0000 | 4.8217 | 14.4651 | 126 |
| 127 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.9451 | 13.9451 | 127 |
| 128 | verify/Aux/TensorMove | 3.0000 | 4.5943 | 13.7830 | 128 |
| 129 | verify/Aux/FloorMod | 6.0000 | 2.2083 | 13.2499 | 129 |
| 130 | verify/Aux/BroadcastTo | 5.0000 | 2.6291 | 13.1455 | 130 |
| 131 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 13.0946 | 13.0946 | 132 |
| 132 | draft2/Aux/SelectV2 | 7.0000 | 1.8523 | 12.9658 | 131 |
| 133 | verify/Aux/Minimum | 6.0000 | 2.0632 | 12.3789 | 134 |
| 134 | draft2/Aux/LogicalAnd | 10.0000 | 1.2341 | 12.3410 | 133 |
| 135 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 12.3367 | 12.3367 | 135 |
| 136 | verify/Aux/Slice | 4.0000 | 2.9477 | 11.7909 | 136 |
| 137 | verify/Sampling/_post_update_kernel | 1.0000 | 11.6182 | 11.6182 | 137 |
| 138 | draft2/Aux/GreaterEqual | 8.0000 | 1.4412 | 11.5294 | 138 |
| 139 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.5782 | 11.1564 | 139 |
| 140 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3657 | 10.7313 | 140 |
| 141 | verify/Aux/ViewCopy | 4.0000 | 2.6282 | 10.5126 | 141 |
| 142 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 10.3705 | 10.3705 | 142 |
| 143 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 10.3046 | 10.3046 | 143 |
| 144 | draft2/Aux/Less | 6.0000 | 1.7104 | 10.2622 | 144 |
| 145 | draft2/Aux/AxpyV2 | 2.0000 | 5.0332 | 10.0664 | 145 |
| 146 | verify/Aux/Cumsum | 2.0000 | 5.0020 | 10.0040 | 146 |
| 147 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.8805 | 9.8805 | 147 |
| 148 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 9.7935 | 9.7935 | 148 |
| 149 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 9.3466 | 9.3466 | 149 |
| 150 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 9.3301 | 9.3301 | 150 |
| 151 | draft1/Router/MoeGatingTopK | 1.0000 | 9.2502 | 9.2502 | 151 |
| 152 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.8300 | 8.8300 | 152 |
| 153 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 8.6800 | 8.6800 | 153 |
| 154 | verify/Aux/Mul | 4.3659 | 1.9270 | 8.4129 | 154 |
| 155 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 4.0244 | 2.0869 | 8.3985 | 155 |
| 156 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.0996 | 8.0996 | 156 |
| 157 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0271 | 8.0271 | 157 |
| 158 | draft2/Aux/Range | 4.0000 | 1.9982 | 7.9930 | 158 |
| 159 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 7.7722 | 7.7723 | 159 |
| 160 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.7095 | 7.7095 | 160 |
| 161 | draft2/Router/MoeGatingTopK | 1.0000 | 7.4760 | 7.4760 | 162 |
| 162 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4699 | 7.4699 | 161 |
| 163 | draft1/Router/MatMulV3 | 1.0000 | 7.1033 | 7.1033 | 163 |
| 164 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 6.9910 | 6.9910 | 164 |
| 165 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.9882 | 6.9882 | 165 |
| 166 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.9593 | 6.9593 | 167 |
| 167 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 6.9354 | 6.9354 | 166 |
| 168 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.6976 | 6.6976 | 168 |
| 169 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.6316 | 6.6316 | 169 |
| 170 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.5536 | 6.5536 | 170 |
| 171 | draft2/Aux/ViewCopy | 2.0000 | 3.2011 | 6.4023 | 171 |
| 172 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1113 | 6.3339 | 172 |
| 173 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.3239 | 6.3239 | 173 |
| 174 | draft1/Aux/DynamicMxQuant | 1.0000 | 6.2800 | 6.2800 | 175 |
| 175 | draft1/Aux/Sub | 2.0000 | 3.1258 | 6.2516 | 174 |
| 176 | draft1/QSA.gate/Sigmoid | 1.0000 | 6.2072 | 6.2072 | 177 |
| 177 | verify/Aux/Tile | 1.0000 | 6.1495 | 6.1495 | 176 |
| 178 | verify/Aux/Greater | 3.0000 | 2.0321 | 6.0962 | 179 |
| 179 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.0917 | 6.0918 | 178 |
| 180 | draft2/Aux/FloorMod | 3.0000 | 2.0190 | 6.0571 | 180 |
| 181 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 6.0438 | 6.0438 | 181 |
| 182 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 5.9365 | 5.9365 | 182 |
| 183 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.8465 | 5.8465 | 183 |
| 184 | draft1/Aux/Cast | 3.0000 | 1.9469 | 5.8406 | 184 |
| 185 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7986 | 5.7986 | 186 |
| 186 | draft1/Aux/GatherV2 | 1.0000 | 5.7360 | 5.7360 | 185 |
| 187 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6635 | 5.6635 | 187 |
| 188 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 5.5699 | 5.5699 | 188 |
| 189 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.5382 | 5.5382 | 189 |
| 190 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 5.4951 | 5.4951 | 190 |
| 191 | draft2/Aux/Cumsum | 1.0000 | 5.4439 | 5.4439 | 192 |
| 192 | verify/Aux/ZerosLike | 1.0000 | 5.4239 | 5.4239 | 191 |
| 193 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.4129 | 5.4129 | 194 |
| 194 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 5.3812 | 5.3812 | 193 |
| 195 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.3251 | 5.3251 | 195 |
| 196 | draft1/Aux/AscendQuantV2 | 1.0000 | 5.2805 | 5.2805 | 196 |
| 197 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 5.2332 | 5.2332 | 197 |
| 198 | draft1/QSA.gate/Mul | 1.0000 | 5.1458 | 5.1458 | 198 |
| 199 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.0843 | 5.0843 | 199 |
| 200 | draft2/Router/MatMulV3 | 1.0000 | 5.0190 | 5.0190 | 202 |
| 201 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.9857 | 4.9857 | 201 |
| 202 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.9474 | 4.9474 | 200 |
| 203 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.8829 | 4.8829 | 204 |
| 204 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.8766 | 4.8766 | 205 |
| 205 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8613 | 4.8613 | 203 |
| 206 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.8385 | 4.8385 | 206 |
| 207 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 4.6742 | 4.6742 | 207 |
| 208 | draft2/Aux/Greater | 2.0000 | 2.3065 | 4.6130 | 208 |
| 209 | verify/Aux/Transpose | 1.0000 | 4.5087 | 4.5087 | 209 |
| 210 | draft2/Aux/IndexPutV2 | 1.0000 | 4.4872 | 4.4872 | 210 |
| 211 | verify/Aux/ReduceSum | 1.0000 | 4.3895 | 4.3895 | 212 |
| 212 | verify/Aux/MaskedFill | 2.0000 | 2.1643 | 4.3287 | 213 |
| 213 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.3285 | 4.3285 | 211 |
| 214 | draft1/Aux/ViewCopy | 1.0000 | 4.3104 | 4.3104 | 214 |
| 215 | verify/Aux/Equal | 2.0000 | 2.1251 | 4.2502 | 215 |
| 216 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.2345 | 4.2345 | 216 |
| 217 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.1025 | 4.1025 | 217 |
| 218 | draft1/Shared.gate/MatMulV3 | 1.0000 | 4.0787 | 4.0787 | 218 |
| 219 | draft2/QSA.gate/Mul | 1.0000 | 3.9985 | 3.9985 | 220 |
| 220 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9973 | 3.9973 | 219 |
| 221 | draft2/Shared.gate/MatMulV3 | 1.0000 | 3.8489 | 3.8489 | 221 |
| 222 | draft2/Aux/Minimum | 2.0000 | 1.8356 | 3.6712 | 222 |
| 223 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 3.0882 | 3.0882 | 223 |
| 224 | draft1/Aux/Fill | 2.0000 | 1.4595 | 2.9190 | 224 |
| 225 | verify/Aux/NotEqual | 1.0000 | 2.8566 | 2.8566 | 225 |
| 226 | draft2/Aux/Equal | 1.0000 | 2.8291 | 2.8291 | 226 |
| 227 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6646 | 2.6646 | 227 |
| 228 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5389 | 2.5389 | 228 |
| 229 | draft2/Aux/MaskedFill | 1.0000 | 2.4548 | 2.4548 | 229 |
| 230 | draft1/Aux/BroadcastTo | 1.0000 | 2.2653 | 2.2653 | 230 |
| 231 | draft2/Aux/BroadcastTo | 1.0000 | 1.9631 | 1.9631 | 231 |
| 232 | draft1/Router.cast/Cast | 1.0000 | 1.8622 | 1.8622 | 232 |
| 233 | draft2/Router.cast/Cast | 1.0000 | 1.8325 | 1.8325 | 233 |
| 234 | verify/Aux/_apply_write_kernel | 0.3659 | 2.9480 | 1.0785 | 234 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 21 |
| 18 | draft2/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 20 |
| 19 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2885 | 308.6560 | 23 |
| 20 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 13.3524 | 267.0471 | 18 |
| 21 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.7234 | 261.7023 | 26 |
| 22 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 25.9456 | 259.4555 | 27 |
| 23 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2354 | 249.4156 | 28 |
| 24 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 6.2215 | 248.8598 | 25 |
| 25 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 24.4576 | 244.5761 | 29 |
| 26 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 224.0020 | 224.0020 | 8 |
| 27 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 19.6177 | 196.1769 | 32 |
| 28 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.8039 | 192.1541 | 31 |
| 29 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.5837 | 167.5118 | 35 |
| 30 | draft1/HC/TextGatedResidual | 3.0000 | 55.7317 | 167.1950 | 34 |
| 31 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.5541 | 166.6245 | 36 |
| 32 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 159.0489 | 159.0489 | 38 |
| 33 | verify/Sampling/_resample_kernel | 1.0000 | 127.3043 | 127.3043 | 33 |
| 34 | commit/GDN.state/compact_dma_kernel | 3.0000 | 41.8779 | 125.6336 | 39 |
| 35 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 117.6425 | 117.6425 | 40 |
| 36 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 111.5733 | 111.5733 | 44 |
| 37 | verify/QSA.projection.quant/DynamicMxQuant | 20.0000 | 5.4372 | 108.7437 | 41 |
| 38 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8585 | 88.5855 | 45 |
| 39 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 8.8364 | 88.3642 | 46 |
| 40 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 82.5491 | 82.5491 | 42 |
| 41 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 82.1081 | 82.1081 | 47 |
| 42 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 80.1329 | 80.1329 | 48 |
| 43 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 79.7130 | 79.7130 | 52 |
| 44 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 1.9600 | 78.3992 | 22 |
| 45 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 77.4340 | 77.4340 | 61 |
| 46 | verify/Router.cast/Cast | 40.0000 | 1.8935 | 75.7394 | 49 |
| 47 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 74.7706 | 74.7706 | 15 |
| 48 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 74.1214 | 74.1214 | 50 |
| 49 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 6.9039 | 69.0385 | 54 |
| 50 | verify/Aux/Cast | 49.0000 | 1.4066 | 68.9235 | 51 |
| 51 | verify/PLE/_lookup_quantized | 1.0000 | 66.8390 | 66.8390 | 53 |
| 52 | verify/Aux/SearchSorted | 2.0000 | 32.5842 | 65.1684 | 55 |
| 53 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 58.4725 | 58.4725 | 56 |
| 54 | verify/Aux/DynamicMxQuant | 10.0000 | 5.3493 | 53.4933 | 58 |
| 55 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.3435 | 53.4349 | 57 |
| 56 | draft1/Aux/TensorMove | 5.0000 | 10.6260 | 53.1301 | 63 |
| 57 | verify/Aux/AscendQuantV2 | 10.0000 | 5.1442 | 51.4417 | 59 |
| 58 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 51.0158 | 51.0158 | 143 |
| 59 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7732 | 47.7323 | 62 |
| 60 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 44.8387 | 44.8387 | 67 |
| 61 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.4687 | 44.6870 | 68 |
| 62 | draft1/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 85 |
| 63 | draft1/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 92 |
| 64 | draft2/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 86 |
| 65 | draft2/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 91 |
| 66 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 41.9473 | 41.9473 | 69 |
| 67 | verify/PLE/_ple_gate_kernel | 1.0000 | 41.6177 | 41.6177 | 72 |
| 68 | verify/Aux/ClipByValueV2 | 22.0000 | 1.8628 | 40.9815 | 70 |
| 69 | draft2/Aux/TensorMove | 3.0000 | 13.6603 | 40.9809 | 80 |
| 70 | draft2/Aux/SearchSorted | 1.0000 | 40.8545 | 40.8545 | 75 |
| 71 | verify/Aux/Sub | 27.0000 | 1.5103 | 40.7769 | 73 |
| 72 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 39.4141 | 39.4141 | 83 |
| 73 | draft1/QSA.projection/MatMulV3 | 2.0000 | 19.6225 | 39.2449 | 60 |
| 74 | verify/Router/MatMulV3 | 40.0000 | 0.9811 | 39.2449 | 24 |
| 75 | verify/PLE/MatMulV3 | 1.0000 | 39.2449 | 39.2449 | 64 |
| 76 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.9800 | 39.1996 | 30 |
| 77 | verify/Aux/GatherV2 | 17.0000 | 2.2844 | 38.8352 | 74 |
| 78 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 37.2943 | 37.2943 | 43 |
| 79 | draft1/Aux/Mul | 8.0000 | 4.3832 | 35.0655 | 76 |
| 80 | draft2/Aux/Mul | 10.0000 | 3.5025 | 35.0254 | 77 |
| 81 | draft2/Aux/Cast | 27.0000 | 1.2774 | 34.4893 | 79 |
| 82 | draft1/Sampling/ArgMaxV2 | 1.0000 | 32.5057 | 32.5057 | 65 |
| 83 | draft2/Sampling/ArgMaxV2 | 1.0000 | 32.2352 | 32.2352 | 66 |
| 84 | draft2/Aux/Add | 16.0000 | 2.0132 | 32.2106 | 81 |
| 85 | verify/Aux/Fill | 23.0000 | 1.3912 | 31.9967 | 82 |
| 86 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 29.5920 | 29.5920 | 84 |
| 87 | verify/Aux/Add | 16.3659 | 1.7597 | 28.7985 | 89 |
| 88 | verify/Aux/Index | 9.0000 | 3.0955 | 27.8591 | 90 |
| 89 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.9016 | 26.7047 | 71 |
| 90 | verify/Aux/FloorDiv | 16.0000 | 1.6663 | 26.6612 | 88 |
| 91 | draft1/Aux/Add | 8.0000 | 2.8862 | 23.0896 | 93 |
| 92 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 11.1847 | 22.3693 | 96 |
| 93 | draft1/Aux/RmsNorm | 4.0000 | 5.5356 | 22.1425 | 94 |
| 94 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.8804 | 21.8804 | 98 |
| 95 | verify/Aux/SelectV2 | 13.0000 | 1.6264 | 21.1427 | 97 |
| 96 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.5015 | 21.0030 | 99 |
| 97 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 20.3572 | 20.3572 | 101 |
| 98 | draft2/Aux/Sub | 12.0000 | 1.6659 | 19.9905 | 100 |
| 99 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.6449 | 19.9346 | 105 |
| 100 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 19.4092 | 19.4093 | 108 |
| 101 | draft1/Aux/Index | 4.0000 | 4.8049 | 19.2194 | 104 |
| 102 | draft2/Aux/RmsNorm | 4.0000 | 4.7074 | 18.8295 | 102 |
| 103 | verify/Aux/GreaterEqual | 13.0000 | 1.4082 | 18.3070 | 109 |
| 104 | draft2/Aux/GatherV2 | 10.0000 | 1.8197 | 18.1970 | 103 |
| 105 | draft2/Aux/Fill | 13.0000 | 1.3623 | 17.7094 | 113 |
| 106 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.8760 | 17.6279 | 110 |
| 107 | verify/Aux/LogicalAnd | 15.0000 | 1.1714 | 17.5712 | 114 |
| 108 | verify/Aux/_zero_kv_blocks_kernel | 1.0976 | 15.9874 | 17.5471 | 111 |
| 109 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.7469 | 17.4691 | 112 |
| 110 | draft1/Aux/Slice | 4.0000 | 4.3670 | 17.4682 | 115 |
| 111 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.4220 | 16.8816 | 37 |
| 112 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 16.7994 | 16.7994 | 107 |
| 113 | verify/Aux/Range | 9.3659 | 1.7695 | 16.5732 | 116 |
| 114 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.4025 | 16.2074 | 117 |
| 115 | draft1/Aux/ConcatD | 4.0000 | 4.0261 | 16.1044 | 118 |
| 116 | draft2/Aux/ConcatD | 4.0000 | 3.9102 | 15.6406 | 121 |
| 117 | verify/Aux/Less | 10.0000 | 1.5264 | 15.2640 | 119 |
| 118 | draft2/Aux/Slice | 4.0000 | 3.7703 | 15.0813 | 125 |
| 119 | draft2/QSA.projection/MatMulV3 | 3.0000 | 4.9274 | 14.7821 | 78 |
| 120 | draft2/Aux/Index | 5.0000 | 2.9426 | 14.7131 | 120 |
| 121 | verify/Aux/AxpyV2 | 3.0000 | 4.7588 | 14.2763 | 126 |
| 122 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.9451 | 13.9451 | 127 |
| 123 | verify/Aux/TensorMove | 3.0000 | 4.5943 | 13.7830 | 128 |
| 124 | draft2/Aux/FloorDiv | 8.0000 | 1.7192 | 13.7540 | 122 |
| 125 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 13.0946 | 13.0946 | 131 |
| 126 | verify/Aux/BroadcastTo | 5.0000 | 2.6181 | 13.0905 | 130 |
| 127 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 12.5890 | 12.5890 | 123 |
| 128 | draft2/Aux/SelectV2 | 7.0000 | 1.7959 | 12.5713 | 132 |
| 129 | draft2/Aux/LogicalAnd | 10.0000 | 1.2140 | 12.1396 | 134 |
| 130 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 12.0712 | 12.0712 | 135 |
| 131 | verify/Aux/Minimum | 6.0000 | 1.9941 | 11.9649 | 133 |
| 132 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 3.9837 | 11.9511 | 124 |
| 133 | verify/Aux/Slice | 4.0000 | 2.9477 | 11.7909 | 136 |
| 134 | verify/Sampling/_post_update_kernel | 1.0000 | 11.6182 | 11.6182 | 137 |
| 135 | verify/Aux/FloorMod | 6.0000 | 1.8853 | 11.3116 | 129 |
| 136 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.5782 | 11.1564 | 139 |
| 137 | draft2/Aux/GreaterEqual | 8.0000 | 1.3734 | 10.9869 | 138 |
| 138 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3657 | 10.7313 | 140 |
| 139 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 10.3705 | 10.3705 | 142 |
| 140 | draft2/Aux/AxpyV2 | 2.0000 | 4.9686 | 9.9373 | 145 |
| 141 | verify/Aux/ViewCopy | 4.0000 | 2.4695 | 9.8780 | 141 |
| 142 | draft2/Aux/Less | 6.0000 | 1.6292 | 9.7751 | 144 |
| 143 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.7201 | 9.7201 | 147 |
| 144 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 9.3301 | 9.3301 | 150 |
| 145 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 3.0004 | 9.0011 | 87 |
| 146 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.8300 | 8.8300 | 152 |
| 147 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 8.6800 | 8.6800 | 153 |
| 148 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 4.0244 | 2.0869 | 8.3985 | 155 |
| 149 | verify/Aux/Cumsum | 2.0000 | 4.1430 | 8.2860 | 146 |
| 150 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 8.2673 | 8.2673 | 148 |
| 151 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.0996 | 8.0996 | 156 |
| 152 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 8.0465 | 8.0465 | 149 |
| 153 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0257 | 8.0257 | 157 |
| 154 | verify/Aux/Mul | 4.3659 | 1.8184 | 7.9390 | 154 |
| 155 | draft1/Router/MoeGatingTopK | 1.0000 | 7.7827 | 7.7827 | 151 |
| 156 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.7095 | 7.7095 | 160 |
| 157 | draft2/Aux/Range | 4.0000 | 1.9082 | 7.6329 | 158 |
| 158 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4699 | 7.4699 | 162 |
| 159 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 6.9910 | 6.9910 | 164 |
| 160 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.9882 | 6.9882 | 165 |
| 161 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.8062 | 6.8062 | 166 |
| 162 | draft2/Router/MoeGatingTopK | 1.0000 | 6.7633 | 6.7633 | 161 |
| 163 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.6976 | 6.6976 | 168 |
| 164 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.3591 | 6.3591 | 170 |
| 165 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1113 | 6.3339 | 172 |
| 166 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.3239 | 6.3239 | 173 |
| 167 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 6.1829 | 6.1829 | 167 |
| 168 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.1082 | 6.1082 | 169 |
| 169 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.0917 | 6.0918 | 179 |
| 170 | draft2/Aux/ViewCopy | 2.0000 | 3.0292 | 6.0584 | 171 |
| 171 | draft1/Aux/DynamicMxQuant | 1.0000 | 5.9747 | 5.9747 | 174 |
| 172 | draft1/Aux/Sub | 2.0000 | 2.9232 | 5.8463 | 175 |
| 173 | verify/Aux/Greater | 3.0000 | 1.9377 | 5.8132 | 178 |
| 174 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7986 | 5.7986 | 185 |
| 175 | verify/Aux/Tile | 1.0000 | 5.7533 | 5.7533 | 177 |
| 176 | draft1/Aux/GatherV2 | 1.0000 | 5.6915 | 5.6915 | 186 |
| 177 | draft1/QSA.gate/Sigmoid | 1.0000 | 5.6875 | 5.6875 | 176 |
| 178 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.6772 | 5.6772 | 181 |
| 179 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6635 | 5.6635 | 187 |
| 180 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 5.5699 | 5.5699 | 188 |
| 181 | draft1/Aux/Cast | 3.0000 | 1.8498 | 5.5494 | 184 |
| 182 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.5382 | 5.5382 | 189 |
| 183 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.4857 | 5.4857 | 183 |
| 184 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.2439 | 5.2439 | 193 |
| 185 | verify/Aux/ZerosLike | 1.0000 | 5.2011 | 5.2011 | 192 |
| 186 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.1244 | 5.1244 | 195 |
| 187 | draft1/Aux/AscendQuantV2 | 1.0000 | 5.1147 | 5.1147 | 196 |
| 188 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.7005 | 5.1015 | 106 |
| 189 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.0843 | 5.0843 | 199 |
| 190 | draft2/Aux/FloorMod | 3.0000 | 1.6893 | 5.0680 | 180 |
| 191 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.8837 | 4.8837 | 194 |
| 192 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8613 | 4.8613 | 205 |
| 193 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.7620 | 4.7620 | 201 |
| 194 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.7560 | 4.7560 | 202 |
| 195 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.7291 | 4.7291 | 203 |
| 196 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.7209 | 4.7209 | 206 |
| 197 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.6269 | 4.6269 | 204 |
| 198 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.6260 | 4.6260 | 190 |
| 199 | draft2/Aux/Cumsum | 1.0000 | 4.5079 | 4.5079 | 191 |
| 200 | draft1/QSA.gate/Mul | 1.0000 | 4.4325 | 4.4325 | 198 |
| 201 | draft2/Aux/Greater | 2.0000 | 2.1972 | 4.3944 | 208 |
| 202 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.2345 | 4.2345 | 216 |
| 203 | verify/Aux/ReduceSum | 1.0000 | 4.2279 | 4.2279 | 211 |
| 204 | verify/Aux/MaskedFill | 2.0000 | 2.0952 | 4.1903 | 212 |
| 205 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.1025 | 4.1025 | 217 |
| 206 | draft1/Aux/ViewCopy | 1.0000 | 4.0910 | 4.0910 | 214 |
| 207 | verify/Aux/Equal | 2.0000 | 2.0138 | 4.0275 | 215 |
| 208 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.0097 | 4.0097 | 213 |
| 209 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9973 | 3.9973 | 220 |
| 210 | verify/Aux/Transpose | 1.0000 | 3.9795 | 3.9795 | 209 |
| 211 | draft2/Aux/IndexPutV2 | 1.0000 | 3.9251 | 3.9251 | 210 |
| 212 | draft2/QSA.gate/Mul | 1.0000 | 3.5861 | 3.5861 | 219 |
| 213 | draft2/Aux/Minimum | 2.0000 | 1.7802 | 3.5603 | 222 |
| 214 | draft2/HC/MatMulV3.272 | 2.0000 | 1.7717 | 3.5434 | 95 |
| 215 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 3.0882 | 3.0882 | 223 |
| 216 | draft1/Aux/Fill | 2.0000 | 1.4355 | 2.8710 | 224 |
| 217 | verify/Aux/NotEqual | 1.0000 | 2.7459 | 2.7459 | 225 |
| 218 | draft2/Aux/Equal | 1.0000 | 2.6838 | 2.6838 | 226 |
| 219 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6646 | 2.6646 | 227 |
| 220 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.4077 | 2.4077 | 228 |
| 221 | draft2/Aux/MaskedFill | 1.0000 | 2.3269 | 2.3269 | 229 |
| 222 | draft1/Aux/BroadcastTo | 1.0000 | 2.2151 | 2.2151 | 230 |
| 223 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 1.9600 | 1.9600 | 159 |
| 224 | draft2/Aux/BroadcastTo | 1.0000 | 1.9110 | 1.9110 | 231 |
| 225 | draft1/Router.cast/Cast | 1.0000 | 1.7862 | 1.7862 | 232 |
| 226 | draft2/Router.cast/Cast | 1.0000 | 1.7661 | 1.7661 | 233 |
| 227 | verify/Aux/_apply_write_kernel | 0.3659 | 2.9069 | 1.0635 | 234 |
| 228 | draft1/Router/MatMulV3 | 1.0000 | 0.9811 | 0.9811 | 163 |
| 229 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.9800 | 0.9800 | 197 |
| 230 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.7210 | 0.7210 | 182 |
| 231 | draft2/Router/MatMulV3 | 1.0000 | 0.4558 | 0.4558 | 200 |
| 232 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.4476 | 0.4476 | 207 |
| 233 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.4220 | 0.4220 | 218 |
| 234 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.1414 | 0.1414 | 221 |

</details>

### F3 · Top16 · D 整步（service step）· verify + draft1 + draft2 + 异步提交

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | verify/GDN/gdn_recoverssm_verify_chunked_kernel | 30.0000 | 194.6409 | 5839.2284 | 1 |
| 2 | verify/HC/TextGatedResidual | 81.0000 | 58.2715 | 4719.9879 | 2 |
| 3 | verify/Routed.GMM1/GroupedMatmul | 40.0000 | 79.7130 | 3188.5198 | 3 |
| 4 | commit/GDN.state/gdn_recoverssm_state_commit_kernel | 3.0000 | 828.3779 | 2485.1338 | 4 |
| 5 | verify/QSA/GenericBlockSparseAttention | 10.0000 | 224.0020 | 2240.0198 | 5 |
| 6 | verify/Routed.GMM2/GroupedMatmul | 40.0000 | 41.9473 | 1677.8927 | 6 |
| 7 | verify/Router/MoeInitRoutingV3 | 40.0000 | 29.0190 | 1160.7597 | 7 |
| 8 | verify/Logits/MatMulV3 | 1.0000 | 951.6900 | 951.6900 | 8 |
| 9 | verify/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 10.4502 | 836.0122 | 9 |
| 10 | verify/GDN/CausalConv1d | 30.0000 | 24.7662 | 742.9865 | 10 |
| 11 | verify/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 23.5197 | 705.5924 | 11 |
| 12 | verify/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 57.7078 | 577.0776 | 12 |
| 13 | verify/GDN.projection/MatMulV3 | 60.0000 | 8.1010 | 486.0597 | 13 |
| 14 | verify/Routed.activation/SwigluGroupQuant | 40.0000 | 8.4208 | 336.8303 | 14 |
| 15 | verify/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 8.1190 | 324.7590 | 15 |
| 16 | verify/Router/MoeGatingTopK | 40.0000 | 8.0228 | 320.9101 | 16 |

T_stage = Top16 + Tail − O + G = 26593.4599 + 8285.5824 − 12.9907 + 515.5484 = **35381.6000 µs**。W=34879.0424，U=34866.0517。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 17 |
| 18 | draft2/Logits/MatMulV3 | 1.0000 | 317.2300 | 317.2300 | 18 |
| 19 | verify/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 10.2885 | 308.6560 | 19 |
| 20 | verify/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 13.3524 | 267.0471 | 20 |
| 21 | verify/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 8.7234 | 261.7023 | 21 |
| 22 | verify/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 10.0000 | 25.9456 | 259.4555 | 22 |
| 23 | verify/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 6.2354 | 249.4156 | 23 |
| 24 | verify/Shared.quant/DynamicMxQuant | 40.0000 | 6.2215 | 248.8598 | 24 |
| 25 | verify/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 24.4576 | 244.5761 | 25 |
| 26 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 224.0020 | 224.0020 | 26 |
| 27 | verify/QSA/_prepare_qsa_gbsa_rows_kernel | 10.0000 | 19.6177 | 196.1769 | 27 |
| 28 | verify/Shared.activation/SwigluGroupQuant | 40.0000 | 4.8039 | 192.1541 | 28 |
| 29 | verify/GDN.projection.quant/DynamicMxQuant | 30.0000 | 5.5837 | 167.5118 | 29 |
| 30 | draft1/HC/TextGatedResidual | 3.0000 | 55.7317 | 167.1950 | 30 |
| 31 | verify/GDN.verify_init/ZerosLike | 30.0000 | 5.5541 | 166.6245 | 31 |
| 32 | verify/PLE/_ple_conv_spec_writeback_kernel | 1.0000 | 159.0489 | 159.0489 | 32 |
| 33 | verify/Sampling/_resample_kernel | 1.0000 | 127.3043 | 127.3043 | 33 |
| 34 | commit/GDN.state/compact_dma_kernel | 3.0000 | 41.8779 | 125.6336 | 34 |
| 35 | verify/PLE/_ple_conv_spec_kernel | 1.0000 | 117.6425 | 117.6425 | 35 |
| 36 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 111.5733 | 111.5733 | 36 |
| 37 | verify/QSA.projection.quant/DynamicMxQuant | 20.0000 | 5.4372 | 108.7437 | 37 |
| 38 | verify/QSA/_pack_qsa_group_indices_kernel | 10.0000 | 8.8585 | 88.5855 | 38 |
| 39 | verify/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 8.8364 | 88.3642 | 39 |
| 40 | verify/Sampling/_compute_local_logits_stats_kernel | 1.0000 | 82.5491 | 82.5491 | 40 |
| 41 | verify/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 82.1081 | 82.1081 | 41 |
| 42 | draft2/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 80.1329 | 80.1329 | 42 |
| 43 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 79.7130 | 79.7130 | 43 |
| 44 | verify/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 1.9600 | 78.3992 | 44 |
| 45 | draft2/Routed.GMM1/GroupedMatmul | 1.0000 | 77.4340 | 77.4340 | 45 |
| 46 | verify/Router.cast/Cast | 40.0000 | 1.8935 | 75.7394 | 46 |
| 47 | draft2/QSA/GenericBlockSparseAttention | 1.0000 | 74.7706 | 74.7706 | 47 |
| 48 | verify/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 74.1214 | 74.1214 | 48 |
| 49 | verify/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 6.9039 | 69.0385 | 49 |
| 50 | verify/Aux/Cast | 49.0000 | 1.4066 | 68.9235 | 50 |
| 51 | verify/PLE/_lookup_quantized | 1.0000 | 66.8390 | 66.8390 | 51 |
| 52 | verify/Aux/SearchSorted | 2.0000 | 32.5842 | 65.1684 | 52 |
| 53 | verify/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 58.4725 | 58.4725 | 53 |
| 54 | verify/Aux/DynamicMxQuant | 10.0000 | 5.3493 | 53.4933 | 54 |
| 55 | verify/QSA.query.quant/DynamicMxQuant | 10.0000 | 5.3435 | 53.4349 | 55 |
| 56 | draft1/Aux/TensorMove | 5.0000 | 10.6260 | 53.1301 | 56 |
| 57 | verify/Aux/AscendQuantV2 | 10.0000 | 5.1442 | 51.4417 | 57 |
| 58 | verify/Sampling/_probabilistic_rejection_kernel | 1.0000 | 51.0158 | 51.0158 | 58 |
| 59 | verify/QSA.rotation/TensorMove | 10.0000 | 4.7732 | 47.7323 | 59 |
| 60 | draft2/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 44.8387 | 44.8387 | 60 |
| 61 | verify/QSA.Indexer/_quantize_qsa_indexer_kernel | 10.0000 | 4.4687 | 44.6870 | 61 |
| 62 | draft1/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 62 |
| 63 | draft1/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 63 |
| 64 | draft2/Aux/NotEqual | 1.0000 | 42.5121 | 42.5121 | 64 |
| 65 | draft2/Sampling/MaskedFill | 1.0000 | 42.5121 | 42.5121 | 65 |
| 66 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 41.9473 | 41.9473 | 66 |
| 67 | verify/PLE/_ple_gate_kernel | 1.0000 | 41.6177 | 41.6177 | 67 |
| 68 | verify/Aux/ClipByValueV2 | 22.0000 | 1.8628 | 40.9815 | 68 |
| 69 | draft2/Aux/TensorMove | 3.0000 | 13.6603 | 40.9809 | 69 |
| 70 | draft2/Aux/SearchSorted | 1.0000 | 40.8545 | 40.8545 | 70 |
| 71 | verify/Aux/Sub | 27.0000 | 1.5103 | 40.7769 | 71 |
| 72 | draft2/Routed.GMM2/GroupedMatmul | 1.0000 | 39.4141 | 39.4141 | 72 |
| 73 | draft1/QSA.projection/MatMulV3 | 2.0000 | 19.6225 | 39.2449 | 73 |
| 74 | verify/PLE/MatMulV3 | 1.0000 | 39.2449 | 39.2449 | 75 |
| 75 | verify/Router/MatMulV3 | 40.0000 | 0.9811 | 39.2449 | 74 |
| 76 | verify/Shared.down/QuantBatchMatmulV3 | 40.0000 | 0.9800 | 39.1996 | 76 |
| 77 | verify/Aux/GatherV2 | 17.0000 | 2.2844 | 38.8352 | 77 |
| 78 | draft2/QSA.Indexer/LightningIndexerV2 | 1.0000 | 37.2943 | 37.2943 | 78 |
| 79 | draft1/Aux/Mul | 8.0000 | 4.3832 | 35.0655 | 79 |
| 80 | draft2/Aux/Mul | 10.0000 | 3.5025 | 35.0254 | 80 |
| 81 | draft2/Aux/Cast | 27.0000 | 1.2774 | 34.4893 | 81 |
| 82 | draft1/Sampling/ArgMaxV2 | 1.0000 | 32.5057 | 32.5057 | 82 |
| 83 | draft2/Sampling/ArgMaxV2 | 1.0000 | 32.2352 | 32.2352 | 83 |
| 84 | draft2/Aux/Add | 16.0000 | 2.0132 | 32.2106 | 84 |
| 85 | verify/Aux/Fill | 23.0000 | 1.3912 | 31.9967 | 85 |
| 86 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 29.5920 | 29.5920 | 86 |
| 87 | verify/Aux/Add | 16.4286 | 1.7680 | 29.0449 | 87 |
| 88 | verify/Aux/Index | 9.0000 | 3.0955 | 27.8591 | 88 |
| 89 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 8.9016 | 26.7047 | 89 |
| 90 | verify/Aux/FloorDiv | 16.0000 | 1.6663 | 26.6612 | 90 |
| 91 | draft1/Aux/Add | 8.0000 | 2.8862 | 23.0896 | 91 |
| 92 | draft2/HC/_hc_combine_final_norm_segmented_kernel | 2.0000 | 11.1847 | 22.3693 | 92 |
| 93 | draft1/Aux/RmsNorm | 4.0000 | 5.5356 | 22.1425 | 93 |
| 94 | draft2/Aux/_compute_slot_mappings_kernel | 1.0000 | 21.8804 | 21.8804 | 94 |
| 95 | verify/Aux/SelectV2 | 13.0000 | 1.6264 | 21.1427 | 95 |
| 96 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 10.5015 | 21.0030 | 96 |
| 97 | verify/Aux/_zero_kv_blocks_kernel | 1.2857 | 16.1448 | 20.7576 | 108 |
| 98 | draft2/Router/MoeInitRoutingV3 | 1.0000 | 20.3572 | 20.3572 | 97 |
| 99 | draft2/Aux/Sub | 12.0000 | 1.6659 | 19.9905 | 98 |
| 100 | draft2/HC/_hc_gate_mix_kernel | 3.0000 | 6.6449 | 19.9346 | 99 |
| 101 | draft1/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 19.4093 | 19.4093 | 100 |
| 102 | draft1/Aux/Index | 4.0000 | 4.8049 | 19.2194 | 101 |
| 103 | draft2/Aux/RmsNorm | 4.0000 | 4.7074 | 18.8295 | 102 |
| 104 | verify/Aux/GreaterEqual | 13.0000 | 1.4082 | 18.3070 | 103 |
| 105 | draft2/Aux/GatherV2 | 10.0000 | 1.8197 | 18.1970 | 104 |
| 106 | draft2/Aux/Fill | 13.0000 | 1.3623 | 17.7094 | 105 |
| 107 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.8760 | 17.6279 | 106 |
| 108 | verify/Aux/LogicalAnd | 15.0000 | 1.1714 | 17.5712 | 107 |
| 109 | draft2/Aux/ClipByValueV2 | 10.0000 | 1.7469 | 17.4691 | 109 |
| 110 | draft1/Aux/Slice | 4.0000 | 4.3670 | 17.4682 | 110 |
| 111 | verify/Shared.gate/MatMulV3 | 40.0000 | 0.4220 | 16.8816 | 111 |
| 112 | verify/Aux/_compute_slot_mappings_kernel | 1.0000 | 16.7994 | 16.7994 | 112 |
| 113 | verify/Aux/Range | 9.4286 | 1.7744 | 16.7298 | 113 |
| 114 | draft2/QSA.projection.quant/DynamicMxQuant | 3.0000 | 5.4025 | 16.2074 | 114 |
| 115 | draft1/Aux/ConcatD | 4.0000 | 4.0261 | 16.1044 | 115 |
| 116 | draft2/Aux/ConcatD | 4.0000 | 3.9102 | 15.6406 | 116 |
| 117 | verify/Aux/Less | 10.0000 | 1.5264 | 15.2640 | 117 |
| 118 | draft2/Aux/Slice | 4.0000 | 3.7703 | 15.0813 | 118 |
| 119 | draft2/QSA.projection/MatMulV3 | 3.0000 | 4.9274 | 14.7821 | 119 |
| 120 | draft2/Aux/Index | 5.0000 | 2.9426 | 14.7131 | 120 |
| 121 | verify/Aux/AxpyV2 | 3.0000 | 4.7588 | 14.2763 | 121 |
| 122 | draft2/QSA/_prepare_qsa_gbsa_rows_kernel | 1.0000 | 13.9451 | 13.9451 | 122 |
| 123 | verify/Aux/TensorMove | 3.0000 | 4.5943 | 13.7830 | 123 |
| 124 | draft2/Aux/FloorDiv | 8.0000 | 1.7192 | 13.7540 | 124 |
| 125 | draft1/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 13.0946 | 13.0946 | 125 |
| 126 | verify/Aux/BroadcastTo | 5.0000 | 2.6181 | 13.0905 | 126 |
| 127 | verify/Sampling/_categorical_finalize_kernel | 1.0000 | 12.5890 | 12.5890 | 127 |
| 128 | draft2/Aux/SelectV2 | 7.0000 | 1.7959 | 12.5713 | 128 |
| 129 | draft2/Aux/LogicalAnd | 10.0000 | 1.2140 | 12.1396 | 129 |
| 130 | verify/Aux/_gather_block_tables_kernel | 1.0000 | 12.0712 | 12.0712 | 130 |
| 131 | verify/Aux/Minimum | 6.0000 | 1.9941 | 11.9649 | 131 |
| 132 | verify/Aux/_token_request_mapping_kernel | 3.0000 | 3.9837 | 11.9511 | 132 |
| 133 | verify/Aux/Slice | 4.0000 | 2.9477 | 11.7909 | 133 |
| 134 | verify/Sampling/_post_update_kernel | 1.0000 | 11.6182 | 11.6182 | 134 |
| 135 | verify/Aux/FloorMod | 6.0000 | 1.8853 | 11.3116 | 135 |
| 136 | draft2/HC/_hc_down_silu_inject_kernel | 2.0000 | 5.5782 | 11.1564 | 136 |
| 137 | draft2/Aux/GreaterEqual | 8.0000 | 1.3734 | 10.9869 | 137 |
| 138 | draft2/Aux/_token_request_mapping_kernel | 2.0000 | 5.3657 | 10.7313 | 138 |
| 139 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 10.3705 | 10.3705 | 139 |
| 140 | draft2/Aux/AxpyV2 | 2.0000 | 4.9686 | 9.9373 | 140 |
| 141 | verify/Aux/ViewCopy | 4.0000 | 2.4695 | 9.8780 | 141 |
| 142 | verify/Aux/_refill_mxfp_v_scale_pages_kernel | 4.7143 | 2.0933 | 9.8686 | 148 |
| 143 | draft2/Aux/Less | 6.0000 | 1.6292 | 9.7751 | 142 |
| 144 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 9.7201 | 9.7201 | 143 |
| 145 | verify/PLE/_ple_ngram_ids_kernel | 1.0000 | 9.3301 | 9.3301 | 144 |
| 146 | draft2/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 3.0004 | 9.0011 | 145 |
| 147 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 8.8300 | 8.8300 | 146 |
| 148 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 8.6800 | 8.6800 | 147 |
| 149 | verify/Aux/Cumsum | 2.0000 | 4.1430 | 8.2860 | 149 |
| 150 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 8.2673 | 8.2673 | 150 |
| 151 | draft2/QSA/_compress_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 8.0996 | 8.0996 | 151 |
| 152 | verify/Aux/Mul | 4.4286 | 1.8272 | 8.0919 | 154 |
| 153 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 8.0465 | 8.0465 | 152 |
| 154 | draft2/Aux/_prepare_decode_inputs_kernel | 1.0000 | 8.0257 | 8.0257 | 153 |
| 155 | draft1/Router/MoeGatingTopK | 1.0000 | 7.7827 | 7.7827 | 155 |
| 156 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 7.7095 | 7.7095 | 156 |
| 157 | draft2/Aux/Range | 4.0000 | 1.9082 | 7.6329 | 157 |
| 158 | draft2/Aux/_grouped_gemma_rmsnorm_kernel | 1.0000 | 7.4699 | 7.4699 | 158 |
| 159 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 6.9910 | 6.9910 | 159 |
| 160 | verify/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 6.9882 | 6.9882 | 160 |
| 161 | verify/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 6.8062 | 6.8062 | 161 |
| 162 | draft2/Router/MoeGatingTopK | 1.0000 | 6.7633 | 6.7633 | 162 |
| 163 | draft2/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 6.6976 | 6.6976 | 163 |
| 164 | verify/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 6.3591 | 6.3591 | 164 |
| 165 | commit/GDN.state/gdn_recoverssm_plan_kernel | 3.0000 | 2.1113 | 6.3339 | 165 |
| 166 | draft2/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 6.3239 | 6.3239 | 166 |
| 167 | draft2/Routed.activation/SwigluGroupQuant | 1.0000 | 6.1829 | 6.1829 | 167 |
| 168 | draft2/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 6.1082 | 6.1082 | 168 |
| 169 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 6.0918 | 6.0918 | 169 |
| 170 | draft2/Aux/ViewCopy | 2.0000 | 3.0292 | 6.0584 | 170 |
| 171 | draft1/Aux/DynamicMxQuant | 1.0000 | 5.9747 | 5.9747 | 171 |
| 172 | draft1/Aux/Sub | 2.0000 | 2.9232 | 5.8463 | 172 |
| 173 | verify/Aux/Greater | 3.0000 | 1.9377 | 5.8132 | 173 |
| 174 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 5.7986 | 5.7986 | 174 |
| 175 | verify/Aux/Tile | 1.0000 | 5.7533 | 5.7533 | 175 |
| 176 | draft1/Aux/GatherV2 | 1.0000 | 5.6915 | 5.6915 | 176 |
| 177 | draft1/QSA.gate/Sigmoid | 1.0000 | 5.6875 | 5.6875 | 177 |
| 178 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 5.6772 | 5.6772 | 178 |
| 179 | draft2/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 5.6635 | 5.6635 | 179 |
| 180 | draft2/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 5.5699 | 5.5699 | 180 |
| 181 | draft1/Aux/Cast | 3.0000 | 1.8498 | 5.5494 | 181 |
| 182 | draft2/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 5.5382 | 5.5382 | 182 |
| 183 | draft1/QSA.query.quant/DynamicMxQuant | 1.0000 | 5.4857 | 5.4857 | 183 |
| 184 | draft2/Aux/DynamicMxQuant | 1.0000 | 5.2439 | 5.2439 | 184 |
| 185 | verify/Aux/ZerosLike | 1.0000 | 5.2011 | 5.2011 | 185 |
| 186 | draft2/Shared.quant/DynamicMxQuant | 1.0000 | 5.1244 | 5.1244 | 186 |
| 187 | draft1/Aux/AscendQuantV2 | 1.0000 | 5.1147 | 5.1147 | 187 |
| 188 | draft2/HC/MatMulV3.8192 | 3.0000 | 1.7005 | 5.1015 | 188 |
| 189 | draft2/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 5.0843 | 5.0843 | 189 |
| 190 | draft2/Aux/FloorMod | 3.0000 | 1.6893 | 5.0680 | 190 |
| 191 | verify/Aux/_prepare_rope_positions_kernel | 1.0000 | 4.8837 | 4.8837 | 191 |
| 192 | draft1/QSA.rotation/TensorMove | 1.0000 | 4.8613 | 4.8613 | 192 |
| 193 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 4.7620 | 4.7620 | 193 |
| 194 | draft2/Aux/AscendQuantV2 | 1.0000 | 4.7560 | 4.7560 | 194 |
| 195 | draft2/QSA.query.quant/DynamicMxQuant | 1.0000 | 4.7291 | 4.7291 | 195 |
| 196 | draft2/Shared.activation/SwigluGroupQuant | 1.0000 | 4.7209 | 4.7209 | 196 |
| 197 | draft2/QSA.gate/Sigmoid | 1.0000 | 4.6269 | 4.6269 | 197 |
| 198 | verify/Sampling/_gather_draft_sampled_kernel | 1.0000 | 4.6260 | 4.6260 | 198 |
| 199 | draft2/Aux/Cumsum | 1.0000 | 4.5079 | 4.5079 | 199 |
| 200 | draft1/QSA.gate/Mul | 1.0000 | 4.4325 | 4.4325 | 200 |
| 201 | draft2/Aux/Greater | 2.0000 | 2.1972 | 4.3944 | 201 |
| 202 | draft2/HC/_hc_silu_kernel | 1.0000 | 4.2345 | 4.2345 | 202 |
| 203 | verify/Aux/ReduceSum | 1.0000 | 4.2279 | 4.2279 | 203 |
| 204 | verify/Aux/MaskedFill | 2.0000 | 2.0952 | 4.1903 | 204 |
| 205 | draft2/QSA.rotation/TensorMove | 1.0000 | 4.1025 | 4.1025 | 205 |
| 206 | draft1/Aux/ViewCopy | 1.0000 | 4.0910 | 4.0910 | 206 |
| 207 | verify/Aux/Equal | 2.0000 | 2.0138 | 4.0275 | 207 |
| 208 | verify/Aux/_expand_idx_mapping_kernel | 1.0000 | 4.0097 | 4.0097 | 208 |
| 209 | draft2/Sampling/_update_draft_inputs_kernel | 1.0000 | 3.9973 | 3.9973 | 209 |
| 210 | verify/Aux/Transpose | 1.0000 | 3.9795 | 3.9795 | 210 |
| 211 | draft2/Aux/IndexPutV2 | 1.0000 | 3.9251 | 3.9251 | 211 |
| 212 | draft2/QSA.gate/Mul | 1.0000 | 3.5861 | 3.5861 | 212 |
| 213 | draft2/Aux/Minimum | 2.0000 | 1.7802 | 3.5603 | 213 |
| 214 | draft2/HC/MatMulV3.272 | 2.0000 | 1.7717 | 3.5434 | 214 |
| 215 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 3.0882 | 3.0882 | 215 |
| 216 | draft1/Aux/Fill | 2.0000 | 1.4355 | 2.8710 | 216 |
| 217 | verify/Aux/NotEqual | 1.0000 | 2.7459 | 2.7459 | 217 |
| 218 | draft2/Aux/Equal | 1.0000 | 2.6838 | 2.6838 | 218 |
| 219 | draft2/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6646 | 2.6646 | 219 |
| 220 | verify/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.4077 | 2.4077 | 220 |
| 221 | draft2/Aux/MaskedFill | 1.0000 | 2.3269 | 2.3269 | 221 |
| 222 | draft1/Aux/BroadcastTo | 1.0000 | 2.2151 | 2.2151 | 222 |
| 223 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 1.9600 | 1.9600 | 223 |
| 224 | draft2/Aux/BroadcastTo | 1.0000 | 1.9110 | 1.9110 | 224 |
| 225 | draft1/Router.cast/Cast | 1.0000 | 1.7862 | 1.7862 | 225 |
| 226 | draft2/Router.cast/Cast | 1.0000 | 1.7661 | 1.7661 | 226 |
| 227 | verify/Aux/_apply_write_kernel | 0.4286 | 2.8941 | 1.2403 | 227 |
| 228 | draft1/Router/MatMulV3 | 1.0000 | 0.9811 | 0.9811 | 228 |
| 229 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.9800 | 0.9800 | 229 |
| 230 | draft2/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 0.7210 | 0.7210 | 230 |
| 231 | draft2/Router/MatMulV3 | 1.0000 | 0.4558 | 0.4558 | 231 |
| 232 | draft2/Shared.down/QuantBatchMatmulV3 | 1.0000 | 0.4476 | 0.4476 | 232 |
| 233 | draft1/Shared.gate/MatMulV3 | 1.0000 | 0.4220 | 0.4220 | 233 |
| 234 | draft2/Shared.gate/MatMulV3 | 1.0000 | 0.1414 | 0.1414 | 234 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
