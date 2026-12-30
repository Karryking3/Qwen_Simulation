# c8/16k-1-pure-p · P 单次 forward · 调度 chunk 含 MTP

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 6。KV 容量 4679417 token，采样峰值 0.4715%。P 命中采样 disabled%，正式全程 0.0000%。
评分窗口 total，计入 444 条。D 客户端 actual —，MTP 全程代理 —%。总窗 TPS 37622.2591。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 2.3 | 111 | 444 | 1/0 | 0.47 | 609.6 | — | 37622.2591 | 0 | 实测 |
| Braw | 2.3000 | 111 | 444 | 1.0000/110 | 0.3501 | 91714.3438 | — | 15644.8796 | -58.4159 | SLO |
| Bcal | 2.3000 | 111 | 444 | 0.9892/1 | 0.3501 | 430.4545 | — | 37684.3237 | 0.1650 | 条件可行 |
| V1.5 | 2.3000 | 111 | 444 | 0.8925/0 | 0.3501 | 387.9469 | — | 37692.5519 | 0.1868 | 条件可行 |
| F0-limit | 2.3000 | 111 | 444 | 0.8115/0 | 0.3501 | 352.6706 | — | 37699.5977 | 0.2056 | 条件可行 |
| F3 | 2.8211 | 128 | 512 | 0.9949/1 | 0.3501 | 353.5682 | — | 46219.6816 | 22.8520 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 8192 | 8192 | 1 | 10 | 1.0000 | 0 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 8192 / 8192 / 1</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81 | 383.0147 | 31024.1890 |
| 2 | prefill/Routed.GMM1/GroupedMatmul | 40 | 410.9471 | 16437.8850 |
| 3 | prefill/QSA/GenericBlockSparseAttention | 10 | 1596.7265 | 15967.2650 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 487.4534 | 14623.6030 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 456.5263 | 13695.7900 |
| 6 | prefill/GDN.projection/MatMulV3 | 60 | 175.7279 | 10543.6710 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 122.2934 | 9783.4720 |
| 8 | prefill/Routed.GMM2/GroupedMatmul | 40 | 221.0325 | 8841.2990 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40 | 194.1215 | 7764.8590 |
| 10 | prefill/GDN/CausalConv1d | 30 | 231.8176 | 6954.5270 |
| 11 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 140.8802 | 5635.2080 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20 | 276.7810 | 5535.6200 |
| 13 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 136.8273 | 4104.8200 |
| 14 | prefill/Aux/UnionSparseGen | 10 | 367.8591 | 3678.5910 |
| 15 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 114.5998 | 3437.9940 |
| 16 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 339.8247 | 3398.2470 |
| 17 | prefill/Routed.activation/SwigluGroupQuant | 40 | 84.7823 | 3391.2920 |
| 18 | prefill/Router/MoeGatingTopK | 40 | 75.7314 | 3029.2580 |
| 19 | prefill/PLE/_ple_conv_kernel | 1 | 1852.1360 | 1852.1360 |
| 20 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 45.3670 | 1814.6810 |
| 21 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 43.5666 | 1742.6640 |
| 22 | draft1/QSA/GenericBlockSparseAttention | 1 | 1700.1120 | 1700.1120 |
| 23 | prefill/QSA/_qsa_main_q_gate_kernel | 10 | 143.3556 | 1433.5560 |
| 24 | prefill/PLE/_lookup_quantized | 1 | 1350.6540 | 1350.6540 |
| 25 | prefill/Router/MatMulV3 | 40 | 32.3231 | 1292.9220 |
| 26 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10 | 116.3586 | 1163.5860 |
| 27 | draft1/HC/TextGatedResidual | 3 | 383.7077 | 1151.1230 |
| 28 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 25.2527 | 1010.1090 |
| 29 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10 | 85.8266 | 858.2660 |
| 30 | draft1/QSA.projection/MatMulV3 | 2 | 403.5195 | 807.0390 |
| 31 | prefill/PLE/MatMulV3 | 1 | 801.3920 | 801.3920 |
| 32 | prefill/Shared.quant/DynamicMxQuant | 40 | 18.2157 | 728.6270 |
| 33 | prefill/QSA/_qsa_qli_query_kernel | 10 | 70.3411 | 703.4110 |
| 34 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 22.3393 | 670.1780 |
| 35 | prefill/Aux/DynamicMxQuant | 20 | 30.7707 | 615.4140 |
| 36 | prefill/Shared.activation/SwigluGroupQuant | 40 | 15.3581 | 614.3220 |
| 37 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 186.1503 | 558.4510 |
| 38 | prefill/Shared.gate/MatMulV3 | 40 | 13.0469 | 521.8760 |
| 39 | prefill/QSA.projection.quant/DynamicMxQuant | 20 | 24.3751 | 487.5020 |
| 40 | prefill/QSA/_qsa_main_kv_c8_kernel | 10 | 43.4819 | 434.8190 |
| 41 | prefill/GDN/fused_gdn_gating_kernel | 30 | 14.0789 | 422.3660 |
| 42 | prefill/Aux/Transpose | 91 | 4.6246 | 420.8370 |
| 43 | prefill/PLE/_ple_gate_kernel | 1 | 415.1550 | 415.1550 |
| 44 | draft1/Routed.GMM1/GroupedMatmul | 1 | 412.7220 | 412.7220 |
| 45 | draft1/Aux/UnionSparseGen | 1 | 350.3580 | 350.3580 |
| 46 | prefill/QSA/_qsa_idx_k_compress_kernel | 10 | 33.8060 | 338.0600 |
| 47 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 29.5825 | 295.8250 |
| 48 | prefill/Logits/MatMulV3 | 1 | 283.5060 | 283.5060 |
| 49 | draft1/QSA.Indexer/LightningIndexerV2 | 1 | 272.1440 | 272.1440 |
| 50 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 122.8595 | 245.7190 |
| 51 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1 | 220.3700 | 220.3700 |
| 52 | draft1/Routed.GMM2/GroupedMatmul | 1 | 219.5680 | 219.5680 |
| 53 | prefill/Aux/SearchSorted | 2 | 101.0665 | 202.1330 |
| 54 | draft1/Router/MoeInitRoutingV3 | 1 | 192.2370 | 192.2370 |
| 55 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 190.2600 | 190.2600 |
| 56 | prefill/Router.cast/Cast | 40 | 4.6514 | 186.0580 |
| 57 | draft1/Aux/TensorMove | 4 | 44.5397 | 178.1590 |
| 58 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1 | 168.3160 | 168.3160 |
| 59 | prefill/GDN/_gather_ssm_states_kernel | 30 | 5.4979 | 164.9360 |
| 60 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1 | 159.5830 | 159.5830 |
| 61 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 5.2389 | 157.1680 |
| 62 | draft1/Aux/RmsNorm | 4 | 38.8935 | 155.5740 |
| 63 | draft1/Aux/Add | 8 | 18.0764 | 144.6110 |
| 64 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 138.9010 | 138.9010 |
| 65 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 44.9893 | 134.9680 |
| 66 | draft1/Aux/Slice | 5 | 24.6876 | 123.4380 |
| 67 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1 | 120.1370 | 120.1370 |
| 68 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1 | 115.4780 | 115.4780 |
| 69 | prefill/Aux/TensorMove | 2 | 46.3775 | 92.7550 |
| 70 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1 | 87.3580 | 87.3580 |
| 71 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 85.3450 | 85.3450 |
| 72 | draft1/Routed.activation/SwigluGroupQuant | 1 | 83.9620 | 83.9620 |
| 73 | draft1/Aux/Mul | 8 | 10.4424 | 83.5390 |
| 74 | prefill/Aux/GatherV2 | 17 | 4.5520 | 77.3840 |
| 75 | draft1/Router/MoeGatingTopK | 1 | 76.4660 | 76.4660 |
| 76 | prefill/Aux/AscendQuantV2 | 10 | 7.5358 | 75.3580 |
| 77 | prefill/Aux/Cast | 42 | 1.6490 | 69.2600 |
| 78 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 22.9883 | 68.9650 |
| 79 | draft1/QSA.gate/Mul | 1 | 62.7840 | 62.7840 |
| 80 | draft1/Aux/DynamicMxQuant | 2 | 31.1490 | 62.2980 |
| 81 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 55.6800 | 55.6800 |
| 82 | prefill/Aux/ClipByValueV2 | 20 | 2.5941 | 51.8830 |
| 83 | draft1/Aux/ConcatD | 4 | 12.8413 | 51.3650 |
| 84 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 51.2860 | 51.2860 |
| 85 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 45.0750 | 45.0750 |
| 86 | prefill/Aux/Tile | 1 | 44.5000 | 44.5000 |
| 87 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 43.9600 | 43.9600 |
| 88 | prefill/Aux/Sub | 26 | 1.6430 | 42.7190 |
| 89 | prefill/Aux/FloorDiv | 15 | 2.7209 | 40.8130 |
| 90 | prefill/Aux/Fill | 25 | 1.5826 | 39.5660 |
| 91 | prefill/Aux/Add | 16 | 2.4334 | 38.9350 |
| 92 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 3.3470 | 36.8170 |
| 93 | prefill/Aux/Index | 9 | 4.0307 | 36.2760 |
| 94 | draft1/QSA.gate/Sigmoid | 1 | 36.2500 | 36.2500 |
| 95 | draft1/Router/MatMulV3 | 1 | 32.6890 | 32.6890 |
| 96 | prefill/Aux/SelectV2 | 13 | 2.0496 | 26.6450 |
| 97 | prefill/Aux/Range | 8 | 3.1587 | 25.2700 |
| 98 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 25.0420 | 25.0420 |
| 99 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 24.9170 | 24.9170 |
| 100 | prefill/Aux/LogicalAnd | 15 | 1.6611 | 24.9170 |
| 101 | prefill/Aux/GreaterEqual | 13 | 1.8842 | 24.4950 |
| 102 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 23.2110 | 23.2110 |
| 103 | prefill/Aux/Less | 10 | 2.0493 | 20.4930 |
| 104 | draft1/Aux/GatherV2 | 1 | 17.8700 | 17.8700 |
| 105 | prefill/Aux/FloorMod | 6 | 2.9757 | 17.8540 |
| 106 | draft1/Shared.quant/DynamicMxQuant | 1 | 17.7840 | 17.7840 |
| 107 | draft1/Shared.activation/SwigluGroupQuant | 1 | 14.8570 | 14.8570 |
| 108 | prefill/Aux/_apply_write_kernel | 5 | 2.8484 | 14.2420 |
| 109 | prefill/Aux/Mul | 5 | 2.7074 | 13.5370 |
| 110 | draft1/Shared.gate/MatMulV3 | 1 | 13.4000 | 13.4000 |
| 111 | prefill/Aux/Greater | 7 | 1.8524 | 12.9670 |
| 112 | draft1/Aux/Index | 3 | 4.2680 | 12.8040 |
| 113 | draft1/Aux/Sub | 2 | 5.8935 | 11.7870 |
| 114 | prefill/Aux/ViewCopy | 4 | 2.9025 | 11.6100 |
| 115 | prefill/Aux/_token_request_mapping_kernel | 3 | 3.4817 | 10.4450 |
| 116 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 9.4400 | 9.4400 |
| 117 | prefill/Aux/AxpyV2 | 3 | 3.0890 | 9.2670 |
| 118 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 9.0240 | 9.0240 |
| 119 | draft1/Aux/Fill | 5 | 1.7826 | 8.9130 |
| 120 | prefill/Sampling/_categorical_sample_kernel | 1 | 7.8900 | 7.8900 |
| 121 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 7.7750 | 7.7750 |
| 122 | prefill/Aux/Minimum | 3 | 2.5603 | 7.6810 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.5380 | 7.5380 |
| 124 | draft1/Aux/AscendQuantV2 | 1 | 6.7520 | 6.7520 |
| 125 | prefill/Aux/MaskedFill | 2 | 3.2980 | 6.5960 |
| 126 | draft1/Aux/Cast | 3 | 2.1313 | 6.3940 |
| 127 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1 | 5.3650 | 5.3650 |
| 128 | prefill/Aux/ZerosLike | 2 | 2.6705 | 5.3410 |
| 129 | draft1/Aux/BroadcastTo | 3 | 1.7317 | 5.1950 |
| 130 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 5.1790 | 5.1790 |
| 131 | prefill/Aux/Equal | 2 | 2.5425 | 5.0850 |
| 132 | prefill/Aux/Cumsum | 2 | 2.3160 | 4.6320 |
| 133 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 4.3200 | 4.3200 |
| 134 | draft1/Router.cast/Cast | 1 | 4.1220 | 4.1220 |
| 135 | draft1/Aux/IndexPutV2 | 1 | 3.8340 | 3.8340 |
| 136 | prefill/Aux/Slice | 1 | 3.4500 | 3.4500 |
| 137 | prefill/Sampling/_post_update_kernel | 1 | 3.0290 | 3.0290 |
| 138 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.0220 | 3.0220 |
| 139 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.4920 | 2.4920 |
| 140 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.4910 | 2.4910 |
| 141 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.1820 | 2.1820 |
| 142 | prefill/Aux/BroadcastTo | 1 | 2.0110 | 2.0110 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 1.6390 | 1.6390 |

</details>

### observed · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 383.6785 | 31077.9547 | 新 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 2097.9649 | 20979.6492 | 新 |
| 3 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 410.1815 | 16407.2618 | 新 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 491.7678 | 14753.0327 | 新 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 460.4727 | 13814.1811 | 新 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 177.0827 | 10624.9632 | 新 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 122.6431 | 9811.4463 | 新 |
| 8 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 221.1690 | 8846.7600 | 新 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 193.9479 | 7757.9159 | 新 |
| 10 | prefill/GDN/CausalConv1d | 30.0000 | 234.7273 | 7041.8202 | 新 |
| 11 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 141.0145 | 5640.5786 | 新 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 281.1080 | 5622.1596 | 新 |
| 13 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 442.4473 | 4424.4726 | 新 |
| 14 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 137.0081 | 4110.2416 | 新 |
| 15 | prefill/Aux/UnionSparseGen | 10.0000 | 379.5559 | 3795.5593 | 新 |
| 16 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 114.6550 | 3439.6511 | 新 |

T_stage = Top16 + Tail − O + G = 168147.6479 + 38149.9658 − 774.8767 + 10756.5865 = **216279.3235 µs**。W=206297.6137，U=205522.7370。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 84.9148 | 3396.5903 | 新 |
| 18 | prefill/Router/MoeGatingTopK | 40.0000 | 75.9907 | 3039.6277 | 新 |
| 19 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 2261.3532 | 2261.3532 | 新 |
| 20 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1852.9914 | 1852.9914 | 新 |
| 21 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.5910 | 1823.6384 | 新 |
| 22 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.4447 | 1737.7896 | 新 |
| 23 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 143.8765 | 1438.7651 | 新 |
| 24 | prefill/PLE/_lookup_quantized | 1.0000 | 1351.1960 | 1351.1960 | 新 |
| 25 | prefill/Router/MatMulV3 | 40.0000 | 32.1854 | 1287.4152 | 新 |
| 26 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 117.1909 | 1171.9091 | 新 |
| 27 | draft1/HC/TextGatedResidual | 3.0000 | 385.2140 | 1155.6421 | 新 |
| 28 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.3817 | 1015.2679 | 新 |
| 29 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 84.8397 | 848.3967 | 新 |
| 30 | draft1/QSA.projection/MatMulV3 | 2.0000 | 420.5600 | 841.1199 | 新 |
| 31 | prefill/PLE/MatMulV3 | 1.0000 | 801.2468 | 801.2468 | 新 |
| 32 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2121 | 728.4852 | 新 |
| 33 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 71.5266 | 715.2658 | 新 |
| 34 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.4275 | 672.8252 | 新 |
| 35 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.4815 | 619.2607 | 新 |
| 36 | prefill/Aux/DynamicMxQuant | 20.0000 | 29.3758 | 587.5156 | 新 |
| 37 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 191.2787 | 573.8361 | 新 |
| 38 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 56.9642 | 569.6419 | 新 |
| 39 | prefill/Shared.gate/MatMulV3 | 40.0000 | 13.0788 | 523.1515 | 新 |
| 40 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 24.2636 | 485.2727 | 新 |
| 41 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 44.2093 | 442.0933 | 新 |
| 42 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 14.0973 | 422.9176 | 新 |
| 43 | prefill/Aux/Transpose | 91.0000 | 4.6289 | 421.2318 | 新 |
| 44 | prefill/PLE/_ple_gate_kernel | 1.0000 | 415.5724 | 415.5724 | 新 |
| 45 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 407.5989 | 407.5989 | 新 |
| 46 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 398.9651 | 398.9651 | 新 |
| 47 | draft1/Aux/UnionSparseGen | 1.0000 | 359.4712 | 359.4712 | 新 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 34.2882 | 342.8816 | 新 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 285.7912 | 285.7912 | 新 |
| 50 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 123.1901 | 246.3801 | 新 |
| 51 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 224.8360 | 224.8360 | 新 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 221.6559 | 221.6559 | 新 |
| 53 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 193.4228 | 193.4228 | 新 |
| 54 | prefill/Router.cast/Cast | 40.0000 | 4.5868 | 183.4715 | 新 |
| 55 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.9249 | 177.7460 | 新 |
| 56 | draft1/Aux/TensorMove | 4.0000 | 44.3597 | 177.4386 | 新 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 169.1194 | 169.1194 | 新 |
| 58 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 159.6268 | 159.6268 | 新 |
| 59 | draft1/Aux/RmsNorm | 4.0000 | 39.8163 | 159.2653 | 新 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2239 | 156.7169 | 新 |
| 61 | draft1/Aux/Add | 8.0000 | 18.2607 | 146.0857 | 新 |
| 62 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 140.2613 | 140.2613 | 新 |
| 63 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 43.1178 | 129.3533 | 新 |
| 64 | draft1/Aux/Slice | 5.0000 | 24.4727 | 122.3637 | 新 |
| 65 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 119.5716 | 119.5716 | 新 |
| 66 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.5813 | 116.5813 | 新 |
| 67 | prefill/Aux/SearchSorted | 2.0000 | 52.5884 | 105.1768 | 新 |
| 68 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 92.8835 | 92.8835 | 新 |
| 69 | prefill/Aux/TensorMove | 2.0000 | 46.1601 | 92.3201 | 新 |
| 70 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 85.9686 | 85.9686 | 新 |
| 71 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 85.3406 | 85.3406 | 新 |
| 72 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 84.8388 | 84.8388 | 新 |
| 73 | draft1/Aux/Mul | 8.0000 | 10.3610 | 82.8880 | 新 |
| 74 | prefill/Aux/GatherV2 | 17.0000 | 4.5702 | 77.6937 | 新 |
| 75 | draft1/Router/MoeGatingTopK | 1.0000 | 77.5646 | 77.5646 | 新 |
| 76 | prefill/Aux/AscendQuantV2 | 10.0000 | 7.5400 | 75.4000 | 新 |
| 77 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.9046 | 71.7138 | 新 |
| 78 | prefill/Aux/Cast | 42.0000 | 1.6501 | 69.3026 | 新 |
| 79 | draft1/QSA.gate/Mul | 1.0000 | 61.8808 | 61.8808 | 新 |
| 80 | draft1/Aux/DynamicMxQuant | 2.0000 | 29.8124 | 59.6247 | 新 |
| 81 | draft1/Aux/ConcatD | 4.0000 | 14.7773 | 59.1090 | 新 |
| 82 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 54.8542 | 54.8542 | 新 |
| 83 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 53.9474 | 53.9474 | 新 |
| 84 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 51.8088 | 51.8088 | 新 |
| 85 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.5311 | 50.6224 | 新 |
| 86 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.9010 | 45.9010 | 新 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.2499 | 44.2499 | 新 |
| 88 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.4384 | 43.4384 | 新 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.6564 | 43.0669 | 新 |
| 90 | prefill/Aux/FloorDiv | 15.0000 | 2.7387 | 41.0806 | 新 |
| 91 | prefill/Aux/Add | 16.0000 | 2.4598 | 39.3564 | 新 |
| 92 | prefill/Aux/Fill | 24.5000 | 1.5633 | 38.3011 | 新 |
| 93 | prefill/Aux/Index | 9.0000 | 4.1009 | 36.9077 | 新 |
| 94 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.9130 | 35.9130 | 新 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 2.9858 | 32.8438 | 新 |
| 96 | draft1/Router/MatMulV3 | 1.0000 | 32.6490 | 32.6490 | 新 |
| 97 | prefill/Aux/SelectV2 | 13.0000 | 2.0254 | 26.3300 | 新 |
| 98 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.6670 | 25.6670 | 新 |
| 99 | prefill/Aux/LogicalAnd | 15.0000 | 1.6153 | 24.2296 | 新 |
| 100 | prefill/Aux/Range | 8.0000 | 3.0223 | 24.1781 | 新 |
| 101 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 23.7155 | 23.7155 | 新 |
| 102 | prefill/Aux/GreaterEqual | 13.0000 | 1.8182 | 23.6360 | 新 |
| 103 | prefill/Aux/Less | 10.0000 | 2.0251 | 20.2514 | 新 |
| 104 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.6277 | 18.6277 | 新 |
| 105 | draft1/Aux/GatherV2 | 1.0000 | 17.9290 | 17.9290 | 新 |
| 106 | prefill/Aux/FloorMod | 6.0000 | 2.9863 | 17.9175 | 新 |
| 107 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.7264 | 15.7264 | 新 |
| 108 | prefill/Aux/Mul | 5.0000 | 2.6732 | 13.3660 | 新 |
| 109 | draft1/Aux/Index | 3.0000 | 4.4221 | 13.2664 | 新 |
| 110 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.9770 | 12.9770 | 新 |
| 111 | prefill/Aux/Greater | 7.0000 | 1.8295 | 12.8066 | 新 |
| 112 | prefill/Aux/ViewCopy | 4.0000 | 2.9886 | 11.9545 | 新 |
| 113 | draft1/Aux/Sub | 2.0000 | 5.9507 | 11.9014 | 新 |
| 114 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.4605 | 10.3815 | 新 |
| 115 | prefill/Aux/AxpyV2 | 3.0000 | 3.1012 | 9.3035 | 新 |
| 116 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 9.1333 | 9.1333 | 新 |
| 117 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 9.1047 | 9.1047 | 新 |
| 118 | draft1/Aux/Fill | 5.0000 | 1.7845 | 8.9223 | 新 |
| 119 | prefill/Aux/_apply_write_kernel | 3.0000 | 2.8616 | 8.5847 | 新 |
| 120 | prefill/Aux/Minimum | 3.0000 | 2.7333 | 8.2000 | 新 |
| 121 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9470 | 7.9470 | 新 |
| 122 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.8699 | 7.8699 | 新 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3773 | 7.3773 | 新 |
| 124 | draft1/Aux/AscendQuantV2 | 1.0000 | 7.1797 | 7.1797 | 新 |
| 125 | draft1/Aux/Cast | 3.0000 | 2.2287 | 6.6860 | 新 |
| 126 | prefill/Aux/MaskedFill | 2.0000 | 3.3026 | 6.6052 | 新 |
| 127 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.7147 | 5.7147 | 新 |
| 128 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 5.5079 | 5.5079 | 新 |
| 129 | draft1/Aux/BroadcastTo | 3.0000 | 1.8236 | 5.4708 | 新 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.3830 | 4.7659 | 新 |
| 131 | prefill/Aux/Cumsum | 2.0000 | 2.3117 | 4.6234 | 新 |
| 132 | draft1/Router.cast/Cast | 1.0000 | 4.2834 | 4.2834 | 新 |
| 133 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.2515 | 4.2515 | 新 |
| 134 | prefill/Aux/Slice | 1.0000 | 3.7972 | 3.7972 | 新 |
| 135 | draft1/Aux/IndexPutV2 | 1.0000 | 3.6181 | 3.6181 | 新 |
| 136 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.5065 | 3.5065 | 新 |
| 137 | prefill/Aux/ZerosLike | 1.5000 | 2.3105 | 3.4658 | 新 |
| 138 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0558 | 3.0558 | 新 |
| 139 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4540 | 2.4540 | 新 |
| 140 | prefill/Aux/BroadcastTo | 1.0000 | 2.3733 | 2.3733 | 新 |
| 141 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1993 | 2.1993 | 新 |
| 142 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1916 | 2.1916 | 新 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.6418 | 1.6418 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 84.7067 | 3388.2684 | 17 |
| 18 | prefill/Router/MoeGatingTopK | 40.0000 | 75.7406 | 3029.6259 | 18 |
| 19 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 2261.0182 | 2261.0182 | 19 |
| 20 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1851.2651 | 1851.2651 | 20 |
| 21 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.4619 | 1818.4743 | 21 |
| 22 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.3898 | 1735.5924 | 22 |
| 23 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 143.3793 | 1433.7926 | 23 |
| 24 | prefill/PLE/_lookup_quantized | 1.0000 | 1350.9263 | 1350.9263 | 24 |
| 25 | prefill/Router/MatMulV3 | 40.0000 | 32.1283 | 1285.1333 | 25 |
| 26 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7342 | 1167.3421 | 26 |
| 27 | draft1/HC/TextGatedResidual | 3.0000 | 382.8490 | 1148.5471 | 27 |
| 28 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.3137 | 1012.5467 | 28 |
| 29 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 85.1169 | 851.1694 | 29 |
| 30 | draft1/QSA.projection/MatMulV3 | 2.0000 | 409.3977 | 818.7954 | 30 |
| 31 | prefill/PLE/MatMulV3 | 1.0000 | 801.3117 | 801.3117 | 31 |
| 32 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2087 | 728.3486 | 32 |
| 33 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 70.9011 | 709.0113 | 33 |
| 34 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.4154 | 672.4624 | 34 |
| 35 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.4554 | 618.2169 | 35 |
| 36 | prefill/Aux/DynamicMxQuant | 20.0000 | 29.5901 | 591.8011 | 36 |
| 37 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 56.8569 | 568.5693 | 38 |
| 38 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 187.8189 | 563.4567 | 37 |
| 39 | prefill/Shared.gate/MatMulV3 | 40.0000 | 13.0668 | 522.6703 | 39 |
| 40 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 24.2331 | 484.6613 | 40 |
| 41 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 43.8629 | 438.6290 | 41 |
| 42 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 14.0972 | 422.9150 | 42 |
| 43 | prefill/Aux/Transpose | 91.0000 | 4.6298 | 421.3141 | 43 |
| 44 | prefill/PLE/_ple_gate_kernel | 1.0000 | 415.3453 | 415.3453 | 44 |
| 45 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 401.1516 | 401.1516 | 45 |
| 46 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 380.7476 | 380.7476 | 46 |
| 47 | draft1/Aux/UnionSparseGen | 1.0000 | 359.7256 | 359.7256 | 47 |
| 48 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 34.1221 | 341.2211 | 48 |
| 49 | prefill/Logits/MatMulV3 | 1.0000 | 285.2693 | 285.2693 | 49 |
| 50 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 123.4396 | 246.8791 | 50 |
| 51 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 222.7836 | 222.7836 | 51 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 221.5549 | 221.5549 | 52 |
| 53 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 191.7990 | 191.7990 | 53 |
| 54 | prefill/Router.cast/Cast | 40.0000 | 4.5999 | 183.9951 | 54 |
| 55 | draft1/Aux/TensorMove | 4.0000 | 44.3307 | 177.3227 | 56 |
| 56 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.8389 | 175.1684 | 55 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 170.1641 | 170.1641 | 57 |
| 58 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 159.4941 | 159.4941 | 58 |
| 59 | draft1/Aux/RmsNorm | 4.0000 | 39.4704 | 157.8817 | 59 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2427 | 157.2810 | 60 |
| 61 | draft1/Aux/Add | 8.0000 | 18.1319 | 145.0553 | 61 |
| 62 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 139.6563 | 139.6563 | 62 |
| 63 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 42.7832 | 128.3497 | 63 |
| 64 | draft1/Aux/Slice | 5.0000 | 24.4692 | 122.3459 | 64 |
| 65 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 119.6114 | 119.6114 | 65 |
| 66 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.9164 | 116.9164 | 66 |
| 67 | prefill/Aux/SearchSorted | 2.0000 | 53.9012 | 107.8024 | 67 |
| 68 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 93.5251 | 93.5251 | 68 |
| 69 | prefill/Aux/TensorMove | 2.0000 | 46.0186 | 92.0373 | 69 |
| 70 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 85.4920 | 85.4920 | 71 |
| 71 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 85.4439 | 85.4439 | 72 |
| 72 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 84.4141 | 84.4141 | 70 |
| 73 | draft1/Aux/Mul | 8.0000 | 10.2756 | 82.2044 | 73 |
| 74 | prefill/Aux/GatherV2 | 17.0000 | 4.6051 | 78.2869 | 74 |
| 75 | draft1/Router/MoeGatingTopK | 1.0000 | 76.1291 | 76.1291 | 75 |
| 76 | prefill/Aux/AscendQuantV2 | 10.0000 | 7.4934 | 74.9336 | 76 |
| 77 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.8597 | 71.5791 | 77 |
| 78 | prefill/Aux/Cast | 42.0000 | 1.6526 | 69.4081 | 78 |
| 79 | draft1/QSA.gate/Mul | 1.0000 | 62.0820 | 62.0820 | 79 |
| 80 | draft1/Aux/DynamicMxQuant | 2.0000 | 30.1802 | 60.3604 | 80 |
| 81 | draft1/Aux/ConcatD | 4.0000 | 14.6058 | 58.4231 | 81 |
| 82 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 54.9297 | 54.9297 | 82 |
| 83 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 54.1613 | 54.1613 | 83 |
| 84 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 52.0770 | 52.0770 | 84 |
| 85 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.5280 | 50.5601 | 85 |
| 86 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.1297 | 45.1297 | 86 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.2074 | 44.2074 | 87 |
| 88 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.3707 | 43.3707 | 88 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.6435 | 42.7314 | 89 |
| 90 | prefill/Aux/FloorDiv | 15.0000 | 2.7625 | 41.4379 | 90 |
| 91 | prefill/Aux/Add | 16.0000 | 2.4559 | 39.2949 | 91 |
| 92 | prefill/Aux/Fill | 24.5000 | 1.5620 | 38.2678 | 92 |
| 93 | prefill/Aux/Index | 9.0000 | 4.1100 | 36.9901 | 93 |
| 94 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.6901 | 35.6901 | 94 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.0030 | 33.0328 | 95 |
| 96 | draft1/Router/MatMulV3 | 1.0000 | 32.7010 | 32.7010 | 96 |
| 97 | prefill/Aux/SelectV2 | 13.0000 | 2.0199 | 26.2583 | 97 |
| 98 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.1467 | 25.1467 | 98 |
| 99 | prefill/Aux/Range | 8.0000 | 3.0462 | 24.3699 | 100 |
| 100 | prefill/Aux/LogicalAnd | 15.0000 | 1.6218 | 24.3270 | 99 |
| 101 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 23.7650 | 23.7650 | 101 |
| 102 | prefill/Aux/GreaterEqual | 13.0000 | 1.8164 | 23.6134 | 102 |
| 103 | prefill/Aux/Less | 10.0000 | 2.0391 | 20.3910 | 103 |
| 104 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.6791 | 18.6791 | 104 |
| 105 | prefill/Aux/FloorMod | 6.0000 | 2.9950 | 17.9703 | 106 |
| 106 | draft1/Aux/GatherV2 | 1.0000 | 17.9401 | 17.9401 | 105 |
| 107 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.5163 | 15.5163 | 107 |
| 108 | prefill/Aux/Mul | 5.0000 | 2.6776 | 13.3880 | 108 |
| 109 | draft1/Aux/Index | 3.0000 | 4.3832 | 13.1496 | 109 |
| 110 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.9654 | 12.9654 | 110 |
| 111 | prefill/Aux/Greater | 7.0000 | 1.8205 | 12.7437 | 111 |
| 112 | prefill/Aux/ViewCopy | 4.0000 | 2.9881 | 11.9524 | 112 |
| 113 | draft1/Aux/Sub | 2.0000 | 5.9554 | 11.9107 | 113 |
| 114 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.4479 | 10.3437 | 114 |
| 115 | prefill/Aux/AxpyV2 | 3.0000 | 3.0916 | 9.2749 | 115 |
| 116 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 9.1981 | 9.1981 | 117 |
| 117 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.9604 | 8.9604 | 116 |
| 118 | draft1/Aux/Fill | 5.0000 | 1.7478 | 8.7389 | 118 |
| 119 | prefill/Aux/_apply_write_kernel | 3.0000 | 2.8477 | 8.5430 | 119 |
| 120 | prefill/Aux/Minimum | 3.0000 | 2.7242 | 8.1727 | 120 |
| 121 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9027 | 7.9027 | 121 |
| 122 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.8204 | 7.8204 | 122 |
| 123 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3597 | 7.3597 | 123 |
| 124 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.9441 | 6.9441 | 124 |
| 125 | draft1/Aux/Cast | 3.0000 | 2.2196 | 6.6589 | 125 |
| 126 | prefill/Aux/MaskedFill | 2.0000 | 3.3109 | 6.6217 | 126 |
| 127 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.7301 | 5.7301 | 127 |
| 128 | draft1/Aux/BroadcastTo | 3.0000 | 1.8270 | 5.4811 | 129 |
| 129 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 5.2643 | 5.2643 | 128 |
| 130 | prefill/Aux/Equal | 2.0000 | 2.3644 | 4.7289 | 130 |
| 131 | prefill/Aux/Cumsum | 2.0000 | 2.3248 | 4.6496 | 131 |
| 132 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.2737 | 4.2737 | 133 |
| 133 | draft1/Router.cast/Cast | 1.0000 | 4.2731 | 4.2731 | 132 |
| 134 | prefill/Aux/Slice | 1.0000 | 3.7647 | 3.7647 | 134 |
| 135 | draft1/Aux/IndexPutV2 | 1.0000 | 3.5707 | 3.5707 | 135 |
| 136 | prefill/Aux/ZerosLike | 1.5000 | 2.3323 | 3.4985 | 137 |
| 137 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.3887 | 3.3887 | 136 |
| 138 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0103 | 3.0103 | 138 |
| 139 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.4396 | 2.4396 | 139 |
| 140 | prefill/Aux/BroadcastTo | 1.0000 | 2.2963 | 2.2963 | 140 |
| 141 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.2191 | 2.2191 | 141 |
| 142 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1833 | 2.1833 | 142 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.6237 | 1.6237 | 143 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Router/MoeGatingTopK | 40.0000 | 51.9794 | 2079.1751 | 18 |
| 18 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 204.9042 | 2049.0417 | 13 |
| 19 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 21 |
| 20 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1624.3756 | 1624.3756 | 20 |
| 21 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.1251 | 1445.0032 | 22 |
| 22 | prefill/PLE/_lookup_quantized | 1.0000 | 1303.2630 | 1303.2630 | 24 |
| 23 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 1242.9879 | 1242.9879 | 19 |
| 24 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7342 | 1167.3421 | 26 |
| 25 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 106.0358 | 1060.3583 | 23 |
| 26 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 25 |
| 27 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 28 |
| 28 | draft1/HC/TextGatedResidual | 3.0000 | 278.7381 | 836.2144 | 27 |
| 29 | draft1/QSA.projection/MatMulV3 | 2.0000 | 408.6896 | 817.3791 | 30 |
| 30 | prefill/PLE/MatMulV3 | 1.0000 | 801.3117 | 801.3117 | 31 |
| 31 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 74.1027 | 741.0274 | 41 |
| 32 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 71.8061 | 718.0607 | 29 |
| 33 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.0223 | 600.8926 | 32 |
| 34 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 59.0176 | 590.1756 | 33 |
| 35 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1635 | 574.9051 | 34 |
| 36 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 56.8563 | 568.5626 | 37 |
| 37 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.3167 | 558.9502 | 38 |
| 38 | prefill/Aux/DynamicMxQuant | 20.0000 | 26.1731 | 523.4613 | 36 |
| 39 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.8978 | 475.9135 | 35 |
| 40 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 22.7744 | 455.4877 | 40 |
| 41 | prefill/Aux/Transpose | 91.0000 | 4.4385 | 403.9041 | 43 |
| 42 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 38.6089 | 386.0887 | 48 |
| 43 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.8246 | 384.7375 | 42 |
| 44 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 39 |
| 45 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 334.5031 | 334.5031 | 45 |
| 46 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 318.2455 | 318.2455 | 46 |
| 47 | prefill/PLE/_ple_gate_kernel | 1.0000 | 302.9600 | 302.9600 | 44 |
| 48 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 49 |
| 49 | draft1/Aux/UnionSparseGen | 1.0000 | 257.0676 | 257.0676 | 47 |
| 50 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 20.9226 | 230.1483 | 95 |
| 51 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 112.0563 | 224.1126 | 50 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 204.0695 | 204.0695 | 52 |
| 53 | draft1/Aux/TensorMove | 4.0000 | 46.3759 | 185.5035 | 55 |
| 54 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 179.3980 | 179.3980 | 53 |
| 55 | prefill/Router.cast/Cast | 40.0000 | 4.4209 | 176.8364 | 54 |
| 56 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.6820 | 170.4614 | 56 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 170.1641 | 170.1641 | 57 |
| 58 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 51 |
| 59 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 159.4941 | 159.4941 | 58 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2427 | 157.2810 | 60 |
| 61 | draft1/Aux/RmsNorm | 4.0000 | 33.3268 | 133.3070 | 59 |
| 62 | draft1/Aux/Slice | 5.0000 | 24.4692 | 122.3459 | 64 |
| 63 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 39.9647 | 119.8942 | 63 |
| 64 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.9164 | 116.9164 | 66 |
| 65 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 116.2698 | 116.2698 | 62 |
| 66 | draft1/Aux/Add | 8.0000 | 14.5202 | 116.1618 | 61 |
| 67 | prefill/Aux/SearchSorted | 2.0000 | 53.9012 | 107.8024 | 67 |
| 68 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 116 |
| 69 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 107.0231 | 107.0231 | 65 |
| 70 | draft1/Aux/Mul | 8.0000 | 13.0798 | 104.6388 | 73 |
| 71 | prefill/Aux/TensorMove | 2.0000 | 47.9138 | 95.8275 | 69 |
| 72 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 93.5251 | 93.5251 | 68 |
| 73 | prefill/Aux/GatherV2 | 17.0000 | 4.4842 | 76.2318 | 74 |
| 74 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 71.8061 | 71.8061 | 71 |
| 75 | prefill/Aux/AscendQuantV2 | 10.0000 | 6.8010 | 68.0104 | 76 |
| 76 | prefill/Aux/Cast | 42.0000 | 1.5951 | 66.9940 | 78 |
| 77 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.5911 | 64.7733 | 77 |
| 78 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 63.1113 | 63.1113 | 72 |
| 79 | draft1/Aux/ConcatD | 4.0000 | 15.7004 | 62.8016 | 81 |
| 80 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 58.0399 | 58.0399 | 70 |
| 81 | draft1/QSA.gate/Mul | 1.0000 | 54.5391 | 54.5391 | 79 |
| 82 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 54.1606 | 54.1606 | 83 |
| 83 | draft1/Aux/DynamicMxQuant | 2.0000 | 26.7518 | 53.5036 | 80 |
| 84 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.5186 | 52.5186 | 82 |
| 85 | draft1/Router/MoeGatingTopK | 1.0000 | 52.3061 | 52.3061 | 75 |
| 86 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.4248 | 48.4962 | 85 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.8788 | 44.8788 | 87 |
| 88 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 86 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.6014 | 41.6374 | 89 |
| 90 | prefill/Aux/Add | 16.0000 | 2.3655 | 37.8487 | 91 |
| 91 | prefill/Aux/Fill | 24.5000 | 1.5161 | 37.1433 | 92 |
| 92 | prefill/Aux/FloorDiv | 15.0000 | 2.4390 | 36.5853 | 90 |
| 93 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.1735 | 36.1735 | 88 |
| 94 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 101 |
| 95 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.9030 | 35.9030 | 94 |
| 96 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.6834 | 35.6834 | 84 |
| 97 | prefill/Aux/Index | 9.0000 | 3.9369 | 35.4320 | 93 |
| 98 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 137 |
| 99 | prefill/Aux/_apply_write_kernel | 3.0000 | 10.9571 | 32.8713 | 119 |
| 100 | prefill/Aux/SelectV2 | 13.0000 | 1.9065 | 24.7847 | 97 |
| 101 | prefill/Aux/LogicalAnd | 15.0000 | 1.5903 | 23.8543 | 100 |
| 102 | prefill/Aux/Range | 8.0000 | 2.8891 | 23.1126 | 99 |
| 103 | prefill/Aux/GreaterEqual | 13.0000 | 1.6741 | 21.7627 | 102 |
| 104 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 96 |
| 105 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 98 |
| 106 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 127 |
| 107 | prefill/Aux/Less | 10.0000 | 1.8907 | 18.9072 | 103 |
| 108 | draft1/Aux/GatherV2 | 1.0000 | 17.9690 | 17.9690 | 106 |
| 109 | prefill/Aux/FloorMod | 6.0000 | 2.5969 | 15.5816 | 105 |
| 110 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 15.4577 | 15.4577 | 104 |
| 111 | prefill/Aux/Mul | 5.0000 | 2.5442 | 12.7208 | 108 |
| 112 | prefill/Aux/Greater | 7.0000 | 1.7325 | 12.1276 | 111 |
| 113 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 11.9811 | 11.9811 | 107 |
| 114 | draft1/Aux/Index | 3.0000 | 3.9687 | 11.9060 | 109 |
| 115 | prefill/Aux/ViewCopy | 4.0000 | 2.8225 | 11.2898 | 112 |
| 116 | draft1/Aux/Sub | 2.0000 | 5.1533 | 10.3067 | 113 |
| 117 | prefill/Aux/AxpyV2 | 3.0000 | 3.0724 | 9.2172 | 115 |
| 118 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.0090 | 9.0269 | 114 |
| 119 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 110 |
| 120 | draft1/Aux/Fill | 5.0000 | 1.6682 | 8.3412 | 118 |
| 121 | prefill/Aux/Minimum | 3.0000 | 2.6571 | 7.9712 | 120 |
| 122 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.5249 | 7.5249 | 117 |
| 123 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3990 | 7.3990 | 121 |
| 124 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3104 | 7.3104 | 123 |
| 125 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.7494 | 6.7494 | 122 |
| 126 | prefill/Aux/MaskedFill | 2.0000 | 3.2007 | 6.4014 | 126 |
| 127 | draft1/Aux/Cast | 3.0000 | 2.0871 | 6.2613 | 125 |
| 128 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.2422 | 6.2422 | 124 |
| 129 | draft1/Aux/BroadcastTo | 3.0000 | 1.7902 | 5.3707 | 128 |
| 130 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 4.8693 | 4.8693 | 129 |
| 131 | prefill/Aux/Cumsum | 2.0000 | 2.2252 | 4.4504 | 131 |
| 132 | prefill/Aux/Equal | 2.0000 | 2.1973 | 4.3946 | 130 |
| 133 | draft1/Router.cast/Cast | 1.0000 | 4.1723 | 4.1723 | 133 |
| 134 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.0099 | 4.0099 | 132 |
| 135 | prefill/Aux/Slice | 1.0000 | 3.7647 | 3.7647 | 134 |
| 136 | prefill/Aux/ZerosLike | 1.5000 | 2.2904 | 3.4357 | 136 |
| 137 | draft1/Aux/IndexPutV2 | 1.0000 | 3.2261 | 3.2261 | 135 |
| 138 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 2.9620 | 2.9620 | 138 |
| 139 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.3382 | 2.3382 | 139 |
| 140 | prefill/Aux/BroadcastTo | 1.0000 | 2.2474 | 2.2474 | 140 |
| 141 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1833 | 2.1833 | 142 |
| 142 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.0523 | 2.0523 | 141 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.6237 | 1.6237 | 143 |

</details>

### F3 · Top16 · P 单次 forward · 调度 chunk 含 MTP

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 278.3329 | 22544.9668 | 1 |
| 2 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 489.7116 | 14691.3486 | 2 |
| 3 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 334.5031 | 13380.1232 | 3 |
| 4 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 1212.6312 | 12126.3122 | 4 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 339.2010 | 10176.0313 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 167.9524 | 10077.1464 | 6 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 111.1973 | 8895.7807 | 7 |
| 8 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 181.7523 | 7270.0918 | 8 |
| 9 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 9 |
| 10 | prefill/GDN/CausalConv1d | 30.0000 | 196.5306 | 5895.9181 | 10 |
| 11 | prefill/QSA.projection/QuantBatchMatmulV3 | 20.0000 | 278.6893 | 5573.7870 | 11 |
| 12 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 117.3703 | 4694.8102 | 12 |
| 13 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 111.7420 | 3352.2613 | 13 |
| 14 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 110.9215 | 3327.6445 | 14 |
| 15 | prefill/Aux/UnionSparseGen | 10.0000 | 271.2218 | 2712.2176 | 15 |
| 16 | prefill/Routed.activation/SwigluGroupQuant | 40.0000 | 63.1113 | 2524.4539 | 16 |

T_stage = Top16 + Tail − O + G = 133932.9552 + 31615.3261 − 268.4058 + 11057.7616 = **176337.6370 µs**。W=165548.2813，U=165279.8755。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Router/MoeGatingTopK | 40.0000 | 51.9794 | 2079.1751 | 17 |
| 18 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 201.6300 | 2016.2997 | 18 |
| 19 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 19 |
| 20 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1624.3756 | 1624.3756 | 20 |
| 21 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.1251 | 1445.0032 | 21 |
| 22 | prefill/PLE/_lookup_quantized | 1.0000 | 1303.2630 | 1303.2630 | 22 |
| 23 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 1212.6312 | 1212.6312 | 23 |
| 24 | prefill/QSA/_store_qsa_mxfp8_kv_kernel | 10.0000 | 116.7342 | 1167.3421 | 24 |
| 25 | prefill/QSA/_qsa_main_q_gate_kernel | 10.0000 | 106.0358 | 1060.3583 | 25 |
| 26 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 26 |
| 27 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 27 |
| 28 | draft1/HC/TextGatedResidual | 3.0000 | 278.7381 | 836.2144 | 28 |
| 29 | draft1/QSA.projection/MatMulV3 | 2.0000 | 408.6896 | 817.3791 | 29 |
| 30 | prefill/PLE/MatMulV3 | 1.0000 | 801.3117 | 801.3117 | 30 |
| 31 | prefill/QSA/_qsa_main_kv_c8_kernel | 10.0000 | 74.1027 | 741.0274 | 31 |
| 32 | prefill/QSA/_qsa_sigmoid_mul_kernel | 10.0000 | 71.8061 | 718.0607 | 32 |
| 33 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.0223 | 600.8926 | 33 |
| 34 | prefill/QSA/_qsa_qli_query_kernel | 10.0000 | 59.0176 | 590.1756 | 34 |
| 35 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1635 | 574.9051 | 35 |
| 36 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.3167 | 558.9502 | 37 |
| 37 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 52.9599 | 529.5994 | 36 |
| 38 | prefill/Aux/DynamicMxQuant | 20.0000 | 26.1731 | 523.4613 | 38 |
| 39 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.8978 | 475.9135 | 39 |
| 40 | prefill/QSA.projection.quant/DynamicMxQuant | 20.0000 | 22.7744 | 455.4877 | 40 |
| 41 | prefill/Aux/Transpose | 91.0000 | 4.4385 | 403.9041 | 41 |
| 42 | prefill/QSA/_qsa_idx_k_compress_kernel | 10.0000 | 38.6089 | 386.0887 | 42 |
| 43 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.8246 | 384.7375 | 43 |
| 44 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 44 |
| 45 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 334.5031 | 334.5031 | 45 |
| 46 | prefill/PLE/_ple_gate_kernel | 1.0000 | 302.9600 | 302.9600 | 47 |
| 47 | draft1/QSA.Indexer/LightningIndexerV2 | 1.0000 | 301.2173 | 301.2173 | 46 |
| 48 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 48 |
| 49 | draft1/Aux/UnionSparseGen | 1.0000 | 256.1191 | 256.1191 | 49 |
| 50 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 20.9226 | 230.1483 | 50 |
| 51 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 112.0563 | 224.1126 | 51 |
| 52 | draft1/QSA/press_qsa_groups_norm_mrope_store_segments_kernel | 1.0000 | 204.0695 | 204.0695 | 52 |
| 53 | draft1/Aux/TensorMove | 4.0000 | 46.3759 | 185.5035 | 53 |
| 54 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 179.3980 | 179.3980 | 54 |
| 55 | prefill/Router.cast/Cast | 40.0000 | 4.4209 | 176.8364 | 55 |
| 56 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.6820 | 170.4614 | 56 |
| 57 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 170.1641 | 170.1641 | 57 |
| 58 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 58 |
| 59 | prefill/QSA.Indexer/LightningIndexerV2Metadata | 1.0000 | 159.4941 | 159.4941 | 59 |
| 60 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2427 | 157.2810 | 60 |
| 61 | draft1/Aux/RmsNorm | 4.0000 | 33.3268 | 133.3070 | 61 |
| 62 | draft1/Aux/Slice | 5.0000 | 24.4692 | 122.3459 | 62 |
| 63 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 40.3148 | 120.9445 | 63 |
| 64 | draft1/QSA/_store_qsa_mxfp8_kv_kernel | 1.0000 | 116.9164 | 116.9164 | 64 |
| 65 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 116.2698 | 116.2698 | 65 |
| 66 | draft1/Aux/Add | 8.0000 | 14.5202 | 116.1618 | 66 |
| 67 | prefill/Aux/SearchSorted | 2.0000 | 53.9012 | 107.8024 | 67 |
| 68 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 68 |
| 69 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 1.0000 | 107.0231 | 107.0231 | 69 |
| 70 | draft1/Aux/Mul | 8.0000 | 13.0798 | 104.6388 | 70 |
| 71 | prefill/Aux/TensorMove | 2.0000 | 47.9138 | 95.8275 | 71 |
| 72 | prefill/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 93.5251 | 93.5251 | 72 |
| 73 | prefill/Aux/GatherV2 | 17.0000 | 4.4842 | 76.2318 | 73 |
| 74 | draft1/QSA/_qsa_sigmoid_mul_kernel | 1.0000 | 71.8061 | 71.8061 | 74 |
| 75 | prefill/Aux/AscendQuantV2 | 10.0000 | 6.8010 | 68.0104 | 75 |
| 76 | prefill/Aux/Cast | 42.0000 | 1.5951 | 66.9940 | 76 |
| 77 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.5911 | 64.7733 | 77 |
| 78 | draft1/Routed.activation/SwigluGroupQuant | 1.0000 | 63.1113 | 63.1113 | 78 |
| 79 | draft1/Aux/ConcatD | 4.0000 | 15.7004 | 62.8016 | 79 |
| 80 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 58.0399 | 58.0399 | 80 |
| 81 | draft1/QSA.gate/Mul | 1.0000 | 54.5391 | 54.5391 | 81 |
| 82 | draft1/Aux/DynamicMxQuant | 2.0000 | 26.7518 | 53.5036 | 83 |
| 83 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.5186 | 52.5186 | 84 |
| 84 | draft1/Router/MoeGatingTopK | 1.0000 | 52.3061 | 52.3061 | 85 |
| 85 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 49.9548 | 49.9548 | 82 |
| 86 | prefill/Aux/ClipByValueV2 | 20.0000 | 2.4248 | 48.4962 | 86 |
| 87 | prefill/Aux/Tile | 1.0000 | 44.8788 | 44.8788 | 87 |
| 88 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 88 |
| 89 | prefill/Aux/Sub | 26.0000 | 1.6014 | 41.6374 | 89 |
| 90 | prefill/Aux/Add | 16.0000 | 2.3656 | 37.8500 | 90 |
| 91 | prefill/Aux/Fill | 24.5713 | 1.5157 | 37.2428 | 91 |
| 92 | prefill/Aux/_apply_write_kernel | 3.2852 | 11.2970 | 37.1123 | 99 |
| 93 | prefill/Aux/FloorDiv | 15.0000 | 2.4390 | 36.5853 | 92 |
| 94 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.1735 | 36.1735 | 93 |
| 95 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 94 |
| 96 | draft1/QSA.gate/Sigmoid | 1.0000 | 35.9030 | 35.9030 | 95 |
| 97 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.6834 | 35.6834 | 96 |
| 98 | prefill/Aux/Index | 9.0000 | 3.9369 | 35.4320 | 97 |
| 99 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 98 |
| 100 | prefill/Aux/SelectV2 | 13.0000 | 1.9065 | 24.7847 | 100 |
| 101 | prefill/Aux/LogicalAnd | 15.0000 | 1.5903 | 23.8543 | 101 |
| 102 | prefill/Aux/Range | 8.0000 | 2.8891 | 23.1126 | 102 |
| 103 | prefill/Aux/GreaterEqual | 13.0000 | 1.6741 | 21.7627 | 103 |
| 104 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 104 |
| 105 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 105 |
| 106 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 106 |
| 107 | prefill/Aux/Less | 10.0000 | 1.8907 | 18.9072 | 107 |
| 108 | draft1/Aux/GatherV2 | 1.0000 | 17.9690 | 17.9690 | 108 |
| 109 | prefill/Aux/FloorMod | 6.0000 | 2.5969 | 15.5816 | 109 |
| 110 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 15.4577 | 15.4577 | 110 |
| 111 | prefill/Aux/Mul | 5.0000 | 2.5466 | 12.7331 | 111 |
| 112 | prefill/Aux/Greater | 7.0000 | 1.7325 | 12.1276 | 112 |
| 113 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 11.9811 | 11.9811 | 113 |
| 114 | draft1/Aux/Index | 3.0000 | 3.9687 | 11.9060 | 114 |
| 115 | prefill/Aux/ViewCopy | 4.0000 | 2.8225 | 11.2898 | 115 |
| 116 | draft1/Aux/Sub | 2.0000 | 5.1533 | 10.3067 | 116 |
| 117 | prefill/Aux/AxpyV2 | 3.0000 | 3.0724 | 9.2172 | 117 |
| 118 | prefill/Aux/_token_request_mapping_kernel | 3.0000 | 3.0090 | 9.0269 | 118 |
| 119 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 119 |
| 120 | draft1/Aux/Fill | 5.0000 | 1.6682 | 8.3412 | 120 |
| 121 | prefill/Aux/Minimum | 3.0000 | 2.6571 | 7.9712 | 121 |
| 122 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.5249 | 7.5249 | 122 |
| 123 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3990 | 7.3990 | 123 |
| 124 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3104 | 7.3104 | 124 |
| 125 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.7494 | 6.7494 | 125 |
| 126 | prefill/Aux/MaskedFill | 2.0000 | 3.2007 | 6.4014 | 126 |
| 127 | draft1/Aux/Cast | 3.0000 | 2.0871 | 6.2613 | 127 |
| 128 | draft1/Aux/AscendQuantV2 | 1.0000 | 6.2422 | 6.2422 | 128 |
| 129 | draft1/Aux/BroadcastTo | 3.0000 | 1.7902 | 5.3707 | 129 |
| 130 | draft1/QSA/_prepare_qsa_lightning_v2_inputs_kernel | 1.0000 | 4.8693 | 4.8693 | 130 |
| 131 | prefill/Aux/Cumsum | 2.0000 | 2.2252 | 4.4504 | 131 |
| 132 | prefill/Aux/Equal | 2.0000 | 2.1973 | 4.3946 | 132 |
| 133 | draft1/Router.cast/Cast | 1.0000 | 4.1723 | 4.1723 | 133 |
| 134 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.0099 | 4.0099 | 134 |
| 135 | prefill/Aux/Slice | 1.0000 | 3.7647 | 3.7647 | 135 |
| 136 | prefill/Aux/ZerosLike | 1.5713 | 2.2960 | 3.6076 | 136 |
| 137 | draft1/Aux/IndexPutV2 | 1.0000 | 3.2261 | 3.2261 | 137 |
| 138 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 2.9620 | 2.9620 | 138 |
| 139 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.3382 | 2.3382 | 139 |
| 140 | prefill/Aux/BroadcastTo | 1.0000 | 2.2474 | 2.2474 | 140 |
| 141 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1833 | 2.1833 | 141 |
| 142 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.0523 | 2.0523 | 142 |
| 143 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.6237 | 1.6237 | 143 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
