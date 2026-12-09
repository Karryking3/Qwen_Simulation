
# A3_single-P2 分层耗时


满载 · A3_single · 每副本 BS 1 · 4 个采样步 · 平均时延 8335.514 ms


[索引](README.md) · [逐次调用与完整 shape](A3_single-P2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|198.5892|281.4526|198.5892|226.1040|904.7350|
|2|5–8|198.5892|198.5892|198.5892|226.1040|821.8715|
|3|9–12|198.5892|198.5892|198.5892|226.1040|821.8715|
|4|13–16|198.5892|198.5892|198.5892|226.1040|821.8715|
|5|17–20|198.5892|198.5892|198.5892|226.1040|821.8715|
|6|21–24|198.5892|198.5892|198.5892|226.1040|821.8715|
|7|25–28|198.5892|198.5892|198.5892|226.1040|821.8715|
|8|29–32|198.5892|198.5892|198.5892|226.1040|821.8715|
|9|33–36|198.5892|198.5892|198.5892|226.1040|821.8715|
|10|37–40|198.5892|198.5892|198.5892|226.1040|821.8715|

未标层事件（含输入输出） 29.1217 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_rmsnorm.default | 336 | 1026.06784 | 12.3167% | — | 59.9607% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 120 | 863.706885 | 10.3678% | 26.3879% | 59.6249% |
| aten.mm.default | 124 | 550.974991 | 6.6138% | 69.9212% | 9.0144% |
| aten.add.Tensor | 328 | 501.144281 | 6.0156% | — | 59.9215% |
| tensor_cast.hc_gated_stream_mean.default | 324 | 371.436574 | 4.4586% | — | 59.8953% |
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 160 | 355.915112 | 4.2723% | 65.7288% | 27.4917% |
| aten.mm.default | 160 | 355.867736 | 4.2718% | 69.8426% | 10.7194% |
| tensor_cast.dynamic_quantize_symmetric.default | 160 | 333.865644 | 4.0077% | — | 43.9038% |
| tensor_cast.unpermute_tokens.default | 160 | 326.158725 | 3.9151% | — | 59.9411% |
| aten.mul.Tensor | 160 | 325.920306 | 3.9123% | — | 59.9411% |
| aten.mm.default | 120 | 266.900802 | 3.2038% | 69.8426% | 10.7194% |
| tensor_cast.grouped_matmul_quant_int4.default | 160 | 204.727358 | 2.4575% | 57.1342% | 59.7655% |
| tensor_cast.qsa_indexer.default | 10 | 204.533746 | 2.4552% | 7.1485% | 59.9853% |
| aten.mul.Tensor | 320 | 204.169994 | 2.4508% | — | 59.8119% |
| tensor_cast.init_routing_v2.default | 160 | 183.74336 | 2.2056% | — | 59.8955% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|1026.246|—|59.53|
|aten.unsqueeze.default|4|0.000|—|—|
|aten.expand.default|8|0.000|—|—|
|aten.slice.Tensor|4|0.000|—|—|
|aten.arange.start|4|8.993|—|6.63|
|aten.detach.default|4|0.000|—|—|
|aten.add.Tensor|8|19.974|—|11.94|
|aten.select.int|4|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.index_select.default|12|89.596|—|43.93|
|aten.repeat.default|4|2551.132|—|59.81|
|tensor_cast.grouped_rmsnorm.default|4|12215.093|—|59.96|
|aten.t.default|12|0.000|—|—|
|aten.mm.default|12|8354.678|37.32|58.06|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|135.157|—|56.45|
|aten.silu.default|4|135.157|—|56.45|
|tensor_cast.hc_gated_stream_mean.default|4|4585.637|—|59.90|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|8|24430.187|—|59.96|
|aten.t.default|64|0.000|—|—|
|aten.view.default|96|0.000|—|—|
|aten.mm.default|64|54222.930|62.58|24.82|
|aten._unsafe_view.default|56|0.000|—|—|
|aten.div.Tensor|16|290.287|—|53.39|
|aten.silu.default|12|532.626|—|57.30|
|tensor_cast.hc_gated_stream_mean.default|8|9171.273|—|59.90|
|aten.sigmoid.default|12|28.470|—|9.42|
|aten.mul.Tensor|28|14687.202|—|59.77|
|aten.transpose.int|8|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|4|4077.259|—|59.88|
|aten.split_with_sizes.default|4|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|4|3099.495|—|59.85|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|4|28790.229|26.39|59.62|
|tensor_cast.linear_attn_gated_rmsnorm.default|4|3059.759|—|59.84|
|aten.unsqueeze.default|20|0.000|—|—|
|aten.add.Tensor|12|13756.910|—|59.90|
|aten._to_copy.default|8|212.695|—|55.49|
|aten._softmax.default|4|262.313|—|58.17|
|aten.topk.default|4|147.078|—|56.74|
|aten.sum.dim_IntList|8|4598.107|—|59.79|
|aten.div_.Tensor|4|16.444|—|30.81|
|tensor_cast.init_routing_v2.default|4|4593.584|—|59.90|
|tensor_cast.dynamic_quantize_symmetric.default|8|10442.282|—|43.88|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|4|8897.878|65.73|27.49|
|tensor_cast.grouped_matmul_quant_int4.default|4|5118.184|57.13|59.77|
|tensor_cast.unpermute_tokens.default|4|8153.968|—|59.94|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|4|24.889|—|40.71|
|aten.embedding.default|4|1041.147|—|59.54|
|aten.view.default|116|0.000|—|—|
|aten.t.default|72|0.000|—|—|
|aten.mm.default|72|76454.663|64.70|20.52|
|aten._unsafe_view.default|64|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|20|61075.467|—|59.96|
|tensor_cast.qwen4_ple_gate.default|4|6620.142|—|59.93|
|tensor_cast.qwen4_ple_short_conv.default|4|4077.259|—|59.88|
|aten.add.Tensor|20|25979.941|—|59.91|
|aten.div.Tensor|16|290.287|—|53.39|
|aten.silu.default|12|532.626|—|57.30|
|tensor_cast.hc_gated_stream_mean.default|8|9171.273|—|59.90|
|aten.sigmoid.default|12|28.470|—|9.42|
|aten.mul.Tensor|28|14687.202|—|59.77|
|aten.transpose.int|8|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|4|4077.259|—|59.88|
|aten.split_with_sizes.default|4|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|4|3099.495|—|59.85|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|4|28790.229|26.39|59.62|
|tensor_cast.linear_attn_gated_rmsnorm.default|4|3059.759|—|59.84|
|aten.unsqueeze.default|20|0.000|—|—|
|aten._to_copy.default|8|212.695|—|55.49|
|aten._softmax.default|4|262.313|—|58.17|
|aten.topk.default|4|147.078|—|56.74|
|aten.sum.dim_IntList|8|4598.107|—|59.79|
|aten.div_.Tensor|4|16.444|—|30.81|
|tensor_cast.init_routing_v2.default|4|4593.584|—|59.90|
|tensor_cast.dynamic_quantize_symmetric.default|8|10442.282|—|43.88|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|4|8897.878|65.73|27.49|
|tensor_cast.grouped_matmul_quant_int4.default|4|5118.184|57.13|59.77|
|tensor_cast.unpermute_tokens.default|4|8153.968|—|59.94|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|8|24430.187|—|59.96|
|aten.t.default|48|0.000|—|—|
|aten.view.default|176|0.000|—|—|
|aten.mm.default|48|26478.709|57.39|38.82|
|aten._unsafe_view.default|48|0.000|—|—|
|aten.div.Tensor|16|290.287|—|53.39|
|aten.silu.default|12|532.626|—|57.30|
|tensor_cast.hc_gated_stream_mean.default|8|9171.273|—|59.90|
|aten.sigmoid.default|16|2070.976|—|59.07|
|aten.mul.Tensor|32|17746.960|—|59.78|
|aten.transpose.int|16|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|24|13526.039|—|47.42|
|tensor_cast.static_quant_linear.default|16|10132.051|69.45|20.97|
|aten.split.Tensor|4|0.000|—|—|
|aten.clone.default|4|2042.505|—|59.76|
|aten.cat.default|8|143.157|—|53.29|
|tensor_cast.qsa_qk_norm_rope.default|4|2328.611|—|59.79|
|tensor_cast.reshape_and_cache.default|4|517.620|—|59.07|
|aten.slice.Tensor|8|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|4|294.103|—|58.37|
|tensor_cast.qsa_indexer_k_pool_cache.default|4|48.730|—|50.15|
|tensor_cast.qsa_indexer.default|4|51283.988|7.13|59.98|
|aten.select.int|8|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|4|19309.060|63.90|16.02|
|aten.unsqueeze.default|20|0.000|—|—|
|aten.add.Tensor|12|13756.910|—|59.90|
|aten._to_copy.default|8|212.695|—|55.49|
|aten._softmax.default|4|262.313|—|58.17|
|aten.topk.default|4|147.078|—|56.74|
|aten.sum.dim_IntList|8|4598.107|—|59.79|
|aten.div_.Tensor|4|16.444|—|30.81|
|tensor_cast.init_routing_v2.default|4|4593.584|—|59.90|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|4|8897.878|65.73|27.49|
|tensor_cast.grouped_matmul_quant_int4.default|4|5118.184|57.13|59.77|
|tensor_cast.unpermute_tokens.default|4|8153.968|—|59.94|

</details>
