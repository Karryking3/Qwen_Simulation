# c8/128k-1-pure-p · P 单次 forward · 调度 chunk 含 MTP

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 7。KV 容量 4679417 token，采样峰值 2.8287%。P 命中采样 disabled%，正式全程 0.0000%。
评分窗口 total，计入 80 条。D 客户端 actual —，MTP 全程代理 —%。总窗 TPS 30803.1505。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 0.24199 | 20 | 80 | 1/0 | 0.47 | 9162.7 | — | 30803.1505 | 0 | 实测 |
| Braw | 0.2420 | 20 | 80 | 1.0000/19 | 2.8010 | 129835.6514 | — | 15590.2766 | -49.3874 | SLO |
| Bcal | 0.2420 | 20 | 80 | 0.9787/0 | 2.8010 | 4043.2273 | — | 31726.4410 | 2.9974 | 条件可行 |
| V1.5 | 0.2420 | 20 | 80 | 0.8984/0 | 2.8010 | 3707.8921 | — | 31758.6639 | 3.1020 | 条件可行 |
| F0-limit | 0.2420 | 20 | 80 | 0.7427/0 | 2.8010 | 3058.9978 | — | 31821.1613 | 3.3049 | 条件可行 |
| F3 | 0.3252 | 96 | 384 | 0.9947/0 | 2.8010 | 3058.9599 | — | 42621.9277 | 38.3687 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 8192 | 8192 | 1 | 9 | 1.0000 | 0 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 8192 / 8192 / 1</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 3574.0819 | 35740.8190 |
| 2 | prefill/HC/TextGatedResidual | 81 | 381.7388 | 30920.8410 |
| 3 | prefill/Routed.GMM1/GroupedMatmul | 40 | 409.3917 | 16375.6690 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 487.3562 | 14620.6850 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 456.1592 | 13684.7750 |
| 6 | prefill/GDN.projection/MatMulV3 | 60 | 175.9575 | 10557.4530 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 122.2110 | 9776.8790 |
| 8 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 964.0380 | 9640.3800 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40 | 219.6475 | 8785.9010 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40 | 192.4802 | 7699.2060 |
| 11 | prefill/GDN/CausalConv1d | 30 | 233.0553 | 6991.6580 |
| 12 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 139.6469 | 5585.8750 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 20 | 276.7467 | 5534.9340 |
| 14 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 137.3343 | 4120.0280 |
| 15 | prefill/Aux/UnionSparseGen | 10 | 385.0916 | 3850.9160 |
| 16 | draft1/QSA/GenericBlockSparseAttention | 1 | 3542.8570 | 3542.8570 |
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 115.3109 | 3459.3270 |
| 18 | prefill/Routed.activation/SwigluGroupQuant | 40 | 84.5877 | 3383.5100 |
| 19 | prefill/Router/MoeGatingTopK | 40 | 75.9312 | 3037.2470 |
| 20 | prefill/PLE/_ple_conv_kernel | 1 | 1857.8680 | 1857.8680 |
| 21 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 45.3495 | 1813.9810 |
| 22 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 43.9025 | 1756.1010 |
| 23 | prefill/QSA/_qsa_main_q_gate_kernel | 10 | 143.3662 | 1433.6620 |
| 24 | prefill/Router/MatMulV3 | 40 | 32.7563 | 1310.2540 |
| 25 | prefill/PLE/_lookup_quantized | 1 | 1239.7530 | 1239.7530 |
| 26 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 116.7827 | 1167.8270 |
| 27 | draft1/HC/TextGatedResidual | 3 | 381.8297 | 1145.4890 |
| 28 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 1056.3360 | 1056.3360 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 25.3219 | 1012.8760 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 84.6224 | 846.2240 |
| 31 | draft1/QSA.projection/MatMulV3 | 2 | 403.3235 | 806.6470 |
| 32 | prefill/PLE/MatMulV3 | 1 | 800.7660 | 800.7660 |
| 33 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10 | 79.8430 | 798.4300 |
| 34 | prefill/Shared.quant/DynamicMxQuant | 40 | 18.4535 | 738.1410 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10 | 70.1674 | 701.6740 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 22.3409 | 670.2270 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40 | 15.3511 | 614.0450 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 186.0163 | 558.0490 |
| 39 | prefill/Aux/DynamicMxQuant | 20 | 27.8117 | 556.2350 |
| 40 | prefill/Shared.gate/MatMulV3 | 40 | 12.8514 | 514.0560 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20 | 24.2188 | 484.3770 |
| 42 | prefill/QSA/_qsa_main_kv_c8_kernel | 10 | 43.5525 | 435.5250 |
| 43 | prefill/Aux/Transpose | 91 | 4.6740 | 425.3370 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30 | 14.0399 | 421.1970 |
| 45 | prefill/PLE/_ple_gate_kernel | 1 | 415.5080 | 415.5080 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1 | 402.6010 | 402.6010 |
| 47 | draft1/Aux/UnionSparseGen | 1 | 378.1510 | 378.1510 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10 | 34.1631 | 341.6310 |
| 49 | prefill/Logits/MatMulV3 | 1 | 287.5550 | 287.5550 |
| 50 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 121.7925 | 243.5850 |
| 51 | draft1/Routed.GMM2/GroupedMatmul | 1 | 221.6430 | 221.6430 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1 | 221.0720 | 221.0720 |
| 53 | prefill/Aux/SearchSorted | 2 | 101.7260 | 203.4520 |
| 54 | draft1/Router/MoeInitRoutingV3 | 1 | 189.0500 | 189.0500 |
| 55 | prefill/GDN/_gather_ssm_states_kernel | 30 | 6.2942 | 188.8260 |
| 56 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 186.5950 | 186.5950 |
| 57 | prefill/Router.cast/Cast | 40 | 4.6243 | 184.9720 |
| 58 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1 | 179.2460 | 179.2460 |
| 59 | draft1/Aux/TensorMove | 4 | 44.0003 | 176.0010 |
| 60 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1 | 160.8200 | 160.8200 |
| 61 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 5.2328 | 156.9830 |
| 62 | draft1/Aux/RmsNorm | 4 | 38.9177 | 155.6710 |
| 63 | draft1/Aux/Add | 8 | 18.0661 | 144.5290 |
| 64 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 138.3990 | 138.3990 |
| 65 | draft1/Aux/Slice | 5 | 24.3512 | 121.7560 |
| 66 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 120.9230 | 120.9230 |
| 67 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 40.1040 | 120.3120 |
| 68 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 116.9850 | 116.9850 |
| 69 | prefill/Aux/TensorMove | 2 | 46.1860 | 92.3720 |
| 70 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 88.4020 | 88.4020 |
| 71 | draft1/Aux/Mul | 8 | 10.5629 | 84.5030 |
| 72 | draft1/Routed.activation/SwigluGroupQuant | 1 | 83.6230 | 83.6230 |
| 73 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 82.7730 | 82.7730 |
| 74 | prefill/Aux/GatherV2 | 17 | 4.7038 | 79.9650 |
| 75 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 78.5520 | 78.5520 |
| 76 | prefill/Aux/AscendQuantV2 | 10 | 7.6274 | 76.2740 |
| 77 | draft1/Router/MoeGatingTopK | 1 | 76.2030 | 76.2030 |
| 78 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 24.1707 | 72.5120 |
| 79 | prefill/Aux/Cast | 42 | 1.6865 | 70.8310 |
| 80 | draft1/QSA.gate/Mul | 1 | 61.1940 | 61.1940 |
| 81 | draft1/Aux/ConcatD | 4 | 14.6560 | 58.6240 |
| 82 | draft1/Aux/DynamicMxQuant | 2 | 27.7495 | 55.4990 |
| 83 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 55.0220 | 55.0220 |
| 84 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 52.1900 | 52.1900 |
| 85 | prefill/Aux/ClipByValueV2 | 20 | 2.4438 | 48.8750 |
| 86 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 45.0530 | 45.0530 |
| 87 | prefill/Aux/Tile | 1 | 44.7140 | 44.7140 |
| 88 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 44.5960 | 44.5960 |
| 89 | prefill/Aux/Sub | 26 | 1.6237 | 42.2170 |
| 90 | prefill/Aux/FloorDiv | 15 | 2.7464 | 41.1960 |
| 91 | prefill/Aux/Add | 16 | 2.4358 | 38.9720 |
| 92 | prefill/Aux/Fill | 24 | 1.5610 | 37.4640 |
| 93 | prefill/Aux/Index | 9 | 4.1480 | 37.3320 |
| 94 | draft1/QSA.gate/Sigmoid | 1 | 35.9570 | 35.9570 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 3.0850 | 33.9350 |
| 96 | draft1/Router/MatMulV3 | 1 | 31.6880 | 31.6880 |
| 97 | prefill/Aux/Range | 8 | 3.2612 | 26.0900 |
| 98 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 25.5640 | 25.5640 |
| 99 | prefill/Aux/SelectV2 | 13 | 1.9607 | 25.4890 |
| 100 | prefill/Aux/LogicalAnd | 15 | 1.6641 | 24.9620 |
| 101 | prefill/Aux/GreaterEqual | 13 | 1.8639 | 24.2310 |
| 102 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 23.9920 | 23.9920 |
| 103 | prefill/Aux/Less | 10 | 2.1881 | 21.8810 |
| 104 | draft1/Shared.quant/DynamicMxQuant | 1 | 18.6720 | 18.6720 |
| 105 | prefill/Aux/FloorMod | 6 | 3.0578 | 18.3470 |
| 106 | draft1/Aux/GatherV2 | 1 | 16.8000 | 16.8000 |
| 107 | draft1/Shared.activation/SwigluGroupQuant | 1 | 16.3880 | 16.3880 |
| 108 | prefill/Aux/Mul | 5 | 2.6664 | 13.3320 |
| 109 | draft1/Aux/Index | 3 | 4.2723 | 12.8170 |
| 110 | prefill/Aux/Greater | 7 | 1.8004 | 12.6030 |
| 111 | draft1/Shared.gate/MatMulV3 | 1 | 12.2310 | 12.2310 |
| 112 | draft1/Aux/Sub | 2 | 6.0450 | 12.0900 |
| 113 | prefill/Aux/ViewCopy | 4 | 2.9685 | 11.8740 |
| 114 | prefill/Aux/_token_request_mapping_kernel | 3 | 3.4357 | 10.3070 |
| 115 | prefill/Aux/AxpyV2 | 3 | 3.0700 | 9.2100 |
| 116 | draft1/Aux/Fill | 5 | 1.8364 | 9.1820 |
| 117 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 9.1540 | 9.1540 |
| 118 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 8.9830 | 8.9830 |
| 119 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 8.1670 | 8.1670 |
| 120 | prefill/Sampling/_categorical_sample_kernel | 1 | 8.1340 | 8.1340 |
| 121 | prefill/Aux/Minimum | 3 | 2.5483 | 7.6450 |
| 122 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.4130 | 7.4130 |
| 123 | prefill/Aux/MaskedFill | 2 | 3.4870 | 6.9740 |
| 124 | draft1/Aux/AscendQuantV2 | 1 | 6.9610 | 6.9610 |
| 125 | draft1/Aux/Cast | 3 | 2.2343 | 6.7030 |
| 126 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 6.3580 | 6.3580 |
| 127 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 5.9420 | 5.9420 |
| 128 | draft1/Aux/BroadcastTo | 3 | 1.8757 | 5.6270 |
| 129 | prefill/Aux/Equal | 2 | 2.2825 | 4.5650 |
| 130 | draft1/Router.cast/Cast | 1 | 4.2730 | 4.2730 |
| 131 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 4.1710 | 4.1710 |
| 132 | prefill/Aux/Slice | 1 | 4.0270 | 4.0270 |
| 133 | prefill/Aux/Cumsum | 2 | 1.9470 | 3.8940 |
| 134 | draft1/Aux/IndexPutV2 | 1 | 3.3000 | 3.3000 |
| 135 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.2210 | 3.2210 |
| 136 | prefill/Aux/_apply_write_kernel | 1 | 3.1030 | 3.1030 |
| 137 | prefill/Sampling/_post_update_kernel | 1 | 2.9120 | 2.9120 |
| 138 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.5860 | 2.5860 |
| 139 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.1800 | 2.1800 |
| 140 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.0870 | 2.0870 |
| 141 | prefill/Aux/BroadcastTo | 1 | 2.0410 | 2.0410 |
| 142 | prefill/Aux/ZerosLike | 1 | 2.0410 | 2.0410 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 2.0050 | 2.0050 |

</details>

### observed · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 5069.2923 | 50692.9231 | 新 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 382.3127 | 30967.3269 | 新 |
| 3 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 2003.5601 | 20035.6012 | 新 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 404.7960 | 16191.8383 | 新 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 487.0321 | 14610.9631 | 新 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 455.7192 | 13671.5764 | 新 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 175.8353 | 10550.1177 | 新 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 122.1169 | 9769.3506 | 新 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 218.0780 | 8723.1182 | 新 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 192.3301 | 7693.2029 | 新 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 233.5499 | 7006.4971 | 新 |
| 12 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 139.8912 | 5595.6484 | 新 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 277.0130 | 5540.2593 | 新 |
| 14 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 5067.0851 | 5067.0851 | 新 |
| 15 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 137.4229 | 4122.6863 | 新 |
| 16 | prefill/Aux/UnionSparseGen | 10.0000 | 386.9212 | 3869.2119 | 新 |

T_stage = Top16 + Tail − O + G = 214107.4067 + 41242.5133 − 774.1452 + 9499.0970 = **264074.8718 µs**。W=255349.9200，U=254575.7748。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 115.2149 | 3456.4463 | 新 |
| 18 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 84.5617 | 3382.4680 | 新 |
| 19 | prefill/Router/MoeGatingTopK | 40.0000 | 75.8298 | 3033.1908 | 新 |
| 20 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 2318.1117 | 2318.1117 | 新 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1858.6667 | 1858.6667 | 新 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.3320 | 1813.2799 | 新 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.7690 | 1750.7607 | 新 |
| 24 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 142.9060 | 1429.0598 | 新 |
| 25 | prefill/Router/MatMulV3 | 40.0000 | 32.6227 | 1304.9081 | 新 |
| 26 | prefill/PLE/_lookup_quantized | 1.0000 | 1238.4324 | 1238.4324 | 新 |
| 27 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7149 | 1167.1489 | 新 |
| 28 | draft1/HC/TextGatedResidual | 3.0000 | 381.2693 | 1143.8080 | 新 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.2942 | 1011.7672 | 新 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 85.1178 | 851.1779 | 新 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 406.3271 | 812.6541 | 新 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 801.0936 | 801.0936 | 新 |
| 33 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 75.7992 | 757.9919 | 新 |
| 34 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2580 | 730.3198 | 新 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 70.4861 | 704.8614 | 新 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.3345 | 670.0361 | 新 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.5387 | 621.5492 | 新 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 187.1783 | 561.5348 | 新 |
| 39 | prefill/Aux/DynamicMxQuant | 20.0000 | 27.6967 | 553.9336 | 新 |
| 40 | prefill/Shared.gate/MatMulV3 | 40.0000 | 12.9200 | 516.7997 | 新 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 24.2137 | 484.2733 | 新 |
| 42 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 43.5522 | 435.5216 | 新 |
| 43 | prefill/Aux/Transpose | 91.0000 | 4.6711 | 425.0679 | 新 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 13.9752 | 419.2559 | 新 |
| 45 | prefill/PLE/_ple_gate_kernel | 1.0000 | 416.7559 | 416.7559 | 新 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 396.8757 | 396.8757 | 新 |
| 47 | draft1/Aux/UnionSparseGen | 1.0000 | 373.0513 | 373.0513 | 新 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 33.8941 | 338.9410 | 新 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 285.4478 | 285.4478 | 新 |
| 50 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 122.8722 | 245.7444 | 新 |
| 51 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 220.3576 | 220.3576 | 新 |
| 52 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 219.0818 | 219.0818 | 新 |
| 53 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 193.4097 | 193.4097 | 新 |
| 54 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.3013 | 189.0394 | 新 |
| 55 | prefill/Router.cast/Cast | 40.0000 | 4.5882 | 183.5280 | 新 |
| 56 | draft1/Aux/TensorMove | 4.0000 | 43.8084 | 175.2338 | 新 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 168.8413 | 168.8413 | 新 |
| 58 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 164.5177 | 164.5177 | 新 |
| 59 | draft1/Aux/RmsNorm | 4.0000 | 40.6004 | 162.4018 | 新 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2705 | 158.1160 | 新 |
| 61 | draft1/Aux/Add | 8.0000 | 18.0530 | 144.4243 | 新 |
| 62 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 138.7013 | 138.7013 | 新 |
| 63 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 41.5870 | 124.7611 | 新 |
| 64 | draft1/Aux/Slice | 5.0000 | 24.4235 | 122.1176 | 新 |
| 65 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 120.8977 | 120.8977 | 新 |
| 66 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.5523 | 116.5523 | 新 |
| 67 | prefill/Aux/SearchSorted | 2.0000 | 55.6982 | 111.3963 | 新 |
| 68 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 99.7912 | 99.7912 | 新 |
| 69 | prefill/Aux/TensorMove | 2.0000 | 45.9965 | 91.9930 | 新 |
| 70 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 86.7133 | 86.7133 | 新 |
| 71 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 84.3264 | 84.3264 | 新 |
| 72 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 84.0997 | 84.0997 | 新 |
| 73 | draft1/Aux/Mul | 8.0000 | 10.3040 | 82.4317 | 新 |
| 74 | prefill/Aux/GatherV2 | 17.0000 | 4.5029 | 76.5492 | 新 |
| 75 | draft1/Router/MoeGatingTopK | 1.0000 | 75.9709 | 75.9709 | 新 |
| 76 | prefill/Aux/AscendQuantV2 | 10.0000 | 7.5538 | 75.5380 | 新 |
| 77 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 74.7876 | 74.7876 | 新 |
| 78 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.7251 | 71.1753 | 新 |
| 79 | prefill/Aux/Cast | 42.0000 | 1.6687 | 70.0838 | 新 |
| 80 | draft1/QSA.gate/Mul | 1.0000 | 62.0779 | 62.0779 | 新 |
| 81 | draft1/Aux/ConcatD | 4.0000 | 14.7912 | 59.1649 | 新 |
| 82 | draft1/Aux/DynamicMxQuant | 2.0000 | 28.0549 | 56.1098 | 新 |
| 83 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 54.6633 | 54.6633 | 新 |
| 84 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 51.7576 | 51.7576 | 新 |
| 85 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.5314 | 50.6281 | 新 |
| 86 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.2390 | 45.2390 | 新 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.7493 | 44.7493 | 新 |
| 88 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.9188 | 43.9188 | 新 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.6158 | 42.0100 | 新 |
| 90 | prefill/Aux/FloorDiv | 15.0000 | 2.7065 | 40.5969 | 新 |
| 91 | prefill/Aux/Add | 16.0000 | 2.4568 | 39.3096 | 新 |
| 92 | prefill/Aux/Fill | 24.0000 | 1.5905 | 38.1718 | 新 |
| 93 | prefill/Aux/Index | 9.0000 | 4.2042 | 37.8381 | 新 |
| 94 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.5003 | 35.5003 | 新 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 2.9912 | 32.9036 | 新 |
| 96 | draft1/Router/MatMulV3 | 1.0000 | 32.4784 | 32.4784 | 新 |
| 97 | prefill/Aux/SelectV2 | 13.0000 | 1.9995 | 25.9933 | 新 |
| 98 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.3621 | 25.3621 | 新 |
| 99 | prefill/Aux/Range | 8.0000 | 3.1390 | 25.1122 | 新 |
| 100 | prefill/Aux/LogicalAnd | 15.0000 | 1.6437 | 24.6557 | 新 |
| 101 | prefill/Aux/GreaterEqual | 13.0000 | 1.8470 | 24.0114 | 新 |
| 102 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 23.8036 | 23.8036 | 新 |
| 103 | prefill/Aux/Less | 10.0000 | 2.0858 | 20.8578 | 新 |
| 104 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.0471 | 18.0471 | 新 |
| 105 | prefill/Aux/FloorMod | 6.0000 | 2.9991 | 17.9947 | 新 |
| 106 | draft1/Aux/GatherV2 | 1.0000 | 17.5263 | 17.5263 | 新 |
| 107 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.6694 | 15.6694 | 新 |
| 108 | prefill/Aux/Mul | 5.0000 | 2.7160 | 13.5802 | 新 |
| 109 | draft1/Aux/Index | 3.0000 | 4.4304 | 13.2911 | 新 |
| 110 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.8742 | 12.8742 | 新 |
| 111 | prefill/Aux/Greater | 7.0000 | 1.8176 | 12.7232 | 新 |
| 112 | draft1/Aux/Sub | 2.0000 | 6.0798 | 12.1596 | 新 |
| 113 | prefill/Aux/ViewCopy | 4.0000 | 2.9906 | 11.9624 | 新 |
| 114 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.4696 | 10.4087 | 新 |
| 115 | prefill/Aux/AxpyV2 | 3.0000 | 3.0931 | 9.2792 | 新 |
| 116 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 9.0076 | 9.0076 | 新 |
| 117 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.9778 | 8.9778 | 新 |
| 118 | draft1/Aux/Fill | 5.0000 | 1.7745 | 8.8724 | 新 |
| 119 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9683 | 7.9683 | 新 |
| 120 | prefill/Aux/Minimum | 3.0000 | 2.5971 | 7.7914 | 新 |
| 121 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.7243 | 7.7243 | 新 |
| 122 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4530 | 7.4530 | 新 |
| 123 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.9507 | 6.9507 | 新 |
| 124 | draft1/Aux/Cast | 3.0000 | 2.2920 | 6.8759 | 新 |
| 125 | prefill/Aux/MaskedFill | 2.0000 | 3.2540 | 6.5080 | 新 |
| 126 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 6.1233 | 6.1233 | 新 |
| 127 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 5.6426 | 5.6426 | 新 |
| 128 | draft1/Aux/BroadcastTo | 3.0000 | 1.8600 | 5.5799 | 新 |
| 129 | draft1/Router.cast/Cast | 1.0000 | 4.5798 | 4.5798 | 新 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.2763 | 4.5526 | 新 |
| 131 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.2286 | 4.2286 | 新 |
| 132 | prefill/Aux/Cumsum | 2.0000 | 2.0350 | 4.0700 | 新 |
| 133 | prefill/Aux/Slice | 1.0000 | 3.9546 | 3.9546 | 新 |
| 134 | draft1/Aux/IndexPutV2 | 1.0000 | 3.3929 | 3.3929 | 新 |
| 135 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1824 | 3.1824 | 新 |
| 136 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.9852 | 2.9852 | 新 |
| 137 | prefill/Sampling/_post_update_kernel | 1.0000 | 2.9050 | 2.9050 | 新 |
| 138 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4556 | 2.4556 | 新 |
| 139 | prefill/Aux/ZerosLike | 1.0000 | 2.2810 | 2.2810 | 新 |
| 140 | prefill/Aux/BroadcastTo | 1.0000 | 2.2670 | 2.2670 | 新 |
| 141 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1726 | 2.1726 | 新 |
| 142 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1267 | 2.1267 | 新 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.6817 | 1.6817 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 115.2404 | 3457.2120 | 17 |
| 18 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 84.5989 | 3383.9545 | 18 |
| 19 | prefill/Router/MoeGatingTopK | 40.0000 | 75.8672 | 3034.6872 | 19 |
| 20 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 1867.3265 | 1867.3265 | 20 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1859.2883 | 1859.2883 | 21 |
| 22 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.3340 | 1813.3608 | 22 |
| 23 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.7887 | 1751.5495 | 23 |
| 24 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 142.9403 | 1429.4032 | 24 |
| 25 | prefill/Router/MatMulV3 | 40.0000 | 32.6329 | 1305.3180 | 25 |
| 26 | prefill/PLE/_lookup_quantized | 1.0000 | 1239.5667 | 1239.5667 | 26 |
| 27 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7682 | 1167.6818 | 27 |
| 28 | draft1/HC/TextGatedResidual | 3.0000 | 381.0831 | 1143.2493 | 28 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.3036 | 1012.1460 | 29 |
| 30 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 85.3053 | 853.0527 | 30 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 407.8338 | 815.6677 | 31 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 801.0807 | 801.0807 | 32 |
| 33 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 76.5279 | 765.2785 | 33 |
| 34 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.3020 | 732.0795 | 34 |
| 35 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 70.4274 | 704.2737 | 35 |
| 36 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.3399 | 670.1980 | 36 |
| 37 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.5139 | 620.5567 | 37 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 187.7148 | 563.1445 | 38 |
| 39 | prefill/Aux/DynamicMxQuant | 20.0000 | 27.6978 | 553.9563 | 39 |
| 40 | prefill/Shared.gate/MatMulV3 | 40.0000 | 12.9172 | 516.6873 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 24.2112 | 484.2240 | 41 |
| 42 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 43.5591 | 435.5913 | 42 |
| 43 | prefill/Aux/Transpose | 91.0000 | 4.6759 | 425.5055 | 43 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 13.9947 | 419.8418 | 44 |
| 45 | prefill/PLE/_ple_gate_kernel | 1.0000 | 416.5502 | 416.5502 | 45 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 395.1152 | 395.1152 | 46 |
| 47 | draft1/Aux/UnionSparseGen | 1.0000 | 373.8590 | 373.8590 | 47 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 33.9740 | 339.7405 | 48 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 285.1473 | 285.1473 | 49 |
| 50 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 122.6462 | 245.2923 | 50 |
| 51 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 220.4133 | 220.4133 | 51 |
| 52 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 219.2872 | 219.2872 | 52 |
| 53 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 193.3372 | 193.3372 | 53 |
| 54 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.3148 | 189.4448 | 54 |
| 55 | prefill/Router.cast/Cast | 40.0000 | 4.5955 | 183.8187 | 55 |
| 56 | draft1/Aux/TensorMove | 4.0000 | 43.8925 | 175.5698 | 56 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 170.5875 | 170.5875 | 57 |
| 58 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 165.5283 | 165.5283 | 58 |
| 59 | draft1/Aux/RmsNorm | 4.0000 | 40.5926 | 162.3705 | 59 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2576 | 157.7295 | 60 |
| 61 | draft1/Aux/Add | 8.0000 | 18.0346 | 144.2770 | 61 |
| 62 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 138.4860 | 138.4860 | 62 |
| 63 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 41.6432 | 124.9295 | 63 |
| 64 | draft1/Aux/Slice | 5.0000 | 24.5256 | 122.6278 | 64 |
| 65 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 121.1287 | 121.1287 | 65 |
| 66 | prefill/Aux/SearchSorted | 2.0000 | 59.5589 | 119.1178 | 67 |
| 67 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.5615 | 116.5615 | 66 |
| 68 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 105.1245 | 105.1245 | 68 |
| 69 | prefill/Aux/TensorMove | 2.0000 | 46.1134 | 92.2268 | 69 |
| 70 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 86.5083 | 86.5083 | 70 |
| 71 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 84.5515 | 84.5515 | 71 |
| 72 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 83.8475 | 83.8475 | 72 |
| 73 | draft1/Aux/Mul | 8.0000 | 10.3294 | 82.6348 | 73 |
| 74 | prefill/Aux/GatherV2 | 17.0000 | 4.4922 | 76.3667 | 74 |
| 75 | draft1/Router/MoeGatingTopK | 1.0000 | 75.9993 | 75.9993 | 75 |
| 76 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 75.1978 | 75.1978 | 77 |
| 77 | prefill/Aux/AscendQuantV2 | 10.0000 | 7.5026 | 75.0257 | 76 |
| 78 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.7276 | 71.1828 | 78 |
| 79 | prefill/Aux/Cast | 42.0000 | 1.6765 | 70.4125 | 79 |
| 80 | draft1/QSA.gate/Mul | 1.0000 | 62.2172 | 62.2172 | 80 |
| 81 | draft1/Aux/ConcatD | 4.0000 | 14.7985 | 59.1940 | 81 |
| 82 | draft1/Aux/DynamicMxQuant | 2.0000 | 28.0012 | 56.0023 | 82 |
| 83 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 54.6922 | 54.6922 | 83 |
| 84 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 51.7628 | 51.7628 | 84 |
| 85 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.5206 | 50.4122 | 85 |
| 86 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.1117 | 45.1117 | 86 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.8255 | 44.8255 | 87 |
| 88 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 44.0775 | 44.0775 | 88 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.6027 | 41.6705 | 89 |
| 90 | prefill/Aux/FloorDiv | 15.0000 | 2.7066 | 40.5987 | 90 |
| 91 | prefill/Aux/Add | 16.0000 | 2.4631 | 39.4095 | 91 |
| 92 | prefill/Aux/Fill | 24.0000 | 1.5933 | 38.2402 | 92 |
| 93 | prefill/Aux/Index | 9.0000 | 4.2005 | 37.8045 | 93 |
| 94 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.3763 | 35.3763 | 94 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.0166 | 33.1830 | 95 |
| 96 | draft1/Router/MatMulV3 | 1.0000 | 32.4485 | 32.4485 | 96 |
| 97 | prefill/Aux/SelectV2 | 13.0000 | 2.0010 | 26.0127 | 97 |
| 98 | prefill/Aux/Range | 8.0000 | 3.1854 | 25.4833 | 99 |
| 99 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.3288 | 25.3288 | 98 |
| 100 | prefill/Aux/LogicalAnd | 15.0000 | 1.6476 | 24.7143 | 100 |
| 101 | prefill/Aux/GreaterEqual | 13.0000 | 1.8640 | 24.2318 | 101 |
| 102 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 23.9128 | 23.9128 | 102 |
| 103 | prefill/Aux/Less | 10.0000 | 2.0821 | 20.8207 | 103 |
| 104 | prefill/Aux/FloorMod | 6.0000 | 3.0036 | 18.0213 | 105 |
| 105 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 17.9305 | 17.9305 | 104 |
| 106 | draft1/Aux/GatherV2 | 1.0000 | 17.4908 | 17.4908 | 106 |
| 107 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.8068 | 15.8068 | 107 |
| 108 | prefill/Aux/Mul | 5.0000 | 2.7299 | 13.6493 | 108 |
| 109 | draft1/Aux/Index | 3.0000 | 4.3966 | 13.1898 | 109 |
| 110 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.8032 | 12.8032 | 110 |
| 111 | prefill/Aux/Greater | 7.0000 | 1.8206 | 12.7440 | 111 |
| 112 | draft1/Aux/Sub | 2.0000 | 6.0612 | 12.1223 | 112 |
| 113 | prefill/Aux/ViewCopy | 4.0000 | 2.9801 | 11.9205 | 113 |
| 114 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.4299 | 10.2897 | 114 |
| 115 | prefill/Aux/AxpyV2 | 3.0000 | 3.0794 | 9.2382 | 115 |
| 116 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.9870 | 8.9870 | 116 |
| 117 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.9528 | 8.9528 | 117 |
| 118 | draft1/Aux/Fill | 5.0000 | 1.7816 | 8.9078 | 118 |
| 119 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9448 | 7.9448 | 119 |
| 120 | prefill/Aux/Minimum | 3.0000 | 2.5902 | 7.7705 | 120 |
| 121 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.7367 | 7.7367 | 121 |
| 122 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4753 | 7.4753 | 122 |
| 123 | draft1/Aux/Cast | 3.0000 | 2.3326 | 6.9978 | 124 |
| 124 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.6425 | 6.6425 | 123 |
| 125 | prefill/Aux/MaskedFill | 2.0000 | 3.2918 | 6.5837 | 125 |
| 126 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 6.1480 | 6.1480 | 126 |
| 127 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 5.6102 | 5.6102 | 127 |
| 128 | draft1/Aux/BroadcastTo | 3.0000 | 1.8561 | 5.5683 | 128 |
| 129 | prefill/Aux/Equal | 2.0000 | 2.2838 | 4.5677 | 130 |
| 130 | draft1/Router.cast/Cast | 1.0000 | 4.3830 | 4.3830 | 129 |
| 131 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.2323 | 4.2323 | 131 |
| 132 | prefill/Aux/Cumsum | 2.0000 | 2.0208 | 4.0417 | 132 |
| 133 | prefill/Aux/Slice | 1.0000 | 3.9050 | 3.9050 | 133 |
| 134 | draft1/Aux/IndexPutV2 | 1.0000 | 3.4230 | 3.4230 | 134 |
| 135 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1812 | 3.1812 | 135 |
| 136 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.9845 | 2.9845 | 136 |
| 137 | prefill/Sampling/_post_update_kernel | 1.0000 | 2.8990 | 2.8990 | 137 |
| 138 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4913 | 2.4913 | 138 |
| 139 | prefill/Aux/ZerosLike | 1.0000 | 2.2478 | 2.2478 | 139 |
| 140 | prefill/Aux/BroadcastTo | 1.0000 | 2.1885 | 2.1885 | 140 |
| 141 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1648 | 2.1648 | 141 |
| 142 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1295 | 2.1295 | 142 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7048 | 1.7048 | 143 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 63.1113 | 2524.4539 | 18 |
| 18 | prefill/Router/MoeGatingTopK | 40.0000 | 52.0766 | 2083.0645 | 19 |
| 19 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 1915.3783 | 1915.3783 | 14 |
| 20 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 22 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1633.7425 | 1633.7425 | 21 |
| 22 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.5352 | 1461.4076 | 23 |
| 23 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 1387.7212 | 1387.7212 | 20 |
| 24 | prefill/PLE/_lookup_quantized | 1.0000 | 1191.8700 | 1191.8700 | 26 |
| 25 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7682 | 1167.6818 | 27 |
| 26 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 105.8629 | 1058.6294 | 24 |
| 27 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 85.3046 | 853.0460 | 30 |
| 28 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 25 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 29 |
| 30 | draft1/HC/TextGatedResidual | 3.0000 | 276.9854 | 830.9562 | 28 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 407.6547 | 815.3095 | 31 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 801.0807 | 801.0807 | 32 |
| 33 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 74.1027 | 741.0274 | 42 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 71.8061 | 718.0607 | 33 |
| 35 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.1233 | 604.9326 | 34 |
| 36 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 58.6474 | 586.4740 | 35 |
| 37 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1004 | 573.0114 | 36 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.2134 | 558.6401 | 38 |
| 39 | prefill/Aux/DynamicMxQuant | 20.0000 | 24.2913 | 485.8262 | 39 |
| 40 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.9544 | 478.1771 | 37 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 22.9755 | 459.5098 | 41 |
| 42 | prefill/Aux/Transpose | 91.0000 | 4.4855 | 408.1797 | 43 |
| 43 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 38.6089 | 386.0887 | 48 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.7139 | 381.4173 | 44 |
| 45 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 40 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 334.5031 | 334.5031 | 46 |
| 47 | prefill/PLE/_ple_gate_kernel | 1.0000 | 304.3409 | 304.3409 | 45 |
| 48 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 49 |
| 49 | draft1/Aux/UnionSparseGen | 1.0000 | 267.9875 | 267.9875 | 47 |
| 50 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 20.9226 | 230.1483 | 95 |
| 51 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 111.3044 | 222.6088 | 50 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 203.1245 | 203.1245 | 51 |
| 53 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.3148 | 189.4448 | 54 |
| 54 | draft1/Aux/TensorMove | 4.0000 | 46.3354 | 185.3417 | 56 |
| 55 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 180.9426 | 180.9426 | 53 |
| 56 | prefill/Router.cast/Cast | 40.0000 | 4.4167 | 176.6693 | 55 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 170.5875 | 170.5875 | 57 |
| 58 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 52 |
| 59 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 165.5283 | 165.5283 | 58 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2576 | 157.7295 | 60 |
| 61 | draft1/Aux/RmsNorm | 4.0000 | 33.6954 | 134.7816 | 59 |
| 62 | draft1/Aux/Slice | 5.0000 | 24.5256 | 122.6278 | 64 |
| 63 | prefill/Aux/SearchSorted | 2.0000 | 59.5589 | 119.1178 | 66 |
| 64 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 38.8857 | 116.6570 | 63 |
| 65 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.5615 | 116.5615 | 67 |
| 66 | draft1/Aux/Add | 8.0000 | 14.4243 | 115.3948 | 61 |
| 67 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 115.1743 | 115.1743 | 62 |
| 68 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 108.5097 | 108.5097 | 65 |
| 69 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 116 |
| 70 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 105.1245 | 105.1245 | 68 |
| 71 | draft1/Aux/Mul | 8.0000 | 13.0438 | 104.3507 | 73 |
| 72 | prefill/Aux/TensorMove | 2.0000 | 48.1288 | 96.2577 | 69 |
| 73 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 86.5077 | 86.5077 | 70 |
| 74 | prefill/Aux/GatherV2 | 17.0000 | 4.3727 | 74.3353 | 74 |
| 75 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 71.8061 | 71.8061 | 76 |
| 76 | prefill/Aux/AscendQuantV2 | 10.0000 | 6.8021 | 68.0213 | 77 |
| 77 | prefill/Aux/Cast | 42.0000 | 1.6194 | 68.0136 | 79 |
| 78 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.5229 | 64.5687 | 78 |
| 79 | draft1/Aux/ConcatD | 4.0000 | 15.8400 | 63.3600 | 81 |
| 80 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 63.1113 | 63.1113 | 72 |
| 81 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 57.3844 | 57.3844 | 71 |
| 82 | draft1/QSA.gate/Mul | 1.0000 | 54.7404 | 54.7404 | 80 |
| 83 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.2855 | 52.2855 | 83 |
| 84 | draft1/Router/MoeGatingTopK | 1.0000 | 52.2362 | 52.2362 | 75 |
| 85 | draft1/Aux/DynamicMxQuant | 2.0000 | 24.6165 | 49.2331 | 82 |
| 86 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.4182 | 48.3634 | 85 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.8788 | 44.8788 | 87 |
| 88 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 86 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.5600 | 40.5603 | 89 |
| 90 | prefill/Aux/Add | 16.0000 | 2.3688 | 37.9002 | 91 |
| 91 | prefill/Aux/Fill | 24.0000 | 1.5473 | 37.1358 | 92 |
| 92 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.8347 | 36.8347 | 88 |
| 93 | prefill/Aux/Index | 9.0000 | 4.0286 | 36.2574 | 93 |
| 94 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 102 |
| 95 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.9030 | 35.9030 | 94 |
| 96 | prefill/Aux/FloorDiv | 15.0000 | 2.3841 | 35.7622 | 90 |
| 97 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.4384 | 35.4384 | 84 |
| 98 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 137 |
| 99 | prefill/Aux/SelectV2 | 13.0000 | 1.8855 | 24.5121 | 97 |
| 100 | prefill/Aux/Range | 8.0000 | 3.0335 | 24.2684 | 98 |
| 101 | prefill/Aux/LogicalAnd | 15.0000 | 1.6167 | 24.2505 | 100 |
| 102 | prefill/Aux/GreaterEqual | 13.0000 | 1.7228 | 22.3963 | 101 |
| 103 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 96 |
| 104 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 99 |
| 105 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 126 |
| 106 | prefill/Aux/Less | 10.0000 | 1.9319 | 19.3193 | 103 |
| 107 | draft1/Aux/GatherV2 | 1.0000 | 17.9690 | 17.9690 | 106 |
| 108 | prefill/Aux/FloorMod | 6.0000 | 2.5973 | 15.5838 | 104 |
| 109 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 14.7835 | 14.7835 | 105 |
| 110 | prefill/Aux/Mul | 5.0000 | 2.5931 | 12.9653 | 108 |
| 111 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 12.2066 | 12.2066 | 107 |
| 112 | prefill/Aux/Greater | 7.0000 | 1.7338 | 12.1367 | 111 |
| 113 | draft1/Aux/Index | 3.0000 | 4.0048 | 12.0145 | 109 |
| 114 | prefill/Aux/ViewCopy | 4.0000 | 2.8152 | 11.2607 | 113 |
| 115 | draft1/Aux/Sub | 2.0000 | 5.2786 | 10.5571 | 112 |
| 116 | prefill/Aux/AxpyV2 | 3.0000 | 3.0601 | 9.1803 | 115 |
| 117 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 110 |
| 118 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 2.9926 | 8.9779 | 114 |
| 119 | draft1/Aux/Fill | 5.0000 | 1.7015 | 8.5075 | 118 |
| 120 | prefill/Aux/Minimum | 3.0000 | 2.5178 | 7.5534 | 120 |
| 121 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.5192 | 7.5192 | 117 |
| 122 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.4504 | 7.4504 | 119 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4260 | 7.4260 | 122 |
| 124 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.6067 | 6.6067 | 121 |
| 125 | draft1/Aux/Cast | 3.0000 | 2.1923 | 6.5769 | 123 |
| 126 | prefill/Aux/MaskedFill | 2.0000 | 3.1807 | 6.3614 | 125 |
| 127 | draft1/Aux/AscendQuantV2 | 1.0000 | 5.9364 | 5.9364 | 124 |
| 128 | draft1/Aux/BroadcastTo | 3.0000 | 1.8216 | 5.4647 | 128 |
| 129 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 5.2155 | 5.2155 | 127 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.1180 | 4.2360 | 129 |
| 131 | draft1/Router.cast/Cast | 1.0000 | 4.1867 | 4.1867 | 130 |
| 132 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.9702 | 3.9702 | 131 |
| 133 | prefill/Aux/Slice | 1.0000 | 3.9050 | 3.9050 | 133 |
| 134 | prefill/Aux/Cumsum | 2.0000 | 1.9241 | 3.8482 | 132 |
| 135 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1309 | 3.1309 | 135 |
| 136 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0810 | 3.0810 | 134 |
| 137 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.9443 | 2.9443 | 136 |
| 138 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4093 | 2.4093 | 138 |
| 139 | prefill/Aux/ZerosLike | 1.0000 | 2.2095 | 2.2095 | 139 |
| 140 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1648 | 2.1648 | 141 |
| 141 | prefill/Aux/BroadcastTo | 1.0000 | 2.1470 | 2.1470 | 140 |
| 142 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 1.9663 | 1.9663 | 142 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7048 | 1.7048 | 143 |

</details>

### F3 · Top16 · P 单次 forward · 调度 chunk 含 MTP

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 277.3624 | 22466.3524 | 1 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 1954.8770 | 19548.7698 | 2 |
| 3 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 487.2961 | 14618.8822 | 3 |
| 4 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 334.5031 | 13380.1232 | 4 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 337.0595 | 10111.7857 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 167.2056 | 10032.3349 | 6 |
| 7 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 942.1672 | 9421.6722 | 7 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 110.8593 | 8868.7452 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 180.3900 | 7215.5992 | 9 |
| 10 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 10 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 196.6279 | 5898.8383 | 11 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 276.9854 | 5539.7088 | 12 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 116.4677 | 4658.7082 | 13 |
| 14 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 112.2247 | 3366.7403 | 14 |
| 15 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.5559 | 3346.6779 | 15 |
| 16 | prefill/Aux/UnionSparseGen | 10.0000 | 280.6932 | 2806.9323 | 16 |

T_stage = Top16 + Tail − O + G = 147971.9322 + 33737.3895 − 268.4058 + 9744.0752 = **191184.9910 µs**。W=181709.3217，U=181440.9159。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 63.1113 | 2524.4539 | 17 |
| 18 | prefill/Router/MoeGatingTopK | 40.0000 | 52.0766 | 2083.0645 | 18 |
| 19 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 1872.0140 | 1872.0140 | 19 |
| 20 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 20 |
| 21 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1633.7425 | 1633.7425 | 21 |
| 22 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.5352 | 1461.4076 | 22 |
| 23 | prefill/PLE/_lookup_quantized | 1.0000 | 1191.8700 | 1191.8700 | 24 |
| 24 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7682 | 1167.6818 | 25 |
| 25 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 105.8629 | 1058.6294 | 26 |
| 26 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 1001.0711 | 1001.0711 | 23 |
| 27 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 85.3046 | 853.0460 | 27 |
| 28 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 28 |
| 29 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 29 |
| 30 | draft1/HC/TextGatedResidual | 3.0000 | 276.9854 | 830.9562 | 30 |
| 31 | draft1/QSA.projection/MatMulV3 | 2.0000 | 407.6547 | 815.3095 | 31 |
| 32 | prefill/PLE/MatMulV3 | 1.0000 | 801.0807 | 801.0807 | 32 |
| 33 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 74.1027 | 741.0274 | 33 |
| 34 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 71.8061 | 718.0607 | 34 |
| 35 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.1233 | 604.9326 | 35 |
| 36 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 58.6474 | 586.4740 | 36 |
| 37 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1004 | 573.0114 | 37 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.2134 | 558.6401 | 38 |
| 39 | prefill/Aux/DynamicMxQuant | 20.0000 | 24.2913 | 485.8262 | 39 |
| 40 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.9544 | 478.1771 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 22.9755 | 459.5098 | 41 |
| 42 | prefill/Aux/Transpose | 91.0000 | 4.4855 | 408.1797 | 42 |
| 43 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 38.6089 | 386.0887 | 43 |
| 44 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.7139 | 381.4173 | 44 |
| 45 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 45 |
| 46 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 334.5031 | 334.5031 | 46 |
| 47 | prefill/PLE/_ple_gate_kernel | 1.0000 | 304.3409 | 304.3409 | 47 |
| 48 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 48 |
| 49 | draft1/Aux/UnionSparseGen | 1.0000 | 267.9875 | 267.9875 | 49 |
| 50 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 20.9226 | 230.1483 | 50 |
| 51 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 111.3044 | 222.6088 | 51 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 203.1245 | 203.1245 | 52 |
| 53 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.3148 | 189.4448 | 53 |
| 54 | draft1/Aux/TensorMove | 4.0000 | 46.3354 | 185.3417 | 54 |
| 55 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 180.9426 | 180.9426 | 55 |
| 56 | prefill/Router.cast/Cast | 40.0000 | 4.4167 | 176.6693 | 56 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 170.5875 | 170.5875 | 57 |
| 58 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 58 |
| 59 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 165.5283 | 165.5283 | 59 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2576 | 157.7295 | 60 |
| 61 | draft1/Aux/RmsNorm | 4.0000 | 33.6954 | 134.7816 | 61 |
| 62 | draft1/Aux/Slice | 5.0000 | 24.5256 | 122.6278 | 62 |
| 63 | prefill/Aux/SearchSorted | 2.0000 | 59.5589 | 119.1178 | 63 |
| 64 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 38.8857 | 116.6570 | 64 |
| 65 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.5615 | 116.5615 | 65 |
| 66 | draft1/Aux/Add | 8.0000 | 14.4243 | 115.3948 | 66 |
| 67 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 115.1743 | 115.1743 | 67 |
| 68 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 108.5097 | 108.5097 | 68 |
| 69 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 69 |
| 70 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 105.1245 | 105.1245 | 70 |
| 71 | draft1/Aux/Mul | 8.0000 | 13.0438 | 104.3507 | 71 |
| 72 | prefill/Aux/TensorMove | 2.0000 | 48.1288 | 96.2577 | 72 |
| 73 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 86.5077 | 86.5077 | 73 |
| 74 | prefill/Aux/GatherV2 | 17.0000 | 4.3727 | 74.3353 | 74 |
| 75 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 71.8061 | 71.8061 | 75 |
| 76 | prefill/Aux/AscendQuantV2 | 10.0000 | 6.8021 | 68.0213 | 76 |
| 77 | prefill/Aux/Cast | 42.0000 | 1.6194 | 68.0136 | 77 |
| 78 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.5229 | 64.5687 | 78 |
| 79 | draft1/Aux/ConcatD | 4.0000 | 15.8400 | 63.3600 | 79 |
| 80 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 63.1113 | 63.1113 | 80 |
| 81 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 57.3844 | 57.3844 | 81 |
| 82 | draft1/QSA.gate/Mul | 1.0000 | 54.7404 | 54.7404 | 82 |
| 83 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.2855 | 52.2855 | 83 |
| 84 | draft1/Router/MoeGatingTopK | 1.0000 | 52.2362 | 52.2362 | 84 |
| 85 | draft1/Aux/DynamicMxQuant | 2.0000 | 24.6165 | 49.2331 | 85 |
| 86 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.4182 | 48.3634 | 86 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.8788 | 44.8788 | 87 |
| 88 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 88 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.5600 | 40.5603 | 89 |
| 90 | prefill/Aux/Add | 16.0000 | 2.3688 | 37.9002 | 90 |
| 91 | prefill/Aux/Fill | 24.0000 | 1.5473 | 37.1358 | 91 |
| 92 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.8347 | 36.8347 | 92 |
| 93 | prefill/Aux/Index | 9.0000 | 4.0286 | 36.2574 | 93 |
| 94 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 94 |
| 95 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.9030 | 35.9030 | 95 |
| 96 | prefill/Aux/FloorDiv | 15.0000 | 2.3841 | 35.7622 | 96 |
| 97 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.4384 | 35.4384 | 97 |
| 98 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 98 |
| 99 | prefill/Aux/SelectV2 | 13.0000 | 1.8855 | 24.5121 | 99 |
| 100 | prefill/Aux/Range | 8.0000 | 3.0335 | 24.2684 | 100 |
| 101 | prefill/Aux/LogicalAnd | 15.0000 | 1.6167 | 24.2505 | 101 |
| 102 | prefill/Aux/GreaterEqual | 13.0000 | 1.7228 | 22.3963 | 102 |
| 103 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 103 |
| 104 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 104 |
| 105 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 105 |
| 106 | prefill/Aux/Less | 10.0000 | 1.9319 | 19.3193 | 106 |
| 107 | draft1/Aux/GatherV2 | 1.0000 | 17.9690 | 17.9690 | 107 |
| 108 | prefill/Aux/FloorMod | 6.0000 | 2.5973 | 15.5838 | 108 |
| 109 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 14.7835 | 14.7835 | 109 |
| 110 | prefill/Aux/Mul | 5.0000 | 2.5931 | 12.9653 | 110 |
| 111 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 12.2066 | 12.2066 | 111 |
| 112 | prefill/Aux/Greater | 7.0000 | 1.7338 | 12.1367 | 112 |
| 113 | draft1/Aux/Index | 3.0000 | 4.0048 | 12.0145 | 113 |
| 114 | prefill/Aux/ViewCopy | 4.0000 | 2.8152 | 11.2607 | 114 |
| 115 | draft1/Aux/Sub | 2.0000 | 5.2786 | 10.5571 | 115 |
| 116 | prefill/Aux/AxpyV2 | 3.0000 | 3.0601 | 9.1803 | 116 |
| 117 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 117 |
| 118 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 2.9926 | 8.9779 | 118 |
| 119 | draft1/Aux/Fill | 5.0000 | 1.7015 | 8.5075 | 119 |
| 120 | prefill/Aux/Minimum | 3.0000 | 2.5178 | 7.5534 | 120 |
| 121 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.5192 | 7.5192 | 121 |
| 122 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.4504 | 7.4504 | 122 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4260 | 7.4260 | 123 |
| 124 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.6067 | 6.6067 | 124 |
| 125 | draft1/Aux/Cast | 3.0000 | 2.1923 | 6.5769 | 125 |
| 126 | prefill/Aux/MaskedFill | 2.0000 | 3.1807 | 6.3614 | 126 |
| 127 | draft1/Aux/AscendQuantV2 | 1.0000 | 5.9364 | 5.9364 | 127 |
| 128 | draft1/Aux/BroadcastTo | 3.0000 | 1.8216 | 5.4647 | 128 |
| 129 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 5.2155 | 5.2155 | 129 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.1180 | 4.2360 | 130 |
| 131 | draft1/Router.cast/Cast | 1.0000 | 4.1867 | 4.1867 | 131 |
| 132 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.9702 | 3.9702 | 132 |
| 133 | prefill/Aux/Slice | 1.0000 | 3.9050 | 3.9050 | 133 |
| 134 | prefill/Aux/Cumsum | 2.0000 | 1.9241 | 3.8482 | 134 |
| 135 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1309 | 3.1309 | 135 |
| 136 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0810 | 3.0810 | 136 |
| 137 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.9443 | 2.9443 | 137 |
| 138 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4093 | 2.4093 | 138 |
| 139 | prefill/Aux/ZerosLike | 1.0000 | 2.2095 | 2.2095 | 139 |
| 140 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1648 | 2.1648 | 140 |
| 141 | prefill/Aux/BroadcastTo | 1.0000 | 2.1470 | 2.1470 | 141 |
| 142 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 1.9663 | 1.9663 | 142 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7048 | 1.7048 | 143 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
