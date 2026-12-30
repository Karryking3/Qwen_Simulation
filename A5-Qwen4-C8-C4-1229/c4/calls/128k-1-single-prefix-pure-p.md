# c4/128k-1-single-prefix-pure-p · P 单次 forward · 调度 chunk 含 MTP

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 0。KV 容量 8215324 token，采样峰值 1.9879%。P 命中采样 89.648%，正式全程 90.3955%。
评分窗口 total，计入 200 条。D 客户端 actual —，MTP 全程代理 —%。总窗 TPS 221189.8664。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 1.800029 | 50 | 200 | 1/1 | 1.7 | 4355.8 | — | 221189.8664 | 0 | 实测 |
| Braw | 1.8000 | 50 | 200 | 1.0000/49 | 1.5955 | 28945.6390 | — | 150655.8709 | -31.8884 | SLO |
| Bcal | 1.8000 | 50 | 200 | 1.0000/6 | 1.5955 | 2011.2478 | — | 229946.2269 | 3.9588 | unstable arrival |
| V1.5 | 1.8000 | 50 | 200 | 0.9599/0 | 1.5955 | 533.1709 | — | 235988.7422 | 6.6906 | 条件可行 |
| F0-limit | 1.8000 | 50 | 200 | 0.8022/0 | 1.5955 | 445.2081 | — | 236175.2725 | 6.7749 | 条件可行 |
| F3 | 2.2360 | 96 | 384 | 0.9955/1 | 1.5955 | 445.9542 | — | 293080.5671 | 32.5018 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 6912 | 6912 | 1 | 4 | 0.5714 | 0 |
| 6656 | 6656 | 2 | 3 | 0.4286 | 1 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 6912 / 6912 / 1</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 6999.3418 | 69993.4180 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 4670.4748 | 46704.7480 |
| 3 | prefill/Aux/Cast | 71 | 610.2491 | 43327.6880 |
| 4 | prefill/HC/TextGatedResidual | 81 | 356.5833 | 28883.2490 |
| 5 | prefill/QSA.projection/MatMulV3 | 40 | 313.0455 | 12521.8220 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 412.0124 | 12360.3710 |
| 7 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 385.8755 | 11576.2640 |
| 8 | prefill/GDN.projection/MatMulV3 | 60 | 152.1046 | 9126.2740 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 104.3111 | 8344.8910 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40 | 202.5043 | 8100.1720 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1 | 6774.7700 | 6774.7700 |
| 12 | prefill/GDN/CausalConv1d | 30 | 199.5318 | 5985.9530 |
| 13 | prefill/Router/MoeInitRoutingV3 | 40 | 132.1597 | 5286.3880 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40 | 131.2619 | 5250.4750 |
| 15 | prefill/QSA/_store_mxfp4_kv_kernel | 10 | 522.2121 | 5222.1210 |
| 16 | prefill/QSA.projection/QuantBatchMatmulV3 | 30 | 172.8259 | 5184.7760 |
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 122.4305 | 4897.2190 |
| 18 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 4611.9580 | 4611.9580 |
| 19 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 118.8745 | 3566.2340 |
| 20 | prefill/Aux/UnionSparseGen | 10 | 343.8172 | 3438.1720 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 170.1852 | 3403.7050 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 321.7048 | 3217.0480 |
| 23 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 96.7192 | 2901.5750 |
| 24 | prefill/Router/MoeGatingTopK | 40 | 64.6521 | 2586.0850 |
| 25 | prefill/Routed.activation/SwiGlu | 40 | 57.2969 | 2291.8750 |
| 26 | prefill/QSA/_compress_qsa_groups_kernel | 10 | 179.3668 | 1793.6680 |
| 27 | prefill/PLE/_ple_conv_kernel | 1 | 1631.5540 | 1631.5540 |
| 28 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 40.3458 | 1613.8340 |
| 29 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 36.1465 | 1445.8580 |
| 30 | prefill/QSA.rotation/Cast | 41 | 30.4984 | 1250.4360 |
| 31 | prefill/Router/MatMulV3 | 40 | 29.1519 | 1166.0780 |
| 32 | prefill/PLE/_lookup_quantized | 1 | 1152.4010 | 1152.4010 |
| 33 | draft1/HC/TextGatedResidual | 3 | 354.6477 | 1063.9430 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 22.4235 | 896.9410 |
| 35 | prefill/Routed.quant/DynamicMxQuant | 40 | 20.5998 | 823.9900 |
| 36 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10 | 76.1936 | 761.9360 |
| 37 | draft1/QSA.projection/MatMulV3 | 2 | 343.0340 | 686.0680 |
| 38 | prefill/PLE/MatMulV3 | 1 | 684.7110 | 684.7110 |
| 39 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 67.0605 | 670.6050 |
| 40 | prefill/Shared.quant/DynamicMxQuant | 40 | 16.3208 | 652.8300 |
| 41 | prefill/QSA.Indexer/_store_indexer_keys | 10 | 64.1085 | 641.0850 |
| 42 | prefill/QSA.projection.quant/DynamicMxQuant | 30 | 20.6350 | 619.0510 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 19.1897 | 575.6900 |
| 44 | prefill/Shared.activation/SwigluGroupQuant | 40 | 14.0445 | 561.7780 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 549.3340 | 549.3340 |
| 46 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10 | 53.8494 | 538.4940 |
| 47 | prefill/QSA.gate/Mul | 10 | 49.0883 | 490.8830 |
| 48 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 161.4803 | 484.4410 |
| 49 | prefill/Aux/Transpose | 91 | 5.2495 | 477.7010 |
| 50 | prefill/Aux/DynamicMxQuant | 18 | 26.0626 | 469.1270 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40 | 10.6430 | 425.7190 |
| 52 | prefill/Shared.gate/MatMulV3 | 40 | 10.5736 | 422.9450 |
| 53 | prefill/GDN/fused_gdn_gating_kernel | 30 | 13.8383 | 415.1490 |
| 54 | prefill/QSA.gate/Sigmoid | 10 | 39.8791 | 398.7910 |
| 55 | prefill/PLE/_ple_gate_kernel | 1 | 349.1050 | 349.1050 |
| 56 | prefill/QSA.rotation/TensorMove | 10 | 34.5132 | 345.1320 |
| 57 | draft1/Aux/UnionSparseGen | 1 | 325.4350 | 325.4350 |
| 58 | prefill/Logits/MatMulV3 | 1 | 288.0470 | 288.0470 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 118.5900 | 237.1800 |
| 60 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 229.8500 | 229.8500 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1 | 212.8130 | 212.8130 |
| 62 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 104.6640 | 209.3280 |
| 63 | prefill/GDN/_gather_ssm_states_kernel | 30 | 6.3142 | 189.4260 |
| 64 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 186.2810 | 186.2810 |
| 65 | prefill/Router.cast/Cast | 40 | 4.0383 | 161.5330 |
| 66 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 5.2352 | 157.0570 |
| 67 | prefill/Aux/SearchSorted | 1 | 152.5570 | 152.5570 |
| 68 | draft1/Aux/TensorMove | 4 | 36.8785 | 147.5140 |
| 69 | draft1/Aux/RmsNorm | 4 | 33.7455 | 134.9820 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1 | 133.2400 | 133.2400 |
| 71 | draft1/Routed.GMM2/GroupedMatmul | 1 | 133.1500 | 133.1500 |
| 72 | draft1/Aux/Add | 8 | 15.3485 | 122.7880 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 121.1180 | 121.1180 |
| 74 | prefill/Aux/precopy_mamba_align_fused_kernel | 1 | 113.4470 | 113.4470 |
| 75 | draft1/Aux/Slice | 4 | 23.3897 | 93.5590 |
| 76 | prefill/Aux/TensorMove | 2 | 38.8240 | 77.6480 |
| 77 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 25.1053 | 75.3160 |
| 78 | draft1/Aux/Mul | 8 | 9.0653 | 72.5220 |
| 79 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 71.1890 | 71.1890 |
| 80 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1 | 67.0950 | 67.0950 |
| 81 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 66.3090 | 66.3090 |
| 82 | draft1/Router/MoeGatingTopK | 1 | 65.7030 | 65.7030 |
| 83 | prefill/Aux/GatherV2 | 13 | 4.8931 | 63.6100 |
| 84 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 20.8057 | 62.4170 |
| 85 | draft1/Routed.activation/SwiGlu | 1 | 56.0970 | 56.0970 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 50.1640 | 50.1640 |
| 87 | draft1/QSA.gate/Mul | 1 | 49.9540 | 49.9540 |
| 88 | draft1/Aux/ConcatD | 4 | 12.1212 | 48.4850 |
| 89 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 47.4540 | 47.4540 |
| 90 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 44.5870 | 44.5870 |
| 91 | prefill/Aux/ClipByValueV2 | 16 | 2.7538 | 44.0610 |
| 92 | prefill/Aux/Sub | 23 | 1.8097 | 41.6230 |
| 93 | prefill/Aux/Add | 16 | 2.5444 | 40.7110 |
| 94 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 40.2470 | 40.2470 |
| 95 | draft1/Aux/DynamicMxQuant | 1 | 37.8230 | 37.8230 |
| 96 | prefill/Aux/Tile | 1 | 37.5430 | 37.5430 |
| 97 | draft1/QSA.gate/Sigmoid | 1 | 35.9150 | 35.9150 |
| 98 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 35.8090 | 35.8090 |
| 99 | draft1/QSA.rotation/TensorMove | 1 | 34.8500 | 34.8500 |
| 100 | prefill/Aux/FloorDiv | 12 | 2.8644 | 34.3730 |
| 101 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 3.0017 | 33.0190 |
| 102 | prefill/Aux/Index | 7 | 4.1099 | 28.7690 |
| 103 | draft1/Router/MatMulV3 | 1 | 28.5370 | 28.5370 |
| 104 | prefill/Aux/Fill | 17 | 1.6266 | 27.6520 |
| 105 | prefill/Aux/Range | 10 | 2.4194 | 24.1940 |
| 106 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 22.2730 | 22.2730 |
| 107 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 22.0570 | 22.0570 |
| 108 | draft1/Routed.quant/DynamicMxQuant | 1 | 20.7310 | 20.7310 |
| 109 | prefill/Aux/SelectV2 | 8 | 2.2418 | 17.9340 |
| 110 | draft1/Shared.quant/DynamicMxQuant | 1 | 16.9350 | 16.9350 |
| 111 | prefill/Aux/LogicalAnd | 10 | 1.6624 | 16.6240 |
| 112 | prefill/Aux/GreaterEqual | 9 | 1.8334 | 16.5010 |
| 113 | prefill/QSA.Indexer.quant/DynamicMxQuant | 2 | 7.8370 | 15.6740 |
| 114 | draft1/Aux/GatherV2 | 1 | 15.5940 | 15.5940 |
| 115 | draft1/Shared.activation/SwigluGroupQuant | 1 | 13.2120 | 13.2120 |
| 116 | draft1/Aux/Index | 3 | 4.3967 | 13.1900 |
| 117 | prefill/Aux/Less | 6 | 2.1287 | 12.7720 |
| 118 | prefill/Aux/Mul | 4 | 2.9958 | 11.9830 |
| 119 | prefill/Aux/FloorMod | 3 | 3.7120 | 11.1360 |
| 120 | draft1/Shared.gate/MatMulV3 | 1 | 10.8160 | 10.8160 |
| 121 | prefill/Aux/Greater | 6 | 1.7988 | 10.7930 |
| 122 | draft1/Aux/Sub | 2 | 5.0715 | 10.1430 |
| 123 | draft1/Router.prequant/DynamicMxQuant | 1 | 9.8930 | 9.8930 |
| 124 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 8.8530 | 8.8530 |
| 125 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 8.7540 | 8.7540 |
| 126 | prefill/Aux/GatherElements | 4 | 2.1627 | 8.6510 |
| 127 | prefill/Sampling/_categorical_sample_kernel | 1 | 8.4900 | 8.4900 |
| 128 | draft1/Aux/Fill | 5 | 1.6046 | 8.0230 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 7.8630 | 7.8630 |
| 130 | prefill/Aux/_token_request_mapping_kernel | 2 | 3.5550 | 7.1100 |
| 131 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.0450 | 7.0450 |
| 132 | draft1/Aux/Cast | 3 | 2.2317 | 6.6950 |
| 133 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 6.5730 | 6.5730 |
| 134 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 6.5260 | 6.5260 |
| 135 | prefill/Aux/ViewCopy | 2 | 3.2445 | 6.4890 |
| 136 | prefill/Aux/Minimum | 2 | 3.2090 | 6.4180 |
| 137 | prefill/Aux/AxpyV2 | 2 | 3.1645 | 6.3290 |
| 138 | draft1/Aux/BroadcastTo | 3 | 1.9117 | 5.7350 |
| 139 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1 | 5.5540 | 5.5540 |
| 140 | draft1/Router.cast/Cast | 1 | 4.7350 | 4.7350 |
| 141 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 4.2500 | 4.2500 |
| 142 | prefill/Aux/Slice | 1 | 3.8640 | 3.8640 |
| 143 | draft1/Aux/postprocess_mamba_fused_kernel | 1 | 3.6740 | 3.6740 |
| 144 | prefill/Aux/MaskedFill | 1 | 3.5360 | 3.5360 |
| 145 | draft1/Aux/IndexPutV2 | 1 | 3.4070 | 3.4070 |
| 146 | prefill/Sampling/_post_update_kernel | 1 | 3.3630 | 3.3630 |
| 147 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.0480 | 3.0480 |
| 148 | prefill/Aux/Equal | 1 | 2.7840 | 2.7840 |
| 149 | prefill/Aux/_apply_write_kernel | 1 | 2.6990 | 2.6990 |
| 150 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.5650 | 2.5650 |
| 151 | prefill/Aux/BroadcastTo | 1 | 2.4710 | 2.4710 |
| 152 | prefill/Aux/ZerosLike | 1 | 2.4580 | 2.4580 |
| 153 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.2820 | 2.2820 |
| 154 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.1360 | 2.1360 |
| 155 | prefill/Aux/Cumsum | 1 | 2.1300 | 2.1300 |
| 156 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 1.6390 | 1.6390 |

</details>

<details><summary>代表步 1 · T / T2 / 活跃 6656 / 6656 / 2</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 6830.3511 | 68303.5110 |
| 2 | prefill/Aux/Cast | 72 | 628.1980 | 45230.2540 |
| 3 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 4415.6988 | 44156.9880 |
| 4 | prefill/HC/TextGatedResidual | 81 | 354.2774 | 28696.4730 |
| 5 | prefill/QSA.projection/MatMulV3 | 40 | 302.5448 | 12101.7910 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 396.2818 | 11888.4550 |
| 7 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 375.4001 | 11262.0020 |
| 8 | prefill/GDN.projection/MatMulV3 | 60 | 146.3586 | 8781.5150 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 100.4767 | 8038.1370 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40 | 198.4560 | 7938.2400 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1 | 6634.8940 | 6634.8940 |
| 12 | prefill/GDN/CausalConv1d | 30 | 192.5779 | 5777.3360 |
| 13 | prefill/Router/MoeInitRoutingV3 | 40 | 127.8810 | 5115.2390 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40 | 127.3534 | 5094.1360 |
| 15 | prefill/QSA/_store_mxfp4_kv_kernel | 10 | 501.6325 | 5016.3250 |
| 16 | prefill/QSA.projection/QuantBatchMatmulV3 | 30 | 163.6713 | 4910.1380 |
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 117.4402 | 4697.6100 |
| 18 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 4347.4860 | 4347.4860 |
| 19 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 114.4221 | 3432.6630 |
| 20 | prefill/Aux/UnionSparseGen | 10 | 325.6568 | 3256.5680 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 162.4929 | 3249.8570 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 310.5309 | 3105.3090 |
| 23 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 93.1176 | 2793.5270 |
| 24 | prefill/Router/MoeGatingTopK | 40 | 62.5647 | 2502.5880 |
| 25 | prefill/Routed.activation/SwiGlu | 40 | 54.6650 | 2186.6010 |
| 26 | prefill/QSA/_compress_qsa_groups_kernel | 10 | 170.4981 | 1704.9810 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 38.6850 | 1547.3990 |
| 28 | prefill/PLE/_ple_conv_kernel | 1 | 1505.3710 | 1505.3710 |
| 29 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 34.8982 | 1395.9260 |
| 30 | prefill/Router/MatMulV3 | 40 | 28.6007 | 1144.0280 |
| 31 | prefill/QSA.rotation/Cast | 40 | 27.8608 | 1114.4300 |
| 32 | prefill/PLE/_lookup_quantized | 1 | 1108.7330 | 1108.7330 |
| 33 | draft1/HC/TextGatedResidual | 3 | 352.6887 | 1058.0660 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 21.3307 | 853.2280 |
| 35 | prefill/Routed.quant/DynamicMxQuant | 40 | 20.1411 | 805.6430 |
| 36 | prefill/QSA.Indexer/_store_indexer_keys | 10 | 72.1748 | 721.7480 |
| 37 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10 | 69.0212 | 690.2120 |
| 38 | draft1/QSA.projection/MatMulV3 | 2 | 328.8560 | 657.7120 |
| 39 | prefill/PLE/MatMulV3 | 1 | 652.7490 | 652.7490 |
| 40 | prefill/Shared.quant/DynamicMxQuant | 40 | 15.9260 | 637.0390 |
| 41 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 63.0414 | 630.4140 |
| 42 | prefill/QSA.projection.quant/DynamicMxQuant | 30 | 19.9956 | 599.8680 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 19.0256 | 570.7680 |
| 44 | prefill/Shared.activation/SwigluGroupQuant | 40 | 13.8397 | 553.5880 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 529.3010 | 529.3010 |
| 46 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10 | 51.7608 | 517.6080 |
| 47 | prefill/Aux/DynamicMxQuant | 20 | 24.2782 | 485.5650 |
| 48 | prefill/Aux/Transpose | 91 | 5.2817 | 480.6310 |
| 49 | prefill/QSA.gate/Mul | 10 | 47.4391 | 474.3910 |
| 50 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 153.1367 | 459.4100 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40 | 10.3444 | 413.7750 |
| 52 | prefill/GDN/fused_gdn_gating_kernel | 30 | 13.6602 | 409.8050 |
| 53 | prefill/Shared.gate/MatMulV3 | 40 | 10.0077 | 400.3080 |
| 54 | prefill/QSA.gate/Sigmoid | 10 | 39.3113 | 393.1130 |
| 55 | prefill/PLE/_ple_gate_kernel | 1 | 336.5960 | 336.5960 |
| 56 | prefill/QSA.rotation/TensorMove | 10 | 33.0611 | 330.6110 |
| 57 | draft1/Aux/UnionSparseGen | 1 | 304.0730 | 304.0730 |
| 58 | prefill/Logits/MatMulV3 | 1 | 288.9680 | 288.9680 |
| 59 | prefill/GDN/_gather_ssm_states_kernel | 30 | 9.1903 | 275.7100 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 7.9134 | 237.4010 |
| 61 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 114.0400 | 228.0800 |
| 62 | draft1/Routed.GMM1/GroupedMatmul | 1 | 207.1600 | 207.1600 |
| 63 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 101.7615 | 203.5230 |
| 64 | prefill/Aux/precopy_mamba_align_fused_kernel | 1 | 196.1920 | 196.1920 |
| 65 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 181.2400 | 181.2400 |
| 66 | prefill/Router.cast/Cast | 40 | 4.1116 | 164.4630 |
| 67 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 158.0850 | 158.0850 |
| 68 | draft1/Aux/TensorMove | 4 | 35.2365 | 140.9460 |
| 69 | draft1/Aux/RmsNorm | 4 | 33.2268 | 132.9070 |
| 70 | draft1/Routed.GMM2/GroupedMatmul | 1 | 126.9410 | 126.9410 |
| 71 | draft1/Router/MoeInitRoutingV3 | 1 | 126.5640 | 126.5640 |
| 72 | draft1/Aux/Add | 8 | 14.9975 | 119.9800 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 117.3380 | 117.3380 |
| 74 | draft1/Aux/Slice | 4 | 23.1500 | 92.6000 |
| 75 | prefill/Aux/SearchSorted | 1 | 90.1450 | 90.1450 |
| 76 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 25.4297 | 76.2890 |
| 77 | draft1/Aux/Mul | 8 | 9.4099 | 75.2790 |
| 78 | prefill/Aux/TensorMove | 2 | 36.6585 | 73.3170 |
| 79 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 68.6950 | 68.6950 |
| 80 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1 | 67.7050 | 67.7050 |
| 81 | draft1/Router/MoeGatingTopK | 1 | 62.8070 | 62.8070 |
| 82 | prefill/Aux/GatherV2 | 13 | 4.7708 | 62.0210 |
| 83 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 61.8720 | 61.8720 |
| 84 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 20.3900 | 61.1700 |
| 85 | draft1/Routed.activation/SwiGlu | 1 | 54.1480 | 54.1480 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 47.1790 | 47.1790 |
| 87 | prefill/Aux/Add | 16 | 2.8985 | 46.3760 |
| 88 | draft1/Aux/ConcatD | 4 | 11.5708 | 46.2830 |
| 89 | draft1/QSA.gate/Mul | 1 | 46.0840 | 46.0840 |
| 90 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 45.6630 | 45.6630 |
| 91 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 45.4180 | 45.4180 |
| 92 | prefill/Aux/ClipByValueV2 | 16 | 2.6827 | 42.9230 |
| 93 | prefill/Aux/Sub | 23 | 1.7740 | 40.8010 |
| 94 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 38.8940 | 38.8940 |
| 95 | draft1/Aux/DynamicMxQuant | 1 | 37.7020 | 37.7020 |
| 96 | prefill/Aux/Tile | 1 | 37.5660 | 37.5660 |
| 97 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 34.3200 | 34.3200 |
| 98 | draft1/QSA.rotation/TensorMove | 1 | 33.6230 | 33.6230 |
| 99 | draft1/QSA.gate/Sigmoid | 1 | 33.5970 | 33.5970 |
| 100 | prefill/Aux/FloorDiv | 12 | 2.7341 | 32.8090 |
| 101 | prefill/Aux/Fill | 19 | 1.6922 | 32.1510 |
| 102 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 2.8045 | 30.8500 |
| 103 | prefill/Aux/Index | 7 | 4.3303 | 30.3120 |
| 104 | draft1/Router/MatMulV3 | 1 | 29.0380 | 29.0380 |
| 105 | prefill/Aux/Range | 10 | 2.3414 | 23.4140 |
| 106 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 21.1680 | 21.1680 |
| 107 | draft1/Routed.quant/DynamicMxQuant | 1 | 20.9730 | 20.9730 |
| 108 | draft1/Shared.quant/DynamicMxQuant | 1 | 17.6010 | 17.6010 |
| 109 | prefill/Aux/SelectV2 | 8 | 2.1356 | 17.0850 |
| 110 | prefill/Aux/_apply_write_kernel | 5 | 3.3906 | 16.9530 |
| 111 | prefill/Aux/LogicalAnd | 10 | 1.6554 | 16.5540 |
| 112 | prefill/Aux/GreaterEqual | 9 | 1.7888 | 16.0990 |
| 113 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 15.2150 | 15.2150 |
| 114 | draft1/Aux/GatherV2 | 1 | 15.1920 | 15.1920 |
| 115 | draft1/Shared.activation/SwigluGroupQuant | 1 | 14.2450 | 14.2450 |
| 116 | draft1/Aux/Index | 3 | 4.2687 | 12.8060 |
| 117 | prefill/Aux/Less | 6 | 2.1283 | 12.7700 |
| 118 | prefill/Aux/Mul | 4 | 3.0810 | 12.3240 |
| 119 | prefill/Aux/FloorMod | 3 | 3.9677 | 11.9030 |
| 120 | draft1/Router.prequant/DynamicMxQuant | 1 | 10.6500 | 10.6500 |
| 121 | prefill/Aux/Greater | 6 | 1.7723 | 10.6340 |
| 122 | draft1/Aux/Sub | 2 | 5.2790 | 10.5580 |
| 123 | draft1/Shared.gate/MatMulV3 | 1 | 9.4800 | 9.4800 |
| 124 | prefill/Aux/GatherElements | 4 | 2.3433 | 9.3730 |
| 125 | draft1/Aux/Fill | 5 | 1.8170 | 9.0850 |
| 126 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 8.8210 | 8.8210 |
| 127 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 8.2720 | 8.2720 |
| 128 | prefill/Aux/_token_request_mapping_kernel | 2 | 3.9705 | 7.9410 |
| 129 | prefill/Sampling/_categorical_sample_kernel | 1 | 7.9340 | 7.9340 |
| 130 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 7.5390 | 7.5390 |
| 131 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 6.9930 | 6.9930 |
| 132 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 6.8240 | 6.8240 |
| 133 | draft1/Aux/Cast | 3 | 2.2413 | 6.7240 |
| 134 | prefill/Aux/ViewCopy | 2 | 3.2665 | 6.5330 |
| 135 | prefill/Aux/AxpyV2 | 2 | 3.0955 | 6.1910 |
| 136 | prefill/Aux/Minimum | 2 | 3.0780 | 6.1560 |
| 137 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1 | 4.9600 | 4.9600 |
| 138 | prefill/Sampling/_post_update_kernel | 1 | 4.3360 | 4.3360 |
| 139 | draft1/Router.cast/Cast | 1 | 4.2570 | 4.2570 |
| 140 | prefill/Aux/ZerosLike | 2 | 2.1215 | 4.2430 |
| 141 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 4.2290 | 4.2290 |
| 142 | draft1/Aux/postprocess_mamba_fused_kernel | 1 | 4.1870 | 4.1870 |
| 143 | draft1/Aux/BroadcastTo | 2 | 2.0640 | 4.1280 |
| 144 | prefill/Aux/Slice | 1 | 3.6820 | 3.6820 |
| 145 | prefill/Aux/MaskedFill | 1 | 3.5360 | 3.5360 |
| 146 | draft1/Aux/IndexPutV2 | 1 | 3.3360 | 3.3360 |
| 147 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 3.1220 | 3.1220 |
| 148 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.0280 | 3.0280 |
| 149 | prefill/Aux/Equal | 1 | 2.8540 | 2.8540 |
| 150 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.6620 | 2.6620 |
| 151 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.4850 | 2.4850 |
| 152 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.4570 | 2.4570 |
| 153 | prefill/Aux/Cumsum | 1 | 2.4340 | 2.4340 |
| 154 | prefill/Aux/BroadcastTo | 1 | 2.2350 | 2.2350 |
| 155 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 2.0940 | 2.0940 |

</details>

### observed · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 6921.9314 | 69219.3137 | 新 |
| 2 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 4561.6381 | 45616.3814 | 新 |
| 3 | prefill/Aux/Cast | 71.5714 | 618.3908 | 44259.1157 | 新 |
| 4 | prefill/HC/TextGatedResidual | 81.0000 | 355.5986 | 28803.4887 | 新 |
| 5 | prefill/QSA.projection/MatMulV3 | 40.0000 | 308.5312 | 12341.2481 | 新 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 405.2170 | 12156.5093 | 新 |
| 7 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 381.3745 | 11441.2336 | 新 |
| 8 | prefill/GDN.projection/MatMulV3 | 60.0000 | 149.6359 | 8978.1520 | 新 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 102.4932 | 8199.4571 | 新 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 200.6832 | 8027.3261 | 新 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 6688.3737 | 6688.3737 | 新 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 196.5701 | 5897.1033 | 新 |
| 13 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 130.4584 | 5218.3350 | 新 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 129.6239 | 5184.9551 | 新 |
| 15 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 513.3047 | 5133.0469 | 新 |
| 16 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 170.5803 | 5117.4096 | 新 |

T_stage = Top16 + Tail − O + G = 282281.4494 + 59102.3387 − 50943.1530 + 13356.1203 = **303796.7554 µs**。W=341383.7881，U=290440.6351。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 120.5744 | 4822.9776 | 新 |
| 18 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 4500.1001 | 4500.1001 | 新 |
| 19 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 116.9354 | 3508.0626 | 新 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 336.2514 | 3362.5143 | 新 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 166.5662 | 3331.3236 | 新 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 316.5202 | 3165.2019 | 新 |
| 23 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 95.1879 | 2855.6363 | 新 |
| 24 | prefill/Router/MoeGatingTopK | 40.0000 | 63.8339 | 2553.3544 | 新 |
| 25 | prefill/Routed.activation/SwiGlu | 40.0000 | 56.1340 | 2245.3607 | 新 |
| 26 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 175.2159 | 1752.1590 | 新 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 39.6938 | 1587.7523 | 新 |
| 28 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1587.3884 | 1587.3884 | 新 |
| 29 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 35.5908 | 1423.6320 | 新 |
| 30 | prefill/Router/MatMulV3 | 40.0000 | 28.8938 | 1155.7520 | 新 |
| 31 | prefill/QSA.rotation/Cast | 40.4286 | 28.2176 | 1140.7960 | 新 |
| 32 | prefill/PLE/_lookup_quantized | 1.0000 | 1137.9567 | 1137.9567 | 新 |
| 33 | draft1/HC/TextGatedResidual | 3.0000 | 353.9925 | 1061.9776 | 新 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 21.9979 | 879.9180 | 新 |
| 35 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 20.3537 | 814.1491 | 新 |
| 36 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 70.4132 | 704.1316 | 新 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 337.0571 | 674.1141 | 新 |
| 38 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 67.2306 | 672.3063 | 新 |
| 39 | prefill/PLE/MatMulV3 | 1.0000 | 670.8354 | 670.8354 | 新 |
| 40 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 65.3773 | 653.7729 | 新 |
| 41 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 16.1360 | 645.4411 | 新 |
| 42 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 20.3815 | 611.4449 | 新 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1289 | 573.8677 | 新 |
| 44 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 13.9807 | 559.2291 | 新 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 540.9670 | 540.9670 | 新 |
| 46 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 53.1597 | 531.5974 | 新 |
| 47 | prefill/QSA.gate/Mul | 10.0000 | 48.2569 | 482.5693 | 新 |
| 48 | prefill/Aux/Transpose | 91.0000 | 5.2766 | 480.1730 | 新 |
| 49 | prefill/Aux/DynamicMxQuant | 19.2857 | 24.8733 | 479.6984 | 新 |
| 50 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 157.8069 | 473.4207 | 新 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 10.5090 | 420.3587 | 新 |
| 52 | prefill/Shared.gate/MatMulV3 | 40.0000 | 10.3344 | 413.3750 | 新 |
| 53 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 13.7636 | 412.9071 | 新 |
| 54 | prefill/QSA.gate/Sigmoid | 10.0000 | 39.4200 | 394.2004 | 新 |
| 55 | prefill/PLE/_ple_gate_kernel | 1.0000 | 344.0781 | 344.0781 | 新 |
| 56 | prefill/QSA.rotation/TensorMove | 10.0000 | 33.7318 | 337.3176 | 新 |
| 57 | draft1/Aux/UnionSparseGen | 1.0000 | 316.5729 | 316.5729 | 新 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 287.7377 | 287.7377 | 新 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 116.5134 | 233.0267 | 新 |
| 60 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 7.5209 | 225.6271 | 新 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 209.0109 | 209.0109 | 新 |
| 62 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 103.3435 | 206.6870 | 新 |
| 63 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 6.4040 | 192.1186 | 新 |
| 64 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 184.2939 | 184.2939 | 新 |
| 65 | prefill/Router.cast/Cast | 40.0000 | 4.1612 | 166.4491 | 新 |
| 66 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 163.0904 | 163.0904 | 新 |
| 67 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 149.3549 | 149.3549 | 新 |
| 68 | draft1/Aux/TensorMove | 4.0000 | 36.2444 | 144.9774 | 新 |
| 69 | draft1/Aux/RmsNorm | 4.0000 | 33.3648 | 133.4593 | 新 |
| 70 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 130.7241 | 130.7241 | 新 |
| 71 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 129.5351 | 129.5351 | 新 |
| 72 | draft1/Aux/Add | 8.0000 | 15.2404 | 121.9233 | 新 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 119.4641 | 119.4641 | 新 |
| 74 | draft1/Aux/Slice | 4.0000 | 23.1566 | 92.6266 | 新 |
| 75 | prefill/Aux/SearchSorted | 1.0000 | 78.5613 | 78.5613 | 新 |
| 76 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 25.0815 | 75.2446 | 新 |
| 77 | prefill/Aux/TensorMove | 2.0000 | 37.3270 | 74.6540 | 新 |
| 78 | draft1/Aux/Mul | 8.0000 | 9.2140 | 73.7121 | 新 |
| 79 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 69.6591 | 69.6591 | 新 |
| 80 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 68.4499 | 68.4499 | 新 |
| 81 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 64.6337 | 64.6337 | 新 |
| 82 | draft1/Router/MoeGatingTopK | 1.0000 | 63.9340 | 63.9340 | 新 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.7541 | 61.8030 | 新 |
| 84 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 20.2618 | 60.7854 | 新 |
| 85 | draft1/Routed.activation/SwiGlu | 1.0000 | 55.0621 | 55.0621 | 新 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 49.2694 | 49.2694 | 新 |
| 87 | draft1/QSA.gate/Mul | 1.0000 | 48.4066 | 48.4066 | 新 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 46.6249 | 46.6249 | 新 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 45.5099 | 45.5099 | 新 |
| 90 | draft1/Aux/ConcatD | 4.0000 | 11.3453 | 45.3811 | 新 |
| 91 | prefill/Aux/Add | 16.0000 | 2.7534 | 44.0551 | 新 |
| 92 | prefill/Aux/ClipByValueV2 | 16.0000 | 2.7367 | 43.7873 | 新 |
| 93 | prefill/Aux/Sub | 23.0000 | 1.7783 | 40.9019 | 新 |
| 94 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 39.7976 | 39.7976 | 新 |
| 95 | draft1/Aux/DynamicMxQuant | 1.0000 | 38.7304 | 38.7304 | 新 |
| 96 | prefill/Aux/Tile | 1.0000 | 37.8166 | 37.8166 | 新 |
| 97 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 35.5317 | 35.5317 | 新 |
| 98 | draft1/QSA.gate/Sigmoid | 1.0000 | 34.9401 | 34.9401 | 新 |
| 99 | draft1/QSA.rotation/TensorMove | 1.0000 | 34.1400 | 34.1400 | 新 |
| 100 | prefill/Aux/FloorDiv | 12.0000 | 2.6979 | 32.3749 | 新 |
| 101 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 2.8313 | 31.1443 | 新 |
| 102 | prefill/Aux/Fill | 17.8571 | 1.6670 | 29.7679 | 新 |
| 103 | prefill/Aux/Index | 7.0000 | 4.1880 | 29.3163 | 新 |
| 104 | draft1/Router/MatMulV3 | 1.0000 | 28.9080 | 28.9080 | 新 |
| 105 | prefill/Aux/Range | 10.0000 | 2.4092 | 24.0921 | 新 |
| 106 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 21.7053 | 21.7053 | 新 |
| 107 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 21.0160 | 21.0160 | 新 |
| 108 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 18.9789 | 18.9789 | 新 |
| 109 | prefill/Aux/SelectV2 | 8.0000 | 2.2402 | 17.9217 | 新 |
| 110 | prefill/Aux/GreaterEqual | 9.0000 | 1.8290 | 16.4610 | 新 |
| 111 | prefill/Aux/LogicalAnd | 10.0000 | 1.6435 | 16.4354 | 新 |
| 112 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 16.3229 | 16.3229 | 新 |
| 113 | draft1/Aux/GatherV2 | 1.0000 | 15.4477 | 15.4477 | 新 |
| 114 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 14.1466 | 14.1466 | 新 |
| 115 | draft1/Aux/Index | 3.0000 | 4.3201 | 12.9603 | 新 |
| 116 | prefill/Aux/Less | 6.0000 | 2.1230 | 12.7377 | 新 |
| 117 | prefill/Aux/Mul | 4.0000 | 3.0847 | 12.3387 | 新 |
| 118 | prefill/Aux/FloorMod | 3.0000 | 3.8754 | 11.6263 | 新 |
| 119 | prefill/Aux/Greater | 6.0000 | 1.8245 | 10.9470 | 新 |
| 120 | draft1/Aux/Sub | 2.0000 | 5.2569 | 10.5139 | 新 |
| 121 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 10.2340 | 10.2340 | 新 |
| 122 | draft1/Shared.gate/MatMulV3 | 1.0000 | 10.1946 | 10.1946 | 新 |
| 123 | prefill/Aux/_apply_write_kernel | 2.7143 | 3.3132 | 8.9930 | 新 |
| 124 | prefill/Aux/GatherElements | 4.0000 | 2.2477 | 8.9907 | 新 |
| 125 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.6573 | 8.6573 | 新 |
| 126 | draft1/Aux/Fill | 5.0000 | 1.7156 | 8.5779 | 新 |
| 127 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.2261 | 8.2261 | 新 |
| 128 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 8.0684 | 8.0684 | 新 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.8801 | 7.8801 | 新 |
| 130 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.6646 | 7.3291 | 新 |
| 131 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.1513 | 7.1513 | 新 |
| 132 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 7.0600 | 7.0600 | 新 |
| 133 | prefill/Aux/ViewCopy | 2.0000 | 3.2977 | 6.5954 | 新 |
| 134 | draft1/Aux/Cast | 3.0000 | 2.1623 | 6.4869 | 新 |
| 135 | prefill/Aux/Minimum | 2.0000 | 3.1646 | 6.3291 | 新 |
| 136 | prefill/Aux/AxpyV2 | 2.0000 | 3.1201 | 6.2401 | 新 |
| 137 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.6786 | 5.6786 | 新 |
| 138 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 5.3271 | 5.3271 | 新 |
| 139 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.7143 | 7.4458 | 5.3184 | 新 |
| 140 | draft1/Aux/BroadcastTo | 2.5714 | 1.9086 | 4.9077 | 新 |
| 141 | draft1/Router.cast/Cast | 1.0000 | 4.2474 | 4.2474 | 新 |
| 142 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 3.9673 | 3.9673 | 新 |
| 143 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.8870 | 3.8870 | 新 |
| 144 | prefill/Aux/Slice | 1.0000 | 3.6864 | 3.6864 | 新 |
| 145 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.6613 | 3.6613 | 新 |
| 146 | prefill/Aux/MaskedFill | 1.0000 | 3.4024 | 3.4024 | 新 |
| 147 | draft1/Aux/IndexPutV2 | 1.0000 | 3.3477 | 3.3477 | 新 |
| 148 | prefill/Aux/ZerosLike | 1.4286 | 2.2609 | 3.2299 | 新 |
| 149 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1059 | 3.1059 | 新 |
| 150 | prefill/Aux/Equal | 1.0000 | 2.8660 | 2.8660 | 新 |
| 151 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5994 | 2.5994 | 新 |
| 152 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.3893 | 2.3893 | 新 |
| 153 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.3713 | 2.3713 | 新 |
| 154 | prefill/Aux/BroadcastTo | 1.0000 | 2.2746 | 2.2746 | 新 |
| 155 | prefill/Aux/Cumsum | 1.0000 | 2.1524 | 2.1524 | 新 |
| 156 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.8521 | 1.8521 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 120.5182 | 4820.7266 | 17 |
| 18 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 4499.6061 | 4499.6061 | 18 |
| 19 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 117.0015 | 3510.0445 | 19 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 336.5829 | 3365.8290 | 20 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 166.6192 | 3332.3837 | 21 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 316.5767 | 3165.7672 | 22 |
| 23 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 95.1215 | 2853.6445 | 23 |
| 24 | prefill/Router/MoeGatingTopK | 40.0000 | 63.8172 | 2552.6887 | 24 |
| 25 | prefill/Routed.activation/SwiGlu | 40.0000 | 56.1467 | 2245.8689 | 25 |
| 26 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 175.4528 | 1754.5278 | 26 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 39.6650 | 1586.6014 | 27 |
| 28 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1578.9674 | 1578.9674 | 28 |
| 29 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 35.6067 | 1424.2669 | 29 |
| 30 | prefill/QSA.rotation/Cast | 40.4286 | 29.1146 | 1177.0619 | 31 |
| 31 | prefill/Router/MatMulV3 | 40.0000 | 28.9477 | 1157.9089 | 30 |
| 32 | prefill/PLE/_lookup_quantized | 1.0000 | 1137.1889 | 1137.1889 | 32 |
| 33 | draft1/HC/TextGatedResidual | 3.0000 | 353.7083 | 1061.1249 | 33 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 21.9822 | 879.2877 | 34 |
| 35 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 20.3927 | 815.7065 | 35 |
| 36 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 71.2941 | 712.9411 | 36 |
| 37 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 67.7497 | 677.4966 | 38 |
| 38 | draft1/QSA.projection/MatMulV3 | 2.0000 | 337.0615 | 674.1231 | 37 |
| 39 | prefill/PLE/MatMulV3 | 1.0000 | 671.0748 | 671.0748 | 39 |
| 40 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 65.3885 | 653.8849 | 40 |
| 41 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 16.1167 | 644.6671 | 41 |
| 42 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 20.3702 | 611.1046 | 42 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1360 | 574.0809 | 43 |
| 44 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 13.9804 | 559.2176 | 44 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 541.0406 | 541.0406 | 45 |
| 46 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 52.8327 | 528.3270 | 46 |
| 47 | prefill/Aux/DynamicMxQuant | 19.2857 | 25.0584 | 483.2694 | 49 |
| 48 | prefill/QSA.gate/Mul | 10.0000 | 48.2633 | 482.6326 | 47 |
| 49 | prefill/Aux/Transpose | 91.0000 | 5.2704 | 479.6071 | 48 |
| 50 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 157.7576 | 473.2729 | 50 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 10.5398 | 421.5934 | 51 |
| 52 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 13.7785 | 413.3554 | 53 |
| 53 | prefill/Shared.gate/MatMulV3 | 40.0000 | 10.3133 | 412.5317 | 52 |
| 54 | prefill/QSA.gate/Sigmoid | 10.0000 | 39.4230 | 394.2304 | 54 |
| 55 | prefill/PLE/_ple_gate_kernel | 1.0000 | 344.5622 | 344.5622 | 55 |
| 56 | prefill/QSA.rotation/TensorMove | 10.0000 | 33.7366 | 337.3659 | 56 |
| 57 | draft1/Aux/UnionSparseGen | 1.0000 | 316.0363 | 316.0363 | 57 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 286.9319 | 286.9319 | 58 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 116.4947 | 232.9894 | 59 |
| 60 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 7.5487 | 226.4620 | 60 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 209.1586 | 209.1586 | 61 |
| 62 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 103.2163 | 206.4326 | 62 |
| 63 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 6.4152 | 192.4556 | 63 |
| 64 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 183.9695 | 183.9695 | 64 |
| 65 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 174.7271 | 174.7271 | 66 |
| 66 | prefill/Router.cast/Cast | 40.0000 | 4.0901 | 163.6022 | 65 |
| 67 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 149.5714 | 149.5714 | 67 |
| 68 | draft1/Aux/TensorMove | 4.0000 | 36.1511 | 144.6045 | 68 |
| 69 | draft1/Aux/RmsNorm | 4.0000 | 33.3186 | 133.2744 | 69 |
| 70 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 130.5941 | 130.5941 | 70 |
| 71 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 128.8291 | 128.8291 | 71 |
| 72 | draft1/Aux/Add | 8.0000 | 15.2281 | 121.8247 | 72 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 119.0923 | 119.0923 | 73 |
| 74 | draft1/Aux/Slice | 4.0000 | 23.1910 | 92.7641 | 74 |
| 75 | prefill/Aux/SearchSorted | 1.0000 | 91.7774 | 91.7774 | 75 |
| 76 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 25.1694 | 75.5081 | 76 |
| 77 | prefill/Aux/TensorMove | 2.0000 | 37.4398 | 74.8796 | 77 |
| 78 | draft1/Aux/Mul | 8.0000 | 9.1898 | 73.5188 | 78 |
| 79 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 69.7768 | 69.7768 | 79 |
| 80 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 68.0141 | 68.0141 | 80 |
| 81 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 64.5626 | 64.5626 | 81 |
| 82 | draft1/Router/MoeGatingTopK | 1.0000 | 64.3151 | 64.3151 | 82 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.7908 | 62.2809 | 83 |
| 84 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 20.2558 | 60.7674 | 84 |
| 85 | draft1/Routed.activation/SwiGlu | 1.0000 | 55.6014 | 55.6014 | 85 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 49.2589 | 49.2589 | 86 |
| 87 | draft1/QSA.gate/Mul | 1.0000 | 48.3136 | 48.3136 | 87 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 46.6712 | 46.6712 | 88 |
| 89 | draft1/Aux/ConcatD | 4.0000 | 11.6616 | 46.6464 | 90 |
| 90 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 45.7529 | 45.7529 | 89 |
| 91 | prefill/Aux/ClipByValueV2 | 16.0000 | 2.7464 | 43.9419 | 92 |
| 92 | prefill/Aux/Add | 16.0000 | 2.7044 | 43.2710 | 91 |
| 93 | prefill/Aux/Sub | 23.0000 | 1.7856 | 41.0687 | 93 |
| 94 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 39.6938 | 39.6938 | 94 |
| 95 | draft1/Aux/DynamicMxQuant | 1.0000 | 38.6876 | 38.6876 | 95 |
| 96 | prefill/Aux/Tile | 1.0000 | 37.3867 | 37.3867 | 96 |
| 97 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 35.5963 | 35.5963 | 97 |
| 98 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.0395 | 35.0395 | 98 |
| 99 | draft1/QSA.rotation/TensorMove | 1.0000 | 34.2800 | 34.2800 | 99 |
| 100 | prefill/Aux/FloorDiv | 12.0000 | 2.7525 | 33.0301 | 100 |
| 101 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 2.8525 | 31.3774 | 101 |
| 102 | prefill/Aux/Fill | 17.8571 | 1.6647 | 29.7274 | 102 |
| 103 | prefill/Aux/Index | 7.0000 | 4.1705 | 29.1936 | 103 |
| 104 | draft1/Router/MatMulV3 | 1.0000 | 28.8664 | 28.8664 | 104 |
| 105 | prefill/Aux/Range | 10.0000 | 2.4354 | 24.3540 | 105 |
| 106 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 21.6904 | 21.6904 | 106 |
| 107 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 20.9924 | 20.9924 | 107 |
| 108 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 18.8952 | 18.8952 | 108 |
| 109 | prefill/Aux/SelectV2 | 8.0000 | 2.2152 | 17.7216 | 109 |
| 110 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 16.5199 | 16.5199 | 112 |
| 111 | prefill/Aux/LogicalAnd | 10.0000 | 1.6439 | 16.4393 | 111 |
| 112 | prefill/Aux/GreaterEqual | 9.0000 | 1.8263 | 16.4370 | 110 |
| 113 | draft1/Aux/GatherV2 | 1.0000 | 15.4312 | 15.4312 | 113 |
| 114 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 14.1736 | 14.1736 | 114 |
| 115 | draft1/Aux/Index | 3.0000 | 4.3903 | 13.1709 | 115 |
| 116 | prefill/Aux/Less | 6.0000 | 2.1305 | 12.7828 | 116 |
| 117 | prefill/Aux/Mul | 4.0000 | 3.0530 | 12.2119 | 117 |
| 118 | prefill/Aux/FloorMod | 3.0000 | 3.8712 | 11.6137 | 118 |
| 119 | prefill/Aux/Greater | 6.0000 | 1.8164 | 10.8986 | 119 |
| 120 | draft1/Aux/Sub | 2.0000 | 5.2995 | 10.5990 | 120 |
| 121 | draft1/Shared.gate/MatMulV3 | 1.0000 | 10.2866 | 10.2866 | 122 |
| 122 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 10.1017 | 10.1017 | 121 |
| 123 | prefill/Aux/_apply_write_kernel | 2.7143 | 3.3332 | 9.0472 | 123 |
| 124 | prefill/Aux/GatherElements | 4.0000 | 2.2532 | 9.0127 | 124 |
| 125 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.6969 | 8.6969 | 125 |
| 126 | draft1/Aux/Fill | 5.0000 | 1.6983 | 8.4916 | 126 |
| 127 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.2277 | 8.2277 | 127 |
| 128 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 8.1173 | 8.1173 | 128 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9361 | 7.9361 | 129 |
| 130 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.6755 | 7.3511 | 130 |
| 131 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.0524 | 7.0524 | 131 |
| 132 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 7.0309 | 7.0309 | 132 |
| 133 | prefill/Aux/ViewCopy | 2.0000 | 3.3028 | 6.6056 | 133 |
| 134 | draft1/Aux/Cast | 3.0000 | 2.1507 | 6.4520 | 134 |
| 135 | prefill/Aux/Minimum | 2.0000 | 3.1835 | 6.3669 | 135 |
| 136 | prefill/Aux/AxpyV2 | 2.0000 | 3.1241 | 6.2482 | 136 |
| 137 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.6483 | 5.6483 | 137 |
| 138 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.7143 | 7.4350 | 5.3107 | 139 |
| 139 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 5.2490 | 5.2490 | 138 |
| 140 | draft1/Aux/BroadcastTo | 2.5714 | 1.9537 | 5.0239 | 140 |
| 141 | draft1/Router.cast/Cast | 1.0000 | 4.4274 | 4.4274 | 141 |
| 142 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.8715 | 3.8715 | 143 |
| 143 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 3.8339 | 3.8339 | 142 |
| 144 | prefill/Aux/Slice | 1.0000 | 3.7316 | 3.7316 | 144 |
| 145 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.6896 | 3.6896 | 145 |
| 146 | draft1/Aux/IndexPutV2 | 1.0000 | 3.4019 | 3.4019 | 147 |
| 147 | prefill/Aux/MaskedFill | 1.0000 | 3.4011 | 3.4011 | 146 |
| 148 | prefill/Aux/ZerosLike | 1.4286 | 2.2883 | 3.2690 | 148 |
| 149 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0349 | 3.0349 | 149 |
| 150 | prefill/Aux/Equal | 1.0000 | 2.8686 | 2.8686 | 150 |
| 151 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.5916 | 2.5916 | 151 |
| 152 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.3651 | 2.3651 | 153 |
| 153 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.3419 | 2.3419 | 152 |
| 154 | prefill/Aux/Cumsum | 1.0000 | 2.2236 | 2.2236 | 155 |
| 155 | prefill/Aux/BroadcastTo | 1.0000 | 2.1963 | 2.1963 | 154 |
| 156 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7943 | 1.7943 | 156 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 345.3606 | 3453.6065 | 15 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 96.0540 | 2881.6213 | 19 |
| 19 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 92.0592 | 2761.7746 | 23 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 245.4916 | 2454.9162 | 20 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 115.7702 | 2315.4032 | 21 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 212.0822 | 2120.8225 | 22 |
| 23 | prefill/Routed.activation/SwiGlu | 40.0000 | 44.7185 | 1788.7404 | 25 |
| 24 | prefill/Router/MoeGatingTopK | 40.0000 | 44.0095 | 1760.3806 | 24 |
| 25 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 1738.3568 | 1738.3568 | 18 |
| 26 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 150.4664 | 1504.6638 | 26 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1391.0286 | 1391.0286 | 28 |
| 28 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 34.7196 | 1388.7851 | 27 |
| 29 | prefill/QSA.rotation/Cast | 40.4286 | 29.9362 | 1210.2769 | 30 |
| 30 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 29.5065 | 1180.2611 | 29 |
| 31 | prefill/PLE/_lookup_quantized | 1.0000 | 1097.7572 | 1097.7572 | 32 |
| 32 | draft1/HC/TextGatedResidual | 3.0000 | 267.2273 | 801.6818 | 33 |
| 33 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 18.8656 | 754.6249 | 35 |
| 34 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 71.2941 | 712.9411 | 36 |
| 35 | prefill/Router/MatMulV3 | 40.0000 | 17.3799 | 695.1963 | 31 |
| 36 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 17.3598 | 694.3926 | 34 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 336.1378 | 672.2755 | 38 |
| 38 | prefill/PLE/MatMulV3 | 1.0000 | 671.0748 | 671.0748 | 39 |
| 39 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 65.3868 | 653.8681 | 40 |
| 40 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 60.6154 | 606.1544 | 37 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 18.7289 | 561.8682 | 42 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 13.4483 | 537.9307 | 41 |
| 43 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 50.6079 | 506.0786 | 46 |
| 44 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 16.4575 | 493.7240 | 43 |
| 45 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 154.7172 | 464.1515 | 50 |
| 46 | prefill/Aux/Transpose | 91.0000 | 4.9459 | 450.0767 | 49 |
| 47 | prefill/QSA.gate/Mul | 10.0000 | 44.7185 | 447.1851 | 48 |
| 48 | prefill/Aux/DynamicMxQuant | 19.2857 | 22.8731 | 441.1244 | 47 |
| 49 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 10.9670 | 438.6814 | 44 |
| 50 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 9.4328 | 377.3124 | 51 |
| 51 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.4748 | 374.2454 | 52 |
| 52 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 363.8145 | 363.8145 | 45 |
| 53 | prefill/QSA.rotation/TensorMove | 10.0000 | 33.7366 | 337.3659 | 56 |
| 54 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 29.8130 | 327.9430 | 101 |
| 55 | prefill/QSA.gate/Sigmoid | 10.0000 | 32.5226 | 325.2259 | 54 |
| 56 | prefill/Shared.gate/MatMulV3 | 40.0000 | 7.4578 | 298.3128 | 53 |
| 57 | prefill/Logits/MatMulV3 | 1.0000 | 272.2690 | 272.2690 | 58 |
| 58 | prefill/PLE/_ple_gate_kernel | 1.0000 | 251.0673 | 251.0673 | 55 |
| 59 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 7.5487 | 226.4620 | 60 |
| 60 | draft1/Aux/UnionSparseGen | 1.0000 | 225.7525 | 225.7525 | 57 |
| 61 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 6.4152 | 192.4556 | 63 |
| 62 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 93.7534 | 187.5069 | 62 |
| 63 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 91.8411 | 183.6821 | 59 |
| 64 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 174.7271 | 174.7271 | 65 |
| 65 | prefill/Router.cast/Cast | 40.0000 | 3.9453 | 157.8123 | 66 |
| 66 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 157.3402 | 157.3402 | 64 |
| 67 | draft1/Aux/TensorMove | 4.0000 | 38.5769 | 154.3076 | 68 |
| 68 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 149.5452 | 149.5452 | 67 |
| 69 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 141.8651 | 141.8651 | 61 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 125.8369 | 125.8369 | 71 |
| 71 | draft1/Aux/RmsNorm | 4.0000 | 27.7232 | 110.8926 | 69 |
| 72 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 101.7317 | 101.7317 | 70 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 99.6396 | 99.6396 | 73 |
| 74 | draft1/Aux/Add | 8.0000 | 12.1841 | 97.4727 | 72 |
| 75 | draft1/Aux/Slice | 4.0000 | 23.1910 | 92.7641 | 74 |
| 76 | prefill/Aux/SearchSorted | 1.0000 | 91.7774 | 91.7774 | 75 |
| 77 | draft1/Aux/Mul | 8.0000 | 11.2022 | 89.6175 | 78 |
| 78 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 89.4370 | 89.4370 | 125 |
| 79 | prefill/Aux/TensorMove | 2.0000 | 38.6774 | 77.3547 | 77 |
| 80 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 23.8747 | 71.6241 | 76 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 68.0141 | 68.0141 | 80 |
| 82 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 64.5610 | 64.5610 | 81 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.6315 | 60.2094 | 83 |
| 84 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 18.6687 | 56.0062 | 84 |
| 85 | draft1/Aux/ConcatD | 4.0000 | 13.5743 | 54.2971 | 89 |
| 86 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 47.5270 | 47.5270 | 79 |
| 87 | draft1/QSA.gate/Mul | 1.0000 | 44.7185 | 44.7185 | 87 |
| 88 | draft1/Routed.activation/SwiGlu | 1.0000 | 44.7185 | 44.7185 | 85 |
| 89 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 44.5882 | 44.5882 | 88 |
| 90 | draft1/Router/MoeGatingTopK | 1.0000 | 44.4597 | 44.4597 | 82 |
| 91 | prefill/Aux/ClipByValueV2 | 16.0000 | 2.6609 | 42.5737 | 91 |
| 92 | prefill/Aux/Add | 16.0000 | 2.6178 | 41.8842 | 92 |
| 93 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 41.0900 | 41.0900 | 86 |
| 94 | prefill/Aux/Sub | 23.0000 | 1.7438 | 40.1074 | 93 |
| 95 | prefill/Aux/Tile | 1.0000 | 37.2654 | 37.2654 | 96 |
| 96 | draft1/Aux/DynamicMxQuant | 1.0000 | 35.1309 | 35.1309 | 95 |
| 97 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 34.7196 | 34.7196 | 94 |
| 98 | draft1/QSA.rotation/TensorMove | 1.0000 | 34.2800 | 34.2800 | 99 |
| 99 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 31.4477 | 31.4477 | 90 |
| 100 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 29.8651 | 29.8651 | 108 |
| 101 | prefill/Sampling/_post_update_kernel | 1.0000 | 29.8129 | 29.8129 | 142 |
| 102 | draft1/QSA.gate/Sigmoid | 1.0000 | 29.8123 | 29.8123 | 98 |
| 103 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 29.5332 | 29.5332 | 97 |
| 104 | prefill/Aux/FloorDiv | 12.0000 | 2.4533 | 29.4394 | 100 |
| 105 | prefill/Aux/Fill | 17.8571 | 1.6162 | 28.8612 | 102 |
| 106 | prefill/Aux/Index | 7.0000 | 3.9920 | 27.9438 | 103 |
| 107 | prefill/Aux/_apply_write_kernel | 2.7143 | 9.4916 | 25.7628 | 123 |
| 108 | prefill/Aux/Range | 10.0000 | 2.3097 | 23.0974 | 105 |
| 109 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 137 |
| 110 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 18.8656 | 18.8656 | 107 |
| 111 | draft1/Router/MatMulV3 | 1.0000 | 17.3799 | 17.3799 | 104 |
| 112 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 17.3598 | 17.3598 | 106 |
| 113 | prefill/Aux/SelectV2 | 8.0000 | 2.1017 | 16.8134 | 109 |
| 114 | prefill/Aux/LogicalAnd | 10.0000 | 1.6092 | 16.0922 | 111 |
| 115 | draft1/Aux/GatherV2 | 1.0000 | 15.4022 | 15.4022 | 113 |
| 116 | prefill/Aux/GreaterEqual | 9.0000 | 1.6954 | 15.2589 | 112 |
| 117 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 13.8513 | 13.8513 | 110 |
| 118 | draft1/Aux/Index | 3.0000 | 4.0060 | 12.0180 | 115 |
| 119 | prefill/Aux/Less | 6.0000 | 1.9809 | 11.8852 | 116 |
| 120 | prefill/Aux/Mul | 4.0000 | 2.9042 | 11.6169 | 117 |
| 121 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 11.1618 | 11.1618 | 114 |
| 122 | prefill/Aux/Greater | 6.0000 | 1.7223 | 10.3339 | 119 |
| 123 | prefill/Aux/FloorMod | 3.0000 | 3.3396 | 10.0187 | 118 |
| 124 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 9.4328 | 9.4328 | 122 |
| 125 | draft1/Aux/Sub | 2.0000 | 4.6054 | 9.2109 | 120 |
| 126 | draft1/Aux/Fill | 5.0000 | 1.6326 | 8.1631 | 126 |
| 127 | prefill/Aux/GatherElements | 4.0000 | 2.0256 | 8.1024 | 124 |
| 128 | draft1/Shared.gate/MatMulV3 | 1.0000 | 7.4578 | 7.4578 | 121 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.4059 | 7.4059 | 129 |
| 130 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.1840 | 7.1840 | 127 |
| 131 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 6.9955 | 6.9955 | 131 |
| 132 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.9434 | 6.9434 | 128 |
| 133 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 6.4545 | 6.4545 | 132 |
| 134 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.1844 | 6.3687 | 130 |
| 135 | prefill/Aux/ViewCopy | 2.0000 | 3.1213 | 6.2426 | 133 |
| 136 | prefill/Aux/Minimum | 2.0000 | 3.1129 | 6.2259 | 135 |
| 137 | prefill/Aux/AxpyV2 | 2.0000 | 3.1009 | 6.2018 | 136 |
| 138 | draft1/Aux/Cast | 3.0000 | 2.0317 | 6.0950 | 134 |
| 139 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.7143 | 6.9135 | 4.9382 | 138 |
| 140 | draft1/Aux/BroadcastTo | 2.5714 | 1.9042 | 4.8964 | 140 |
| 141 | draft1/Router.cast/Cast | 1.0000 | 4.2847 | 4.2847 | 141 |
| 142 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 4.0328 | 4.0328 | 139 |
| 143 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 3.8339 | 3.8339 | 143 |
| 144 | prefill/Aux/Slice | 1.0000 | 3.7316 | 3.7316 | 144 |
| 145 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.5053 | 3.5053 | 145 |
| 146 | prefill/Aux/MaskedFill | 1.0000 | 3.2622 | 3.2622 | 147 |
| 147 | prefill/Aux/ZerosLike | 1.4286 | 2.2468 | 3.2097 | 148 |
| 148 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0538 | 3.0538 | 146 |
| 149 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 2.9713 | 2.9713 | 149 |
| 150 | prefill/Aux/Equal | 1.0000 | 2.6635 | 2.6635 | 150 |
| 151 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.4745 | 2.4745 | 151 |
| 152 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.3651 | 2.3651 | 152 |
| 153 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.2204 | 2.2204 | 153 |
| 154 | prefill/Aux/BroadcastTo | 1.0000 | 2.1387 | 2.1387 | 155 |
| 155 | prefill/Aux/Cumsum | 1.0000 | 2.1026 | 2.1026 | 154 |
| 156 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7943 | 1.7943 | 156 |

</details>

### F3 · Top16 · P 单次 forward · 调度 chunk 含 MTP

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/Aux/Cast | 71.7302 | 615.9688 | 44183.5330 | 1 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 3781.1811 | 37811.8111 | 2 |
| 3 | prefill/HC/TextGatedResidual | 81.0000 | 268.4409 | 21743.7120 | 3 |
| 4 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 1735.3013 | 17353.0127 | 4 |
| 5 | prefill/QSA.projection/MatMulV3 | 40.0000 | 304.9937 | 12199.7483 | 5 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 404.7515 | 12142.5448 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 141.6862 | 8501.1701 | 7 |
| 8 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 282.2778 | 8468.3341 | 8 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 92.9967 | 7439.7352 | 9 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 141.5335 | 5661.3388 | 10 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 127.5791 | 5103.1644 | 11 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 165.6568 | 4969.7047 | 12 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 154.5983 | 4637.9483 | 13 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 101.6557 | 4066.2290 | 14 |
| 15 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 100.8846 | 4035.3827 | 15 |
| 16 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 3657.2047 | 3657.2047 | 16 |

T_stage = Top16 + Tail − O + G = 201974.5740 + 47035.6027 − 22095.0250 + 13363.2175 = **240278.3693 µs**。W=249010.1768，U=226915.1517。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 344.9371 | 3449.3711 | 17 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 95.9357 | 2878.0723 | 18 |
| 19 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 91.9581 | 2758.7436 | 19 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 245.0369 | 2450.3691 | 20 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 115.5970 | 2311.9395 | 21 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 211.8412 | 2118.4115 | 22 |
| 23 | prefill/Routed.activation/SwiGlu | 40.0000 | 44.6651 | 1786.6044 | 23 |
| 24 | prefill/Router/MoeGatingTopK | 40.0000 | 43.9649 | 1758.5943 | 24 |
| 25 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 1735.1928 | 1735.1928 | 25 |
| 26 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 150.2363 | 1502.3634 | 26 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1387.1869 | 1387.1869 | 27 |
| 28 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 34.6782 | 1387.1267 | 28 |
| 29 | prefill/QSA.rotation/Cast | 40.2698 | 29.9688 | 1206.8402 | 29 |
| 30 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 29.4748 | 1178.9900 | 30 |
| 31 | prefill/PLE/_lookup_quantized | 1.0000 | 1096.3183 | 1096.3183 | 31 |
| 32 | draft1/HC/TextGatedResidual | 3.0000 | 267.2195 | 801.6586 | 32 |
| 33 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 18.8431 | 753.7237 | 33 |
| 34 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 71.1822 | 711.8217 | 34 |
| 35 | prefill/Router/MatMulV3 | 40.0000 | 17.3592 | 694.3661 | 35 |
| 36 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 17.3391 | 693.5634 | 36 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 335.7322 | 671.4645 | 37 |
| 38 | prefill/PLE/MatMulV3 | 1.0000 | 670.0664 | 670.0664 | 38 |
| 39 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 65.2887 | 652.8870 | 39 |
| 40 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 60.7844 | 607.8442 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 18.7088 | 561.2639 | 41 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 13.4354 | 537.4153 | 42 |
| 43 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 50.5237 | 505.2373 | 43 |
| 44 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 16.4509 | 493.5281 | 44 |
| 45 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 154.5239 | 463.5718 | 45 |
| 46 | prefill/Aux/Transpose | 91.0000 | 4.9467 | 450.1518 | 46 |
| 47 | prefill/QSA.gate/Mul | 10.0000 | 44.6651 | 446.6511 | 47 |
| 48 | prefill/Aux/DynamicMxQuant | 19.2302 | 22.9335 | 441.0143 | 48 |
| 49 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 10.9601 | 438.4027 | 49 |
| 50 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 9.4215 | 376.8619 | 50 |
| 51 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.4702 | 374.1054 | 51 |
| 52 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 363.4065 | 363.4065 | 52 |
| 53 | prefill/QSA.rotation/TensorMove | 10.0000 | 33.6976 | 336.9756 | 53 |
| 54 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 29.7774 | 327.5514 | 54 |
| 55 | prefill/QSA.gate/Sigmoid | 10.0000 | 32.5253 | 325.2532 | 55 |
| 56 | prefill/Shared.gate/MatMulV3 | 40.0000 | 7.4489 | 297.9566 | 56 |
| 57 | prefill/Logits/MatMulV3 | 1.0000 | 272.2733 | 272.2733 | 57 |
| 58 | prefill/PLE/_ple_gate_kernel | 1.0000 | 250.7595 | 250.7595 | 58 |
| 59 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 7.6414 | 229.2424 | 59 |
| 60 | draft1/Aux/UnionSparseGen | 1.0000 | 225.2352 | 225.2352 | 60 |
| 61 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 6.5008 | 195.0238 | 61 |
| 62 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 93.7031 | 187.4062 | 62 |
| 63 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 91.7381 | 183.4762 | 63 |
| 64 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 173.4133 | 173.4133 | 64 |
| 65 | prefill/Router.cast/Cast | 40.0000 | 3.9450 | 157.7996 | 65 |
| 66 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 157.1673 | 157.1673 | 66 |
| 67 | draft1/Aux/TensorMove | 4.0000 | 38.5303 | 154.1214 | 67 |
| 68 | prefill/Aux/precopy_mamba_align_fused_kernel | 1.0000 | 152.1498 | 152.1498 | 68 |
| 69 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 141.5335 | 141.5335 | 69 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 125.7190 | 125.7190 | 70 |
| 71 | draft1/Aux/RmsNorm | 4.0000 | 27.6907 | 110.7627 | 71 |
| 72 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 101.6557 | 101.6557 | 72 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 99.5412 | 99.5412 | 73 |
| 74 | draft1/Aux/Add | 8.0000 | 12.1732 | 97.3854 | 74 |
| 75 | draft1/Aux/Slice | 4.0000 | 23.1832 | 92.7327 | 75 |
| 76 | prefill/Aux/SearchSorted | 1.0000 | 90.6950 | 90.6950 | 76 |
| 77 | draft1/Aux/Mul | 8.0000 | 11.1942 | 89.5540 | 77 |
| 78 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 89.3302 | 89.3302 | 78 |
| 79 | prefill/Aux/TensorMove | 2.0000 | 38.6343 | 77.2685 | 79 |
| 80 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 23.8900 | 71.6700 | 80 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 68.0135 | 68.0135 | 81 |
| 82 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 64.4189 | 64.4189 | 82 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.6301 | 60.1919 | 83 |
| 84 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 18.6473 | 55.9420 | 84 |
| 85 | draft1/Aux/ConcatD | 4.0000 | 13.5517 | 54.2068 | 85 |
| 86 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 47.4875 | 47.4875 | 86 |
| 87 | draft1/QSA.gate/Mul | 1.0000 | 44.6651 | 44.6651 | 87 |
| 88 | draft1/Routed.activation/SwiGlu | 1.0000 | 44.6651 | 44.6651 | 88 |
| 89 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 44.5309 | 44.5309 | 89 |
| 90 | draft1/Router/MoeGatingTopK | 1.0000 | 44.4138 | 44.4138 | 90 |
| 91 | prefill/Aux/ClipByValueV2 | 16.0000 | 2.6576 | 42.5217 | 91 |
| 92 | prefill/Aux/Add | 16.0000 | 2.6301 | 42.0820 | 92 |
| 93 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 41.0282 | 41.0282 | 93 |
| 94 | prefill/Aux/Sub | 23.0000 | 1.7437 | 40.1047 | 94 |
| 95 | prefill/Aux/Tile | 1.0000 | 37.2209 | 37.2209 | 95 |
| 96 | draft1/Aux/DynamicMxQuant | 1.0000 | 35.0545 | 35.0545 | 96 |
| 97 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 34.6782 | 34.6782 | 97 |
| 98 | draft1/QSA.rotation/TensorMove | 1.0000 | 34.2539 | 34.2539 | 98 |
| 99 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 31.4627 | 31.4627 | 99 |
| 100 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 29.8295 | 29.8295 | 100 |
| 101 | prefill/Sampling/_post_update_kernel | 1.0000 | 29.7773 | 29.7773 | 101 |
| 102 | draft1/QSA.gate/Sigmoid | 1.0000 | 29.7767 | 29.7767 | 102 |
| 103 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 29.4966 | 29.4966 | 103 |
| 104 | prefill/Aux/FloorDiv | 12.0000 | 2.4491 | 29.3888 | 104 |
| 105 | prefill/Aux/Fill | 17.9206 | 1.6174 | 28.9854 | 105 |
| 106 | prefill/Aux/Index | 7.0000 | 3.9941 | 27.9586 | 106 |
| 107 | prefill/Aux/_apply_write_kernel | 2.8412 | 9.6672 | 27.4664 | 107 |
| 108 | prefill/Aux/Range | 10.0000 | 2.3067 | 23.0666 | 108 |
| 109 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 109 |
| 110 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 18.8431 | 18.8431 | 110 |
| 111 | draft1/Router/MatMulV3 | 1.0000 | 17.3592 | 17.3592 | 111 |
| 112 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 17.3391 | 17.3391 | 112 |
| 113 | prefill/Aux/SelectV2 | 8.0000 | 2.0989 | 16.7914 | 113 |
| 114 | prefill/Aux/LogicalAnd | 10.0000 | 1.6070 | 16.0704 | 114 |
| 115 | draft1/Aux/GatherV2 | 1.0000 | 15.3955 | 15.3955 | 115 |
| 116 | prefill/Aux/GreaterEqual | 9.0000 | 1.6945 | 15.2502 | 116 |
| 117 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 13.8686 | 13.8686 | 117 |
| 118 | draft1/Aux/Index | 3.0000 | 4.0015 | 12.0045 | 118 |
| 119 | prefill/Aux/Less | 6.0000 | 1.9823 | 11.8936 | 119 |
| 120 | prefill/Aux/Mul | 4.0000 | 2.9088 | 11.6352 | 120 |
| 121 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 11.1623 | 11.1623 | 121 |
| 122 | prefill/Aux/Greater | 6.0000 | 1.7220 | 10.3321 | 122 |
| 123 | prefill/Aux/FloorMod | 3.0000 | 3.3419 | 10.0256 | 123 |
| 124 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 9.4215 | 9.4215 | 124 |
| 125 | draft1/Aux/Sub | 2.0000 | 4.6069 | 9.2138 | 125 |
| 126 | draft1/Aux/Fill | 5.0000 | 1.6329 | 8.1643 | 126 |
| 127 | prefill/Aux/GatherElements | 4.0000 | 2.0264 | 8.1054 | 127 |
| 128 | draft1/Shared.gate/MatMulV3 | 1.0000 | 7.4489 | 7.4489 | 128 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.4116 | 7.4116 | 129 |
| 130 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.1603 | 7.1603 | 130 |
| 131 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 6.9857 | 6.9857 | 131 |
| 132 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.9376 | 6.9376 | 132 |
| 133 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 6.4741 | 6.4741 | 133 |
| 134 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.1926 | 6.3851 | 134 |
| 135 | prefill/Aux/ViewCopy | 2.0000 | 3.1205 | 6.2411 | 135 |
| 136 | prefill/Aux/Minimum | 2.0000 | 3.1080 | 6.2161 | 136 |
| 137 | prefill/Aux/AxpyV2 | 2.0000 | 3.1005 | 6.2009 | 137 |
| 138 | draft1/Aux/Cast | 3.0000 | 2.0317 | 6.0950 | 138 |
| 139 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.7698 | 7.1283 | 5.4877 | 139 |
| 140 | draft1/Aux/BroadcastTo | 2.5397 | 1.9106 | 4.8524 | 140 |
| 141 | draft1/Router.cast/Cast | 1.0000 | 4.2880 | 4.2880 | 141 |
| 142 | prefill/Aux/preprocess_mamba_align_fused_kernel | 1.0000 | 4.0203 | 4.0203 | 142 |
| 143 | draft1/Aux/postprocess_mamba_fused_kernel | 1.0000 | 3.8489 | 3.8489 | 143 |
| 144 | prefill/Aux/Slice | 1.0000 | 3.7308 | 3.7308 | 144 |
| 145 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.4801 | 3.4801 | 145 |
| 146 | prefill/Aux/ZerosLike | 1.4603 | 2.2443 | 3.2774 | 147 |
| 147 | prefill/Aux/MaskedFill | 1.0000 | 3.2537 | 3.2537 | 146 |
| 148 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0546 | 3.0546 | 148 |
| 149 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 2.9707 | 2.9707 | 149 |
| 150 | prefill/Aux/Equal | 1.0000 | 2.6647 | 2.6647 | 150 |
| 151 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.4750 | 2.4750 | 151 |
| 152 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.3785 | 2.3785 | 152 |
| 153 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.2240 | 2.2240 | 153 |
| 154 | prefill/Aux/BroadcastTo | 1.0000 | 2.1312 | 2.1312 | 154 |
| 155 | prefill/Aux/Cumsum | 1.0000 | 2.1101 | 2.1101 | 155 |
| 156 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.8084 | 1.8084 | 156 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
