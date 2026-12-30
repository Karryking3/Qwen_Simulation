# c8/128k-1-single-prefix-pure-p · P 单次 forward · 调度 chunk 含 MTP

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 2。KV 容量 4524725 token，采样峰值 3.6668%。P 命中采样 89.844%，正式全程 90.7227%。
评分窗口 total，计入 200 条。D 客户端 actual —，MTP 全程代理 —%。总窗 TPS 252946.0398。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 2.072638 | 50 | 200 | 2/1 | 3.4 | 4384.3 | — | 252946.0398 | 0 | 实测 |
| Braw | 2.0726 | 50 | 200 | 1.0000/49 | 2.8968 | 27551.3312 | — | 164736.2929 | -34.8730 | SLO |
| Bcal | 2.0726 | 50 | 200 | 1.0000/2 | 2.8968 | 945.6527 | — | 269112.7585 | 6.3914 | unstable arrival |
| V1.5 | 2.0726 | 50 | 200 | 0.9454/0 | 2.8968 | 455.9712 | — | 271756.6912 | 7.4366 | 条件可行 |
| F0-limit | 2.0726 | 50 | 200 | 0.7419/0 | 2.8968 | 357.4854 | — | 272034.4254 | 7.5464 | 条件可行 |
| F3 | 2.7851 | 32 | 128 | 0.9957/1 | 2.8968 | 359.5409 | — | 365077.3446 | 44.3301 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 8192 | 8192 | 2 | 4 | 0.5714 | 0 |
| 7680 | 7680 | 2 | 3 | 0.4286 | 1 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 8192 / 8192 / 2</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 7852.9908 | 78529.9080 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 3987.7251 | 39877.2510 |
| 3 | prefill/HC/TextGatedResidual | 81 | 382.6468 | 30994.3900 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40 | 404.1734 | 16166.9370 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 487.2125 | 14616.3740 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 458.6335 | 13759.0050 |
| 7 | prefill/GDN.projection/MatMulV3 | 60 | 175.9206 | 10555.2350 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 121.9053 | 9752.4250 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40 | 218.5466 | 8741.8650 |
| 10 | draft1/QSA/GenericBlockSparseAttention | 1 | 7876.4770 | 7876.4770 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40 | 191.6364 | 7665.4570 |
| 12 | prefill/GDN/CausalConv1d | 30 | 234.2479 | 7027.4360 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 140.0094 | 5600.3780 |
| 14 | prefill/QSA.projection/QuantBatchMatmulV3 | 20 | 277.0376 | 5540.7530 |
| 15 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 4483.2650 | 4483.2650 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 137.8788 | 4136.3630 |
| 17 | prefill/Aux/UnionSparseGen | 10 | 400.6262 | 4006.2620 |
| 18 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 115.2942 | 3458.8260 |
| 19 | prefill/Routed.activation/SwigluGroupQuant | 40 | 84.4614 | 3378.4570 |
| 20 | prefill/Router/MoeGatingTopK | 40 | 75.7276 | 3029.1030 |
| 21 | prefill/PLE/_ple_conv_kernel | 1 | 1938.4320 | 1938.4320 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 45.1748 | 1806.9920 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 43.5125 | 1740.5020 |
| 24 | prefill/QSA/_qsa_main_q_gate_kernel | 10 | 144.5276 | 1445.2760 |
| 25 | prefill/PLE/_lookup_quantized | 1 | 1372.8830 | 1372.8830 |
| 26 | prefill/Router/MatMulV3 | 40 | 32.4630 | 1298.5220 |
| 27 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 117.7034 | 1177.0340 |
| 28 | draft1/HC/TextGatedResidual | 3 | 378.6920 | 1136.0760 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 25.3847 | 1015.3860 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 84.5918 | 845.9180 |
| 31 | draft1/QSA.projection/MatMulV3 | 2 | 403.2320 | 806.4640 |
| 32 | prefill/PLE/MatMulV3 | 1 | 800.9980 | 800.9980 |
| 33 | prefill/Shared.quant/DynamicMxQuant | 40 | 18.2332 | 729.3260 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10 | 72.4066 | 724.0660 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10 | 70.3895 | 703.8950 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 22.3630 | 670.8910 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40 | 15.3862 | 615.4490 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 186.1797 | 558.5390 |
| 39 | prefill/Aux/DynamicMxQuant | 20 | 27.5555 | 551.1100 |
| 40 | prefill/Shared.gate/MatMulV3 | 40 | 13.3040 | 532.1610 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20 | 24.3046 | 486.0920 |
| 42 | prefill/QSA/_qsa_main_kv_c8_kernel | 10 | 43.2669 | 432.6690 |
| 43 | prefill/Aux/Transpose | 91 | 4.6955 | 427.2910 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30 | 13.9545 | 418.6340 |
| 45 | prefill/PLE/_ple_gate_kernel | 1 | 417.5780 | 417.5780 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1 | 407.2670 | 407.2670 |
| 47 | draft1/Aux/UnionSparseGen | 1 | 373.2070 | 373.2070 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10 | 33.8218 | 338.2180 |
| 49 | prefill/Logits/MatMulV3 | 1 | 284.9980 | 284.9980 |
| 50 | prefill/GDN/_gather_ssm_states_kernel | 30 | 9.3038 | 279.1150 |
| 51 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 122.9970 | 245.9940 |
| 52 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 8.0554 | 241.6610 |
| 53 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1 | 219.9450 | 219.9450 |
| 54 | draft1/Routed.GMM2/GroupedMatmul | 1 | 217.0230 | 217.0230 |
| 55 | prefill/Aux/SearchSorted | 2 | 106.1750 | 212.3500 |
| 56 | prefill/Aux/precopy_mamba_align_fused_kernel | 1 | 198.4300 | 198.4300 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 190.5260 | 190.5260 |
| 58 | draft1/Router/MoeInitRoutingV3 | 1 | 188.8120 | 188.8120 |
| 59 | prefill/Router.cast/Cast | 40 | 4.5849 | 183.3960 |
| 60 | draft1/Aux/TensorMove | 4 | 44.2245 | 176.8980 |
| 61 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1 | 172.5950 | 172.5950 |
| 62 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1 | 164.4490 | 164.4490 |
| 63 | draft1/Aux/RmsNorm | 4 | 39.2610 | 157.0440 |
| 64 | draft1/Aux/Add | 8 | 17.8663 | 142.9300 |
| 65 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 138.2780 | 138.2780 |
| 66 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 45.2150 | 135.6450 |
| 67 | draft1/Aux/Slice | 5 | 23.8706 | 119.3530 |
| 68 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 116.9770 | 116.9770 |
| 69 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 114.6970 | 114.6970 |
| 70 | prefill/Aux/TensorMove | 2 | 46.2535 | 92.5070 |
| 71 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 84.4090 | 84.4090 |
| 72 | draft1/Routed.activation/SwigluGroupQuant | 1 | 84.2450 | 84.2450 |
| 73 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 83.8100 | 83.8100 |
| 74 | draft1/Aux/Mul | 8 | 10.0936 | 80.7490 |
| 75 | prefill/Aux/AscendQuantV2 | 10 | 7.6411 | 76.4110 |
| 76 | draft1/Router/MoeGatingTopK | 1 | 75.5960 | 75.5960 |
| 77 | prefill/Aux/GatherV2 | 17 | 4.3677 | 74.2510 |
| 78 | prefill/Aux/Cast | 46 | 1.6118 | 74.1410 |
| 79 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 23.8043 | 71.4130 |
| 80 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 70.8410 | 70.8410 |
| 81 | draft1/QSA.gate/Mul | 1 | 62.5750 | 62.5750 |
| 82 | draft1/Aux/ConcatD | 4 | 15.1995 | 60.7980 |
| 83 | draft1/Aux/DynamicMxQuant | 2 | 28.6230 | 57.2460 |
| 84 | prefill/Aux/ClipByValueV2 | 24 | 2.3603 | 56.6470 |
| 85 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 55.9970 | 55.9970 |
| 86 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 54.8330 | 54.8330 |
| 87 | prefill/Aux/Add | 20 | 2.6176 | 52.3520 |
| 88 | prefill/Aux/Sub | 30 | 1.6018 | 48.0530 |
| 89 | prefill/Aux/FloorDiv | 19 | 2.3904 | 45.4180 |
| 90 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 45.1780 | 45.1780 |
| 91 | prefill/Aux/Tile | 1 | 44.3440 | 44.3440 |
| 92 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 43.2820 | 43.2820 |
| 93 | prefill/Aux/Fill | 26 | 1.6285 | 42.3420 |
| 94 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 3.5505 | 39.0560 |
| 95 | prefill/Aux/Index | 9 | 3.9494 | 35.5450 |
| 96 | draft1/QSA.gate/Sigmoid | 1 | 34.9580 | 34.9580 |
| 97 | draft1/Router/MatMulV3 | 1 | 31.7780 | 31.7780 |
| 98 | prefill/Aux/Range | 12 | 2.5401 | 30.4810 |
| 99 | prefill/Aux/SelectV2 | 13 | 2.0750 | 26.9750 |
| 100 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 26.3940 | 26.3940 |
| 101 | prefill/Aux/GreaterEqual | 13 | 1.8408 | 23.9300 |
| 102 | prefill/Aux/LogicalAnd | 15 | 1.5564 | 23.3460 |
| 103 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 22.8830 | 22.8830 |
| 104 | prefill/Aux/Less | 10 | 2.0935 | 20.9350 |
| 105 | draft1/Aux/GatherV2 | 1 | 18.3220 | 18.3220 |
| 106 | draft1/Shared.quant/DynamicMxQuant | 1 | 17.8700 | 17.8700 |
| 107 | prefill/Aux/FloorMod | 6 | 2.9372 | 17.6230 |
| 108 | prefill/Aux/_apply_write_kernel | 5 | 3.3754 | 16.8770 |
| 109 | draft1/Shared.activation/SwigluGroupQuant | 1 | 16.3200 | 16.3200 |
| 110 | prefill/Aux/Mul | 5 | 2.8422 | 14.2110 |
| 111 | prefill/Aux/Greater | 7 | 1.9497 | 13.6480 |
| 112 | draft1/Aux/Index | 3 | 4.3570 | 13.0710 |
| 113 | draft1/Shared.gate/MatMulV3 | 1 | 12.8230 | 12.8230 |
| 114 | draft1/Aux/Sub | 2 | 6.2145 | 12.4290 |
| 115 | prefill/Aux/ViewCopy | 4 | 3.0697 | 12.2790 |
| 116 | prefill/Aux/_token_request_mapping_kernel | 3 | 3.8017 | 11.4050 |
| 117 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 10.8730 | 10.8730 |
| 118 | prefill/Aux/GatherElements | 4 | 2.3357 | 9.3430 |
| 119 | draft1/Aux/Fill | 5 | 1.8586 | 9.2930 |
| 120 | prefill/Aux/AxpyV2 | 3 | 3.0937 | 9.2810 |
| 121 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 9.1770 | 9.1770 |
| 122 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 8.7810 | 8.7810 |
| 123 | prefill/Sampling/_categorical_sample_kernel | 1 | 8.3790 | 8.3790 |
| 124 | prefill/Aux/Minimum | 3 | 2.6797 | 8.0390 |
| 125 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 7.9400 | 7.9400 |
| 126 | draft1/Aux/AscendQuantV2 | 1 | 7.5480 | 7.5480 |
| 127 | draft1/Aux/Cast | 3 | 2.2453 | 6.7360 |
| 128 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 5.9750 | 5.9750 |
| 129 | prefill/Aux/MaskedFill | 2 | 2.9560 | 5.9120 |
| 130 | prefill/Aux/ZerosLike | 2 | 2.9405 | 5.8810 |
| 131 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1 | 4.8280 | 4.8280 |
| 132 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 4.6580 | 4.6580 |
| 133 | draft1/Aux/postprocess_mamba_fused_kernel | 1 | 4.5960 | 4.5960 |
| 134 | draft1/Router.cast/Cast | 1 | 4.5760 | 4.5760 |
| 135 | prefill/Aux/Equal | 2 | 2.2755 | 4.5510 |
| 136 | prefill/Aux/Cumsum | 2 | 2.1935 | 4.3870 |
| 137 | prefill/Sampling/_post_update_kernel | 1 | 4.1310 | 4.1310 |
| 138 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 4.0040 | 4.0040 |
| 139 | prefill/Aux/Slice | 1 | 3.8060 | 3.8060 |
| 140 | draft1/Aux/BroadcastTo | 2 | 1.8300 | 3.6600 |
| 141 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.0970 | 3.0970 |
| 142 | draft1/Aux/IndexPutV2 | 1 | 2.9840 | 2.9840 |
| 143 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.7200 | 2.7200 |
| 144 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.6630 | 2.6630 |
| 145 | prefill/Aux/BroadcastTo | 1 | 2.3020 | 2.3020 |
| 146 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.2530 | 2.2530 |
| 147 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 2.1560 | 2.1560 |

</details>

<details><summary>代表步 1 · T / T2 / 活跃 7680 / 7680 / 2</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 7396.2919 | 73962.9190 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 3829.3727 | 38293.7270 |
| 3 | prefill/HC/TextGatedResidual | 81 | 364.0793 | 29490.4250 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40 | 384.5435 | 15381.7390 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 455.7422 | 13672.2660 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 430.2725 | 12908.1740 |
| 7 | prefill/GDN.projection/MatMulV3 | 60 | 167.5401 | 10052.4060 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 114.7776 | 9182.2080 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40 | 207.0270 | 8281.0800 |
| 10 | draft1/QSA/GenericBlockSparseAttention | 1 | 7387.5880 | 7387.5880 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40 | 181.0007 | 7240.0300 |
| 12 | prefill/GDN/CausalConv1d | 30 | 220.3376 | 6610.1280 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 20 | 264.6721 | 5293.4410 |
| 14 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 132.1017 | 5284.0690 |
| 15 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 4320.3820 | 4320.3820 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 130.3280 | 3909.8390 |
| 17 | prefill/Aux/UnionSparseGen | 10 | 374.3791 | 3743.7910 |
| 18 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 107.0953 | 3212.8580 |
| 19 | prefill/Routed.activation/SwigluGroupQuant | 40 | 79.8996 | 3195.9830 |
| 20 | prefill/Router/MoeGatingTopK | 40 | 71.3498 | 2853.9920 |
| 21 | prefill/PLE/_ple_conv_kernel | 1 | 1838.7370 | 1838.7370 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 42.7365 | 1709.4580 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 40.9320 | 1637.2820 |
| 24 | prefill/QSA/_qsa_main_q_gate_kernel | 10 | 137.0716 | 1370.7160 |
| 25 | prefill/PLE/_lookup_quantized | 1 | 1295.3920 | 1295.3920 |
| 26 | prefill/Router/MatMulV3 | 40 | 31.3838 | 1255.3510 |
| 27 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 110.7917 | 1107.9170 |
| 28 | draft1/HC/TextGatedResidual | 3 | 361.1920 | 1083.5760 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 23.9802 | 959.2060 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 77.2521 | 772.5210 |
| 31 | draft1/QSA.projection/MatMulV3 | 2 | 378.4600 | 756.9200 |
| 32 | prefill/PLE/MatMulV3 | 1 | 751.6190 | 751.6190 |
| 33 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10 | 68.9124 | 689.1240 |
| 34 | prefill/Shared.quant/DynamicMxQuant | 40 | 17.2077 | 688.3070 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10 | 66.5046 | 665.0460 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 21.2683 | 638.0480 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40 | 15.0115 | 600.4590 |
| 38 | prefill/Aux/DynamicMxQuant | 20 | 27.0748 | 541.4960 |
| 39 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 176.4697 | 529.4090 |
| 40 | prefill/Aux/Transpose | 91 | 5.2746 | 479.9880 |
| 41 | prefill/Shared.gate/MatMulV3 | 40 | 11.9076 | 476.3020 |
| 42 | prefill/QSA.projection.quant/DynamicMxQuant | 20 | 23.0744 | 461.4890 |
| 43 | prefill/QSA/_qsa_main_kv_c8_kernel | 10 | 41.2675 | 412.6750 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30 | 13.4526 | 403.5780 |
| 45 | prefill/PLE/_ple_gate_kernel | 1 | 391.8010 | 391.8010 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1 | 383.5110 | 383.5110 |
| 47 | draft1/Aux/UnionSparseGen | 1 | 353.7350 | 353.7350 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10 | 35.3178 | 353.1780 |
| 49 | prefill/Logits/MatMulV3 | 1 | 283.0120 | 283.0120 |
| 50 | prefill/GDN/_gather_ssm_states_kernel | 30 | 9.4068 | 282.2050 |
| 51 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 8.0005 | 240.0140 |
| 52 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 116.4925 | 232.9850 |
| 53 | draft1/Routed.GMM2/GroupedMatmul | 1 | 211.7660 | 211.7660 |
| 54 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1 | 206.0070 | 206.0070 |
| 55 | prefill/Aux/precopy_mamba_align_fused_kernel | 1 | 197.6110 | 197.6110 |
| 56 | prefill/Router.cast/Cast | 40 | 4.6043 | 184.1710 |
| 57 | draft1/Router/MoeInitRoutingV3 | 1 | 180.1540 | 180.1540 |
| 58 | draft1/Aux/TensorMove | 4 | 41.2578 | 165.0310 |
| 59 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 157.1660 | 157.1660 |
| 60 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1 | 155.2890 | 155.2890 |
| 61 | draft1/Aux/RmsNorm | 4 | 37.7430 | 150.9720 |
| 62 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 45.6697 | 137.0090 |
| 63 | draft1/Aux/Add | 8 | 17.1230 | 136.9840 |
| 64 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 131.5590 | 131.5590 |
| 65 | prefill/Aux/SearchSorted | 2 | 61.1335 | 122.2670 |
| 66 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 113.7110 | 113.7110 |
| 67 | draft1/Aux/Slice | 5 | 22.4710 | 112.3550 |
| 68 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 110.3960 | 110.3960 |
| 69 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1 | 100.3740 | 100.3740 |
| 70 | prefill/Aux/TensorMove | 2 | 43.1485 | 86.2970 |
| 71 | draft1/Routed.activation/SwigluGroupQuant | 1 | 80.2930 | 80.2930 |
| 72 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 79.9460 | 79.9460 |
| 73 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 79.8160 | 79.8160 |
| 74 | prefill/Aux/GatherV2 | 17 | 4.5356 | 77.1050 |
| 75 | prefill/Aux/Cast | 46 | 1.6698 | 76.8120 |
| 76 | draft1/Aux/Mul | 8 | 9.4693 | 75.7540 |
| 77 | prefill/Aux/AscendQuantV2 | 10 | 7.4968 | 74.9680 |
| 78 | draft1/Router/MoeGatingTopK | 1 | 70.4830 | 70.4830 |
| 79 | prefill/Aux/ClipByValueV2 | 24 | 2.8715 | 68.9170 |
| 80 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 68.7860 | 68.7860 |
| 81 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 21.7230 | 65.1690 |
| 82 | prefill/Aux/Add | 20 | 3.1904 | 63.8080 |
| 83 | draft1/QSA.gate/Mul | 1 | 57.0350 | 57.0350 |
| 84 | draft1/Aux/DynamicMxQuant | 2 | 27.6615 | 55.3230 |
| 85 | prefill/Aux/FloorDiv | 19 | 2.8928 | 54.9630 |
| 86 | draft1/Aux/ConcatD | 4 | 13.6422 | 54.5690 |
| 87 | prefill/Aux/Sub | 30 | 1.8006 | 54.0190 |
| 88 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 53.8660 | 53.8660 |
| 89 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 51.7940 | 51.7940 |
| 90 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 42.6930 | 42.6930 |
| 91 | prefill/Aux/Fill | 26 | 1.5829 | 41.1560 |
| 92 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 40.4490 | 40.4490 |
| 93 | prefill/Aux/Tile | 1 | 39.4940 | 39.4940 |
| 94 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 3.2476 | 35.7240 |
| 95 | prefill/Aux/Index | 9 | 3.9450 | 35.5050 |
| 96 | prefill/Aux/Range | 12 | 2.6717 | 32.0610 |
| 97 | draft1/QSA.gate/Sigmoid | 1 | 30.1610 | 30.1610 |
| 98 | draft1/Router/MatMulV3 | 1 | 29.8900 | 29.8900 |
| 99 | prefill/Aux/SelectV2 | 13 | 2.1385 | 27.8000 |
| 100 | prefill/Aux/LogicalAnd | 15 | 1.6140 | 24.2100 |
| 101 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 23.9270 | 23.9270 |
| 102 | prefill/Aux/GreaterEqual | 13 | 1.8290 | 23.7770 |
| 103 | prefill/Aux/FloorMod | 6 | 3.8843 | 23.3060 |
| 104 | prefill/Aux/Less | 10 | 2.1416 | 21.4160 |
| 105 | prefill/Aux/_apply_write_kernel | 5 | 3.7194 | 18.5970 |
| 106 | draft1/Shared.quant/DynamicMxQuant | 1 | 17.6260 | 17.6260 |
| 107 | prefill/Aux/Mul | 5 | 3.4452 | 17.2260 |
| 108 | draft1/Aux/GatherV2 | 1 | 16.6400 | 16.6400 |
| 109 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 15.9790 | 15.9790 |
| 110 | draft1/Shared.activation/SwigluGroupQuant | 1 | 15.0910 | 15.0910 |
| 111 | prefill/Aux/Greater | 7 | 1.9143 | 13.4000 |
| 112 | prefill/Aux/ViewCopy | 4 | 3.0308 | 12.1230 |
| 113 | draft1/Aux/Index | 3 | 4.0287 | 12.0860 |
| 114 | draft1/Shared.gate/MatMulV3 | 1 | 12.0080 | 12.0080 |
| 115 | draft1/Aux/Sub | 2 | 5.6775 | 11.3550 |
| 116 | prefill/Aux/_token_request_mapping_kernel | 3 | 3.7120 | 11.1360 |
| 117 | prefill/Aux/Minimum | 3 | 3.3993 | 10.1980 |
| 118 | prefill/Aux/AxpyV2 | 3 | 3.1647 | 9.4940 |
| 119 | prefill/Aux/GatherElements | 4 | 2.3485 | 9.3940 |
| 120 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 9.3100 | 9.3100 |
| 121 | draft1/Aux/Fill | 5 | 1.7946 | 8.9730 |
| 122 | prefill/Sampling/_categorical_sample_kernel | 1 | 7.8730 | 7.8730 |
| 123 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 7.8060 | 7.8060 |
| 124 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.3380 | 7.3380 |
| 125 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 7.2160 | 7.2160 |
| 126 | draft1/Aux/AscendQuantV2 | 1 | 7.0020 | 7.0020 |
| 127 | draft1/Aux/Cast | 3 | 2.2453 | 6.7360 |
| 128 | prefill/Aux/MaskedFill | 2 | 2.9295 | 5.8590 |
| 129 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1 | 5.1090 | 5.1090 |
| 130 | draft1/Router.cast/Cast | 1 | 4.9120 | 4.9120 |
| 131 | prefill/Aux/Equal | 2 | 2.4540 | 4.9080 |
| 132 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 4.8520 | 4.8520 |
| 133 | prefill/Aux/Cumsum | 2 | 2.3785 | 4.7570 |
| 134 | prefill/Aux/ZerosLike | 2 | 2.3600 | 4.7200 |
| 135 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 4.4030 | 4.4030 |
| 136 | draft1/Aux/postprocess_mamba_fused_kernel | 1 | 4.3400 | 4.3400 |
| 137 | prefill/Aux/Slice | 1 | 3.8670 | 3.8670 |
| 138 | draft1/Aux/IndexPutV2 | 1 | 3.6040 | 3.6040 |
| 139 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 3.4420 | 3.4420 |
| 140 | draft1/Aux/BroadcastTo | 2 | 1.6600 | 3.3200 |
| 141 | prefill/Sampling/_post_update_kernel | 1 | 3.2700 | 3.2700 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.0700 | 3.0700 |
| 143 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.8660 | 2.8660 |
| 144 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.7390 | 2.7390 |
| 145 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.6320 | 2.6320 |
| 146 | prefill/Aux/BroadcastTo | 1 | 1.9920 | 1.9920 |
| 147 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 1.9800 | 1.9800 |

</details>

### observed · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 7735.1882 | 77351.8816 | 新 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 3945.9714 | 39459.7137 | 新 |
| 3 | prefill/HC/TextGatedResidual | 81.0000 | 374.4673 | 30331.8511 | 新 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 395.2942 | 15811.7690 | 新 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 473.6380 | 14209.1406 | 新 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 446.3758 | 13391.2747 | 新 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 172.2010 | 10332.0610 | 新 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 118.8658 | 9509.2621 | 新 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 213.3776 | 8535.1047 | 新 |
| 10 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 7688.3577 | 7688.3577 | 新 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 186.7223 | 7468.8919 | 新 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 228.1206 | 6843.6169 | 新 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 136.6353 | 5465.4110 | 新 |
| 14 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 271.6900 | 5433.8006 | 新 |
| 15 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 4446.3421 | 4446.3421 | 新 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 134.6281 | 4038.8437 | 新 |

T_stage = Top16 + Tail − O + G = 260317.3224 + 42582.9191 − 757.5530 + 15985.4524 = **318128.1410 µs**。W=302900.2416，U=302142.6886。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Aux/UnionSparseGen | 10.0000 | 387.9209 | 3879.2087 | 新 |
| 18 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.5253 | 3345.7597 | 新 |
| 19 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 82.5081 | 3300.3230 | 新 |
| 20 | prefill/Router/MoeGatingTopK | 40.0000 | 73.7901 | 2951.6030 | 新 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1895.3040 | 1895.3040 | 新 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 44.1739 | 1766.9564 | 新 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 42.3486 | 1693.9444 | 新 |
| 24 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 141.3386 | 1413.3863 | 新 |
| 25 | prefill/PLE/_lookup_quantized | 1.0000 | 1340.1751 | 1340.1751 | 新 |
| 26 | prefill/Router/MatMulV3 | 40.0000 | 32.0108 | 1280.4323 | 新 |
| 27 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 114.5518 | 1145.5177 | 新 |
| 28 | draft1/HC/TextGatedResidual | 3.0000 | 372.4924 | 1117.4773 | 新 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 24.7917 | 991.6697 | 新 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 81.0160 | 810.1596 | 新 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 392.7826 | 785.5653 | 新 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 780.1071 | 780.1071 | 新 |
| 33 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 17.8529 | 714.1159 | 新 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 70.6609 | 706.6090 | 新 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 68.7918 | 687.9177 | 新 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 21.8533 | 655.6004 | 新 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.2177 | 608.7090 | 新 |
| 38 | prefill/Aux/DynamicMxQuant | 20.0000 | 27.3981 | 547.9616 | 新 |
| 39 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 181.9105 | 545.7316 | 新 |
| 40 | prefill/Shared.gate/MatMulV3 | 40.0000 | 12.6355 | 505.4209 | 新 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 23.8000 | 476.0009 | 新 |
| 42 | prefill/Aux/Transpose | 91.0000 | 4.9515 | 450.5849 | 新 |
| 43 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 42.4744 | 424.7441 | 新 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 13.7050 | 411.1490 | 新 |
| 45 | prefill/PLE/_ple_gate_kernel | 1.0000 | 406.8703 | 406.8703 | 新 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 398.2350 | 398.2350 | 新 |
| 47 | draft1/Aux/UnionSparseGen | 1.0000 | 365.2673 | 365.2673 | 新 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 34.5415 | 345.4150 | 新 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 284.0350 | 284.0350 | 新 |
| 50 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 9.3674 | 281.0219 | 新 |
| 51 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 119.8131 | 239.6263 | 新 |
| 52 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 7.9685 | 239.0536 | 新 |
| 53 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 215.5619 | 215.5619 | 新 |
| 54 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 214.1626 | 214.1626 | 新 |
| 55 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 198.4751 | 198.4751 | 新 |
| 56 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 186.0559 | 186.0559 | 新 |
| 57 | prefill/Router.cast/Cast | 40.0000 | 4.5374 | 181.4970 | 新 |
| 58 | draft1/Aux/TensorMove | 4.0000 | 43.1524 | 172.6097 | 新 |
| 59 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 161.8821 | 161.8821 | 新 |
| 60 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 157.7883 | 157.7883 | 新 |
| 61 | draft1/Aux/RmsNorm | 4.0000 | 38.6999 | 154.7996 | 新 |
| 62 | draft1/Aux/Add | 8.0000 | 17.7608 | 142.0863 | 新 |
| 63 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 136.2553 | 136.2553 | 新 |
| 64 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 44.4767 | 133.4301 | 新 |
| 65 | draft1/Aux/Slice | 5.0000 | 23.5467 | 117.7337 | 新 |
| 66 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 115.2284 | 115.2284 | 新 |
| 67 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 114.7504 | 114.7504 | 新 |
| 68 | prefill/Aux/SearchSorted | 2.0000 | 55.7388 | 111.4776 | 新 |
| 69 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 97.0210 | 97.0210 | 新 |
| 70 | prefill/Aux/TensorMove | 2.0000 | 44.8891 | 89.7781 | 新 |
| 71 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 83.2491 | 83.2491 | 新 |
| 72 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 82.6993 | 82.6993 | 新 |
| 73 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 82.5719 | 82.5719 | 新 |
| 74 | draft1/Aux/Mul | 8.0000 | 9.9568 | 79.6543 | 新 |
| 75 | prefill/Aux/GatherV2 | 17.0000 | 4.5166 | 76.7829 | 新 |
| 76 | prefill/Aux/Cast | 46.0000 | 1.6627 | 76.4849 | 新 |
| 77 | prefill/Aux/AscendQuantV2 | 10.0000 | 7.5908 | 75.9076 | 新 |
| 78 | draft1/Router/MoeGatingTopK | 1.0000 | 73.7059 | 73.7059 | 新 |
| 79 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 71.2706 | 71.2706 | 新 |
| 80 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 22.8325 | 68.4974 | 新 |
| 81 | prefill/Aux/ClipByValueV2 | 24.0000 | 2.5757 | 61.8163 | 新 |
| 82 | draft1/QSA.gate/Mul | 1.0000 | 59.8447 | 59.8447 | 新 |
| 83 | draft1/Aux/ConcatD | 4.0000 | 14.2700 | 57.0799 | 新 |
| 84 | prefill/Aux/Add | 20.0000 | 2.8319 | 56.6384 | 新 |
| 85 | draft1/Aux/DynamicMxQuant | 2.0000 | 28.1096 | 56.2193 | 新 |
| 86 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 54.6721 | 54.6721 | 新 |
| 87 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 53.2720 | 53.2720 | 新 |
| 88 | prefill/Aux/Sub | 30.0000 | 1.6766 | 50.2993 | 新 |
| 89 | prefill/Aux/FloorDiv | 19.0000 | 2.6296 | 49.9629 | 新 |
| 90 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 44.1460 | 44.1460 | 新 |
| 91 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 42.7746 | 42.7746 | 新 |
| 92 | prefill/Aux/Tile | 1.0000 | 41.7203 | 41.7203 | 新 |
| 93 | prefill/Aux/Fill | 25.4286 | 1.5958 | 40.5793 | 新 |
| 94 | prefill/Aux/Index | 9.0000 | 4.0733 | 36.6600 | 新 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.1504 | 34.6544 | 新 |
| 96 | draft1/QSA.gate/Sigmoid | 1.0000 | 32.4174 | 32.4174 | 新 |
| 97 | draft1/Router/MatMulV3 | 1.0000 | 31.2731 | 31.2731 | 新 |
| 98 | prefill/Aux/Range | 12.0000 | 2.5729 | 30.8744 | 新 |
| 99 | prefill/Aux/SelectV2 | 13.0000 | 2.0608 | 26.7909 | 新 |
| 100 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.1400 | 25.1400 | 新 |
| 101 | prefill/Aux/LogicalAnd | 15.0000 | 1.6008 | 24.0120 | 新 |
| 102 | prefill/Aux/GreaterEqual | 13.0000 | 1.8441 | 23.9731 | 新 |
| 103 | prefill/Aux/Less | 10.0000 | 2.0973 | 20.9730 | 新 |
| 104 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 20.3431 | 20.3431 | 新 |
| 105 | prefill/Aux/FloorMod | 6.0000 | 3.3444 | 20.0663 | 新 |
| 106 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 17.6111 | 17.6111 | 新 |
| 107 | draft1/Aux/GatherV2 | 1.0000 | 17.3283 | 17.3283 | 新 |
| 108 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.4493 | 15.4493 | 新 |
| 109 | prefill/Aux/Mul | 5.0000 | 3.0603 | 15.3013 | 新 |
| 110 | prefill/Aux/Greater | 7.0000 | 1.9071 | 13.3500 | 新 |
| 111 | prefill/Aux/_apply_write_kernel | 3.8571 | 3.4354 | 13.2507 | 新 |
| 112 | draft1/Aux/Index | 3.0000 | 4.2954 | 12.8863 | 新 |
| 113 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.4987 | 12.4987 | 新 |
| 114 | prefill/Aux/ViewCopy | 4.0000 | 3.0042 | 12.0167 | 新 |
| 115 | draft1/Aux/Sub | 2.0000 | 5.7564 | 11.5127 | 新 |
| 116 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.8252 | 11.4756 | 新 |
| 117 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 9.5674 | 9.5674 | 新 |
| 118 | prefill/Aux/GatherElements | 4.0000 | 2.3882 | 9.5527 | 新 |
| 119 | prefill/Aux/AxpyV2 | 3.0000 | 3.1768 | 9.5304 | 新 |
| 120 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.9629 | 8.9629 | 新 |
| 121 | draft1/Aux/Fill | 5.0000 | 1.7469 | 8.7344 | 新 |
| 122 | prefill/Aux/Minimum | 3.0000 | 2.9053 | 8.7160 | 新 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.2037 | 8.2037 | 新 |
| 124 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 8.1129 | 8.1129 | 新 |
| 125 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9914 | 7.9914 | 新 |
| 126 | draft1/Aux/AscendQuantV2 | 1.0000 | 7.1500 | 7.1500 | 新 |
| 127 | draft1/Aux/Cast | 3.0000 | 2.2167 | 6.6501 | 新 |
| 128 | prefill/Aux/MaskedFill | 2.0000 | 3.0480 | 6.0960 | 新 |
| 129 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.7119 | 5.7119 | 新 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.4924 | 4.9847 | 新 |
| 131 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 4.8973 | 4.8973 | 新 |
| 132 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 4.6696 | 4.6696 | 新 |
| 133 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 4.4966 | 4.4966 | 新 |
| 134 | prefill/Aux/Cumsum | 2.0000 | 2.2370 | 4.4740 | 新 |
| 135 | draft1/Router.cast/Cast | 1.0000 | 4.4170 | 4.4170 | 新 |
| 136 | prefill/Aux/ZerosLike | 1.7143 | 2.3996 | 4.1136 | 新 |
| 137 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.9196 | 3.9196 | 新 |
| 138 | prefill/Aux/Slice | 1.0000 | 3.8324 | 3.8324 | 新 |
| 139 | draft1/Aux/BroadcastTo | 2.0000 | 1.9056 | 3.8113 | 新 |
| 140 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.7819 | 3.7819 | 新 |
| 141 | draft1/Aux/IndexPutV2 | 1.0000 | 3.4540 | 3.4540 | 新 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0903 | 3.0903 | 新 |
| 143 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.7243 | 2.7243 | 新 |
| 144 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6407 | 2.6407 | 新 |
| 145 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.5423 | 2.5423 | 新 |
| 146 | prefill/Aux/BroadcastTo | 1.0000 | 2.1224 | 2.1224 | 新 |
| 147 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 2.0081 | 2.0081 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Aux/UnionSparseGen | 10.0000 | 388.0822 | 3880.8224 | 17 |
| 18 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.5693 | 3347.0801 | 18 |
| 19 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 82.5111 | 3300.4428 | 19 |
| 20 | prefill/Router/MoeGatingTopK | 40.0000 | 73.8077 | 2952.3088 | 20 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1910.6175 | 1910.6175 | 21 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 44.1686 | 1766.7429 | 22 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 42.4172 | 1696.6883 | 23 |
| 24 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 141.4311 | 1414.3108 | 24 |
| 25 | prefill/PLE/_lookup_quantized | 1.0000 | 1339.9372 | 1339.9372 | 25 |
| 26 | prefill/Router/MatMulV3 | 40.0000 | 31.9904 | 1279.6162 | 26 |
| 27 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 114.5939 | 1145.9394 | 27 |
| 28 | draft1/HC/TextGatedResidual | 3.0000 | 372.4662 | 1117.3986 | 28 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 24.7590 | 990.3595 | 29 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 80.8267 | 808.2674 | 30 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 392.6335 | 785.2669 | 31 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 780.0515 | 780.0515 | 32 |
| 33 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 17.8300 | 713.2004 | 33 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 70.6953 | 706.9526 | 34 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 68.7545 | 687.5454 | 35 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 21.8909 | 656.7264 | 36 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.2468 | 609.8719 | 37 |
| 38 | prefill/Aux/DynamicMxQuant | 20.0000 | 27.3984 | 547.9684 | 38 |
| 39 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 181.8581 | 545.5743 | 39 |
| 40 | prefill/Shared.gate/MatMulV3 | 40.0000 | 12.6028 | 504.1120 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 23.8296 | 476.5918 | 41 |
| 42 | prefill/Aux/Transpose | 91.0000 | 4.9469 | 450.1719 | 42 |
| 43 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 42.4111 | 424.1105 | 43 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 13.7026 | 411.0771 | 44 |
| 45 | prefill/PLE/_ple_gate_kernel | 1.0000 | 406.6914 | 406.6914 | 45 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 394.4499 | 394.4499 | 46 |
| 47 | draft1/Aux/UnionSparseGen | 1.0000 | 365.2200 | 365.2200 | 47 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 34.6149 | 346.1488 | 48 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 284.6081 | 284.6081 | 49 |
| 50 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 9.3626 | 280.8790 | 50 |
| 51 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 8.0020 | 240.0602 | 52 |
| 52 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 119.9451 | 239.8901 | 51 |
| 53 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 216.1906 | 216.1906 | 53 |
| 54 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 214.1533 | 214.1533 | 54 |
| 55 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 198.0815 | 198.0815 | 55 |
| 56 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 185.5244 | 185.5244 | 56 |
| 57 | prefill/Router.cast/Cast | 40.0000 | 4.5293 | 181.1724 | 57 |
| 58 | draft1/Aux/TensorMove | 4.0000 | 43.2209 | 172.8836 | 58 |
| 59 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 166.7682 | 166.7682 | 59 |
| 60 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 160.3850 | 160.3850 | 60 |
| 61 | draft1/Aux/RmsNorm | 4.0000 | 38.4993 | 153.9972 | 61 |
| 62 | draft1/Aux/Add | 8.0000 | 17.6763 | 141.4102 | 62 |
| 63 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 135.9347 | 135.9347 | 63 |
| 64 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 44.3070 | 132.9210 | 64 |
| 65 | prefill/Aux/SearchSorted | 2.0000 | 65.8904 | 131.7807 | 68 |
| 66 | draft1/Aux/Slice | 5.0000 | 23.4718 | 117.3592 | 65 |
| 67 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 114.6915 | 114.6915 | 66 |
| 68 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 114.4750 | 114.4750 | 67 |
| 69 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 109.9919 | 109.9919 | 69 |
| 70 | prefill/Aux/TensorMove | 2.0000 | 44.8805 | 89.7610 | 70 |
| 71 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 83.1552 | 83.1552 | 71 |
| 72 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 82.8895 | 82.8895 | 72 |
| 73 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 82.6920 | 82.6920 | 73 |
| 74 | draft1/Aux/Mul | 8.0000 | 10.0382 | 80.3054 | 74 |
| 75 | prefill/Aux/GatherV2 | 17.0000 | 4.4783 | 76.1303 | 75 |
| 76 | prefill/Aux/Cast | 46.0000 | 1.6483 | 75.8234 | 76 |
| 77 | prefill/Aux/AscendQuantV2 | 10.0000 | 7.5814 | 75.8136 | 77 |
| 78 | draft1/Router/MoeGatingTopK | 1.0000 | 73.5192 | 73.5192 | 78 |
| 79 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 70.7131 | 70.7131 | 79 |
| 80 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 22.7673 | 68.3018 | 80 |
| 81 | prefill/Aux/ClipByValueV2 | 24.0000 | 2.5646 | 61.5500 | 81 |
| 82 | draft1/QSA.gate/Mul | 1.0000 | 59.9229 | 59.9229 | 82 |
| 83 | draft1/Aux/ConcatD | 4.0000 | 14.2764 | 57.1054 | 83 |
| 84 | prefill/Aux/Add | 20.0000 | 2.8360 | 56.7204 | 84 |
| 85 | draft1/Aux/DynamicMxQuant | 2.0000 | 28.0794 | 56.1588 | 85 |
| 86 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 54.9644 | 54.9644 | 86 |
| 87 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 53.2244 | 53.2244 | 87 |
| 88 | prefill/Aux/Sub | 30.0000 | 1.6825 | 50.4762 | 88 |
| 89 | prefill/Aux/FloorDiv | 19.0000 | 2.6265 | 49.9037 | 89 |
| 90 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 44.0465 | 44.0465 | 90 |
| 91 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 42.9639 | 42.9639 | 91 |
| 92 | prefill/Aux/Tile | 1.0000 | 41.9400 | 41.9400 | 92 |
| 93 | prefill/Aux/Fill | 25.4286 | 1.6055 | 40.8268 | 93 |
| 94 | prefill/Aux/Index | 9.0000 | 4.0500 | 36.4504 | 94 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.2314 | 35.5456 | 95 |
| 96 | draft1/QSA.gate/Sigmoid | 1.0000 | 32.4606 | 32.4606 | 96 |
| 97 | draft1/Router/MatMulV3 | 1.0000 | 31.1709 | 31.1709 | 97 |
| 98 | prefill/Aux/Range | 12.0000 | 2.5611 | 30.7334 | 98 |
| 99 | prefill/Aux/SelectV2 | 13.0000 | 2.0525 | 26.6824 | 99 |
| 100 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 24.9861 | 24.9861 | 100 |
| 101 | prefill/Aux/LogicalAnd | 15.0000 | 1.6060 | 24.0897 | 101 |
| 102 | prefill/Aux/GreaterEqual | 13.0000 | 1.8519 | 24.0749 | 102 |
| 103 | prefill/Aux/Less | 10.0000 | 2.1015 | 21.0152 | 103 |
| 104 | prefill/Aux/FloorMod | 6.0000 | 3.3420 | 20.0521 | 105 |
| 105 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 20.0441 | 20.0441 | 104 |
| 106 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 17.7481 | 17.7481 | 106 |
| 107 | draft1/Aux/GatherV2 | 1.0000 | 17.3319 | 17.3319 | 107 |
| 108 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.5618 | 15.5618 | 108 |
| 109 | prefill/Aux/Mul | 5.0000 | 3.0700 | 15.3499 | 109 |
| 110 | prefill/Aux/Greater | 7.0000 | 1.9035 | 13.3247 | 110 |
| 111 | prefill/Aux/_apply_write_kernel | 3.8571 | 3.4329 | 13.2414 | 111 |
| 112 | draft1/Aux/Index | 3.0000 | 4.2823 | 12.8468 | 112 |
| 113 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.7147 | 12.7147 | 113 |
| 114 | prefill/Aux/ViewCopy | 4.0000 | 3.0265 | 12.1061 | 114 |
| 115 | draft1/Aux/Sub | 2.0000 | 5.8105 | 11.6210 | 115 |
| 116 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.8197 | 11.4592 | 116 |
| 117 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 9.5314 | 9.5314 | 117 |
| 118 | prefill/Aux/GatherElements | 4.0000 | 2.3811 | 9.5244 | 118 |
| 119 | prefill/Aux/AxpyV2 | 3.0000 | 3.1515 | 9.4544 | 119 |
| 120 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 9.1125 | 9.1125 | 120 |
| 121 | draft1/Aux/Fill | 5.0000 | 1.7914 | 8.9572 | 121 |
| 122 | prefill/Aux/Minimum | 3.0000 | 2.9261 | 8.7783 | 122 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.1546 | 8.1546 | 123 |
| 124 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 8.1074 | 8.1074 | 124 |
| 125 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9456 | 7.9456 | 125 |
| 126 | draft1/Aux/AscendQuantV2 | 1.0000 | 7.1750 | 7.1750 | 126 |
| 127 | draft1/Aux/Cast | 3.0000 | 2.2170 | 6.6510 | 127 |
| 128 | prefill/Aux/MaskedFill | 2.0000 | 3.1030 | 6.2060 | 128 |
| 129 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.6364 | 5.6364 | 129 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.4797 | 4.9594 | 130 |
| 131 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 4.8678 | 4.8678 | 131 |
| 132 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 4.6781 | 4.6781 | 132 |
| 133 | prefill/Aux/Cumsum | 2.0000 | 2.2755 | 4.5511 | 134 |
| 134 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 4.4610 | 4.4610 | 133 |
| 135 | draft1/Router.cast/Cast | 1.0000 | 4.3672 | 4.3672 | 135 |
| 136 | prefill/Aux/ZerosLike | 1.7143 | 2.5182 | 4.3169 | 136 |
| 137 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.9227 | 3.9227 | 137 |
| 138 | prefill/Aux/Slice | 1.0000 | 3.8496 | 3.8496 | 138 |
| 139 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.7825 | 3.7825 | 140 |
| 140 | draft1/Aux/BroadcastTo | 2.0000 | 1.8855 | 3.7711 | 139 |
| 141 | draft1/Aux/IndexPutV2 | 1.0000 | 3.4189 | 3.4189 | 141 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0882 | 3.0882 | 142 |
| 143 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.7883 | 2.7883 | 143 |
| 144 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.6805 | 2.6805 | 144 |
| 145 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4949 | 2.4949 | 145 |
| 146 | prefill/Aux/BroadcastTo | 1.0000 | 2.1557 | 2.1557 | 146 |
| 147 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.9714 | 1.9714 | 147 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 107.9955 | 3239.8651 | 18 |
| 18 | prefill/Aux/UnionSparseGen | 10.0000 | 282.0597 | 2820.5970 | 17 |
| 19 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 61.4209 | 2456.8352 | 19 |
| 20 | prefill/Router/MoeGatingTopK | 40.0000 | 50.6916 | 2027.6633 | 20 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1689.7839 | 1689.7839 | 21 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 40.6929 | 1627.7159 | 22 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 35.3410 | 1413.6414 | 23 |
| 24 | prefill/PLE/_lookup_quantized | 1.0000 | 1293.6961 | 1293.6961 | 25 |
| 25 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 114.5939 | 1145.9394 | 27 |
| 26 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 105.2733 | 1052.7329 | 24 |
| 27 | prefill/Router/MatMulV3 | 40.0000 | 20.3700 | 814.7999 | 26 |
| 28 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.3464 | 813.8579 | 29 |
| 29 | draft1/HC/TextGatedResidual | 3.0000 | 271.0864 | 813.2591 | 28 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 80.8247 | 808.2471 | 30 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 392.6335 | 785.2669 | 31 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 780.0515 | 780.0515 | 32 |
| 33 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 72.1178 | 721.1784 | 43 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 69.8827 | 698.8269 | 34 |
| 35 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 14.7333 | 589.3305 | 33 |
| 36 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 57.2560 | 572.5599 | 35 |
| 37 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 18.7492 | 562.4764 | 36 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 180.3868 | 541.1605 | 39 |
| 39 | prefill/Aux/DynamicMxQuant | 20.0000 | 24.0844 | 481.6872 | 38 |
| 40 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.8029 | 472.1156 | 37 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 22.4736 | 449.4727 | 41 |
| 42 | prefill/Aux/Transpose | 91.0000 | 4.6873 | 426.5413 | 42 |
| 43 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 37.6307 | 376.3074 | 48 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.4427 | 373.2799 | 44 |
| 45 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.7407 | 349.6279 | 40 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 325.5432 | 325.5432 | 46 |
| 47 | prefill/PLE/_ple_gate_kernel | 1.0000 | 297.2323 | 297.2323 | 45 |
| 48 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 9.3626 | 280.8790 | 50 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 272.3456 | 272.3456 | 49 |
| 50 | draft1/Aux/UnionSparseGen | 1.0000 | 261.3767 | 261.3767 | 47 |
| 51 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 8.0020 | 240.0602 | 51 |
| 52 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 20.9226 | 230.1484 | 95 |
| 53 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 108.9063 | 217.8127 | 52 |
| 54 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 198.0550 | 198.0550 | 55 |
| 55 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 197.2615 | 197.2615 | 54 |
| 56 | draft1/Aux/TensorMove | 4.0000 | 45.4119 | 181.6474 | 58 |
| 57 | prefill/Router.cast/Cast | 40.0000 | 4.3564 | 174.2575 | 57 |
| 58 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 173.6870 | 173.6870 | 56 |
| 59 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 166.7682 | 166.7682 | 59 |
| 60 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 162.7716 | 162.7716 | 53 |
| 61 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 160.3850 | 160.3850 | 60 |
| 62 | prefill/Aux/SearchSorted | 2.0000 | 65.8904 | 131.7807 | 65 |
| 63 | draft1/Aux/RmsNorm | 4.0000 | 32.5270 | 130.1079 | 61 |
| 64 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 41.4361 | 124.3084 | 64 |
| 65 | draft1/Aux/Slice | 5.0000 | 23.4718 | 117.3592 | 66 |
| 66 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 114.4750 | 114.4750 | 68 |
| 67 | draft1/Aux/Add | 8.0000 | 14.1888 | 113.5106 | 62 |
| 68 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 113.2302 | 113.2302 | 63 |
| 69 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 109.9919 | 109.9919 | 69 |
| 70 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 104.8240 | 104.8240 | 117 |
| 71 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 102.3449 | 102.3449 | 67 |
| 72 | draft1/Aux/Mul | 8.0000 | 12.7465 | 101.9720 | 74 |
| 73 | prefill/Aux/TensorMove | 2.0000 | 46.7012 | 93.4024 | 70 |
| 74 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 82.8879 | 82.8879 | 72 |
| 75 | prefill/Aux/GatherV2 | 17.0000 | 4.3793 | 74.4480 | 75 |
| 76 | prefill/Aux/Cast | 46.0000 | 1.5934 | 73.2956 | 76 |
| 77 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 69.8827 | 69.8827 | 79 |
| 78 | prefill/Aux/AscendQuantV2 | 10.0000 | 6.9052 | 69.0522 | 77 |
| 79 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 20.8804 | 62.6411 | 80 |
| 80 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 61.4209 | 61.4209 | 73 |
| 81 | draft1/Aux/ConcatD | 4.0000 | 15.2505 | 61.0020 | 83 |
| 82 | prefill/Aux/ClipByValueV2 | 24.0000 | 2.4736 | 59.3653 | 81 |
| 83 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 56.4694 | 56.4694 | 71 |
| 84 | prefill/Aux/Add | 20.0000 | 2.7485 | 54.9710 | 84 |
| 85 | draft1/QSA.gate/Mul | 1.0000 | 53.0421 | 53.0421 | 82 |
| 86 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 50.9048 | 50.9048 | 87 |
| 87 | draft1/Router/MoeGatingTopK | 1.0000 | 50.4260 | 50.4260 | 78 |
| 88 | prefill/Aux/Sub | 30.0000 | 1.6545 | 49.6355 | 88 |
| 89 | draft1/Aux/DynamicMxQuant | 2.0000 | 24.7599 | 49.5199 | 85 |
| 90 | prefill/Aux/_apply_write_kernel | 3.8571 | 11.7233 | 45.2184 | 111 |
| 91 | prefill/Aux/FloorDiv | 19.0000 | 2.3373 | 44.4081 | 89 |
| 92 | prefill/Aux/Tile | 1.0000 | 43.6767 | 43.6767 | 92 |
| 93 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 40.6929 | 40.6929 | 90 |
| 94 | prefill/Aux/Fill | 25.4286 | 1.5602 | 39.6739 | 93 |
| 95 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 37.5809 | 37.5809 | 86 |
| 96 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 35.8140 | 35.8140 | 91 |
| 97 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 34.9941 | 34.9941 | 105 |
| 98 | draft1/QSA.gate/Sigmoid | 1.0000 | 34.9413 | 34.9413 | 96 |
| 99 | prefill/Aux/Index | 9.0000 | 3.8603 | 34.7428 | 94 |
| 100 | prefill/Sampling/_post_update_kernel | 1.0000 | 33.8600 | 33.8600 | 139 |
| 101 | prefill/Aux/Range | 12.0000 | 2.4352 | 29.2223 | 98 |
| 102 | prefill/Aux/SelectV2 | 13.0000 | 1.9486 | 25.3316 | 99 |
| 103 | prefill/Aux/LogicalAnd | 15.0000 | 1.5744 | 23.6156 | 101 |
| 104 | prefill/Aux/GreaterEqual | 13.0000 | 1.7101 | 22.2315 | 102 |
| 105 | draft1/Router/MatMulV3 | 1.0000 | 20.3700 | 20.3700 | 97 |
| 106 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.3464 | 20.3464 | 100 |
| 107 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 129 |
| 108 | prefill/Aux/Less | 10.0000 | 1.9569 | 19.5692 | 103 |
| 109 | prefill/Aux/FloorMod | 6.0000 | 2.9193 | 17.5159 | 104 |
| 110 | draft1/Aux/GatherV2 | 1.0000 | 17.4877 | 17.4877 | 107 |
| 111 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 14.6711 | 14.6711 | 106 |
| 112 | prefill/Aux/Mul | 5.0000 | 2.9278 | 14.6392 | 109 |
| 113 | prefill/Aux/Greater | 7.0000 | 1.8118 | 12.6829 | 110 |
| 114 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 12.1213 | 12.1213 | 108 |
| 115 | draft1/Aux/Index | 3.0000 | 3.8818 | 11.6454 | 112 |
| 116 | prefill/Aux/ViewCopy | 4.0000 | 2.8615 | 11.4460 | 114 |
| 117 | draft1/Aux/Sub | 2.0000 | 5.0614 | 10.1229 | 115 |
| 118 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.2485 | 9.7454 | 116 |
| 119 | prefill/Aux/AxpyV2 | 3.0000 | 3.1241 | 9.3724 | 119 |
| 120 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.7407 | 8.7407 | 113 |
| 121 | draft1/Aux/Fill | 5.0000 | 1.7307 | 8.6537 | 121 |
| 122 | prefill/Aux/Minimum | 3.0000 | 2.8527 | 8.5581 | 122 |
| 123 | prefill/Aux/GatherElements | 4.0000 | 2.1062 | 8.4248 | 118 |
| 124 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.0868 | 8.0868 | 123 |
| 125 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.9719 | 7.9719 | 120 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3852 | 7.3852 | 125 |
| 127 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.9046 | 6.9046 | 124 |
| 128 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.4834 | 6.4834 | 126 |
| 129 | draft1/Aux/Cast | 3.0000 | 2.0951 | 6.2852 | 127 |
| 130 | prefill/Aux/MaskedFill | 2.0000 | 2.9938 | 5.9876 | 128 |
| 131 | prefill/Aux/Equal | 2.0000 | 2.3274 | 4.6549 | 130 |
| 132 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 4.4610 | 4.4610 | 134 |
| 133 | prefill/Aux/Cumsum | 2.0000 | 2.1667 | 4.3334 | 133 |
| 134 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 4.2932 | 4.2932 | 132 |
| 135 | prefill/Aux/ZerosLike | 1.7143 | 2.4770 | 4.2463 | 136 |
| 136 | draft1/Router.cast/Cast | 1.0000 | 4.1526 | 4.1526 | 135 |
| 137 | prefill/Aux/Slice | 1.0000 | 3.8496 | 3.8496 | 138 |
| 138 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 3.7473 | 3.7473 | 131 |
| 139 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.7129 | 3.7129 | 137 |
| 140 | draft1/Aux/BroadcastTo | 2.0000 | 1.8159 | 3.6319 | 140 |
| 141 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0671 | 3.0671 | 141 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0385 | 3.0385 | 142 |
| 143 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.7883 | 2.7883 | 143 |
| 144 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5688 | 2.5688 | 144 |
| 145 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4170 | 2.4170 | 145 |
| 146 | prefill/Aux/BroadcastTo | 1.0000 | 2.0965 | 2.0965 | 146 |
| 147 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.9714 | 1.9714 | 147 |

</details>

### F3 · Top16 · P 单次 forward · 调度 chunk 含 MTP

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 3923.8607 | 39238.6075 | 1 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 2278.0752 | 22780.7515 | 2 |
| 3 | prefill/HC/TextGatedResidual | 81.0000 | 273.6673 | 22167.0504 | 3 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 476.2728 | 14288.1846 | 4 |
| 5 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 327.3811 | 13095.2442 | 5 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 331.9146 | 9957.4384 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 164.2965 | 9857.7879 | 7 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 108.3549 | 8668.3951 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 176.0706 | 7042.8244 | 9 |
| 10 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 163.6906 | 6547.6221 | 10 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 193.2407 | 5797.2213 | 11 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 272.8160 | 5456.3201 | 12 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 114.4560 | 4578.2399 | 13 |
| 14 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 4156.0104 | 4156.0104 | 14 |
| 15 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 3772.7510 | 3772.7510 | 15 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 110.7230 | 3321.6904 | 16 |

T_stage = Top16 + Tail − O + G = 180726.1394 + 37141.9538 − 262.6906 + 18099.2857 = **235704.6883 µs**。W=217868.0932，U=217605.4026。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 108.6716 | 3260.1484 | 17 |
| 18 | prefill/Aux/UnionSparseGen | 10.0000 | 283.7643 | 2837.6431 | 18 |
| 19 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 61.7676 | 2470.7057 | 19 |
| 20 | prefill/Router/MoeGatingTopK | 40.0000 | 50.9486 | 2037.9454 | 20 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1695.7433 | 1695.7433 | 21 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 40.9226 | 1636.9055 | 22 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 35.5453 | 1421.8138 | 23 |
| 24 | prefill/PLE/_lookup_quantized | 1.0000 | 1300.6067 | 1300.6067 | 24 |
| 25 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 115.1836 | 1151.8358 | 25 |
| 26 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 105.7071 | 1057.0707 | 26 |
| 27 | prefill/Router/MatMulV3 | 40.0000 | 20.4850 | 819.4000 | 27 |
| 28 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.4613 | 818.4528 | 28 |
| 29 | draft1/HC/TextGatedResidual | 3.0000 | 272.1170 | 816.3510 | 29 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 81.4543 | 814.5432 | 30 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 394.8150 | 789.6299 | 31 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 784.3666 | 784.3666 | 32 |
| 33 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 72.5250 | 725.2500 | 33 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 70.2772 | 702.7723 | 34 |
| 35 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 14.8032 | 592.1271 | 35 |
| 36 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 57.5363 | 575.3632 | 36 |
| 37 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 18.8193 | 564.5788 | 37 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 181.2653 | 543.7960 | 38 |
| 39 | prefill/Aux/DynamicMxQuant | 20.0000 | 24.1234 | 482.4686 | 39 |
| 40 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.8226 | 472.9044 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 22.5599 | 451.1976 | 41 |
| 42 | prefill/Aux/Transpose | 91.0000 | 4.6482 | 422.9903 | 42 |
| 43 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 37.8314 | 378.3138 | 43 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.4938 | 374.8147 | 44 |
| 45 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.7900 | 351.6015 | 45 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 327.3811 | 327.3811 | 46 |
| 47 | prefill/PLE/_ple_gate_kernel | 1.0000 | 298.8757 | 298.8757 | 47 |
| 48 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 9.3578 | 280.7347 | 48 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 272.3456 | 272.3456 | 49 |
| 50 | draft1/Aux/UnionSparseGen | 1.0000 | 262.8562 | 262.8562 | 50 |
| 51 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 8.0097 | 240.2919 | 51 |
| 52 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 20.9226 | 230.1484 | 52 |
| 53 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 109.4080 | 218.8160 | 53 |
| 54 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 198.3371 | 198.3371 | 55 |
| 55 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 197.9706 | 197.9706 | 54 |
| 56 | draft1/Aux/TensorMove | 4.0000 | 45.6374 | 182.5497 | 56 |
| 57 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 174.6729 | 174.6729 | 58 |
| 58 | prefill/Router.cast/Cast | 40.0000 | 4.3621 | 174.4820 | 57 |
| 59 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 168.4737 | 168.4737 | 59 |
| 60 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 163.6906 | 163.6906 | 60 |
| 61 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 161.5810 | 161.5810 | 61 |
| 62 | prefill/Aux/SearchSorted | 2.0000 | 67.8674 | 135.7348 | 62 |
| 63 | draft1/Aux/RmsNorm | 4.0000 | 32.7062 | 130.8249 | 63 |
| 64 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 41.2276 | 123.6828 | 64 |
| 65 | draft1/Aux/Slice | 5.0000 | 23.6208 | 118.1041 | 65 |
| 66 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 115.1230 | 115.1230 | 66 |
| 67 | draft1/Aux/Add | 8.0000 | 14.2524 | 114.0188 | 67 |
| 68 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 113.7833 | 113.7833 | 68 |
| 69 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 113.0891 | 113.0891 | 69 |
| 70 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 105.4158 | 105.4158 | 70 |
| 71 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 102.9287 | 102.9287 | 71 |
| 72 | draft1/Aux/Mul | 8.0000 | 12.8110 | 102.4878 | 72 |
| 73 | prefill/Aux/TensorMove | 2.0000 | 46.9154 | 93.8308 | 73 |
| 74 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 83.4736 | 83.4736 | 74 |
| 75 | prefill/Aux/GatherV2 | 17.0000 | 4.3751 | 74.3759 | 75 |
| 76 | prefill/Aux/Cast | 46.0000 | 1.5916 | 73.2145 | 76 |
| 77 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 70.2772 | 70.2772 | 77 |
| 78 | prefill/Aux/AscendQuantV2 | 10.0000 | 6.9222 | 69.2224 | 78 |
| 79 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 20.9917 | 62.9751 | 79 |
| 80 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 61.7676 | 61.7676 | 80 |
| 81 | draft1/Aux/ConcatD | 4.0000 | 15.3490 | 61.3958 | 81 |
| 82 | prefill/Aux/ClipByValueV2 | 24.0000 | 2.4309 | 58.3427 | 82 |
| 83 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 56.8317 | 56.8317 | 83 |
| 84 | prefill/Aux/Add | 20.0000 | 2.7001 | 54.0026 | 84 |
| 85 | draft1/QSA.gate/Mul | 1.0000 | 53.4349 | 53.4349 | 85 |
| 86 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 51.1457 | 51.1457 | 86 |
| 87 | draft1/Router/MoeGatingTopK | 1.0000 | 50.7623 | 50.7623 | 87 |
| 88 | draft1/Aux/DynamicMxQuant | 2.0000 | 24.8095 | 49.6191 | 89 |
| 89 | prefill/Aux/Sub | 30.0000 | 1.6393 | 49.1778 | 88 |
| 90 | prefill/Aux/Tile | 1.0000 | 43.9233 | 43.9233 | 92 |
| 91 | prefill/Aux/FloorDiv | 19.0000 | 2.3044 | 43.7833 | 91 |
| 92 | prefill/Aux/_apply_write_kernel | 3.6813 | 11.6124 | 42.7490 | 90 |
| 93 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 40.9226 | 40.9226 | 93 |
| 94 | prefill/Aux/Fill | 25.3407 | 1.5640 | 39.6332 | 94 |
| 95 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 37.7481 | 37.7481 | 95 |
| 96 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.0615 | 36.0615 | 96 |
| 97 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.1914 | 35.1914 | 97 |
| 98 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.1386 | 35.1386 | 98 |
| 99 | prefill/Aux/Index | 9.0000 | 3.8716 | 34.8447 | 99 |
| 100 | prefill/Sampling/_post_update_kernel | 1.0000 | 33.8908 | 33.8908 | 100 |
| 101 | prefill/Aux/Range | 12.0000 | 2.4363 | 29.2354 | 101 |
| 102 | prefill/Aux/SelectV2 | 13.0000 | 1.9487 | 25.3326 | 102 |
| 103 | prefill/Aux/LogicalAnd | 15.0000 | 1.5755 | 23.6321 | 103 |
| 104 | prefill/Aux/GreaterEqual | 13.0000 | 1.7113 | 22.2463 | 104 |
| 105 | draft1/Router/MatMulV3 | 1.0000 | 20.4850 | 20.4850 | 105 |
| 106 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.4613 | 20.4613 | 106 |
| 107 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 107 |
| 108 | prefill/Aux/Less | 10.0000 | 1.9534 | 19.5344 | 108 |
| 109 | draft1/Aux/GatherV2 | 1.0000 | 17.5865 | 17.5865 | 110 |
| 110 | prefill/Aux/FloorMod | 6.0000 | 2.8517 | 17.1100 | 109 |
| 111 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 14.7676 | 14.7676 | 111 |
| 112 | prefill/Aux/Mul | 5.0000 | 2.8578 | 14.2889 | 112 |
| 113 | prefill/Aux/Greater | 7.0000 | 1.8162 | 12.7136 | 113 |
| 114 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 12.1799 | 12.1799 | 114 |
| 115 | draft1/Aux/Index | 3.0000 | 3.8870 | 11.6609 | 115 |
| 116 | prefill/Aux/ViewCopy | 4.0000 | 2.8591 | 11.4365 | 116 |
| 117 | draft1/Aux/Sub | 2.0000 | 5.0794 | 10.1587 | 117 |
| 118 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.2607 | 9.7820 | 118 |
| 119 | prefill/Aux/AxpyV2 | 3.0000 | 3.1144 | 9.3431 | 119 |
| 120 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.7900 | 8.7900 | 120 |
| 121 | draft1/Aux/Fill | 5.0000 | 1.7424 | 8.7122 | 121 |
| 122 | prefill/Aux/GatherElements | 4.0000 | 2.1024 | 8.4096 | 123 |
| 123 | prefill/Aux/Minimum | 3.0000 | 2.7821 | 8.3464 | 122 |
| 124 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 8.2297 | 8.2297 | 124 |
| 125 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.2149 | 8.2149 | 125 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3854 | 7.3854 | 126 |
| 127 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.9301 | 6.9301 | 127 |
| 128 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.4750 | 6.4750 | 128 |
| 129 | draft1/Aux/Cast | 3.0000 | 2.0947 | 6.2841 | 129 |
| 130 | prefill/Aux/MaskedFill | 2.0000 | 3.0224 | 6.0448 | 130 |
| 131 | prefill/Aux/Equal | 2.0000 | 2.3260 | 4.6521 | 131 |
| 132 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 4.4496 | 4.4496 | 132 |
| 133 | prefill/Aux/Cumsum | 2.0000 | 2.1775 | 4.3550 | 133 |
| 134 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 4.3222 | 4.3222 | 134 |
| 135 | prefill/Aux/ZerosLike | 1.6703 | 2.5049 | 4.1841 | 135 |
| 136 | draft1/Router.cast/Cast | 1.0000 | 4.1568 | 4.1568 | 136 |
| 137 | prefill/Aux/Slice | 1.0000 | 3.8520 | 3.8520 | 137 |
| 138 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.7604 | 3.7604 | 139 |
| 139 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 3.7417 | 3.7417 | 138 |
| 140 | draft1/Aux/BroadcastTo | 2.0000 | 1.8138 | 3.6276 | 140 |
| 141 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0457 | 3.0457 | 142 |
| 142 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0371 | 3.0371 | 141 |
| 143 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.7831 | 2.7831 | 143 |
| 144 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5809 | 2.5809 | 144 |
| 145 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4063 | 2.4063 | 145 |
| 146 | prefill/Aux/BroadcastTo | 1.0000 | 2.1261 | 2.1261 | 146 |
| 147 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.9756 | 1.9756 | 147 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
