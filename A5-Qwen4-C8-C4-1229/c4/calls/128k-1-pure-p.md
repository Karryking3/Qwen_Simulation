# c4/128k-1-pure-p · P 单次 forward · 调度 chunk 含 MTP

[返回总表](../REVIEW.md) · [来源](../../baseline.json) · [逐次调用](../../calls.csv.gz) · [定价](../../roofline.csv.gz)

TP/PP/DP/EP 均为 1。目标角色卡 1 张，卡号 5。KV 容量 8698578 token，采样峰值 1.5030%。P 命中采样 disabled%，正式全程 0.0000%。
评分窗口 total，计入 80 条。D 客户端 actual —，MTP 全程代理 —%。总窗 TPS 26598.0201。

B0 为实测瞬时运行/等待。仿真列为运行均值/等待上界估计，均为条件推演。

| 档 | RR | CC | N | 运行/等待 | KV % | TTFT ms | TPOT ms | TPS/卡 | 相对 B0 % | 约束 |
|---|---|---|---|---|---|---|---|---|---|---|
| B0 | 0.205015 | 20 | 80 | 1/0 | 0.22 | 7117.5 | — | 26598.0201 | 0 | 实测 |
| Braw | 0.2050 | 20 | 80 | 1.0000/19 | 1.5068 | 112396.0886 | — | 16419.7634 | -38.2670 | SLO |
| Bcal | 0.2050 | 20 | 80 | 0.9585/0 | 1.5068 | 4672.6445 | — | 26885.8517 | 1.0822 | 条件可行 |
| V1.5 | 0.2050 | 20 | 80 | 0.8812/0 | 1.5068 | 4291.5610 | — | 26912.1479 | 1.1810 | 条件可行 |
| F0-limit | 0.2050 | 20 | 80 | 0.7510/0 | 1.5068 | 3651.7521 | — | 26956.4129 | 1.3474 | 条件可行 |
| F3 | 0.2723 | 64 | 256 | 0.9943/0 | 1.5068 | 3651.7521 | — | 35689.8066 | 34.1822 | 条件可行 |

| T | 末次草稿 T | 活跃 | 步数 | 频率 | 代表步 |
|---|---|---|---|---|---|
| 8192 | 8192 | 1 | 7 | 1.0000 | 0 |

[原始 Type 汇总](../../raw_type.csv.gz) · 下表逐形状取代表步，次数和累计均为单次 forward。

<details><summary>代表步 0 · T / T2 / 活跃 8192 / 8192 / 1</summary>

| 排名 | 路径 | 次数 | 单次 µs | 累计 µs |
|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10 | 5939.5516 | 59395.5160 |
| 2 | prefill/HC/TextGatedResidual | 81 | 387.0685 | 31352.5500 |
| 3 | prefill/QSA.projection/MatMulV3 | 40 | 368.2212 | 14728.8490 |
| 4 | prefill/GDN.projection/QuantBatchMatmulV3 | 30 | 486.0148 | 14580.4450 |
| 5 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30 | 455.2416 | 13657.2470 |
| 6 | prefill/Aux/Cast | 65 | 165.0143 | 10725.9310 |
| 7 | prefill/GDN.projection/MatMulV3 | 60 | 175.6038 | 10536.2270 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80 | 121.6293 | 9730.3470 |
| 9 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10 | 950.4555 | 9504.5550 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40 | 230.2422 | 9209.6880 |
| 11 | prefill/GDN/CausalConv1d | 30 | 233.2693 | 6998.0800 |
| 12 | draft1/QSA/GenericBlockSparseAttention | 1 | 6189.2350 | 6189.2350 |
| 13 | prefill/QSA/_store_mxfp4_kv_kernel | 10 | 617.1059 | 6171.0590 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40 | 151.6728 | 6066.9130 |
| 15 | prefill/QSA.projection/QuantBatchMatmulV3 | 30 | 201.2087 | 6036.2610 |
| 16 | prefill/Router/MoeInitRoutingV3 | 40 | 150.6628 | 6026.5120 |
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40 | 143.8161 | 5752.6460 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30 | 138.2334 | 4147.0020 |
| 19 | prefill/Aux/UnionSparseGen | 10 | 388.0987 | 3880.9870 |
| 20 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20 | 193.3829 | 3867.6590 |
| 21 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10 | 380.0625 | 3800.6250 |
| 22 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30 | 114.8653 | 3445.9580 |
| 23 | prefill/Router/MoeGatingTopK | 40 | 75.5544 | 3022.1760 |
| 24 | prefill/Routed.activation/SwiGlu | 40 | 67.6441 | 2705.7640 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10 | 208.7839 | 2087.8390 |
| 26 | prefill/PLE/_ple_conv_kernel | 1 | 1833.6640 | 1833.6640 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40 | 45.4395 | 1817.5800 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40 | 43.9051 | 1756.2030 |
| 29 | prefill/QSA.rotation/Cast | 43 | 36.4725 | 1568.3190 |
| 30 | prefill/Router/MatMulV3 | 40 | 32.7328 | 1309.3120 |
| 31 | prefill/PLE/_lookup_quantized | 1 | 1228.4330 | 1228.4330 |
| 32 | draft1/HC/TextGatedResidual | 3 | 389.4887 | 1168.4660 |
| 33 | prefill/Shared.down/QuantBatchMatmulV3 | 40 | 25.3654 | 1014.6160 |
| 34 | prefill/Routed.quant/DynamicMxQuant | 40 | 25.0464 | 1001.8540 |
| 35 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1 | 870.7840 | 870.7840 |
| 36 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10 | 86.9881 | 869.8810 |
| 37 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10 | 83.5149 | 835.1490 |
| 38 | prefill/Aux/_broadcast_union_inputs_kernel | 10 | 82.6510 | 826.5100 |
| 39 | draft1/QSA.projection/MatMulV3 | 2 | 403.1680 | 806.3360 |
| 40 | prefill/PLE/MatMulV3 | 1 | 800.5560 | 800.5560 |
| 41 | prefill/QSA.Indexer/_store_indexer_keys | 10 | 79.5739 | 795.7390 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40 | 18.2160 | 728.6390 |
| 43 | prefill/QSA.projection.quant/DynamicMxQuant | 30 | 23.9945 | 719.8350 |
| 44 | prefill/GDN.projection.quant/DynamicMxQuant | 30 | 22.5477 | 676.4310 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1 | 650.0590 | 650.0590 |
| 46 | prefill/Shared.activation/SwigluGroupQuant | 40 | 15.7302 | 629.2080 |
| 47 | prefill/QSA.gate/Mul | 10 | 62.0097 | 620.0970 |
| 48 | draft1/QSA.projection/QuantBatchMatmulV3 | 3 | 186.1153 | 558.3460 |
| 49 | prefill/Shared.gate/MatMulV3 | 40 | 13.2963 | 531.8510 |
| 50 | prefill/Aux/DynamicMxQuant | 17 | 30.2166 | 513.6820 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40 | 11.4906 | 459.6260 |
| 52 | prefill/QSA.gate/Sigmoid | 10 | 44.0503 | 440.5030 |
| 53 | prefill/GDN/fused_gdn_gating_kernel | 30 | 14.1301 | 423.9040 |
| 54 | prefill/Aux/Transpose | 91 | 4.6527 | 423.3930 |
| 55 | prefill/PLE/_ple_gate_kernel | 1 | 423.2420 | 423.2420 |
| 56 | draft1/Aux/UnionSparseGen | 1 | 358.9020 | 358.9020 |
| 57 | prefill/QSA.rotation/TensorMove | 10 | 35.6136 | 356.1360 |
| 58 | prefill/Logits/MatMulV3 | 1 | 285.6240 | 285.6240 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2 | 139.9310 | 279.8620 |
| 60 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1 | 242.5620 | 242.5620 |
| 61 | draft1/HC/_hc_combine_final_rowpair_kernel | 2 | 121.2015 | 242.4030 |
| 62 | draft1/Routed.GMM1/GroupedMatmul | 1 | 232.9970 | 232.9970 |
| 63 | draft1/QSA/_compress_qsa_groups_kernel | 1 | 223.0120 | 223.0120 |
| 64 | prefill/GDN/_gather_ssm_states_kernel | 30 | 6.2736 | 188.2080 |
| 65 | prefill/Router.cast/Cast | 40 | 4.6295 | 185.1780 |
| 66 | draft1/Aux/TensorMove | 4 | 44.8837 | 179.5350 |
| 67 | draft1/Aux/RmsNorm | 4 | 40.7670 | 163.0680 |
| 68 | prefill/Aux/SearchSorted | 1 | 157.3360 | 157.3360 |
| 69 | prefill/GDN/_scatter_ssm_states_kernel | 30 | 5.1142 | 153.4260 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1 | 149.7440 | 149.7440 |
| 71 | draft1/Routed.GMM2/GroupedMatmul | 1 | 147.7260 | 147.7260 |
| 72 | draft1/Aux/Add | 8 | 18.4039 | 147.2310 |
| 73 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1 | 140.2310 | 140.2310 |
| 74 | draft1/Aux/Slice | 4 | 27.8607 | 111.4430 |
| 75 | prefill/Aux/TensorMove | 2 | 46.3820 | 92.7640 |
| 76 | draft1/Aux/_broadcast_union_inputs_kernel | 1 | 83.9880 | 83.9880 |
| 77 | draft1/QSA/_pack_qsa_group_indices_kernel | 1 | 82.7380 | 82.7380 |
| 78 | draft1/Aux/Mul | 8 | 10.2200 | 81.7600 |
| 79 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1 | 76.0690 | 76.0690 |
| 80 | draft1/Router/MoeGatingTopK | 1 | 75.7860 | 75.7860 |
| 81 | prefill/Aux/_zero_kv_blocks_kernel | 3 | 24.9750 | 74.9250 |
| 82 | draft1/QSA.projection.quant/DynamicMxQuant | 3 | 23.6627 | 70.9880 |
| 83 | draft1/Routed.activation/SwiGlu | 1 | 68.7730 | 68.7730 |
| 84 | prefill/Aux/GatherV2 | 13 | 4.9155 | 63.9020 |
| 85 | draft1/QSA.gate/Mul | 1 | 62.5520 | 62.5520 |
| 86 | draft1/Aux/ConcatD | 4 | 14.8758 | 59.5030 |
| 87 | draft1/QSA.Indexer/_store_indexer_keys | 1 | 59.1440 | 59.1440 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1 | 53.9850 | 53.9850 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1 | 51.8120 | 51.8120 |
| 90 | prefill/Aux/Tile | 1 | 49.5790 | 49.5790 |
| 91 | draft1/QSA.gate/Sigmoid | 1 | 48.1170 | 48.1170 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1 | 45.6470 | 45.6470 |
| 93 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1 | 44.3670 | 44.3670 |
| 94 | draft1/Aux/DynamicMxQuant | 1 | 44.0970 | 44.0970 |
| 95 | draft1/QSA.rotation/TensorMove | 1 | 35.8370 | 35.8370 |
| 96 | draft1/Router/MatMulV3 | 1 | 32.7700 | 32.7700 |
| 97 | prefill/Aux/ClipByValueV2 | 12 | 2.7280 | 32.7360 |
| 98 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11 | 2.9412 | 32.3530 |
| 99 | prefill/Aux/Sub | 19 | 1.6567 | 31.4770 |
| 100 | prefill/Aux/Index | 7 | 4.3099 | 30.1690 |
| 101 | prefill/Aux/Add | 12 | 2.4603 | 29.5240 |
| 102 | prefill/QSA.Indexer.quant/DynamicMxQuant | 3 | 9.4850 | 28.4550 |
| 103 | prefill/Aux/Fill | 17 | 1.6255 | 27.6340 |
| 104 | draft1/Shared.down/QuantBatchMatmulV3 | 1 | 25.2740 | 25.2740 |
| 105 | draft1/Routed.quant/DynamicMxQuant | 1 | 24.4880 | 24.4880 |
| 106 | prefill/Aux/_prepare_rope_positions_kernel | 1 | 23.3320 | 23.3320 |
| 107 | prefill/Aux/FloorDiv | 8 | 2.7804 | 22.2430 |
| 108 | prefill/Aux/Range | 6 | 3.1355 | 18.8130 |
| 109 | draft1/Shared.quant/DynamicMxQuant | 1 | 17.4230 | 17.4230 |
| 110 | draft1/Aux/GatherV2 | 1 | 17.3880 | 17.3880 |
| 111 | prefill/Aux/SelectV2 | 8 | 2.1209 | 16.9670 |
| 112 | prefill/Aux/LogicalAnd | 10 | 1.6678 | 16.6780 |
| 113 | prefill/Aux/GreaterEqual | 9 | 1.8242 | 16.4180 |
| 114 | draft1/Shared.activation/SwigluGroupQuant | 1 | 14.7670 | 14.7670 |
| 115 | draft1/Aux/Index | 3 | 4.3760 | 13.1280 |
| 116 | draft1/Shared.gate/MatMulV3 | 1 | 12.9250 | 12.9250 |
| 117 | prefill/Aux/Less | 6 | 2.1538 | 12.9230 |
| 118 | draft1/Router.prequant/DynamicMxQuant | 1 | 11.8760 | 11.8760 |
| 119 | prefill/Aux/Mul | 4 | 2.7780 | 11.1120 |
| 120 | draft1/Aux/Sub | 2 | 5.4140 | 10.8280 |
| 121 | prefill/Aux/Greater | 6 | 1.7328 | 10.3970 |
| 122 | prefill/Aux/FloorMod | 3 | 3.2390 | 9.7170 |
| 123 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1 | 8.6760 | 8.6760 |
| 124 | prefill/Aux/_compute_slot_mappings_kernel | 1 | 8.6300 | 8.6300 |
| 125 | draft1/Aux/Fill | 5 | 1.6876 | 8.4380 |
| 126 | prefill/PLE/_ple_conv_writeback_kernel | 1 | 8.2670 | 8.2670 |
| 127 | prefill/Aux/_categorical_prepare_mass_kernel | 1 | 8.0220 | 8.0220 |
| 128 | prefill/Sampling/_categorical_sample_kernel | 1 | 7.6650 | 7.6650 |
| 129 | prefill/Aux/_token_request_mapping_kernel | 2 | 3.7765 | 7.5530 |
| 130 | draft1/Aux/_prepare_prefill_inputs_kernel | 1 | 7.3670 | 7.3670 |
| 131 | prefill/Aux/ViewCopy | 2 | 3.4335 | 6.8670 |
| 132 | draft1/Aux/Cast | 3 | 2.2747 | 6.8240 |
| 133 | prefill/Aux/AxpyV2 | 2 | 3.1235 | 6.2470 |
| 134 | prefill/Aux/_prepare_prefill_inputs_kernel | 1 | 6.1590 | 6.1590 |
| 135 | draft1/Aux/BroadcastTo | 3 | 1.9723 | 5.9170 |
| 136 | prefill/Aux/Minimum | 2 | 2.6940 | 5.3880 |
| 137 | draft1/Router.cast/Cast | 1 | 4.9780 | 4.9780 |
| 138 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1 | 4.2600 | 4.2600 |
| 139 | prefill/Aux/MaskedFill | 1 | 3.8260 | 3.8260 |
| 140 | prefill/Aux/Slice | 1 | 3.7360 | 3.7360 |
| 141 | draft1/Aux/IndexPutV2 | 1 | 3.4600 | 3.4600 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1 | 3.1280 | 3.1280 |
| 143 | prefill/Sampling/_post_update_kernel | 1 | 2.8460 | 2.8460 |
| 144 | prefill/Aux/Equal | 1 | 2.6870 | 2.6870 |
| 145 | prefill/Aux/_apply_write_kernel | 1 | 2.5880 | 2.5880 |
| 146 | prefill/Aux/Cumsum | 1 | 2.3550 | 2.3550 |
| 147 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1 | 2.3160 | 2.3160 |
| 148 | prefill/QSA/_prepare_qsa_lengths_kernel | 1 | 2.2620 | 2.2620 |
| 149 | prefill/Aux/ZerosLike | 1 | 2.2420 | 2.2420 |
| 150 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1 | 2.1950 | 2.1950 |
| 151 | prefill/Aux/BroadcastTo | 1 | 2.0880 | 2.0880 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1 | 1.8820 | 1.8820 |

</details>

### observed · Top16 · P 单次 forward · 调度 chunk 含 MTP

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 7140.4608 | 71404.6077 | 新 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 387.4135 | 31380.4946 | 新 |
| 3 | prefill/Aux/Cast | 66.8571 | 308.3001 | 20612.0656 | 新 |
| 4 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 2015.1017 | 20151.0174 | 新 |
| 5 | prefill/QSA.projection/MatMulV3 | 40.0000 | 390.0757 | 15603.0291 | 新 |
| 6 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.3174 | 14589.5216 | 新 |
| 7 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 454.8158 | 13644.4737 | 新 |
| 8 | prefill/GDN.projection/MatMulV3 | 60.0000 | 175.6836 | 10541.0146 | 新 |
| 9 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 121.5757 | 9726.0527 | 新 |
| 10 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 229.0526 | 9162.1031 | 新 |
| 11 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 7233.4474 | 7233.4474 | 新 |
| 12 | prefill/GDN/CausalConv1d | 30.0000 | 233.6240 | 7008.7193 | 新 |
| 13 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 617.1872 | 6171.8723 | 新 |
| 14 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 151.0488 | 6041.9517 | 新 |
| 15 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 201.2388 | 6037.1651 | 新 |
| 16 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 150.6592 | 6026.3671 | 新 |

T_stage = Top16 + Tail − O + G = 255333.9031 + 65803.2919 − 29621.4684 + 9567.7254 = **301083.4520 µs**。W=321137.1950，U=291515.7266。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 143.7616 | 5750.4654 | 新 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 138.9006 | 4167.0181 | 新 |
| 19 | prefill/Aux/UnionSparseGen | 10.0000 | 391.7551 | 3917.5510 | 新 |
| 20 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 193.7337 | 3874.6739 | 新 |
| 21 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 379.9356 | 3799.3556 | 新 |
| 22 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 115.2150 | 3456.4490 | 新 |
| 23 | prefill/Router/MoeGatingTopK | 40.0000 | 75.6740 | 3026.9581 | 新 |
| 24 | prefill/Routed.activation/SwiGlu | 40.0000 | 67.4819 | 2699.2747 | 新 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 208.8460 | 2088.4601 | 新 |
| 26 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 1935.8750 | 1935.8750 | 新 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1849.5494 | 1849.5494 | 新 |
| 28 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.3934 | 1815.7360 | 新 |
| 29 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.8010 | 1752.0391 | 新 |
| 30 | prefill/QSA.rotation/Cast | 41.1429 | 35.3833 | 1455.7706 | 新 |
| 31 | prefill/Router/MatMulV3 | 40.0000 | 32.6336 | 1305.3460 | 新 |
| 32 | prefill/PLE/_lookup_quantized | 1.0000 | 1233.3161 | 1233.3161 | 新 |
| 33 | draft1/HC/TextGatedResidual | 3.0000 | 384.9641 | 1154.8923 | 新 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.3242 | 1012.9699 | 新 |
| 35 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 24.9603 | 998.4126 | 新 |
| 36 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 82.8786 | 828.7863 | 新 |
| 37 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 82.8547 | 828.5473 | 新 |
| 38 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.1685 | 806.3370 | 新 |
| 39 | prefill/PLE/MatMulV3 | 1.0000 | 800.9166 | 800.9166 | 新 |
| 40 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 79.7948 | 797.9479 | 新 |
| 41 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 76.4761 | 764.7613 | 新 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2868 | 731.4719 | 新 |
| 43 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 23.9895 | 719.6844 | 新 |
| 44 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.4808 | 674.4254 | 新 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 650.2020 | 650.2020 | 新 |
| 46 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.5716 | 622.8643 | 新 |
| 47 | prefill/QSA.gate/Mul | 10.0000 | 62.1148 | 621.1479 | 新 |
| 48 | prefill/Aux/DynamicMxQuant | 19.1429 | 29.2433 | 559.7996 | 新 |
| 49 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.2859 | 558.8577 | 新 |
| 50 | prefill/Shared.gate/MatMulV3 | 40.0000 | 13.0902 | 523.6096 | 新 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.5288 | 461.1534 | 新 |
| 52 | prefill/QSA.gate/Sigmoid | 10.0000 | 44.4929 | 444.9291 | 新 |
| 53 | prefill/Aux/Transpose | 91.0000 | 4.6706 | 425.0251 | 新 |
| 54 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 14.0474 | 421.4226 | 新 |
| 55 | prefill/PLE/_ple_gate_kernel | 1.0000 | 417.6654 | 417.6654 | 新 |
| 56 | prefill/QSA.rotation/TensorMove | 10.0000 | 37.3839 | 373.8393 | 新 |
| 57 | draft1/Aux/UnionSparseGen | 1.0000 | 370.5730 | 370.5730 | 新 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 285.1516 | 285.1516 | 新 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 139.6870 | 279.3740 | 新 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 121.9870 | 243.9740 | 新 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 235.7867 | 235.7867 | 新 |
| 62 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 223.5134 | 223.5134 | 新 |
| 63 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.2711 | 188.1321 | 新 |
| 64 | prefill/Router.cast/Cast | 40.0000 | 4.5848 | 183.3919 | 新 |
| 65 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 181.5473 | 181.5473 | 新 |
| 66 | draft1/Aux/TensorMove | 4.0000 | 44.0703 | 176.2811 | 新 |
| 67 | draft1/Aux/RmsNorm | 4.0000 | 40.7650 | 163.0599 | 新 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.1149 | 153.4460 | 新 |
| 69 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 152.6019 | 152.6019 | 新 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 149.4080 | 149.4080 | 新 |
| 71 | draft1/Aux/Add | 8.0000 | 18.1925 | 145.5403 | 新 |
| 72 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 142.5784 | 142.5784 | 新 |
| 73 | draft1/Aux/Slice | 4.0000 | 27.9173 | 111.6693 | 新 |
| 74 | prefill/Aux/TensorMove | 2.0000 | 45.9093 | 91.8186 | 新 |
| 75 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 29.2739 | 87.8217 | 新 |
| 76 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 83.3863 | 83.3863 | 新 |
| 77 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 83.0967 | 83.0967 | 新 |
| 78 | draft1/Aux/Mul | 8.0000 | 10.3857 | 83.0854 | 新 |
| 79 | prefill/Aux/SearchSorted | 1.0000 | 77.7654 | 77.7654 | 新 |
| 80 | draft1/Router/MoeGatingTopK | 1.0000 | 75.8004 | 75.8004 | 新 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 73.7643 | 73.7643 | 新 |
| 82 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.6962 | 71.0887 | 新 |
| 83 | draft1/Routed.activation/SwiGlu | 1.0000 | 67.1536 | 67.1536 | 新 |
| 84 | draft1/QSA.gate/Mul | 1.0000 | 62.3129 | 62.3129 | 新 |
| 85 | prefill/Aux/GatherV2 | 13.0000 | 4.7506 | 61.7576 | 新 |
| 86 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 58.7906 | 58.7906 | 新 |
| 87 | draft1/Aux/ConcatD | 4.0000 | 14.6494 | 58.5977 | 新 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 54.3883 | 54.3883 | 新 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 52.0089 | 52.0089 | 新 |
| 90 | prefill/Aux/Tile | 1.0000 | 49.5761 | 49.5761 | 新 |
| 91 | draft1/QSA.gate/Sigmoid | 1.0000 | 46.1593 | 46.1593 | 新 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.4384 | 45.4384 | 新 |
| 93 | draft1/Aux/DynamicMxQuant | 1.0000 | 43.6800 | 43.6800 | 新 |
| 94 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.5080 | 43.5080 | 新 |
| 95 | draft1/QSA.rotation/TensorMove | 1.0000 | 37.7911 | 37.7911 | 新 |
| 96 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.0477 | 33.5243 | 新 |
| 97 | draft1/Router/MatMulV3 | 1.0000 | 32.5801 | 32.5801 | 新 |
| 98 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.7035 | 32.4426 | 新 |
| 99 | prefill/Aux/Sub | 19.0000 | 1.6745 | 31.8149 | 新 |
| 100 | prefill/Aux/Add | 12.0000 | 2.4473 | 29.3681 | 新 |
| 101 | prefill/Aux/Index | 7.0000 | 3.9984 | 27.9890 | 新 |
| 102 | prefill/Aux/Fill | 17.0000 | 1.5862 | 26.9659 | 新 |
| 103 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.0866 | 25.0866 | 新 |
| 104 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 24.5947 | 24.5947 | 新 |
| 105 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 23.8387 | 23.8387 | 新 |
| 106 | prefill/Aux/FloorDiv | 8.0000 | 2.9099 | 23.2789 | 新 |
| 107 | prefill/Aux/Range | 6.0000 | 3.1600 | 18.9603 | 新 |
| 108 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.3861 | 18.3861 | 新 |
| 109 | draft1/Aux/GatherV2 | 1.0000 | 17.3077 | 17.3077 | 新 |
| 110 | prefill/Aux/SelectV2 | 8.0000 | 2.1229 | 16.9831 | 新 |
| 111 | prefill/Aux/LogicalAnd | 10.0000 | 1.6563 | 16.5631 | 新 |
| 112 | prefill/Aux/GreaterEqual | 9.0000 | 1.8238 | 16.4141 | 新 |
| 113 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.7527 | 15.7527 | 新 |
| 114 | draft1/Aux/Index | 3.0000 | 4.5121 | 13.5363 | 新 |
| 115 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.9577 | 12.9577 | 新 |
| 116 | prefill/Aux/Less | 6.0000 | 2.1267 | 12.7603 | 新 |
| 117 | draft1/Aux/Sub | 2.0000 | 5.9269 | 11.8539 | 新 |
| 118 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.6503 | 11.6503 | 新 |
| 119 | prefill/Aux/Mul | 4.0000 | 2.6720 | 10.6881 | 新 |
| 120 | prefill/Aux/Greater | 6.0000 | 1.7152 | 10.2911 | 新 |
| 121 | prefill/Aux/FloorMod | 3.0000 | 3.2155 | 9.6464 | 新 |
| 122 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.9486 | 8.9486 | 新 |
| 123 | draft1/Aux/Fill | 5.0000 | 1.7670 | 8.8350 | 新 |
| 124 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.2177 | 8.2177 | 新 |
| 125 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.8571 | 9.5225 | 8.1621 | 新 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.8444 | 7.8444 | 新 |
| 127 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 7.5193 | 7.5193 | 新 |
| 128 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.7576 | 7.5153 | 新 |
| 129 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.4351 | 7.4351 | 新 |
| 130 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4026 | 7.4026 | 新 |
| 131 | prefill/Aux/ViewCopy | 2.0000 | 3.4086 | 6.8171 | 新 |
| 132 | draft1/Aux/Cast | 3.0000 | 2.2080 | 6.6239 | 新 |
| 133 | prefill/Aux/AxpyV2 | 2.0000 | 3.3054 | 6.6109 | 新 |
| 134 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 6.1863 | 6.1863 | 新 |
| 135 | draft1/Aux/BroadcastTo | 3.0000 | 1.8649 | 5.5946 | 新 |
| 136 | prefill/Aux/Minimum | 2.0000 | 2.7641 | 5.5283 | 新 |
| 137 | draft1/Router.cast/Cast | 1.0000 | 4.9584 | 4.9584 | 新 |
| 138 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.0763 | 4.0763 | 新 |
| 139 | prefill/Aux/MaskedFill | 1.0000 | 3.7366 | 3.7366 | 新 |
| 140 | prefill/Aux/Slice | 1.0000 | 3.7144 | 3.7144 | 新 |
| 141 | draft1/Aux/IndexPutV2 | 1.0000 | 3.2544 | 3.2544 | 新 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.2321 | 3.2321 | 新 |
| 143 | prefill/Sampling/_post_update_kernel | 1.0000 | 2.8371 | 2.8371 | 新 |
| 144 | prefill/Aux/Equal | 1.0000 | 2.7697 | 2.7697 | 新 |
| 145 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.6253 | 2.6253 | 新 |
| 146 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.3213 | 2.3213 | 新 |
| 147 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.3174 | 2.3174 | 新 |
| 148 | prefill/Aux/Cumsum | 1.0000 | 2.2849 | 2.2849 | 新 |
| 149 | prefill/Aux/BroadcastTo | 1.0000 | 2.2761 | 2.2761 | 新 |
| 150 | prefill/Aux/ZerosLike | 1.0000 | 2.1964 | 2.1964 | 新 |
| 151 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1791 | 2.1791 | 新 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7100 | 1.7100 | 新 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 143.8569 | 5754.2747 | 17 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 138.7898 | 4163.6945 | 18 |
| 19 | prefill/Aux/UnionSparseGen | 10.0000 | 390.3660 | 3903.6600 | 19 |
| 20 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 193.6474 | 3872.9475 | 20 |
| 21 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 380.1968 | 3801.9685 | 21 |
| 22 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 115.3074 | 3459.2207 | 22 |
| 23 | prefill/Router/MoeGatingTopK | 40.0000 | 75.6658 | 3026.6305 | 23 |
| 24 | prefill/Routed.activation/SwiGlu | 40.0000 | 67.5146 | 2700.5830 | 24 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 208.8890 | 2088.8902 | 25 |
| 26 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1847.2827 | 1847.2827 | 27 |
| 27 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 45.3792 | 1815.1670 | 28 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 43.7911 | 1751.6433 | 29 |
| 29 | prefill/QSA.rotation/Cast | 41.1429 | 35.3912 | 1456.0945 | 30 |
| 30 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 1397.0318 | 1397.0317 | 26 |
| 31 | prefill/Router/MatMulV3 | 40.0000 | 32.6335 | 1305.3390 | 31 |
| 32 | prefill/PLE/_lookup_quantized | 1.0000 | 1231.8383 | 1231.8382 | 32 |
| 33 | draft1/HC/TextGatedResidual | 3.0000 | 382.0054 | 1146.0162 | 33 |
| 34 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 25.3087 | 1012.3477 | 34 |
| 35 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 24.9619 | 998.4745 | 35 |
| 36 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 85.0073 | 850.0732 | 37 |
| 37 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 82.9820 | 829.8202 | 36 |
| 38 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.1393 | 806.2785 | 38 |
| 39 | prefill/PLE/MatMulV3 | 1.0000 | 800.8730 | 800.8730 | 39 |
| 40 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 79.8396 | 798.3960 | 40 |
| 41 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.4636 | 774.6357 | 41 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 18.2343 | 729.3702 | 42 |
| 43 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 23.8873 | 716.6192 | 43 |
| 44 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 22.5636 | 676.9090 | 44 |
| 45 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 650.0168 | 650.0168 | 45 |
| 46 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 15.5655 | 622.6187 | 46 |
| 47 | prefill/QSA.gate/Mul | 10.0000 | 61.8744 | 618.7445 | 47 |
| 48 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 186.2076 | 558.6227 | 49 |
| 49 | prefill/Aux/DynamicMxQuant | 19.1429 | 28.2403 | 540.6000 | 48 |
| 50 | prefill/Shared.gate/MatMulV3 | 40.0000 | 13.1055 | 524.2220 | 50 |
| 51 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.5223 | 460.8918 | 51 |
| 52 | prefill/QSA.gate/Sigmoid | 10.0000 | 44.3607 | 443.6070 | 52 |
| 53 | prefill/Aux/Transpose | 91.0000 | 4.6756 | 425.4805 | 53 |
| 54 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 14.0508 | 421.5230 | 54 |
| 55 | prefill/PLE/_ple_gate_kernel | 1.0000 | 418.4653 | 418.4652 | 55 |
| 56 | prefill/QSA.rotation/TensorMove | 10.0000 | 36.5932 | 365.9318 | 56 |
| 57 | draft1/Aux/UnionSparseGen | 1.0000 | 365.5630 | 365.5630 | 57 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 285.3512 | 285.3512 | 58 |
| 59 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 139.4430 | 278.8860 | 59 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 121.9124 | 243.8247 | 60 |
| 61 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 235.1258 | 235.1257 | 61 |
| 62 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 223.7090 | 223.7090 | 62 |
| 63 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 192.0685 | 192.0685 | 65 |
| 64 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.2416 | 187.2477 | 63 |
| 65 | prefill/Router.cast/Cast | 40.0000 | 4.6143 | 184.5730 | 64 |
| 66 | draft1/Aux/TensorMove | 4.0000 | 44.2994 | 177.1975 | 66 |
| 67 | draft1/Aux/RmsNorm | 4.0000 | 40.9053 | 163.6213 | 67 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.1192 | 153.5772 | 68 |
| 69 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 151.7198 | 151.7198 | 69 |
| 70 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 148.8210 | 148.8210 | 70 |
| 71 | draft1/Aux/Add | 8.0000 | 18.2515 | 146.0118 | 71 |
| 72 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 141.4305 | 141.4305 | 72 |
| 73 | draft1/Aux/Slice | 4.0000 | 27.7908 | 111.1630 | 73 |
| 74 | prefill/Aux/TensorMove | 2.0000 | 46.0115 | 92.0230 | 74 |
| 75 | prefill/Aux/SearchSorted | 1.0000 | 91.1313 | 91.1312 | 79 |
| 76 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 29.1654 | 87.4962 | 75 |
| 77 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 83.4423 | 83.4423 | 76 |
| 78 | draft1/Aux/Mul | 8.0000 | 10.3982 | 83.1855 | 78 |
| 79 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 82.6497 | 82.6497 | 77 |
| 80 | draft1/Router/MoeGatingTopK | 1.0000 | 75.6183 | 75.6183 | 80 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 74.4733 | 74.4732 | 81 |
| 82 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 23.4355 | 70.3065 | 82 |
| 83 | draft1/Routed.activation/SwiGlu | 1.0000 | 67.4207 | 67.4207 | 83 |
| 84 | draft1/QSA.gate/Mul | 1.0000 | 62.7550 | 62.7550 | 84 |
| 85 | prefill/Aux/GatherV2 | 13.0000 | 4.6637 | 60.6283 | 85 |
| 86 | draft1/Aux/ConcatD | 4.0000 | 14.8725 | 59.4900 | 87 |
| 87 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 58.9387 | 58.9387 | 86 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 54.4040 | 54.4040 | 88 |
| 89 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 51.8425 | 51.8425 | 89 |
| 90 | prefill/Aux/Tile | 1.0000 | 49.6215 | 49.6215 | 90 |
| 91 | draft1/QSA.gate/Sigmoid | 1.0000 | 46.4290 | 46.4290 | 91 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 45.3995 | 45.3995 | 92 |
| 93 | draft1/Aux/DynamicMxQuant | 1.0000 | 44.0203 | 44.0203 | 93 |
| 94 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 43.7293 | 43.7293 | 94 |
| 95 | draft1/QSA.rotation/TensorMove | 1.0000 | 36.9960 | 36.9960 | 95 |
| 96 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 3.0712 | 33.7836 | 96 |
| 97 | draft1/Router/MatMulV3 | 1.0000 | 32.6823 | 32.6822 | 97 |
| 98 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.7224 | 32.6688 | 98 |
| 99 | prefill/Aux/Sub | 19.0000 | 1.6818 | 31.9550 | 99 |
| 100 | prefill/Aux/Add | 12.0000 | 2.4599 | 29.5184 | 100 |
| 101 | prefill/Aux/Index | 7.0000 | 4.0995 | 28.6967 | 101 |
| 102 | prefill/Aux/Fill | 17.0000 | 1.5888 | 27.0090 | 102 |
| 103 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 25.1435 | 25.1435 | 103 |
| 104 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 24.9145 | 24.9145 | 104 |
| 105 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 23.8435 | 23.8435 | 105 |
| 106 | prefill/Aux/FloorDiv | 8.0000 | 2.8839 | 23.0710 | 106 |
| 107 | prefill/Aux/Range | 6.0000 | 3.1312 | 18.7873 | 107 |
| 108 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 18.2893 | 18.2892 | 108 |
| 109 | draft1/Aux/GatherV2 | 1.0000 | 17.2780 | 17.2780 | 109 |
| 110 | prefill/Aux/SelectV2 | 8.0000 | 2.1063 | 16.8500 | 110 |
| 111 | prefill/Aux/LogicalAnd | 10.0000 | 1.6608 | 16.6082 | 111 |
| 112 | prefill/Aux/GreaterEqual | 9.0000 | 1.8057 | 16.2517 | 112 |
| 113 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 15.2668 | 15.2667 | 113 |
| 114 | draft1/Aux/Index | 3.0000 | 4.6183 | 13.8550 | 114 |
| 115 | draft1/Shared.gate/MatMulV3 | 1.0000 | 12.9540 | 12.9540 | 115 |
| 116 | prefill/Aux/Less | 6.0000 | 2.1188 | 12.7130 | 116 |
| 117 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.8332 | 11.8332 | 118 |
| 118 | draft1/Aux/Sub | 2.0000 | 5.9084 | 11.8167 | 117 |
| 119 | prefill/Aux/Mul | 4.0000 | 2.7391 | 10.9562 | 119 |
| 120 | prefill/Aux/Greater | 6.0000 | 1.7455 | 10.4732 | 120 |
| 121 | prefill/Aux/FloorMod | 3.0000 | 3.1995 | 9.5985 | 121 |
| 122 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 8.8963 | 8.8962 | 122 |
| 123 | draft1/Aux/Fill | 5.0000 | 1.7402 | 8.7010 | 123 |
| 124 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 8.1975 | 8.1975 | 124 |
| 125 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.8571 | 9.4850 | 8.1300 | 125 |
| 126 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.8118 | 7.8118 | 126 |
| 127 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 7.5640 | 7.5640 | 127 |
| 128 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.7516 | 7.5032 | 128 |
| 129 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.4392 | 7.4392 | 130 |
| 130 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 7.4308 | 7.4307 | 129 |
| 131 | prefill/Aux/ViewCopy | 2.0000 | 3.4078 | 6.8155 | 131 |
| 132 | draft1/Aux/Cast | 3.0000 | 2.2165 | 6.6495 | 132 |
| 133 | prefill/Aux/AxpyV2 | 2.0000 | 3.3189 | 6.6377 | 133 |
| 134 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 5.9910 | 5.9910 | 134 |
| 135 | draft1/Aux/BroadcastTo | 3.0000 | 1.8862 | 5.6585 | 135 |
| 136 | prefill/Aux/Minimum | 2.0000 | 2.7823 | 5.5645 | 136 |
| 137 | draft1/Router.cast/Cast | 1.0000 | 4.7637 | 4.7637 | 137 |
| 138 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 4.0155 | 4.0155 | 138 |
| 139 | prefill/Aux/MaskedFill | 1.0000 | 3.8083 | 3.8082 | 139 |
| 140 | prefill/Aux/Slice | 1.0000 | 3.7230 | 3.7230 | 140 |
| 141 | draft1/Aux/IndexPutV2 | 1.0000 | 3.3718 | 3.3718 | 141 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.2373 | 3.2372 | 142 |
| 143 | prefill/Aux/Equal | 1.0000 | 2.8253 | 2.8253 | 144 |
| 144 | prefill/Sampling/_post_update_kernel | 1.0000 | 2.7378 | 2.7378 | 143 |
| 145 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.6755 | 2.6755 | 145 |
| 146 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.3073 | 2.3072 | 146 |
| 147 | prefill/Aux/Cumsum | 1.0000 | 2.3058 | 2.3057 | 148 |
| 148 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.3028 | 2.3027 | 147 |
| 149 | prefill/Aux/BroadcastTo | 1.0000 | 2.3023 | 2.3022 | 149 |
| 150 | prefill/Aux/ZerosLike | 1.0000 | 2.1918 | 2.1917 | 150 |
| 151 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1585 | 2.1585 | 151 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7978 | 1.7977 | 152 |

</details>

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

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 3745.3931 | 3745.3931 | 12 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 113.6176 | 3408.5275 | 18 |
| 19 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.6206 | 3348.6172 | 22 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 286.2906 | 2862.9058 | 19 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 134.0864 | 2681.7272 | 20 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 254.4939 | 2544.9392 | 21 |
| 23 | prefill/Routed.activation/SwiGlu | 40.0000 | 53.8545 | 2154.1820 | 24 |
| 24 | prefill/Router/MoeGatingTopK | 40.0000 | 51.9123 | 2076.4923 | 23 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 179.0099 | 1790.0990 | 25 |
| 26 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 27 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1620.0548 | 1620.0548 | 26 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.5345 | 1461.3819 | 28 |
| 29 | prefill/QSA.rotation/Cast | 41.1429 | 34.9852 | 1439.3904 | 29 |
| 30 | prefill/PLE/_lookup_quantized | 1.0000 | 1184.1269 | 1184.1269 | 32 |
| 31 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 22.7199 | 908.7955 | 35 |
| 32 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 31 |
| 33 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 34 |
| 34 | draft1/HC/TextGatedResidual | 3.0000 | 277.8769 | 833.6307 | 33 |
| 35 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 82.9814 | 829.8136 | 37 |
| 36 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 81.7867 | 817.8674 | 36 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.1393 | 806.2785 | 38 |
| 38 | prefill/PLE/MatMulV3 | 1.0000 | 800.8730 | 800.8730 | 39 |
| 39 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.4636 | 774.6357 | 41 |
| 40 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 70.0064 | 700.0641 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 21.8277 | 654.8311 | 43 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.0448 | 601.7925 | 42 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.3429 | 580.2866 | 44 |
| 44 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 580.0145 | 580.0145 | 30 |
| 45 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 184.7211 | 554.1633 | 48 |
| 46 | prefill/QSA.gate/Mul | 10.0000 | 54.4339 | 544.3394 | 47 |
| 47 | prefill/Aux/DynamicMxQuant | 19.1429 | 25.6352 | 490.7314 | 49 |
| 48 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.9839 | 479.3551 | 46 |
| 49 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.3599 | 454.3978 | 51 |
| 50 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 436.9049 | 436.9049 | 45 |
| 51 | prefill/Aux/Transpose | 91.0000 | 4.4853 | 408.1661 | 53 |
| 52 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 35.9037 | 394.9409 | 96 |
| 53 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.8141 | 384.4232 | 54 |
| 54 | prefill/QSA.rotation/TensorMove | 10.0000 | 36.5932 | 365.9318 | 56 |
| 55 | prefill/QSA.gate/Sigmoid | 10.0000 | 36.1595 | 361.5954 | 52 |
| 56 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 50 |
| 57 | prefill/PLE/_ple_gate_kernel | 1.0000 | 306.0444 | 306.0444 | 55 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 58 |
| 59 | draft1/Aux/UnionSparseGen | 1.0000 | 261.7045 | 261.7045 | 57 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 110.6152 | 221.2304 | 60 |
| 61 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 109.7472 | 219.4945 | 59 |
| 62 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 192.0685 | 192.0685 | 63 |
| 63 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 191.3074 | 191.3074 | 62 |
| 64 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.2416 | 187.2477 | 64 |
| 65 | draft1/Aux/TensorMove | 4.0000 | 46.2604 | 185.0415 | 66 |
| 66 | prefill/Router.cast/Cast | 40.0000 | 4.4302 | 177.2097 | 65 |
| 67 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 61 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.1192 | 153.5772 | 68 |
| 69 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 145.7156 | 145.7156 | 70 |
| 70 | draft1/Aux/RmsNorm | 4.0000 | 33.6150 | 134.4601 | 67 |
| 71 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 118.0965 | 118.0965 | 72 |
| 72 | draft1/Aux/Add | 8.0000 | 14.6835 | 117.4680 | 71 |
| 73 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 114.7220 | 114.7220 | 69 |
| 74 | draft1/Aux/Slice | 4.0000 | 27.7908 | 111.1630 | 73 |
| 75 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 124 |
| 76 | draft1/Aux/Mul | 8.0000 | 13.1983 | 105.5865 | 78 |
| 77 | prefill/Aux/TensorMove | 2.0000 | 47.7604 | 95.5208 | 74 |
| 78 | prefill/Aux/SearchSorted | 1.0000 | 91.1313 | 91.1312 | 75 |
| 79 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 27.6192 | 82.8576 | 76 |
| 80 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 82.6491 | 82.6491 | 79 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 74.4733 | 74.4732 | 81 |
| 82 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.6250 | 64.8749 | 82 |
| 83 | draft1/Aux/ConcatD | 4.0000 | 15.7663 | 63.0651 | 86 |
| 84 | prefill/Aux/GatherV2 | 13.0000 | 4.5631 | 59.3209 | 85 |
| 85 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 56.6861 | 56.6861 | 77 |
| 86 | draft1/QSA.gate/Mul | 1.0000 | 55.3224 | 55.3224 | 84 |
| 87 | draft1/Routed.activation/SwiGlu | 1.0000 | 53.8545 | 53.8545 | 83 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.0471 | 52.0471 | 88 |
| 89 | draft1/Router/MoeGatingTopK | 1.0000 | 51.8827 | 51.8827 | 80 |
| 90 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 48.9461 | 48.9461 | 87 |
| 91 | prefill/Aux/Tile | 1.0000 | 44.8788 | 44.8788 | 90 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 92 |
| 93 | draft1/Aux/DynamicMxQuant | 1.0000 | 39.7247 | 39.7247 | 93 |
| 94 | draft1/QSA.gate/Sigmoid | 1.0000 | 38.3121 | 38.3121 | 91 |
| 95 | draft1/QSA.rotation/TensorMove | 1.0000 | 36.9960 | 36.9960 | 95 |
| 96 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.4349 | 36.4349 | 94 |
| 97 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 105 |
| 98 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.4389 | 35.4389 | 89 |
| 99 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 144 |
| 100 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.6086 | 31.3030 | 98 |
| 101 | prefill/Aux/Sub | 19.0000 | 1.6404 | 31.1683 | 99 |
| 102 | prefill/Aux/Add | 12.0000 | 2.3713 | 28.4559 | 100 |
| 103 | prefill/Aux/Index | 7.0000 | 3.9126 | 27.3883 | 101 |
| 104 | prefill/Aux/Fill | 17.0000 | 1.5380 | 26.1460 | 102 |
| 105 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 22.7199 | 22.7199 | 104 |
| 106 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 97 |
| 107 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 103 |
| 108 | prefill/Aux/FloorDiv | 8.0000 | 2.5286 | 20.2285 | 106 |
| 109 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 134 |
| 110 | draft1/Aux/GatherV2 | 1.0000 | 17.9690 | 17.9690 | 109 |
| 111 | prefill/Aux/Range | 6.0000 | 2.9592 | 17.7550 | 107 |
| 112 | prefill/Aux/LogicalAnd | 10.0000 | 1.6252 | 16.2520 | 111 |
| 113 | prefill/Aux/SelectV2 | 8.0000 | 1.9926 | 15.9406 | 110 |
| 114 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 15.1120 | 15.1120 | 108 |
| 115 | prefill/Aux/GreaterEqual | 9.0000 | 1.6676 | 15.0082 | 112 |
| 116 | draft1/Aux/Index | 3.0000 | 4.2094 | 12.6283 | 114 |
| 117 | prefill/Aux/Less | 6.0000 | 1.9658 | 11.7945 | 116 |
| 118 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 11.7455 | 11.7455 | 113 |
| 119 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.3599 | 11.3599 | 117 |
| 120 | prefill/Aux/Mul | 4.0000 | 2.6006 | 10.4025 | 119 |
| 121 | draft1/Aux/Sub | 2.0000 | 5.1285 | 10.2569 | 118 |
| 122 | prefill/Aux/Greater | 6.0000 | 1.6640 | 9.9843 | 120 |
| 123 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 115 |
| 124 | draft1/Aux/Fill | 5.0000 | 1.6525 | 8.2624 | 123 |
| 125 | prefill/Aux/FloorMod | 3.0000 | 2.7337 | 8.2011 | 121 |
| 126 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.8571 | 8.9034 | 7.6315 | 125 |
| 127 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.4603 | 7.4603 | 122 |
| 128 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3907 | 7.3907 | 129 |
| 129 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3033 | 7.3033 | 126 |
| 130 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 6.9490 | 6.9490 | 127 |
| 131 | prefill/Aux/AxpyV2 | 2.0000 | 3.2992 | 6.5983 | 133 |
| 132 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.2451 | 6.4902 | 128 |
| 133 | prefill/Aux/ViewCopy | 2.0000 | 3.2208 | 6.4417 | 131 |
| 134 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.3784 | 6.3784 | 130 |
| 135 | draft1/Aux/Cast | 3.0000 | 2.0862 | 6.2587 | 132 |
| 136 | draft1/Aux/BroadcastTo | 3.0000 | 1.8543 | 5.5628 | 135 |
| 137 | prefill/Aux/Minimum | 2.0000 | 2.7014 | 5.4027 | 136 |
| 138 | draft1/Router.cast/Cast | 1.0000 | 4.5743 | 4.5743 | 137 |
| 139 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.7448 | 3.7448 | 138 |
| 140 | prefill/Aux/Slice | 1.0000 | 3.7230 | 3.7230 | 140 |
| 141 | prefill/Aux/MaskedFill | 1.0000 | 3.6501 | 3.6501 | 139 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1859 | 3.1859 | 142 |
| 143 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0149 | 3.0149 | 141 |
| 144 | prefill/Aux/Equal | 1.0000 | 2.6504 | 2.6504 | 143 |
| 145 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.6301 | 2.6301 | 145 |
| 146 | prefill/Aux/BroadcastTo | 1.0000 | 2.2558 | 2.2558 | 149 |
| 147 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.2286 | 2.2286 | 146 |
| 148 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1585 | 2.1585 | 151 |
| 149 | prefill/Aux/ZerosLike | 1.0000 | 2.1496 | 2.1496 | 150 |
| 150 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1431 | 2.1431 | 148 |
| 151 | prefill/Aux/Cumsum | 1.0000 | 2.1389 | 2.1389 | 147 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7978 | 1.7977 | 152 |

</details>

### F3 · Top16 · P 单次 forward · 调度 chunk 含 MTP

按[胜者回放步频](../../winner_steps.csv)重新加权，沿用 F0-limit 同形状单价。未采形状按最近训练图估计。

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 1 | prefill/QSA/GenericBlockSparseAttention | 10.0000 | 3678.5417 | 36785.4172 | 1 |
| 2 | prefill/HC/TextGatedResidual | 81.0000 | 282.7554 | 22903.1872 | 2 |
| 3 | prefill/Aux/Cast | 67.2500 | 238.2602 | 16022.9965 | 3 |
| 4 | prefill/QSA.projection/MatMulV3 | 40.0000 | 366.7313 | 14669.2534 | 4 |
| 5 | prefill/GDN.projection/QuantBatchMatmulV3 | 30.0000 | 486.1462 | 14584.3865 | 5 |
| 6 | prefill/GDN/ChunkGatedDeltaRuleFwd | 30.0000 | 336.1414 | 10084.2408 | 6 |
| 7 | prefill/GDN.projection/MatMulV3 | 60.0000 | 166.8202 | 10009.2105 | 7 |
| 8 | prefill/HC/_hc_combine_final_rowpair_kernel | 80.0000 | 110.1987 | 8815.8958 | 8 |
| 9 | prefill/Routed.GMM1/GroupedMatmul | 40.0000 | 167.2515 | 6690.0616 | 9 |
| 10 | prefill/Router/MoeInitRoutingV3 | 40.0000 | 147.9000 | 5915.9984 | 10 |
| 11 | prefill/GDN/CausalConv1d | 30.0000 | 196.5207 | 5895.6199 | 11 |
| 12 | prefill/QSA.Indexer/QuantLightningIndexerV2 | 10.0000 | 577.0553 | 5770.5532 | 12 |
| 13 | prefill/QSA.projection/QuantBatchMatmulV3 | 30.0000 | 184.9414 | 5548.2408 | 13 |
| 14 | prefill/Router.finalize/MoeFinalizeRoutingV2 | 40.0000 | 120.4582 | 4818.3275 | 14 |
| 15 | prefill/Routed.GMM2/GroupedMatmul | 40.0000 | 114.7220 | 4588.8783 | 15 |
| 16 | prefill/QSA/_store_mxfp4_kv_kernel | 10.0000 | 415.0450 | 4150.4505 | 16 |

T_stage = Top16 + Tail − O + G = 177252.7183 + 53120.3392 − 12581.7459 + 10443.1937 = **228234.5054 µs**。W=230373.0576，U=217791.3116。

<details><summary>完整榜外</summary>

| 名次 | 分支/路径/Type | 次/步 | 单次 µs | 累计 µs/步 | 上档排名 |
|---|---|---|---|---|---|
| 17 | draft1/QSA/GenericBlockSparseAttention | 1.0000 | 3745.3931 | 3745.3931 | 17 |
| 18 | prefill/GDN.norm/_layer_norm_fwd_1pass_kernel_npu | 30.0000 | 113.6176 | 3408.5275 | 18 |
| 19 | prefill/GDN/fused_gdn_projection_prepare_kernel | 30.0000 | 111.6206 | 3348.6172 | 19 |
| 20 | prefill/Aux/UnionSparseGen | 10.0000 | 286.2906 | 2862.9058 | 20 |
| 21 | prefill/QSA/_qsa_rmsnorm_mrope_kernel | 20.0000 | 134.0864 | 2681.7272 | 21 |
| 22 | prefill/QSA.rope/split_qkv_rmsnorm_mrope_kernel | 10.0000 | 254.4939 | 2544.9392 | 22 |
| 23 | prefill/Routed.activation/SwiGlu | 40.0000 | 53.8545 | 2154.1820 | 23 |
| 24 | prefill/Router/MoeGatingTopK | 40.0000 | 51.9123 | 2076.4923 | 24 |
| 25 | prefill/QSA/_compress_qsa_groups_kernel | 10.0000 | 179.0099 | 1790.0990 | 25 |
| 26 | prefill/Shared.projection/QuantBatchMatmulV3 | 40.0000 | 41.8129 | 1672.5154 | 26 |
| 27 | prefill/PLE/_ple_conv_kernel | 1.0000 | 1620.0548 | 1620.0548 | 27 |
| 28 | prefill/Shared.gate/_shared_expert_gate_add_kernel | 40.0000 | 36.5345 | 1461.3819 | 28 |
| 29 | prefill/QSA.rotation/Cast | 40.7500 | 35.2460 | 1436.2737 | 29 |
| 30 | prefill/PLE/_lookup_quantized | 1.0000 | 1184.1269 | 1184.1269 | 30 |
| 31 | prefill/Routed.quant/DynamicMxQuant | 40.0000 | 22.7199 | 908.7955 | 31 |
| 32 | prefill/Router/MatMulV3 | 40.0000 | 20.9306 | 837.2256 | 32 |
| 33 | prefill/Shared.down/QuantBatchMatmulV3 | 40.0000 | 20.9064 | 836.2577 | 33 |
| 34 | draft1/HC/TextGatedResidual | 3.0000 | 277.8769 | 833.6307 | 34 |
| 35 | prefill/Aux/_broadcast_union_inputs_kernel | 10.0000 | 82.9814 | 829.8136 | 35 |
| 36 | prefill/QSA/_store_qsa_key_position_rows_kernel | 10.0000 | 81.7867 | 817.8674 | 36 |
| 37 | draft1/QSA.projection/MatMulV3 | 2.0000 | 403.1392 | 806.2785 | 37 |
| 38 | prefill/PLE/MatMulV3 | 1.0000 | 800.8730 | 800.8730 | 38 |
| 39 | prefill/QSA/GenericBlockSparseAttentionMetadata | 10.0000 | 77.4636 | 774.6358 | 39 |
| 40 | prefill/QSA.Indexer/_store_indexer_keys | 10.0000 | 70.0064 | 700.0641 | 40 |
| 41 | prefill/QSA.projection.quant/DynamicMxQuant | 30.0000 | 21.8277 | 654.8311 | 41 |
| 42 | prefill/Shared.quant/DynamicMxQuant | 40.0000 | 15.0448 | 601.7925 | 42 |
| 43 | prefill/GDN.projection.quant/DynamicMxQuant | 30.0000 | 19.3429 | 580.2866 | 43 |
| 44 | draft1/QSA.Indexer/QuantLightningIndexerV2 | 1.0000 | 580.0145 | 580.0145 | 44 |
| 45 | draft1/QSA.projection/QuantBatchMatmulV3 | 3.0000 | 184.7211 | 554.1633 | 45 |
| 46 | prefill/QSA.gate/Mul | 10.0000 | 54.4339 | 544.3394 | 46 |
| 47 | prefill/Aux/DynamicMxQuant | 19.2500 | 25.5489 | 491.8161 | 47 |
| 48 | prefill/Shared.activation/SwigluGroupQuant | 40.0000 | 11.9839 | 479.3551 | 48 |
| 49 | prefill/Router.prequant/DynamicMxQuant | 40.0000 | 11.3599 | 454.3978 | 49 |
| 50 | draft1/QSA/_store_mxfp4_kv_kernel | 1.0000 | 436.9049 | 436.9049 | 50 |
| 51 | prefill/Aux/Transpose | 91.0000 | 4.4853 | 408.1661 | 51 |
| 52 | prefill/Aux/_refill_mxfp_v_scale_pages_kernel | 11.0000 | 35.9037 | 394.9409 | 52 |
| 53 | prefill/GDN/fused_gdn_gating_kernel | 30.0000 | 12.8141 | 384.4232 | 53 |
| 54 | prefill/QSA.rotation/TensorMove | 10.0000 | 36.5932 | 365.9318 | 54 |
| 55 | prefill/QSA.gate/Sigmoid | 10.0000 | 36.1595 | 361.5954 | 55 |
| 56 | prefill/Shared.gate/MatMulV3 | 40.0000 | 8.9812 | 359.2495 | 56 |
| 57 | prefill/PLE/_ple_gate_kernel | 1.0000 | 306.0444 | 306.0444 | 57 |
| 58 | prefill/Logits/MatMulV3 | 1.0000 | 272.2116 | 272.2116 | 58 |
| 59 | draft1/Aux/UnionSparseGen | 1.0000 | 261.7045 | 261.7045 | 59 |
| 60 | draft1/HC/_hc_combine_final_rowpair_kernel | 2.0000 | 110.6152 | 221.2304 | 60 |
| 61 | draft1/QSA/_qsa_rmsnorm_mrope_kernel | 2.0000 | 109.7472 | 219.4945 | 61 |
| 62 | prefill/QSA.Indexer/QuantLightningIndexerV2Metadata | 1.0000 | 192.0685 | 192.0685 | 62 |
| 63 | draft1/QSA/_compress_qsa_groups_kernel | 1.0000 | 191.3074 | 191.3074 | 63 |
| 64 | prefill/GDN/_gather_ssm_states_kernel | 30.0000 | 6.2416 | 187.2477 | 64 |
| 65 | draft1/Aux/TensorMove | 4.0000 | 46.2604 | 185.0415 | 65 |
| 66 | prefill/Router.cast/Cast | 40.0000 | 4.4302 | 177.2097 | 66 |
| 67 | draft1/Routed.GMM1/GroupedMatmul | 1.0000 | 167.2515 | 167.2515 | 67 |
| 68 | prefill/GDN/_scatter_ssm_states_kernel | 30.0000 | 5.1192 | 153.5772 | 68 |
| 69 | draft1/Router/MoeInitRoutingV3 | 1.0000 | 145.7156 | 145.7156 | 69 |
| 70 | draft1/Aux/RmsNorm | 4.0000 | 33.6150 | 134.4601 | 70 |
| 71 | draft1/Router.finalize/MoeFinalizeRoutingV2 | 1.0000 | 118.0965 | 118.0965 | 71 |
| 72 | draft1/Aux/Add | 8.0000 | 14.6835 | 117.4680 | 72 |
| 73 | draft1/Routed.GMM2/GroupedMatmul | 1.0000 | 114.7220 | 114.7220 | 73 |
| 74 | draft1/Aux/Slice | 4.0000 | 27.7907 | 111.1630 | 74 |
| 75 | prefill/PLE/_ple_conv_writeback_kernel | 1.0000 | 107.7091 | 107.7091 | 75 |
| 76 | draft1/Aux/Mul | 8.0000 | 13.1983 | 105.5865 | 76 |
| 77 | prefill/Aux/TensorMove | 2.0000 | 47.7604 | 95.5208 | 77 |
| 78 | prefill/Aux/SearchSorted | 1.0000 | 91.1313 | 91.1313 | 78 |
| 79 | draft1/Aux/_broadcast_union_inputs_kernel | 1.0000 | 82.6491 | 82.6491 | 80 |
| 80 | prefill/Aux/_zero_kv_blocks_kernel | 3.0000 | 27.1101 | 81.3303 | 79 |
| 81 | draft1/QSA/GenericBlockSparseAttentionMetadata | 1.0000 | 74.4732 | 74.4732 | 81 |
| 82 | draft1/QSA.projection.quant/DynamicMxQuant | 3.0000 | 21.6250 | 64.8749 | 82 |
| 83 | draft1/Aux/ConcatD | 4.0000 | 15.7663 | 63.0651 | 83 |
| 84 | prefill/Aux/GatherV2 | 13.0000 | 4.5631 | 59.3209 | 84 |
| 85 | draft1/QSA/_pack_qsa_group_indices_kernel | 1.0000 | 56.6861 | 56.6861 | 85 |
| 86 | draft1/QSA.gate/Mul | 1.0000 | 55.3224 | 55.3224 | 86 |
| 87 | draft1/Routed.activation/SwiGlu | 1.0000 | 53.8545 | 53.8545 | 87 |
| 88 | draft1/QSA/_store_qsa_key_position_rows_kernel | 1.0000 | 52.0471 | 52.0471 | 88 |
| 89 | draft1/Router/MoeGatingTopK | 1.0000 | 51.8827 | 51.8827 | 89 |
| 90 | draft1/QSA.Indexer/_store_indexer_keys | 1.0000 | 48.9461 | 48.9461 | 90 |
| 91 | prefill/Aux/Tile | 1.0000 | 44.8788 | 44.8788 | 91 |
| 92 | draft1/Shared.projection/QuantBatchMatmulV3 | 1.0000 | 41.8129 | 41.8129 | 92 |
| 93 | draft1/Aux/DynamicMxQuant | 1.0000 | 39.7247 | 39.7247 | 93 |
| 94 | draft1/QSA.gate/Sigmoid | 1.0000 | 38.3121 | 38.3121 | 94 |
| 95 | draft1/QSA.rotation/TensorMove | 1.0000 | 36.9960 | 36.9960 | 95 |
| 96 | draft1/Shared.gate/_shared_expert_gate_add_kernel | 1.0000 | 36.4349 | 36.4349 | 96 |
| 97 | prefill/Aux/_prepare_rope_positions_kernel | 1.0000 | 35.9558 | 35.9558 | 97 |
| 98 | prefill/PLE/_ple_ngram_ids_kernel | 1.0000 | 35.4389 | 35.4389 | 98 |
| 99 | prefill/Sampling/_post_update_kernel | 1.0000 | 34.0103 | 34.0103 | 99 |
| 100 | prefill/Aux/ClipByValueV2 | 12.0000 | 2.6086 | 31.3030 | 100 |
| 101 | prefill/Aux/Sub | 19.0000 | 1.6404 | 31.1683 | 101 |
| 102 | prefill/Aux/Add | 12.0000 | 2.3705 | 28.4460 | 102 |
| 103 | prefill/Aux/Index | 7.0000 | 3.9126 | 27.3883 | 103 |
| 104 | prefill/Aux/Fill | 17.0000 | 1.5380 | 26.1460 | 104 |
| 105 | draft1/Routed.quant/DynamicMxQuant | 1.0000 | 22.7199 | 22.7199 | 105 |
| 106 | draft1/Router/MatMulV3 | 1.0000 | 20.9306 | 20.9306 | 106 |
| 107 | draft1/Shared.down/QuantBatchMatmulV3 | 1.0000 | 20.9064 | 20.9064 | 107 |
| 108 | prefill/Aux/FloorDiv | 8.0000 | 2.5286 | 20.2285 | 108 |
| 109 | prefill/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 19.6434 | 19.6434 | 109 |
| 110 | draft1/Aux/GatherV2 | 1.0000 | 17.9690 | 17.9690 | 110 |
| 111 | prefill/Aux/Range | 6.0000 | 2.9592 | 17.7550 | 111 |
| 112 | prefill/Aux/LogicalAnd | 10.0000 | 1.6252 | 16.2520 | 112 |
| 113 | prefill/Aux/SelectV2 | 8.0000 | 1.9926 | 15.9406 | 113 |
| 114 | draft1/Shared.quant/DynamicMxQuant | 1.0000 | 15.1120 | 15.1120 | 114 |
| 115 | prefill/Aux/GreaterEqual | 9.0000 | 1.6676 | 15.0082 | 115 |
| 116 | draft1/Aux/Index | 3.0000 | 4.2094 | 12.6283 | 116 |
| 117 | prefill/Aux/Less | 6.0000 | 1.9658 | 11.7945 | 117 |
| 118 | draft1/Shared.activation/SwigluGroupQuant | 1.0000 | 11.7455 | 11.7455 | 118 |
| 119 | draft1/Router.prequant/DynamicMxQuant | 1.0000 | 11.3599 | 11.3599 | 119 |
| 120 | prefill/Aux/Mul | 4.0000 | 2.5959 | 10.3834 | 120 |
| 121 | draft1/Aux/Sub | 2.0000 | 5.1285 | 10.2569 | 121 |
| 122 | prefill/Aux/Greater | 6.0000 | 1.6640 | 9.9843 | 122 |
| 123 | draft1/Shared.gate/MatMulV3 | 1.0000 | 8.9812 | 8.9812 | 123 |
| 124 | draft1/Aux/Fill | 5.0000 | 1.6525 | 8.2624 | 124 |
| 125 | prefill/Aux/FloorMod | 3.0000 | 2.7337 | 8.2011 | 125 |
| 126 | prefill/Aux/_compute_slot_mappings_kernel | 1.0000 | 7.4603 | 7.4603 | 127 |
| 127 | draft1/Aux/_prepare_prefill_inputs_kernel | 1.0000 | 7.3907 | 7.3907 | 128 |
| 128 | prefill/Aux/_categorical_prepare_mass_kernel | 1.0000 | 7.3033 | 7.3033 | 129 |
| 129 | draft1/QSA.Indexer.quant/DynamicMxQuant | 1.0000 | 6.9490 | 6.9490 | 130 |
| 130 | prefill/QSA.Indexer.quant/DynamicMxQuant | 0.7500 | 8.9034 | 6.6776 | 126 |
| 131 | prefill/Aux/AxpyV2 | 2.0000 | 3.2992 | 6.5983 | 131 |
| 132 | prefill/Aux/_token_request_mapping_kernel | 2.0000 | 3.2451 | 6.4902 | 132 |
| 133 | prefill/Aux/ViewCopy | 2.0000 | 3.2208 | 6.4417 | 133 |
| 134 | prefill/Sampling/_categorical_sample_kernel | 1.0000 | 6.3784 | 6.3784 | 134 |
| 135 | draft1/Aux/Cast | 3.0000 | 2.0862 | 6.2587 | 135 |
| 136 | draft1/Aux/BroadcastTo | 3.0000 | 1.8543 | 5.5628 | 136 |
| 137 | prefill/Aux/Minimum | 2.0000 | 2.7014 | 5.4027 | 137 |
| 138 | draft1/Router.cast/Cast | 1.0000 | 4.5743 | 4.5743 | 138 |
| 139 | prefill/Aux/_prepare_pos_seq_lens_kernel | 1.0000 | 3.7448 | 3.7448 | 139 |
| 140 | prefill/Aux/Slice | 1.0000 | 3.7230 | 3.7230 | 140 |
| 141 | prefill/Aux/MaskedFill | 1.0000 | 3.6501 | 3.6501 | 141 |
| 142 | prefill/Aux/_gather_block_tables_kernel | 1.0000 | 3.1859 | 3.1859 | 142 |
| 143 | draft1/Aux/IndexPutV2 | 1.0000 | 3.0149 | 3.0149 | 143 |
| 144 | prefill/Aux/Equal | 1.0000 | 2.6504 | 2.6504 | 144 |
| 145 | prefill/Aux/_apply_write_kernel | 1.0000 | 2.6301 | 2.6301 | 145 |
| 146 | prefill/Aux/BroadcastTo | 1.0000 | 2.2558 | 2.2558 | 146 |
| 147 | prefill/Aux/_combine_sampled_and_draft_tokens_kernel | 1.0000 | 2.2286 | 2.2286 | 147 |
| 148 | prefill/Sampling/_get_num_sampled_and_rejected_kernel | 1.0000 | 2.1585 | 2.1585 | 148 |
| 149 | prefill/Aux/ZerosLike | 1.0000 | 2.1496 | 2.1496 | 149 |
| 150 | prefill/QSA/_prepare_qsa_lengths_kernel | 1.0000 | 2.1431 | 2.1431 | 150 |
| 151 | prefill/Aux/Cumsum | 1.0000 | 2.1389 | 2.1389 | 151 |
| 152 | draft1/Sampling/_scatter_num_accepted_kernel | 1.0000 | 1.7977 | 1.7977 | 152 |

</details>

### 复算入口

同一物理事件只付费一次。按 event_id 串联 [原始行](../../events.csv.gz)、[路径](../../mapping.csv.gz) 和 [分量](../../components.csv.gz)。各形状代表步和子 forward 见 [分步排名](../../top16.csv) 与 [阶段](../../stage.csv)。
例如 GMM1 用 2 × 2048 × 1024 × 补齐行数，按 16 行 tile 的均匀分配估计，另见 [集中到 8 专家的敏感性](../../experts.csv.gz)。分块 wave 时长、Recurrent 同形单价与真实 HBM 字节缺失。
