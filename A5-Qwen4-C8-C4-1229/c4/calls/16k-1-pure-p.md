# c4/16k-1-pure-p · P 单次 forward · 调度 chunk 含 MTP

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 4。KV 容量 8698578 token，采样峰值 0.3152%。P 命中采样 disabled%，正式全程 0.0000%。
评分窗口 total，计入 444 条。D 客户端 actual —，MTP 全程代理 —%。总窗 TPS 33052.1687。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 2.03 | 111 | 444 | 1/0 | 0.32 | 1339.9 | — | 33052.1687 | 0 | 实测 |
| Braw | 2.0300 | 111 | 444 | 1.0000/110 | 0.1884 | 83578.6049 | — | 16449.9972 | -50.2302 | SLO |
| Bcal | 2.0300 | 111 | 444 | 1.0000/10 | 0.1884 | 2989.1399 | — | 32519.8430 | -1.6106 | SLO |
| V1.5 | 2.0300 | 111 | 444 | 0.9262/0 | 0.1884 | 456.1902 | — | 33265.5263 | 0.6455 | 条件可行 |
| F0-limit | 2.0300 | 111 | 444 | 0.8188/0 | 0.1884 | 403.2007 | — | 33273.5890 | 0.6699 | 条件可行 |
| F3 | 2.4741 | 111 | 444 | 0.9976/1 | 0.1884 | 405.5245 | — | 40535.7432 | 22.6417 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 8192 | 8192 | 1 | 9 | 1.0000 | 0 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 8192 / 8192 / 1</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 5115.9237 | 51159.2370 |
| 2 | prefill/HC/TextGatedResidual | 81 | 386.5704 | 31312.2010 |
| 3 | prefill/QSA.projection/MatMulV3 | 40 | 368.1302 | 14725.2080 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 486.2762 | 14588.2870 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 455.9196 | 13677.5870 |
| 6 | prefill/GDN.projection/MatMulV3 | 60 | 175.5444 | 10532.6640 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 122.0006 | 9760.0480 |
| 8 | prefill/Routed.GMM1/GroupedMatmul | 40 | 230.3062 | 9212.2470 |
| 9 | prefill/Aux/Cast | 68 | 109.0418 | 7414.8440 |
| 10 | prefill/GDN/CausalConv1d | 30 | 233.6479 | 7009.4370 |
| 11 | prefill/Router/MoeInitRoutingV3 | 40 | 155.3827 | 6215.3080 |
| 12 | prefill/QSA/_store_mxfp4_kv_kernel | 10 | 617.0934 | 6170.9340 |
| 13 | prefill/Routed.GMM2/GroupedMatmul | 40 | 151.4904 | 6059.6170 |
| 14 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 605.4464 | 6054.4640 |
| 15 | prefill/QSA.projection/QuantBatchMatmulV3 | 30 | 201.0385 | 6031.1550 |
| 16 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 143.6941 | 5747.7640 |
| 17 | draft1/QSA/GenericBlockSparseAttention | 1 | 5518.2830 | 5518.2830 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 137.8992 | 4136.9760 |
| 19 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 194.4178 | 3888.3550 |
| 20 | prefill/Aux/UnionSparseGen | 10 | 385.7829 | 3857.8290 |
| 21 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 380.2103 | 3802.1030 |
| 22 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 115.8929 | 3476.7880 |
| 23 | prefill/Router/MoeGatingTopK | 40 | 75.6346 | 3025.3820 |
| 24 | prefill/Routed.activation/SwiGlu | 40 | 67.9380 | 2717.5200 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10 | 208.0220 | 2080.2200 |
| 26 | prefill/PLE/_ple_conv_kernel | 1 | 1852.9870 | 1852.9870 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 45.4397 | 1817.5860 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 43.8131 | 1752.5230 |
| 29 | prefill/QSA.rotation/Cast | 40 | 36.0969 | 1443.8760 |
| 30 | prefill/Router/MatMulV3 | 40 | 32.6546 | 1306.1860 |
| 31 | prefill/PLE/_lookup_quantized | 1 | 1227.5610 | 1227.5610 |
| 32 | draft1/HC/TextGatedResidual | 3 | 383.2833 | 1149.8500 |
| 33 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 25.2984 | 1011.9370 |
| 34 | prefill/Routed.quant/DynamicMxQuant | 40 | 25.0718 | 1002.8700 |
| 35 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10 | 84.5701 | 845.7010 |
| 36 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 84.1670 | 841.6700 |
| 37 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10 | 82.6007 | 826.0070 |
| 38 | prefill/QSA.Indexer/_store_indexer_keys | 10 | 81.7022 | 817.0220 |
| 39 | draft1/QSA.projection/MatMulV3 | 2 | 403.2735 | 806.5470 |
| 40 | prefill/PLE/MatMulV3 | 1 | 801.5180 | 801.5180 |
| 41 | prefill/Shared.quant/DynamicMxQuant | 40 | 18.1632 | 726.5290 |
| 42 | prefill/QSA.projection.quant/DynamicMxQuant | 30 | 23.7770 | 713.3110 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 22.4034 | 672.1010 |
| 44 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 650.8300 | 650.8300 |
| 45 | prefill/QSA.gate/Mul | 10 | 63.3415 | 633.4150 |
| 46 | prefill/Shared.activation/SwigluGroupQuant | 40 | 15.7629 | 630.5160 |
| 47 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 186.2473 | 558.7420 |
| 48 | prefill/Aux/DynamicMxQuant | 20 | 26.9913 | 539.8260 |
| 49 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 522.4940 | 522.4940 |
| 50 | prefill/Shared.gate/MatMulV3 | 40 | 12.9255 | 517.0210 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40 | 11.4558 | 458.2310 |
| 52 | prefill/QSA.gate/Sigmoid | 10 | 44.0594 | 440.5940 |
| 53 | prefill/Aux/Transpose | 91 | 4.7089 | 428.5090 |
| 54 | prefill/GDN/fused_gdn_gating_kernel | 30 | 14.0970 | 422.9110 |
| 55 | prefill/PLE/_ple_gate_kernel | 1 | 418.0740 | 418.0740 |
| 56 | draft1/Aux/UnionSparseGen | 1 | 357.4070 | 357.4070 |
| 57 | prefill/QSA.rotation/TensorMove | 10 | 34.7337 | 347.3370 |
| 58 | prefill/Logits/MatMulV3 | 1 | 285.9150 | 285.9150 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 139.5465 | 279.0930 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 121.9590 | 243.9180 |
| 61 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 243.8510 | 243.8510 |
| 62 | draft1/Routed.GMM1/GroupedMatmul | 1 | 237.3190 | 237.3190 |
| 63 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 222.0650 | 222.0650 |
| 64 | prefill/GDN/_gather_ssm_states_kernel | 30 | 6.2854 | 188.5630 |
| 65 | prefill/Router.cast/Cast | 40 | 4.6231 | 184.9250 |
| 66 | draft1/Aux/TensorMove | 4 | 44.8618 | 179.4470 |
| 67 | draft1/Aux/RmsNorm | 4 | 40.3443 | 161.3770 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 5.3238 | 159.7140 |
| 69 | prefill/Aux/SearchSorted | 1 | 151.8840 | 151.8840 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1 | 149.4420 | 149.4420 |
| 71 | draft1/Routed.GMM2/GroupedMatmul | 1 | 149.1340 | 149.1340 |
| 72 | draft1/Aux/Add | 8 | 17.9132 | 143.3060 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 141.3060 | 141.3060 |
| 74 | draft1/Aux/Slice | 4 | 27.9198 | 111.6790 |
| 75 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 32.2257 | 96.6770 |
| 76 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 92.4440 | 92.4440 |
| 77 | prefill/Aux/TensorMove | 2 | 45.9220 | 91.8440 |
| 78 | draft1/Aux/Mul | 8 | 10.5951 | 84.7610 |
| 79 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 83.6110 | 83.6110 |
| 80 | draft1/Router/MoeGatingTopK | 1 | 75.3710 | 75.3710 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1 | 75.0550 | 75.0550 |
| 82 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 23.7287 | 71.1860 |
| 83 | draft1/Routed.activation/SwiGlu | 1 | 66.9580 | 66.9580 |
| 84 | prefill/Aux/GatherV2 | 13 | 4.9475 | 64.3170 |
| 85 | draft1/QSA.gate/Mul | 1 | 60.5850 | 60.5850 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 58.2350 | 58.2350 |
| 87 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 55.1830 | 55.1830 |
| 88 | draft1/Aux/ConcatD | 4 | 13.6665 | 54.6660 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 51.0610 | 51.0610 |
| 90 | prefill/Aux/Tile | 1 | 48.6430 | 48.6430 |
| 91 | draft1/QSA.gate/Sigmoid | 1 | 48.3690 | 48.3690 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 45.2400 | 45.2400 |
| 93 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 43.1060 | 43.1060 |
| 94 | draft1/Aux/DynamicMxQuant | 1 | 41.1860 | 41.1860 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 3.4809 | 38.2900 |
| 96 | draft1/QSA.rotation/TensorMove | 1 | 36.3240 | 36.3240 |
| 97 | draft1/Router/MatMulV3 | 1 | 34.4860 | 34.4860 |
| 98 | prefill/Aux/ClipByValueV2 | 12 | 2.6832 | 32.1990 |
| 99 | prefill/Aux/Sub | 19 | 1.6829 | 31.9760 |
| 100 | prefill/Aux/Add | 12 | 2.3828 | 28.5930 |
| 101 | prefill/Aux/Index | 7 | 4.0546 | 28.3820 |
| 102 | prefill/Aux/Fill | 17 | 1.5570 | 26.4690 |
| 103 | draft1/Routed.quant/DynamicMxQuant | 1 | 25.2600 | 25.2600 |
| 104 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 25.0820 | 25.0820 |
| 105 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 23.2300 | 23.2300 |
| 106 | prefill/Aux/FloorDiv | 8 | 2.8127 | 22.5020 |
| 107 | prefill/Aux/Range | 6 | 3.2897 | 19.7380 |
| 108 | draft1/Shared.quant/DynamicMxQuant | 1 | 18.8610 | 18.8610 |
| 109 | draft1/Aux/GatherV2 | 1 | 18.2010 | 18.2010 |
| 110 | prefill/Aux/SelectV2 | 8 | 2.1631 | 17.3050 |
| 111 | draft1/Shared.activation/SwigluGroupQuant | 1 | 17.0680 | 17.0680 |
| 112 | prefill/Aux/LogicalAnd | 10 | 1.6207 | 16.2070 |
| 113 | prefill/Aux/GreaterEqual | 9 | 1.7947 | 16.1520 |
| 114 | draft1/Shared.gate/MatMulV3 | 1 | 13.3280 | 13.3280 |
| 115 | prefill/Aux/Less | 6 | 2.2055 | 13.2330 |
| 116 | draft1/Aux/Index | 3 | 4.2607 | 12.7820 |
| 117 | draft1/Aux/Sub | 2 | 5.9960 | 11.9920 |
| 118 | draft1/Router.prequant/DynamicMxQuant | 1 | 11.0180 | 11.0180 |
| 119 | prefill/Aux/Mul | 4 | 2.6570 | 10.6280 |
| 120 | prefill/Aux/Greater | 6 | 1.7213 | 10.3280 |
| 121 | prefill/Aux/FloorMod | 3 | 3.2327 | 9.6980 |
| 122 | draft1/Aux/Fill | 5 | 1.8128 | 9.0640 |
| 123 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 8.9010 | 8.9010 |
| 124 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 8.8800 | 8.8800 |
| 125 | prefill/Sampling/_categorical_sample_kernel | 1 | 8.3870 | 8.3870 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 7.8490 | 7.8490 |
| 127 | prefill/Aux/_token_request_mapping_kernel | 2 | 3.6370 | 7.2740 |
| 128 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 7.2470 | 7.2470 |
| 129 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.0480 | 7.0480 |
| 130 | draft1/Aux/Cast | 3 | 2.2837 | 6.8510 |
| 131 | prefill/Aux/ViewCopy | 2 | 3.4035 | 6.8070 |
| 132 | prefill/Aux/AxpyV2 | 2 | 3.2940 | 6.5880 |
| 133 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 6.1550 | 6.1550 |
| 134 | draft1/Aux/BroadcastTo | 3 | 1.9427 | 5.8280 |
| 135 | prefill/Aux/Minimum | 2 | 2.8410 | 5.6820 |
| 136 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 4.6910 | 4.6910 |
| 137 | draft1/Router.cast/Cast | 1 | 4.0410 | 4.0410 |
| 138 | prefill/Aux/Slice | 1 | 3.8160 | 3.8160 |
| 139 | prefill/Sampling/_post_update_kernel | 1 | 3.7970 | 3.7970 |
| 140 | prefill/Aux/MaskedFill | 1 | 3.4160 | 3.4160 |
| 141 | draft1/Aux/IndexPutV2 | 1 | 3.3800 | 3.3800 |
| 142 | prefill/Aux/_apply_write_kernel | 1 | 3.2150 | 3.2150 |
| 143 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.1820 | 3.1820 |
| 144 | prefill/Aux/Cumsum | 1 | 2.7190 | 2.7190 |
| 145 | prefill/Aux/Equal | 1 | 2.6880 | 2.6880 |
| 146 | prefill/Aux/ZerosLike | 1 | 2.6510 | 2.6510 |
| 147 | prefill/Aux/BroadcastTo | 1 | 2.4320 | 2.4320 |
| 148 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.4270 | 2.4270 |
| 149 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.4090 | 2.4090 |
| 150 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.3390 | 2.3390 |
| 151 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 1.6230 | 1.6230 |

</details>

### observed · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 4194.9134 | 41949.1338 | 新 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 385.4196 | 31218.9894 | 新 |
| 3 | prefill/QSA.projection/MatMulV3 | 40.0000 | 368.1936 | 14727.7434 | 新 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1995 | 14585.9849 | 新 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 455.9994 | 13679.9808 | 新 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 175.5495 | 10532.9719 | 新 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 121.9585 | 9756.6779 | 新 |
| 8 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 231.1960 | 9247.8418 | 新 |
| 9 | prefill/GDN/CausalConv1d | 30.0000 | 232.6852 | 6980.5557 | 新 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 155.1622 | 6206.4898 | 新 |
| 11 | prefill/Aux/Cast | 67.3333 | 91.8992 | 6187.8808 | 新 |
| 12 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 616.5301 | 6165.3007 | 新 |
| 13 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 152.1341 | 6085.3637 | 新 |
| 14 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 201.1338 | 6034.0151 | 新 |
| 15 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 142.5051 | 5700.2034 | 新 |
| 16 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 484.7377 | 4847.3766 | 新 |

T_stage = Top16 + Tail − O + G = 193906.5096 + 62738.9568 − 14335.3689 + 10504.6218 = **252814.7192 µs**。W=256645.4663，U=242310.0974。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 4507.1403 | 4507.1403 | 新 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 137.8522 | 4135.5647 | 新 |
| 19 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 194.6622 | 3893.2447 | 新 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 384.0590 | 3840.5899 | 新 |
| 21 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 380.3163 | 3803.1626 | 新 |
| 22 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 115.5603 | 3466.8080 | 新 |
| 23 | prefill/Router/MoeGatingTopK | 40.0000 | 75.6652 | 3026.6097 | 新 |
| 24 | prefill/Routed.activation/SwiGlu | 40.0000 | 67.8564 | 2714.2550 | 新 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 207.9369 | 2079.3687 | 新 |
| 26 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1854.8513 | 1854.8513 | 新 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.4153 | 1816.6104 | 新 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.7571 | 1750.2829 | 新 |
| 29 | prefill/QSA.rotation/Cast | 40.6667 | 36.3977 | 1480.1727 | 新 |
| 30 | prefill/Router/MatMulV3 | 40.0000 | 32.6882 | 1307.5260 | 新 |
| 31 | prefill/PLE/_lookup_quantized | 1.0000 | 1225.2333 | 1225.2333 | 新 |
| 32 | draft1/HC/TextGatedResidual | 3.0000 | 384.4283 | 1153.2848 | 新 |
| 33 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.2747 | 1010.9867 | 新 |
| 34 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 25.0890 | 1003.5597 | 新 |
| 35 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 83.6473 | 836.4730 | 新 |
| 36 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 83.2441 | 832.4411 | 新 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.2626 | 806.5251 | 新 |
| 38 | prefill/PLE/MatMulV3 | 1.0000 | 800.9532 | 800.9532 | 新 |
| 39 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.4563 | 774.5626 | 新 |
| 40 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2603 | 730.4138 | 新 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 23.9365 | 718.0956 | 新 |
| 42 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.4077 | 672.2303 | 新 |
| 43 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 649.7083 | 649.7083 | 新 |
| 44 | prefill/QSA.gate/Mul | 10.0000 | 62.7196 | 627.1964 | 新 |
| 45 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.6733 | 626.9327 | 新 |
| 46 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 60.2510 | 602.5103 | 新 |
| 47 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.2950 | 558.8849 | 新 |
| 48 | prefill/Aux/DynamicMxQuant | 19.3333 | 28.3596 | 548.2866 | 新 |
| 49 | prefill/Shared.gate/MatMulV3 | 40.0000 | 13.0347 | 521.3893 | 新 |
| 50 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.5694 | 462.7761 | 新 |
| 51 | prefill/QSA.gate/Sigmoid | 10.0000 | 43.8574 | 438.5740 | 新 |
| 52 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 14.1603 | 424.8082 | 新 |
| 53 | prefill/Aux/Transpose | 91.0000 | 4.6463 | 422.8113 | 新 |
| 54 | prefill/PLE/_ple_gate_kernel | 1.0000 | 416.8533 | 416.8533 | 新 |
| 55 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 392.6872 | 392.6872 | 新 |
| 56 | draft1/Aux/UnionSparseGen | 1.0000 | 356.7739 | 356.7739 | 新 |
| 57 | prefill/QSA.rotation/TensorMove | 10.0000 | 34.5538 | 345.5377 | 新 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 284.3683 | 284.3683 | 新 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 139.5230 | 279.0460 | 新 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 122.2080 | 244.4160 | 新 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 235.6074 | 235.6074 | 新 |
| 62 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 223.2433 | 223.2433 | 新 |
| 63 | prefill/Router.cast/Cast | 40.0000 | 4.5766 | 183.0650 | 新 |
| 64 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 182.7950 | 182.7950 | 新 |
| 65 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.9872 | 179.6174 | 新 |
| 66 | draft1/Aux/TensorMove | 4.0000 | 44.3606 | 177.4422 | 新 |
| 67 | draft1/Aux/RmsNorm | 4.0000 | 40.3433 | 161.3733 | 新 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2484 | 157.4526 | 新 |
| 69 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 152.5134 | 152.5134 | 新 |
| 70 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 151.3964 | 151.3964 | 新 |
| 71 | draft1/Aux/Add | 8.0000 | 17.9420 | 143.5362 | 新 |
| 72 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 142.4029 | 142.4029 | 新 |
| 73 | draft1/Aux/Slice | 4.0000 | 28.3321 | 113.3283 | 新 |
| 74 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 32.3515 | 97.0546 | 新 |
| 75 | prefill/Aux/TensorMove | 2.0000 | 46.0148 | 92.0296 | 新 |
| 76 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 84.9608 | 84.9608 | 新 |
| 77 | draft1/Aux/Mul | 8.0000 | 10.2927 | 82.3416 | 新 |
| 78 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 78.2913 | 78.2913 | 新 |
| 79 | prefill/Aux/SearchSorted | 1.0000 | 77.1083 | 77.1083 | 新 |
| 80 | draft1/Router/MoeGatingTopK | 1.0000 | 75.5127 | 75.5127 | 新 |
| 81 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.7284 | 71.1852 | 新 |
| 82 | draft1/Routed.activation/SwiGlu | 1.0000 | 67.0358 | 67.0358 | 新 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.7877 | 62.2406 | 新 |
| 84 | draft1/QSA.gate/Mul | 1.0000 | 62.1821 | 62.1821 | 新 |
| 85 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 59.1849 | 59.1849 | 新 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 58.0669 | 58.0669 | 新 |
| 87 | draft1/Aux/ConcatD | 4.0000 | 14.2845 | 57.1381 | 新 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 55.1280 | 55.1280 | 新 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 51.6581 | 51.6581 | 新 |
| 90 | prefill/Aux/Tile | 1.0000 | 49.8519 | 49.8519 | 新 |
| 91 | draft1/QSA.gate/Sigmoid | 1.0000 | 49.7593 | 49.7593 | 新 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.3166 | 45.3166 | 新 |
| 93 | draft1/Aux/DynamicMxQuant | 1.0000 | 45.0874 | 45.0874 | 新 |
| 94 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.8133 | 43.8133 | 新 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.3099 | 36.4088 | 新 |
| 96 | draft1/QSA.rotation/TensorMove | 1.0000 | 35.4376 | 35.4376 | 新 |
| 97 | draft1/Router/MatMulV3 | 1.0000 | 32.8478 | 32.8478 | 新 |
| 98 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.7003 | 32.4037 | 新 |
| 99 | prefill/Aux/Sub | 19.0000 | 1.6642 | 31.6206 | 新 |
| 100 | prefill/Aux/Add | 12.0000 | 2.4673 | 29.6078 | 新 |
| 101 | prefill/Aux/Fill | 17.4444 | 1.6257 | 28.3598 | 新 |
| 102 | prefill/Aux/Index | 7.0000 | 3.9566 | 27.6963 | 新 |
| 103 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.0279 | 25.0279 | 新 |
| 104 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 24.6117 | 24.6117 | 新 |
| 105 | prefill/Aux/FloorDiv | 8.0000 | 2.8790 | 23.0319 | 新 |
| 106 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 22.2448 | 22.2448 | 新 |
| 107 | prefill/Aux/Range | 6.0000 | 3.1791 | 19.0743 | 新 |
| 108 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.1467 | 18.1467 | 新 |
| 109 | draft1/Aux/GatherV2 | 1.0000 | 17.7863 | 17.7863 | 新 |
| 110 | prefill/Aux/SelectV2 | 8.0000 | 2.1479 | 17.1833 | 新 |
| 111 | prefill/Aux/GreaterEqual | 9.0000 | 1.8609 | 16.7478 | 新 |
| 112 | prefill/Aux/LogicalAnd | 10.0000 | 1.6350 | 16.3498 | 新 |
| 113 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 16.2148 | 16.2148 | 新 |
| 114 | draft1/Aux/Index | 3.0000 | 4.3603 | 13.0808 | 新 |
| 115 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.9911 | 12.9911 | 新 |
| 116 | prefill/Aux/Less | 6.0000 | 2.1603 | 12.9616 | 新 |
| 117 | draft1/Aux/Sub | 2.0000 | 5.9814 | 11.9629 | 新 |
| 118 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.6718 | 11.6718 | 新 |
| 119 | prefill/Aux/Greater | 6.0000 | 1.8234 | 10.9401 | 新 |
| 120 | prefill/Aux/Mul | 4.0000 | 2.6318 | 10.5273 | 新 |
| 121 | prefill/Aux/FloorMod | 3.0000 | 3.1611 | 9.4834 | 新 |
| 122 | draft1/Aux/Fill | 5.0000 | 1.7866 | 8.9331 | 新 |
| 123 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.8997 | 8.8997 | 新 |
| 124 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.7420 | 8.7420 | 新 |
| 125 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.9953 | 7.9953 | 新 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.9289 | 7.9289 | 新 |
| 127 | prefill/Aux/_apply_write_kernel | 2.7778 | 2.7890 | 7.7471 | 新 |
| 128 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 7.5036 | 7.5036 | 新 |
| 129 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.7315 | 7.4630 | 新 |
| 130 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3487 | 7.3487 | 新 |
| 131 | prefill/Aux/AxpyV2 | 2.0000 | 3.3756 | 6.7512 | 新 |
| 132 | prefill/Aux/ViewCopy | 2.0000 | 3.3537 | 6.7074 | 新 |
| 133 | draft1/Aux/Cast | 3.0000 | 2.1986 | 6.5958 | 新 |
| 134 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.6667 | 9.4622 | 6.3081 | 新 |
| 135 | draft1/Aux/BroadcastTo | 3.0000 | 1.8928 | 5.6783 | 新 |
| 136 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.5736 | 5.5736 | 新 |
| 137 | prefill/Aux/Minimum | 2.0000 | 2.7337 | 5.4673 | 新 |
| 138 | draft1/Router.cast/Cast | 1.0000 | 4.6478 | 4.6478 | 新 |
| 139 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.3099 | 4.3099 | 新 |
| 140 | prefill/Aux/Slice | 1.0000 | 3.7306 | 3.7306 | 新 |
| 141 | prefill/Aux/MaskedFill | 1.0000 | 3.6073 | 3.6073 | 新 |
| 142 | draft1/Aux/IndexPutV2 | 1.0000 | 3.5297 | 3.5297 | 新 |
| 143 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.4868 | 3.4868 | 新 |
| 144 | prefill/Aux/ZerosLike | 1.4444 | 2.2595 | 3.2638 | 新 |
| 145 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0929 | 3.0929 | 新 |
| 146 | prefill/Aux/Equal | 1.0000 | 2.7669 | 2.7669 | 新 |
| 147 | prefill/Aux/Cumsum | 1.0000 | 2.4166 | 2.4166 | 新 |
| 148 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.2973 | 2.2973 | 新 |
| 149 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.2908 | 2.2908 | 新 |
| 150 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.2591 | 2.2591 | 新 |
| 151 | prefill/Aux/BroadcastTo | 1.0000 | 2.2262 | 2.2262 | 新 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7404 | 1.7404 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 4502.0280 | 4502.0280 | 17 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 137.7470 | 4132.4087 | 18 |
| 19 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 194.7444 | 3894.8888 | 19 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 384.0251 | 3840.2510 | 20 |
| 21 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 380.3304 | 3803.3045 | 21 |
| 22 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 115.6093 | 3468.2775 | 22 |
| 23 | prefill/Router/MoeGatingTopK | 40.0000 | 75.6430 | 3025.7210 | 23 |
| 24 | prefill/Routed.activation/SwiGlu | 40.0000 | 67.8485 | 2713.9400 | 24 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 207.9528 | 2079.5283 | 25 |
| 26 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1855.9588 | 1855.9588 | 26 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.4230 | 1816.9202 | 27 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.7483 | 1749.9308 | 28 |
| 29 | prefill/QSA.rotation/Cast | 40.6667 | 36.4123 | 1480.7657 | 29 |
| 30 | prefill/Router/MatMulV3 | 40.0000 | 32.6989 | 1307.9565 | 30 |
| 31 | prefill/PLE/_lookup_quantized | 1.0000 | 1225.3538 | 1225.3538 | 31 |
| 32 | draft1/HC/TextGatedResidual | 3.0000 | 383.7294 | 1151.1882 | 32 |
| 33 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.2684 | 1010.7370 | 33 |
| 34 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 25.1196 | 1004.7828 | 34 |
| 35 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 84.1572 | 841.5722 | 35 |
| 36 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 82.7541 | 827.5413 | 36 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.2981 | 806.5962 | 37 |
| 38 | prefill/PLE/MatMulV3 | 1.0000 | 800.9247 | 800.9247 | 38 |
| 39 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.7040 | 777.0395 | 39 |
| 40 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2560 | 730.2417 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 23.9418 | 718.2537 | 41 |
| 42 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.3946 | 671.8388 | 42 |
| 43 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 649.7198 | 649.7198 | 43 |
| 44 | prefill/QSA.gate/Mul | 10.0000 | 62.7860 | 627.8603 | 44 |
| 45 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.6685 | 626.7393 | 45 |
| 46 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 60.1638 | 601.6383 | 46 |
| 47 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.2052 | 558.6155 | 47 |
| 48 | prefill/Aux/DynamicMxQuant | 19.3333 | 28.4562 | 550.1533 | 48 |
| 49 | prefill/Shared.gate/MatMulV3 | 40.0000 | 13.0372 | 521.4872 | 49 |
| 50 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.5553 | 462.2103 | 50 |
| 51 | prefill/QSA.gate/Sigmoid | 10.0000 | 43.8425 | 438.4250 | 51 |
| 52 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 14.1608 | 424.8242 | 52 |
| 53 | prefill/Aux/Transpose | 91.0000 | 4.6457 | 422.7632 | 53 |
| 54 | prefill/PLE/_ple_gate_kernel | 1.0000 | 416.7065 | 416.7065 | 54 |
| 55 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 377.1587 | 377.1587 | 55 |
| 56 | draft1/Aux/UnionSparseGen | 1.0000 | 355.6161 | 355.6161 | 56 |
| 57 | prefill/QSA.rotation/TensorMove | 10.0000 | 34.5008 | 345.0082 | 57 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 284.3413 | 284.3413 | 58 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 139.9222 | 279.8445 | 59 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 122.2805 | 244.5610 | 60 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 235.7458 | 235.7458 | 61 |
| 62 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 223.0515 | 223.0515 | 62 |
| 63 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 187.5140 | 187.5140 | 64 |
| 64 | prefill/Router.cast/Cast | 40.0000 | 4.5872 | 183.4873 | 63 |
| 65 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.9194 | 177.5817 | 65 |
| 66 | draft1/Aux/TensorMove | 4.0000 | 44.2480 | 176.9920 | 66 |
| 67 | draft1/Aux/RmsNorm | 4.0000 | 40.1589 | 160.6355 | 67 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2622 | 157.8647 | 68 |
| 69 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 153.2028 | 153.2028 | 69 |
| 70 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 151.4342 | 151.4342 | 70 |
| 71 | draft1/Aux/Add | 8.0000 | 17.9189 | 143.3515 | 71 |
| 72 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 142.0292 | 142.0292 | 72 |
| 73 | draft1/Aux/Slice | 4.0000 | 28.3911 | 113.5645 | 73 |
| 74 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 32.3201 | 96.9603 | 74 |
| 75 | prefill/Aux/TensorMove | 2.0000 | 46.0622 | 92.1245 | 75 |
| 76 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 84.7927 | 84.7927 | 76 |
| 77 | prefill/Aux/SearchSorted | 1.0000 | 84.6335 | 84.6335 | 79 |
| 78 | draft1/Aux/Mul | 8.0000 | 10.3611 | 82.8888 | 77 |
| 79 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 79.8630 | 79.8630 | 78 |
| 80 | draft1/Router/MoeGatingTopK | 1.0000 | 75.5670 | 75.5670 | 80 |
| 81 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.8289 | 71.4867 | 81 |
| 82 | draft1/Routed.activation/SwiGlu | 1.0000 | 66.8280 | 66.8280 | 82 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.8439 | 62.9705 | 83 |
| 84 | draft1/QSA.gate/Mul | 1.0000 | 62.0383 | 62.0383 | 84 |
| 85 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 59.5921 | 59.5921 | 85 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 58.0015 | 58.0015 | 86 |
| 87 | draft1/Aux/ConcatD | 4.0000 | 13.9120 | 55.6478 | 87 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 55.0795 | 55.0795 | 88 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 51.4318 | 51.4318 | 89 |
| 90 | prefill/Aux/Tile | 1.0000 | 50.0863 | 50.0863 | 90 |
| 91 | draft1/QSA.gate/Sigmoid | 1.0000 | 49.2907 | 49.2907 | 91 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.3452 | 45.3452 | 92 |
| 93 | draft1/Aux/DynamicMxQuant | 1.0000 | 45.0680 | 45.0680 | 93 |
| 94 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.8137 | 43.8137 | 94 |
| 95 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.3439 | 36.7833 | 95 |
| 96 | draft1/QSA.rotation/TensorMove | 1.0000 | 35.7983 | 35.7983 | 96 |
| 97 | draft1/Router/MatMulV3 | 1.0000 | 32.9623 | 32.9623 | 97 |
| 98 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.7023 | 32.4272 | 98 |
| 99 | prefill/Aux/Sub | 19.0000 | 1.6846 | 32.0083 | 99 |
| 100 | prefill/Aux/Add | 12.0000 | 2.4448 | 29.3372 | 100 |
| 101 | prefill/Aux/Fill | 17.4444 | 1.6215 | 28.2860 | 101 |
| 102 | prefill/Aux/Index | 7.0000 | 3.9691 | 27.7835 | 102 |
| 103 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.1390 | 25.1390 | 103 |
| 104 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 24.6165 | 24.6165 | 104 |
| 105 | prefill/Aux/FloorDiv | 8.0000 | 2.8761 | 23.0090 | 105 |
| 106 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 22.2603 | 22.2603 | 106 |
| 107 | prefill/Aux/Range | 6.0000 | 3.1771 | 19.0623 | 107 |
| 108 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.3168 | 18.3168 | 108 |
| 109 | draft1/Aux/GatherV2 | 1.0000 | 18.0235 | 18.0235 | 109 |
| 110 | prefill/Aux/SelectV2 | 8.0000 | 2.1449 | 17.1593 | 110 |
| 111 | prefill/Aux/GreaterEqual | 9.0000 | 1.8670 | 16.8032 | 111 |
| 112 | prefill/Aux/LogicalAnd | 10.0000 | 1.6077 | 16.0772 | 112 |
| 113 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 16.0712 | 16.0712 | 113 |
| 114 | draft1/Aux/Index | 3.0000 | 4.3789 | 13.1367 | 114 |
| 115 | draft1/Shared.gate/MatMulV3 | 1.0000 | 13.0063 | 13.0063 | 115 |
| 116 | prefill/Aux/Less | 6.0000 | 2.1611 | 12.9663 | 116 |
| 117 | draft1/Aux/Sub | 2.0000 | 6.0374 | 12.0748 | 117 |
| 118 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.8607 | 11.8607 | 118 |
| 119 | prefill/Aux/Greater | 6.0000 | 1.8457 | 11.0740 | 119 |
| 120 | prefill/Aux/Mul | 4.0000 | 2.6902 | 10.7607 | 120 |
| 121 | prefill/Aux/FloorMod | 3.0000 | 3.1745 | 9.5235 | 121 |
| 122 | draft1/Aux/Fill | 5.0000 | 1.7994 | 8.9970 | 122 |
| 123 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.8793 | 8.8793 | 123 |
| 124 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.6588 | 8.6588 | 124 |
| 125 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 8.0173 | 8.0173 | 125 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.8458 | 7.8458 | 126 |
| 127 | prefill/Aux/_apply_write_kernel | 2.7778 | 2.8218 | 7.8382 | 127 |
| 128 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 7.5240 | 7.5240 | 128 |
| 129 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4258 | 7.4258 | 130 |
| 130 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.7050 | 7.4100 | 129 |
| 131 | prefill/Aux/AxpyV2 | 2.0000 | 3.3516 | 6.7032 | 131 |
| 132 | prefill/Aux/ViewCopy | 2.0000 | 3.3474 | 6.6948 | 132 |
| 133 | draft1/Aux/Cast | 3.0000 | 2.2128 | 6.6383 | 133 |
| 134 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.6667 | 9.2992 | 6.1995 | 134 |
| 135 | draft1/Aux/BroadcastTo | 3.0000 | 1.8892 | 5.6677 | 135 |
| 136 | prefill/Aux/Minimum | 2.0000 | 2.7775 | 5.5550 | 137 |
| 137 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.4787 | 5.4787 | 136 |
| 138 | draft1/Router.cast/Cast | 1.0000 | 4.6495 | 4.6495 | 138 |
| 139 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.2755 | 4.2755 | 139 |
| 140 | prefill/Aux/Slice | 1.0000 | 3.7182 | 3.7182 | 140 |
| 141 | prefill/Aux/MaskedFill | 1.0000 | 3.5818 | 3.5818 | 141 |
| 142 | draft1/Aux/IndexPutV2 | 1.0000 | 3.5103 | 3.5103 | 142 |
| 143 | prefill/Sampling/_post_update_kernel | 1.0000 | 3.4297 | 3.4297 | 143 |
| 144 | prefill/Aux/ZerosLike | 1.4444 | 2.2576 | 3.2610 | 144 |
| 145 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0937 | 3.0937 | 145 |
| 146 | prefill/Aux/Equal | 1.0000 | 2.7915 | 2.7915 | 146 |
| 147 | prefill/Aux/Cumsum | 1.0000 | 2.4378 | 2.4378 | 147 |
| 148 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.2897 | 2.2897 | 148 |
| 149 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.2793 | 2.2793 | 149 |
| 150 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.2213 | 2.2213 | 150 |
| 151 | prefill/Aux/BroadcastTo | 1.0000 | 2.1570 | 2.1570 | 151 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7382 | 1.7382 | 152 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.9113 | 3357.3395 | 22 |
| 18 | prefill/Aux/UnionSparseGen | 10.0000 | 281.0192 | 2810.1921 | 20 |
| 19 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 134.9539 | 2699.0781 | 19 |
| 20 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 254.5473 | 2545.4727 | 21 |
| 21 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 2417.8011 | 2417.8011 | 17 |
| 22 | prefill/Routed.activation/SwiGlu | 40.0000 | 53.8545 | 2154.1820 | 24 |
| 23 | prefill/Router/MoeGatingTopK | 40.0000 | 51.8977 | 2075.9070 | 23 |
| 24 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 178.6044 | 1786.0442 | 16 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 178.0654 | 1780.6541 | 25 |
| 26 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 27 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1627.6408 | 1627.6408 | 26 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.4862 | 1459.4479 | 28 |
| 29 | prefill/QSA.rotation/Cast | 40.6667 | 35.6962 | 1451.6469 | 29 |
| 30 | prefill/PLE/_lookup_quantized | 1.0000 | 1177.6533 | 1177.6533 | 31 |
| 31 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 22.7199 | 908.7955 | 34 |
| 32 | draft1/HC/TextGatedResidual | 3.0000 | 279.6155 | 838.8464 | 32 |
| 33 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 30 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 33 |
| 35 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.2981 | 806.5962 | 37 |
| 36 | prefill/PLE/MatMulV3 | 1.0000 | 800.9247 | 800.9247 | 38 |
| 37 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 79.5223 | 795.2226 | 36 |
| 38 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.7040 | 777.0395 | 39 |
| 39 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 73.3090 | 733.0899 | 35 |
| 40 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 21.8302 | 654.9049 | 41 |
| 41 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.0608 | 602.4330 | 40 |
| 42 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 60.1632 | 601.6316 | 46 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1816 | 575.4477 | 42 |
| 44 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 184.7627 | 554.2881 | 47 |
| 45 | prefill/QSA.gate/Mul | 10.0000 | 55.3010 | 553.0101 | 44 |
| 46 | prefill/Aux/DynamicMxQuant | 19.3333 | 25.8814 | 500.3731 | 48 |
| 47 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 12.0631 | 482.5247 | 45 |
| 48 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.3599 | 454.3978 | 50 |
| 49 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 436.7070 | 436.7070 | 43 |
| 50 | prefill/Aux/Transpose | 91.0000 | 4.4543 | 405.3389 | 53 |
| 51 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 35.9037 | 394.9411 | 95 |
| 52 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.9192 | 387.5765 | 52 |
| 53 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 49 |
| 54 | prefill/QSA.gate/Sigmoid | 10.0000 | 35.9030 | 359.0303 | 51 |
| 55 | prefill/QSA.rotation/TensorMove | 10.0000 | 35.9030 | 359.0303 | 57 |
| 56 | prefill/PLE/_ple_gate_kernel | 1.0000 | 304.3801 | 304.3801 | 54 |
| 57 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 58 |
| 58 | draft1/Aux/UnionSparseGen | 1.0000 | 253.6822 | 253.6822 | 56 |
| 59 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 110.9468 | 221.8937 | 60 |
| 60 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 110.2398 | 220.4796 | 59 |
| 61 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 190.6762 | 190.6762 | 62 |
| 62 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 187.5140 | 187.5140 | 63 |
| 63 | draft1/Aux/TensorMove | 4.0000 | 46.5682 | 186.2729 | 66 |
| 64 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 184.2898 | 184.2898 | 55 |
| 65 | prefill/Router.cast/Cast | 40.0000 | 4.4115 | 176.4599 | 64 |
| 66 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.7796 | 173.3865 | 65 |
| 67 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 61 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2622 | 157.8647 | 68 |
| 69 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 149.8279 | 149.8279 | 69 |
| 70 | draft1/Aux/RmsNorm | 4.0000 | 33.3447 | 133.3787 | 67 |
| 71 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 118.6527 | 118.6527 | 72 |
| 72 | draft1/Aux/Add | 8.0000 | 14.3860 | 115.0878 | 71 |
| 73 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 114.7220 | 114.7220 | 70 |
| 74 | draft1/Aux/Slice | 4.0000 | 28.3911 | 113.5645 | 73 |
| 75 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 124 |
| 76 | draft1/Aux/Mul | 8.0000 | 13.1715 | 105.3718 | 78 |
| 77 | prefill/Aux/TensorMove | 2.0000 | 48.1503 | 96.3007 | 75 |
| 78 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 30.6225 | 91.8674 | 74 |
| 79 | prefill/Aux/SearchSorted | 1.0000 | 84.6335 | 84.6335 | 77 |
| 80 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 79.8630 | 79.8630 | 79 |
| 81 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.6246 | 64.8738 | 81 |
| 82 | draft1/Aux/ConcatD | 4.0000 | 15.8112 | 63.2449 | 87 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.7620 | 61.9062 | 83 |
| 84 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 59.5915 | 59.5915 | 85 |
| 85 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 57.5801 | 57.5801 | 76 |
| 86 | draft1/QSA.gate/Mul | 1.0000 | 54.5903 | 54.5903 | 84 |
| 87 | draft1/Routed.activation/SwiGlu | 1.0000 | 53.8545 | 53.8545 | 82 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.7207 | 52.7207 | 88 |
| 89 | draft1/Router/MoeGatingTopK | 1.0000 | 51.9008 | 51.9008 | 80 |
| 90 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 48.1314 | 48.1314 | 86 |
| 91 | prefill/Aux/Tile | 1.0000 | 45.0947 | 45.0947 | 90 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 92 |
| 93 | draft1/QSA.gate/Sigmoid | 1.0000 | 41.0760 | 41.0760 | 91 |
| 94 | draft1/Aux/DynamicMxQuant | 1.0000 | 40.7589 | 40.7589 | 93 |
| 95 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.5452 | 36.5452 | 94 |
| 96 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 106 |
| 97 | draft1/QSA.rotation/TensorMove | 1.0000 | 35.9030 | 35.9030 | 96 |
| 98 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.2131 | 35.2131 | 89 |
| 99 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 143 |
| 100 | prefill/Aux/Sub | 19.0000 | 1.6417 | 31.1927 | 99 |
| 101 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.5928 | 31.1139 | 98 |
| 102 | prefill/Aux/_apply_write_kernel | 2.7778 | 10.5859 | 29.4053 | 127 |
| 103 | prefill/Aux/Add | 12.0000 | 2.3574 | 28.2892 | 100 |
| 104 | prefill/Aux/Fill | 17.4444 | 1.5732 | 27.4435 | 101 |
| 105 | prefill/Aux/Index | 7.0000 | 3.7754 | 26.4275 | 102 |
| 106 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 22.7199 | 22.7199 | 104 |
| 107 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 97 |
| 108 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 103 |
| 109 | prefill/Aux/FloorDiv | 8.0000 | 2.5119 | 20.0949 | 105 |
| 110 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 137 |
| 111 | prefill/Aux/Range | 6.0000 | 3.0003 | 18.0021 | 107 |
| 112 | draft1/Aux/GatherV2 | 1.0000 | 17.9906 | 17.9906 | 109 |
| 113 | prefill/Aux/SelectV2 | 8.0000 | 2.0255 | 16.2043 | 110 |
| 114 | prefill/Aux/LogicalAnd | 10.0000 | 1.5739 | 15.7389 | 112 |
| 115 | prefill/Aux/GreaterEqual | 9.0000 | 1.7280 | 15.5519 | 111 |
| 116 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 15.1738 | 15.1738 | 108 |
| 117 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 12.3526 | 12.3526 | 113 |
| 118 | prefill/Aux/Less | 6.0000 | 2.0056 | 12.0337 | 116 |
| 119 | draft1/Aux/Index | 3.0000 | 3.9695 | 11.9086 | 114 |
| 120 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.3599 | 11.3599 | 118 |
| 121 | prefill/Aux/Greater | 6.0000 | 1.7570 | 10.5420 | 119 |
| 122 | draft1/Aux/Sub | 2.0000 | 5.2326 | 10.4651 | 117 |
| 123 | prefill/Aux/Mul | 4.0000 | 2.5512 | 10.2049 | 120 |
| 124 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 115 |
| 125 | draft1/Aux/Fill | 5.0000 | 1.7129 | 8.5643 | 122 |
| 126 | prefill/Aux/FloorMod | 3.0000 | 2.7201 | 8.1602 | 121 |
| 127 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.4648 | 7.4648 | 123 |
| 128 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3771 | 7.3771 | 129 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3615 | 7.3615 | 126 |
| 130 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.9420 | 6.9420 | 125 |
| 131 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 6.8748 | 6.8748 | 128 |
| 132 | prefill/Aux/AxpyV2 | 2.0000 | 3.3320 | 6.6639 | 131 |
| 133 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.1802 | 6.3604 | 130 |
| 134 | prefill/Aux/ViewCopy | 2.0000 | 3.1606 | 6.3213 | 132 |
| 135 | draft1/Aux/Cast | 3.0000 | 2.0812 | 6.2435 | 133 |
| 136 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.6667 | 8.7197 | 5.8131 | 134 |
| 137 | draft1/Aux/BroadcastTo | 3.0000 | 1.8591 | 5.5774 | 135 |
| 138 | prefill/Aux/Minimum | 2.0000 | 2.6988 | 5.3977 | 136 |
| 139 | draft1/Router.cast/Cast | 1.0000 | 4.4591 | 4.4591 | 138 |
| 140 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.9676 | 3.9676 | 139 |
| 141 | prefill/Aux/Slice | 1.0000 | 3.7182 | 3.7182 | 140 |
| 142 | prefill/Aux/MaskedFill | 1.0000 | 3.4213 | 3.4213 | 141 |
| 143 | prefill/Aux/ZerosLike | 1.4444 | 2.2163 | 3.2013 | 144 |
| 144 | draft1/Aux/IndexPutV2 | 1.0000 | 3.1589 | 3.1589 | 142 |
| 145 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0424 | 3.0424 | 145 |
| 146 | prefill/Aux/Equal | 1.0000 | 2.5881 | 2.5881 | 146 |
| 147 | prefill/Aux/Cumsum | 1.0000 | 2.2908 | 2.2908 | 147 |
| 148 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.2213 | 2.2213 | 150 |
| 149 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.1891 | 2.1891 | 148 |
| 150 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1116 | 2.1116 | 149 |
| 151 | prefill/Aux/BroadcastTo | 1.0000 | 2.1024 | 2.1024 | 151 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7382 | 1.7382 | 152 |

</details>

### F3 · Top16 · P 单次 forward · 调度 chunk 含 MTP

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/HC/TextGatedResidual | 81.0000 | 280.2611 | 22701.1460 | 1 |
| 2 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 2175.5631 | 21755.6314 | 2 |
| 3 | prefill/QSA.projection/MatMulV3 | 40.0000 | 366.6590 | 14666.3610 | 3 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1451 | 14584.3538 | 4 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 336.9946 | 10109.8375 | 5 |
| 6 | prefill/GDN.projection/MatMulV3 | 60.0000 | 166.7599 | 10005.5955 | 6 |
| 7 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 110.5937 | 8847.4995 | 7 |
| 8 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 8 |
| 9 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 152.1543 | 6086.1731 | 9 |
| 10 | prefill/Aux/Cast | 67.3333 | 88.5712 | 5963.7922 | 10 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 195.8421 | 5875.2637 | 11 |
| 12 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 184.9063 | 5547.1877 | 12 |
| 13 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 118.9640 | 4758.5596 | 13 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 114.7220 | 4588.8783 | 14 |
| 15 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 414.6081 | 4146.0813 | 15 |
| 16 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 112.6020 | 3378.0588 | 16 |

T_stage = Top16 + Tail − O + G = 149704.4812 + 49449.7735 − 8608.3183 + 11054.4102 = **201600.3466 µs**。W=199154.2547，U=190545.9364。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.9113 | 3357.3395 | 17 |
| 18 | prefill/Aux/UnionSparseGen | 10.0000 | 280.8094 | 2808.0938 | 18 |
| 19 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 134.9539 | 2699.0781 | 19 |
| 20 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 254.5473 | 2545.4727 | 20 |
| 21 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 2347.5385 | 2347.5385 | 21 |
| 22 | prefill/Routed.activation/SwiGlu | 40.0000 | 53.8545 | 2154.1820 | 22 |
| 23 | prefill/Router/MoeGatingTopK | 40.0000 | 51.8977 | 2075.9070 | 23 |
| 24 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 178.6044 | 1786.0442 | 24 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 178.0654 | 1780.6541 | 25 |
| 26 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 26 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1627.6408 | 1627.6408 | 27 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.4862 | 1459.4479 | 28 |
| 29 | prefill/QSA.rotation/Cast | 40.6667 | 35.6962 | 1451.6469 | 29 |
| 30 | prefill/PLE/_lookup_quantized | 1.0000 | 1177.6533 | 1177.6533 | 30 |
| 31 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 22.7199 | 908.7955 | 31 |
| 32 | draft1/HC/TextGatedResidual | 3.0000 | 279.6155 | 838.8464 | 32 |
| 33 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 33 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 34 |
| 35 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.2981 | 806.5962 | 35 |
| 36 | prefill/PLE/MatMulV3 | 1.0000 | 800.9247 | 800.9247 | 36 |
| 37 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 79.5223 | 795.2226 | 37 |
| 38 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.7040 | 777.0395 | 38 |
| 39 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 73.3090 | 733.0899 | 39 |
| 40 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 21.8302 | 654.9049 | 40 |
| 41 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.0608 | 602.4330 | 41 |
| 42 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.1816 | 575.4477 | 43 |
| 43 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 57.1476 | 571.4757 | 42 |
| 44 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 184.7627 | 554.2881 | 44 |
| 45 | prefill/QSA.gate/Mul | 10.0000 | 55.3010 | 553.0101 | 45 |
| 46 | prefill/Aux/DynamicMxQuant | 19.3333 | 25.8814 | 500.3731 | 46 |
| 47 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 12.0631 | 482.5247 | 47 |
| 48 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.3599 | 454.3978 | 48 |
| 49 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 436.7070 | 436.7070 | 49 |
| 50 | prefill/Aux/Transpose | 91.0000 | 4.4543 | 405.3389 | 50 |
| 51 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 35.9037 | 394.9411 | 51 |
| 52 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.9192 | 387.5765 | 52 |
| 53 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 53 |
| 54 | prefill/QSA.gate/Sigmoid | 10.0000 | 35.9030 | 359.0303 | 54 |
| 55 | prefill/QSA.rotation/TensorMove | 10.0000 | 35.9030 | 359.0303 | 55 |
| 56 | prefill/PLE/_ple_gate_kernel | 1.0000 | 304.3801 | 304.3801 | 56 |
| 57 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 57 |
| 58 | draft1/Aux/UnionSparseGen | 1.0000 | 253.2975 | 253.2975 | 58 |
| 59 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 110.9468 | 221.8937 | 59 |
| 60 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 110.2398 | 220.4796 | 60 |
| 61 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 190.6762 | 190.6762 | 61 |
| 62 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 187.5140 | 187.5140 | 62 |
| 63 | draft1/Aux/TensorMove | 4.0000 | 46.5682 | 186.2729 | 63 |
| 64 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 184.2898 | 184.2898 | 64 |
| 65 | prefill/Router.cast/Cast | 40.0000 | 4.4115 | 176.4599 | 65 |
| 66 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 5.7796 | 173.3865 | 66 |
| 67 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 67 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.2622 | 157.8647 | 68 |
| 69 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 149.8279 | 149.8279 | 69 |
| 70 | draft1/Aux/RmsNorm | 4.0000 | 33.3447 | 133.3787 | 70 |
| 71 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 118.6527 | 118.6527 | 71 |
| 72 | draft1/Aux/Add | 8.0000 | 14.3860 | 115.0878 | 72 |
| 73 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 114.7220 | 114.7220 | 73 |
| 74 | draft1/Aux/Slice | 4.0000 | 28.3911 | 113.5645 | 74 |
| 75 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 75 |
| 76 | draft1/Aux/Mul | 8.0000 | 13.1715 | 105.3718 | 76 |
| 77 | prefill/Aux/TensorMove | 2.0000 | 48.1503 | 96.3007 | 77 |
| 78 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 30.6225 | 91.8674 | 78 |
| 79 | prefill/Aux/SearchSorted | 1.0000 | 84.6335 | 84.6335 | 79 |
| 80 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 79.8630 | 79.8630 | 80 |
| 81 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.6246 | 64.8738 | 81 |
| 82 | draft1/Aux/ConcatD | 4.0000 | 15.8112 | 63.2449 | 82 |
| 83 | prefill/Aux/GatherV2 | 13.0000 | 4.7620 | 61.9062 | 83 |
| 84 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 57.5801 | 57.5801 | 85 |
| 85 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 56.1640 | 56.1640 | 84 |
| 86 | draft1/QSA.gate/Mul | 1.0000 | 54.5903 | 54.5903 | 86 |
| 87 | draft1/Routed.activation/SwiGlu | 1.0000 | 53.8545 | 53.8545 | 87 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.7207 | 52.7207 | 88 |
| 89 | draft1/Router/MoeGatingTopK | 1.0000 | 51.9008 | 51.9008 | 89 |
| 90 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 48.1314 | 48.1314 | 90 |
| 91 | prefill/Aux/Tile | 1.0000 | 45.0947 | 45.0947 | 91 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 92 |
| 93 | draft1/QSA.gate/Sigmoid | 1.0000 | 41.0760 | 41.0760 | 93 |
| 94 | draft1/Aux/DynamicMxQuant | 1.0000 | 40.7589 | 40.7589 | 94 |
| 95 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.5452 | 36.5452 | 95 |
| 96 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 96 |
| 97 | draft1/QSA.rotation/TensorMove | 1.0000 | 35.9030 | 35.9030 | 97 |
| 98 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.2131 | 35.2131 | 98 |
| 99 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 99 |
| 100 | prefill/Aux/_apply_write_kernel | 3.0000 | 10.9088 | 32.7265 | 102 |
| 101 | prefill/Aux/Sub | 19.0000 | 1.6417 | 31.1927 | 100 |
| 102 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.5928 | 31.1139 | 101 |
| 103 | prefill/Aux/Add | 12.0000 | 2.3574 | 28.2892 | 103 |
| 104 | prefill/Aux/Fill | 17.5000 | 1.5732 | 27.5314 | 104 |
| 105 | prefill/Aux/Index | 7.0000 | 3.7754 | 26.4275 | 105 |
| 106 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 22.7199 | 22.7199 | 106 |
| 107 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 107 |
| 108 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 108 |
| 109 | prefill/Aux/FloorDiv | 8.0000 | 2.5119 | 20.0949 | 109 |
| 110 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 110 |
| 111 | prefill/Aux/Range | 6.0000 | 3.0003 | 18.0021 | 111 |
| 112 | draft1/Aux/GatherV2 | 1.0000 | 17.9906 | 17.9906 | 112 |
| 113 | prefill/Aux/SelectV2 | 8.0000 | 2.0255 | 16.2043 | 113 |
| 114 | prefill/Aux/LogicalAnd | 10.0000 | 1.5739 | 15.7389 | 114 |
| 115 | prefill/Aux/GreaterEqual | 9.0000 | 1.7280 | 15.5519 | 115 |
| 116 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 15.1738 | 15.1738 | 116 |
| 117 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 12.3526 | 12.3526 | 117 |
| 118 | prefill/Aux/Less | 6.0000 | 2.0056 | 12.0337 | 118 |
| 119 | draft1/Aux/Index | 3.0000 | 3.9695 | 11.9086 | 119 |
| 120 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.3599 | 11.3599 | 120 |
| 121 | prefill/Aux/Greater | 6.0000 | 1.7570 | 10.5420 | 121 |
| 122 | draft1/Aux/Sub | 2.0000 | 5.2326 | 10.4651 | 122 |
| 123 | prefill/Aux/Mul | 4.0000 | 2.5512 | 10.2049 | 123 |
| 124 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 124 |
| 125 | draft1/Aux/Fill | 5.0000 | 1.7129 | 8.5643 | 125 |
| 126 | prefill/Aux/FloorMod | 3.0000 | 2.7201 | 8.1602 | 126 |
| 127 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.4648 | 7.4648 | 127 |
| 128 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3771 | 7.3771 | 128 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3615 | 7.3615 | 129 |
| 130 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.9420 | 6.9420 | 130 |
| 131 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 6.8748 | 6.8748 | 131 |
| 132 | prefill/Aux/AxpyV2 | 2.0000 | 3.3320 | 6.6639 | 132 |
| 133 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.1802 | 6.3604 | 133 |
| 134 | prefill/Aux/ViewCopy | 2.0000 | 3.1606 | 6.3213 | 134 |
| 135 | draft1/Aux/Cast | 3.0000 | 2.0812 | 6.2435 | 135 |
| 136 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.6667 | 8.7197 | 5.8131 | 136 |
| 137 | draft1/Aux/BroadcastTo | 3.0000 | 1.8591 | 5.5774 | 137 |
| 138 | prefill/Aux/Minimum | 2.0000 | 2.6988 | 5.3977 | 138 |
| 139 | draft1/Router.cast/Cast | 1.0000 | 4.4591 | 4.4591 | 139 |
| 140 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.9676 | 3.9676 | 140 |
| 141 | prefill/Aux/Slice | 1.0000 | 3.7182 | 3.7182 | 141 |
| 142 | prefill/Aux/MaskedFill | 1.0000 | 3.4213 | 3.4213 | 142 |
| 143 | prefill/Aux/ZerosLike | 1.5000 | 2.2146 | 3.3219 | 143 |
| 144 | draft1/Aux/IndexPutV2 | 1.0000 | 3.1589 | 3.1589 | 144 |
| 145 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.0424 | 3.0424 | 145 |
| 146 | prefill/Aux/Equal | 1.0000 | 2.5881 | 2.5881 | 146 |
| 147 | prefill/Aux/Cumsum | 1.0000 | 2.2908 | 2.2908 | 147 |
| 148 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.2213 | 2.2213 | 148 |
| 149 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.1891 | 2.1891 | 149 |
| 150 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1116 | 2.1116 | 150 |
| 151 | prefill/Aux/BroadcastTo | 1.0000 | 2.1024 | 2.1024 | 151 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7382 | 1.7382 | 152 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
