
# H20-P3 分层耗时


满载 · H20 · 每副本 BS 8 · 1 个采样步 · 平均时延 6231.230 ms


[索引](README.md) · [逐次调用与完整 shape](H20-P3.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|143.6694|197.1349|143.6694|185.0143|669.4879|
|2|5–8|143.6694|143.6694|143.6694|185.0143|616.0224|
|3|9–12|143.6694|143.6694|143.6694|185.0143|616.0224|
|4|13–16|143.6694|143.6694|143.6694|185.0143|616.0224|
|5|17–20|143.6694|143.6694|143.6694|185.0143|616.0224|
|6|21–24|143.6694|143.6694|143.6694|185.0143|616.0224|
|7|25–28|143.6694|143.6694|143.6694|185.0143|616.0224|
|8|29–32|143.6694|143.6694|143.6694|185.0143|616.0224|
|9|33–36|143.6694|143.6694|143.6694|185.0143|616.0224|
|10|37–40|143.6694|143.6694|143.6694|185.0143|616.0224|

未标层事件（含输入输出） 13.3174 ms，附加层 0.0000 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| aten.mm.default | 41 | 1225.721682 | 19.6840% | 79.9866% | 1.8344% |
| tensor_cast.grouped_matmul_fp8_swiglu.default | 40 | 601.449485 | 9.6587% | 79.5163% | 5.2097% |
| aten.mm.default | 40 | 598.013016 | 9.6035% | 79.9732% | 2.1953% |
| aten.mm.default | 30 | 448.509762 | 7.2027% | 79.9732% | 2.1953% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 337.476552 | 5.4196% | 73.0711% | 53.9951% |
| tensor_cast.qsa_indexer.default | 10 | 311.720537 | 5.0059% | 76.7114% | 55.7497% |
| tensor_cast.qsa_sparse_attention.default | 10 | 305.070839 | 4.8992% | 78.4409% | 4.7516% |
| aten.mm.default | 81 | 303.047839 | 4.8667% | 79.8931% | 11.9359% |
| aten.mm.default | 81 | 303.047839 | 4.8667% | 79.8931% | 11.9359% |
| tensor_cast.grouped_matmul_fp8.default | 40 | 299.106508 | 4.8034% | 79.9465% | 13.9149% |
| tensor_cast.grouped_rmsnorm.default | 84 | 272.336817 | 4.3735% | — | 79.9506% |
| aten.mm.default | 100 | 187.316567 | 3.0081% | 79.7865% | 7.2353% |
| aten.add.Tensor | 82 | 133.008093 | 2.1360% | — | 79.9014% |
| tensor_cast.hc_gated_stream_mean.default | 81 | 98.580033 | 1.5831% | — | 79.8685% |
| tensor_cast.dynamic_quantize_symmetric.default | 40 | 92.415942 | 1.4841% | — | 56.1325% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|1|272.272|—|79.41|
|aten.unsqueeze.default|1|0.000|—|—|
|aten.expand.default|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.264|—|9.32|
|aten.detach.default|1|0.000|—|—|
|aten.add.Tensor|2|5.055|—|16.69|
|aten.select.int|1|0.000|—|—|
|aten.view.default|6|0.000|—|—|
|aten.index_select.default|3|23.423|—|59.51|
|aten.repeat.default|1|677.021|—|79.76|
|tensor_cast.grouped_rmsnorm.default|1|3242.105|—|79.95|
|aten.t.default|3|0.000|—|—|
|aten.mm.default|3|7806.764|77.28|14.71|
|aten._unsafe_view.default|3|0.000|—|—|
|aten.div.Tensor|1|35.751|—|75.52|
|aten.silu.default|1|35.751|—|75.52|
|tensor_cast.hc_gated_stream_mean.default|1|1217.037|—|79.87|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|6484.210|—|79.95|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|82835.189|78.83|5.69|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|76.557|—|71.64|
|aten.silu.default|3|141.004|—|76.60|
|tensor_cast.hc_gated_stream_mean.default|2|2434.075|—|79.87|
|aten.sigmoid.default|3|7.187|—|13.21|
|aten.mul.Tensor|7|3897.545|—|79.71|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|1082.054|—|79.85|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|822.572|—|79.81|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|11249.218|73.07|54.00|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|812.025|—|79.80|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|3651.112|—|79.87|
|aten._to_copy.default|2|56.209|—|74.31|
|aten._softmax.default|1|69.502|—|77.70|
|aten.topk.default|1|38.915|—|75.89|
|aten.sum.dim_IntList|2|1220.224|—|79.74|
|aten.div_.Tensor|1|4.241|—|42.28|
|tensor_cast.init_routing_v2.default|1|1219.147|—|79.87|
|tensor_cast.dynamic_quantize_symmetric.default|2|2890.289|—|56.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|15036.237|79.52|5.21|
|tensor_cast.grouped_matmul_fp8.default|1|7477.663|79.95|13.91|
|tensor_cast.unpermute_tokens.default|1|2164.176|—|79.93|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|6.483|—|55.32|
|aten.embedding.default|1|276.227|—|79.42|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|120208.502|79.18|4.56|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|16210.525|—|79.95|
|tensor_cast.qwen4_ple_gate.default|1|1757.054|—|79.91|
|tensor_cast.qwen4_ple_short_conv.default|1|1082.054|—|79.85|
|aten.add.Tensor|5|6895.212|—|79.88|
|aten.div.Tensor|4|76.557|—|71.64|
|aten.silu.default|3|141.004|—|76.60|
|tensor_cast.hc_gated_stream_mean.default|2|2434.075|—|79.87|
|aten.sigmoid.default|3|7.187|—|13.21|
|aten.mul.Tensor|7|3897.545|—|79.71|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|1082.054|—|79.85|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|822.572|—|79.81|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|11249.218|73.07|54.00|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|812.025|—|79.80|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|56.209|—|74.31|
|aten._softmax.default|1|69.502|—|77.70|
|aten.topk.default|1|38.915|—|75.89|
|aten.sum.dim_IntList|2|1220.224|—|79.74|
|aten.div_.Tensor|1|4.241|—|42.28|
|tensor_cast.init_routing_v2.default|1|1219.147|—|79.87|
|tensor_cast.dynamic_quantize_symmetric.default|2|2890.289|—|56.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|15036.237|79.52|5.21|
|tensor_cast.grouped_matmul_fp8.default|1|7477.663|79.95|13.91|
|tensor_cast.unpermute_tokens.default|1|2164.176|—|79.93|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|6484.210|—|79.95|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|73687.093|78.72|6.21|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|76.557|—|71.64|
|aten.silu.default|3|141.004|—|76.60|
|tensor_cast.hc_gated_stream_mean.default|2|2434.075|—|79.87|
|aten.sigmoid.default|4|549.203|—|78.83|
|aten.mul.Tensor|8|4709.570|—|79.73|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|542.017|—|79.70|
|aten.cat.default|2|37.751|—|71.52|
|tensor_cast.qsa_qk_norm_rope.default|1|617.957|—|79.74|
|tensor_cast.reshape_and_cache.default|1|137.268|—|78.83|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|77.940|—|77.95|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|12.811|—|67.51|
|tensor_cast.qsa_indexer.default|1|31172.054|76.71|55.75|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|30507.084|78.44|4.75|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|3651.112|—|79.87|
|aten._to_copy.default|2|56.209|—|74.31|
|aten._softmax.default|1|69.502|—|77.70|
|aten.topk.default|1|38.915|—|75.89|
|aten.sum.dim_IntList|2|1220.224|—|79.74|
|aten.div_.Tensor|1|4.241|—|42.28|
|tensor_cast.init_routing_v2.default|1|1219.147|—|79.87|
|tensor_cast.dynamic_quantize_symmetric.default|2|2890.289|—|56.11|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|15036.237|79.52|5.21|
|tensor_cast.grouped_matmul_fp8.default|1|7477.663|79.95|13.91|
|tensor_cast.unpermute_tokens.default|1|2164.176|—|79.93|

</details>
