
# A5_950DT_C8-D2 分层耗时


MTP3 · TP1 · 每副本 BS 30 · 展示中间步 · 平均 TPOT 7.869 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT_C8-D2.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../kv_review.md)。表中为中间步，时延来自三点回放。C4/C8 按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.3997|0.4574|0.3997|0.5052|1.7619|
|2|5–8|0.3997|0.3997|0.3997|0.5052|1.7042|
|3|9–12|0.3997|0.3997|0.3997|0.5052|1.7042|
|4|13–16|0.3997|0.3997|0.3997|0.5052|1.7042|
|5|17–20|0.3997|0.3997|0.3997|0.5052|1.7042|
|6|21–24|0.3997|0.3997|0.3997|0.5052|1.7042|
|7|25–28|0.3997|0.3997|0.3997|0.5052|1.7042|
|8|29–32|0.3997|0.3997|0.3997|0.5052|1.7042|
|9|33–36|0.3997|0.3997|0.3997|0.5052|1.7042|
|10|37–40|0.3997|0.3997|0.3997|0.5052|1.7042|

未标层事件（含输入输出） 1.3644 ms，附加层 2.8375 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.457336 | 16.2301% | 2.6928% | 75.3722% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 1.868918 | 8.7735% | 2.4907% | 71.4389% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.61702 | 7.5910% | 6.3405% | 13.2105% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.103996 | 5.1826% | 99.1310% | 17.7429% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.934718 | 4.3879% | 2.9915% | 78.7162% |
| aten.mm.default | 3 | 0.895056 | 4.2018% | 23.6745% | 78.6593% |
| tensor_cast.qsa_indexer.default | 10 | 0.628607 | 2.9509% | 7.4343% | 62.0043% |
| aten.mm.default | 90 | 0.609151 | 2.8596% | 17.2137% | 20.9014% |
| aten.mm.default | 90 | 0.609151 | 2.8596% | 17.2137% | 20.9014% |
| aten.mm.default | 92 | 0.530902 | 2.4923% | 10.0949% | 10.6840% |
| aten.mm.default | 34 | 0.522114 | 2.4510% | 60.6961% | 53.3213% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.482168 | 2.2635% | — | 50.1349% |
| aten.mm.default | 86 | 0.479682 | 2.2518% | 0.3264% | 8.2858% |
| tensor_cast.grouped_matmul.default | 3 | 0.476955 | 2.2390% | 2.9313% | 77.4840% |
| aten.mm.default | 46 | 0.468623 | 2.1999% | 45.7458% | 40.7361% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|9.119|—|9.81|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.02|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.507|—|3.25|
|aten.repeat.default|1|2.698|—|20.71|
|tensor_cast.grouped_rmsnorm.default|1|5.357|—|50.13|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1227.518|40.47|77.54|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.035|—|1.37|
|aten.silu.default|1|2.035|—|1.37|
|tensor_cast.hc_gated_stream_mean.default|1|3.257|—|30.88|
|aten._to_copy.default|7|14.028|—|0.16|
|aten.argmax.default|5|39.643|—|59.82|
|aten.cat.default|3|6.035|—|0.47|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.018|—|0.09|
|aten.mul.Tensor|3|6.066|—|0.87|
|aten.cos.default|1|2.026|—|1.03|
|aten.sin.default|1|2.026|—|1.03|
|tensor_cast.shift_and_update_input_ids.default|3|6.002|—|0.03|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|10.715|—|50.13|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|112.226|22.68|22.89|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.071|—|0.70|
|aten.silu.default|3|6.140|—|1.82|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|30.88|
|aten.sigmoid.default|3|6.001|—|0.02|
|aten.mul.Tensor|7|18.019|—|17.84|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.136|—|28.98|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.849|—|23.84|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|53.901|6.34|13.21|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.838|—|23.63|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|9.772|—|30.88|
|aten._to_copy.default|2|4.054|—|1.07|
|aten._softmax.default|1|2.070|—|2.70|
|aten.topk.default|1|2.038|—|1.50|
|aten.sum.dim_IntList|2|5.259|—|19.15|
|aten.div_.Tensor|1|2.002|—|0.09|
|tensor_cast.init_routing_v2.default|1|3.259|—|30.91|
|tensor_cast.dynamic_quantize_mxfp4.default|1|3.414|—|33.14|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.433|2.69|75.37|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.723|2.49|71.44|
|tensor_cast.unpermute_tokens.default|1|4.237|—|42.24|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.005|—|0.19|
|aten.embedding.default|1|2.284|—|9.94|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|135.246|27.43|26.62|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|26.787|—|50.13|
|tensor_cast.qwen4_ple_gate.default|1|3.816|—|38.07|
|tensor_cast.qwen4_ple_short_conv.default|1|3.136|—|28.98|
|aten.add.Tensor|5|17.125|—|33.28|
|aten.div.Tensor|4|8.071|—|0.70|
|aten.silu.default|3|6.140|—|1.82|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|30.88|
|aten.sigmoid.default|3|6.001|—|0.02|
|aten.mul.Tensor|7|18.019|—|17.84|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.136|—|28.98|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.849|—|23.84|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|53.901|6.34|13.21|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.838|—|23.63|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.054|—|1.07|
|aten._softmax.default|1|2.070|—|2.70|
|aten.topk.default|1|2.038|—|1.50|
|aten.sum.dim_IntList|2|5.259|—|19.15|
|aten.div_.Tensor|1|2.002|—|0.09|
|tensor_cast.init_routing_v2.default|1|3.259|—|30.91|
|tensor_cast.dynamic_quantize_mxfp4.default|1|3.414|—|33.14|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.433|2.69|75.37|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.723|2.49|71.44|
|tensor_cast.unpermute_tokens.default|1|4.237|—|42.24|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|10.715|—|50.13|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|76.324|14.93|17.11|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.071|—|0.70|
|aten.silu.default|3|6.140|—|1.82|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|30.88|
|aten.sigmoid.default|4|8.560|—|5.23|
|aten.mul.Tensor|8|20.857|—|18.63|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|8.838|—|7.59|
|tensor_cast.fp8_linear.default|4|26.689|20.98|20.05|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.559|—|17.47|
|aten.cat.default|2|4.035|—|0.69|
|tensor_cast.qsa_qk_norm_rope.default|1|2.638|—|19.34|
|tensor_cast.reshape_and_cache.default|1|2.140|—|5.23|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.079|—|3.03|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.011|—|0.44|
|tensor_cast.qsa_indexer.default|1|62.861|7.43|62.00|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|84.923|99.13|17.74|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|9.772|—|30.88|
|aten._to_copy.default|2|4.054|—|1.07|
|aten._softmax.default|1|2.070|—|2.70|
|aten.topk.default|1|2.038|—|1.50|
|aten.sum.dim_IntList|2|5.259|—|19.15|
|aten.div_.Tensor|1|2.002|—|0.09|
|tensor_cast.init_routing_v2.default|1|3.259|—|30.91|
|tensor_cast.dynamic_quantize_mxfp4.default|1|3.414|—|33.14|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.433|2.69|75.37|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.723|2.49|71.44|
|tensor_cast.unpermute_tokens.default|1|4.237|—|42.24|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|23.097|—|17.65|
|aten.pow.Tensor_Scalar|3|9.353|—|28.68|
|aten.mean.dim|4|10.376|—|18.32|
|aten.add_.Scalar|2|4.001|—|0.01|
|aten.rsqrt.default|3|6.002|—|0.02|
|aten.mul.Tensor|15|43.251|—|24.51|
|aten.cat.default|3|6.594|—|7.20|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|132.875|22.28|22.73|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.698|—|20.71|
|tensor_cast.grouped_rmsnorm.default|2|10.715|—|50.13|
|aten.div.Tensor|5|10.106|—|0.84|
|aten.silu.default|4|8.175|—|1.71|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|30.88|
|aten.sigmoid.default|5|11.678|—|11.49|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.559|—|17.47|
|tensor_cast.qsa_qk_norm_rope.default|1|2.638|—|19.34|
|tensor_cast.reshape_and_cache.default|1|2.140|—|5.23|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.079|—|3.03|
|tensor_cast.qsa_indexer.default|1|62.861|14.89|62.00|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|84.923|99.13|17.74|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|13.792|—|21.99|
|aten._softmax.default|1|2.070|—|2.70|
|aten.topk.default|1|2.038|—|1.50|
|aten.sum.dim_IntList|2|5.259|—|19.15|
|aten.div_.Tensor|1|2.002|—|0.09|
|tensor_cast.init_routing_v2.default|1|3.259|—|30.91|
|tensor_cast.grouped_matmul_swiglu.default|1|311.573|2.99|78.72|
|tensor_cast.grouped_matmul.default|1|158.985|2.93|77.48|
|tensor_cast.unpermute_tokens.default|1|4.237|—|42.24|

</details>
