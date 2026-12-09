
# A5_950DT-P2 分层耗时


满载 · A5_950DT · 每副本 BS 4 · 8 个采样步 · 平均时延 12411.085 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-P2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|298.2748|427.7294|298.2748|328.2617|1352.5407|
|2|5–8|298.2748|298.2748|298.2748|328.2617|1223.0860|
|3|9–12|298.2748|298.2748|298.2748|328.2617|1223.0860|
|4|13–16|298.2748|298.2748|298.2748|328.2617|1223.0860|
|5|17–20|298.2748|298.2748|298.2748|328.2617|1223.0860|
|6|21–24|298.2748|298.2748|298.2748|328.2617|1223.0860|
|7|25–28|298.2748|298.2748|298.2748|328.2617|1223.0860|
|8|29–32|298.2748|298.2748|298.2748|328.2617|1223.0860|
|9|33–36|298.2748|298.2748|298.2748|328.2617|1223.0860|
|10|37–40|298.2748|298.2748|298.2748|328.2617|1223.0860|

未标层事件（含输入输出） 38.7462 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| aten.mm.default | 248 | 1403.909155 | 11.3227% | 89.9205% | 5.5257% |
| tensor_cast.grouped_rmsnorm.default | 672 | 1231.815879 | 9.9348% | — | 79.9127% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 240 | 1040.625211 | 8.3928% | 40.3558% | 79.1697% |
| aten.mm.default | 320 | 906.547842 | 7.3114% | 89.8412% | 6.5980% |
| aten.mm.default | 240 | 679.910881 | 5.4836% | 89.8412% | 6.5980% |
| aten.add.Tensor | 656 | 601.897938 | 4.8544% | — | 79.8256% |
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 320 | 469.51335 | 3.7867% | 86.6335% | 15.4696% |
| aten.mm.default | 648 | 461.369845 | 3.7210% | 89.3680% | 35.4954% |
| aten.mm.default | 648 | 461.369845 | 3.7210% | 89.3680% | 35.4954% |
| tensor_cast.hc_gated_stream_mean.default | 648 | 446.242289 | 3.5990% | — | 79.7677% |
| tensor_cast.unpermute_tokens.default | 320 | 391.64647 | 3.1587% | — | 79.8693% |
| aten.mul.Tensor | 320 | 391.360367 | 3.1564% | — | 79.8692% |
| tensor_cast.dynamic_quantize_mxfp4.default | 320 | 247.832383 | 1.9988% | — | 79.7934% |
| aten.mul.Tensor | 640 | 245.515992 | 1.9801% | — | 79.5829% |
| aten.mm.default | 640 | 229.43696 | 1.8504% | 88.7448% | 21.4147% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|8|1237.895|—|78.97|
|aten.unsqueeze.default|8|0.000|—|—|
|aten.expand.default|16|0.000|—|—|
|aten.slice.Tensor|8|0.000|—|—|
|aten.arange.start|8|17.192|—|5.55|
|aten.detach.default|8|0.000|—|—|
|aten.add.Tensor|16|36.768|—|10.38|
|aten.select.int|8|0.000|—|—|
|aten.view.default|48|0.000|—|—|
|aten.index_select.default|24|126.753|—|49.70|
|aten.repeat.default|8|3067.758|—|79.58|
|tensor_cast.grouped_rmsnorm.default|8|14664.475|—|79.91|
|aten.t.default|24|0.000|—|—|
|aten.mm.default|24|13749.062|74.59|42.89|
|aten._unsafe_view.default|24|0.000|—|—|
|aten.div.Tensor|8|168.588|—|72.41|
|aten.silu.default|8|168.588|—|72.41|
|tensor_cast.hc_gated_stream_mean.default|8|5509.164|—|79.77|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|16|29328.950|—|79.91|
|aten.t.default|128|0.000|—|—|
|aten.view.default|192|0.000|—|—|
|aten.mm.default|128|130392.874|85.28|16.38|
|aten._unsafe_view.default|112|0.000|—|—|
|aten.div.Tensor|32|373.944|—|66.31|
|aten.silu.default|24|658.352|—|74.17|
|tensor_cast.hc_gated_stream_mean.default|16|11018.328|—|79.77|
|aten.sigmoid.default|24|53.364|—|8.04|
|aten.mul.Tensor|56|17669.442|—|79.49|
|aten.transpose.int|16|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|8|4898.962|—|79.74|
|aten.split_with_sizes.default|8|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|8|3725.793|—|79.66|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|8|34687.507|40.36|79.17|
|tensor_cast.linear_attn_gated_rmsnorm.default|8|3678.110|—|79.65|
|aten.unsqueeze.default|40|0.000|—|—|
|aten.add.Tensor|24|16527.492|—|79.77|
|aten._to_copy.default|16|268.034|—|70.45|
|aten._softmax.default|8|321.176|—|76.01|
|aten.topk.default|8|182.893|—|73.00|
|aten.sum.dim_IntList|16|5530.528|—|79.54|
|aten.div_.Tensor|8|26.133|—|31.02|
|tensor_cast.init_routing_v2.default|8|5518.701|—|79.77|
|tensor_cast.dynamic_quantize_mxfp4.default|8|6195.810|—|79.79|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|8|11737.834|86.63|15.47|
|tensor_cast.grouped_matmul_mxfp4.default|8|5689.385|89.37|77.78|
|tensor_cast.unpermute_tokens.default|8|9791.162|—|79.87|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|8|36.266|—|44.71|
|aten.embedding.default|8|1255.777|—|78.98|
|aten.view.default|232|0.000|—|—|
|aten.t.default|144|0.000|—|—|
|aten.mm.default|144|187032.114|86.67|13.29|
|aten._unsafe_view.default|128|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|40|73322.374|—|79.91|
|tensor_cast.qwen4_ple_gate.default|8|7950.570|—|79.84|
|tensor_cast.qwen4_ple_short_conv.default|8|4898.962|—|79.74|
|aten.add.Tensor|40|31207.930|—|79.79|
|aten.div.Tensor|32|373.944|—|66.31|
|aten.silu.default|24|658.352|—|74.17|
|tensor_cast.hc_gated_stream_mean.default|16|11018.328|—|79.77|
|aten.sigmoid.default|24|53.364|—|8.04|
|aten.mul.Tensor|56|17669.442|—|79.49|
|aten.transpose.int|16|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|8|4898.962|—|79.74|
|aten.split_with_sizes.default|8|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|8|3725.793|—|79.66|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|8|34687.507|40.36|79.17|
|tensor_cast.linear_attn_gated_rmsnorm.default|8|3678.110|—|79.65|
|aten.unsqueeze.default|40|0.000|—|—|
|aten._to_copy.default|16|268.034|—|70.45|
|aten._softmax.default|8|321.176|—|76.01|
|aten.topk.default|8|182.893|—|73.00|
|aten.sum.dim_IntList|16|5530.528|—|79.54|
|aten.div_.Tensor|8|26.133|—|31.02|
|tensor_cast.init_routing_v2.default|8|5518.701|—|79.77|
|tensor_cast.dynamic_quantize_mxfp4.default|8|6195.810|—|79.79|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|8|11737.834|86.63|15.47|
|tensor_cast.grouped_matmul_mxfp4.default|8|5689.385|89.37|77.78|
|tensor_cast.unpermute_tokens.default|8|9791.162|—|79.87|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|16|29328.950|—|79.91|
|aten.t.default|96|0.000|—|—|
|aten.view.default|352|0.000|—|—|
|aten.mm.default|96|61121.413|81.47|26.79|
|aten._unsafe_view.default|96|0.000|—|—|
|aten.div.Tensor|32|373.944|—|66.31|
|aten.silu.default|24|658.352|—|74.17|
|tensor_cast.hc_gated_stream_mean.default|16|11018.328|—|79.77|
|aten.sigmoid.default|32|2510.771|—|77.96|
|aten.mul.Tensor|64|21347.552|—|79.52|
|aten.transpose.int|32|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|32|3726.109|—|78.63|
|tensor_cast.fp8_linear.default|32|27347.667|89.47|12.30|
|aten.split.Tensor|8|0.000|—|—|
|aten.clone.default|8|2457.406|—|79.48|
|aten.cat.default|16|184.588|—|66.13|
|tensor_cast.qsa_qk_norm_rope.default|8|2800.731|—|79.54|
|tensor_cast.reshape_and_cache.default|8|627.544|—|77.96|
|aten.slice.Tensor|16|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|8|359.323|—|76.44|
|tensor_cast.qsa_indexer_k_pool_cache.default|8|64.876|—|60.27|
|tensor_cast.qsa_indexer.default|8|55472.362|20.62|79.94|
|aten.select.int|16|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|8|47072.630|85.90|12.94|
|aten.unsqueeze.default|40|0.000|—|—|
|aten.add.Tensor|24|16527.492|—|79.77|
|aten._to_copy.default|16|268.034|—|70.45|
|aten._softmax.default|8|321.176|—|76.01|
|aten.topk.default|8|182.893|—|73.00|
|aten.sum.dim_IntList|16|5530.528|—|79.54|
|aten.div_.Tensor|8|26.133|—|31.02|
|tensor_cast.init_routing_v2.default|8|5518.701|—|79.77|
|tensor_cast.dynamic_quantize_mxfp4.default|8|6195.810|—|79.79|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|8|11737.834|86.63|15.47|
|tensor_cast.grouped_matmul_mxfp4.default|8|5689.385|89.37|77.78|
|tensor_cast.unpermute_tokens.default|8|9791.162|—|79.87|

</details>
