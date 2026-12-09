
# H20_NVFP4-D1 分层耗时


MTP3 · TP1 · 每副本 BS 118 · 展示中间步 · 平均 TPOT 19.926 ms


[索引](README.md) · [逐次调用与完整 shape](H20_NVFP4-D1.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|1.0184|1.2855|1.0184|1.1444|4.4666|
|2|5–8|1.0184|1.0184|1.0184|1.1444|4.1995|
|3|9–12|1.0184|1.0184|1.0184|1.1444|4.1995|
|4|13–16|1.0184|1.0184|1.0184|1.1444|4.1995|
|5|17–20|1.0184|1.0184|1.0184|1.1444|4.1995|
|6|21–24|1.0184|1.0184|1.0184|1.1444|4.1995|
|7|25–28|1.0184|1.0184|1.0184|1.1444|4.1995|
|8|29–32|1.0184|1.0184|1.0184|1.1444|4.1995|
|9|33–36|1.0184|1.0184|1.0184|1.1444|4.1995|
|10|37–40|1.0184|1.0184|1.0184|1.1444|4.1995|

未标层事件（含输入输出） 7.4186 ms，附加层 4.2512 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 7.599369 | 14.0907% | 30.2755% | 77.7367% |
| aten.mm.default | 44 | 6.105629 | 11.3210% | 77.1174% | 7.7868% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 4.084295 | 7.5731% | 28.1658% | 75.7887% |
| aten.mm.default | 1 | 4.05973 | 7.5275% | 79.9015% | 7.7189% |
| aten.mm.default | 46 | 3.306579 | 6.1311% | 74.4353% | 7.8521% |
| aten.mm.default | 3 | 3.056048 | 5.6665% | 79.6073% | 26.4117% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.980565 | 5.5266% | 40.1628% | 29.8712% |
| tensor_cast.qsa_sparse_attention.default | 13 | 2.826874 | 5.2416% | 100.0000% | 16.2993% |
| aten.mm.default | 30 | 2.156464 | 3.9985% | 74.4353% | 7.8521% |
| aten.mm.default | 90 | 1.954848 | 3.6247% | 61.5842% | 14.0066% |
| aten.mm.default | 90 | 1.954848 | 3.6247% | 61.5842% | 14.0066% |
| aten.mm.default | 112 | 1.49635 | 2.7745% | 50.0605% | 8.4463% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.485446 | 2.7543% | — | 70.3059% |
| aten.add.Tensor | 88 | 0.813993 | 1.5093% | — | 62.7026% |
| tensor_cast.hc_gated_stream_mean.default | 87 | 0.647057 | 1.1998% | — | 58.4872% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|12.838|—|30.15|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.05|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.005|—|0.09|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|14.195|—|12.37|
|aten.repeat.default|1|5.021|—|48.13|
|tensor_cast.grouped_rmsnorm.default|1|16.505|—|70.31|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|7159.219|79.66|15.74|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.151|—|5.62|
|aten.silu.default|1|2.151|—|5.62|
|tensor_cast.hc_gated_stream_mean.default|1|7.437|—|58.49|
|aten._to_copy.default|7|14.123|—|0.70|
|aten.argmax.default|5|138.197|—|74.21|
|aten.cat.default|3|6.153|—|1.99|
|aten.empty.memory_format|1|2.001|—|0.05|
|aten.copy_.default|8|16.078|—|0.39|
|aten.mul.Tensor|3|6.285|—|3.63|
|aten.cos.default|1|2.113|—|4.29|
|aten.sin.default|1|2.113|—|4.29|
|tensor_cast.shift_and_update_input_ids.default|3|6.010|—|0.13|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|33.010|—|70.31|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|450.463|64.87|9.74|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.307|—|2.95|
|aten.silu.default|3|6.604|—|7.32|
|tensor_cast.hc_gated_stream_mean.default|2|14.875|—|58.49|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|31.379|—|44.31|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.854|—|56.66|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.672|—|51.79|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|99.352|40.16|29.87|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.625|—|51.56|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|22.312|—|58.49|
|aten._to_copy.default|2|4.234|—|4.41|
|aten._softmax.default|1|2.302|—|10.50|
|aten.topk.default|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|tensor_cast.init_routing_v2.default|1|7.447|—|58.51|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.916|—|42.90|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.730|30.28|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.984|28.17|75.79|
|tensor_cast.unpermute_tokens.default|1|11.676|—|66.30|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.020|—|0.80|
|aten.embedding.default|1|3.227|—|30.42|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|627.668|67.87|9.20|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|82.525|—|70.31|
|tensor_cast.qwen4_ple_gate.default|1|9.854|—|63.76|
|tensor_cast.qwen4_ple_short_conv.default|1|6.854|—|56.66|
|aten.add.Tensor|5|40.812|—|60.40|
|aten.div.Tensor|4|8.307|—|2.95|
|aten.silu.default|3|6.604|—|7.32|
|tensor_cast.hc_gated_stream_mean.default|2|14.875|—|58.49|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|31.379|—|44.31|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.854|—|56.66|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.672|—|51.79|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|99.352|40.16|29.87|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.625|—|51.56|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.234|—|4.41|
|aten._softmax.default|1|2.302|—|10.50|
|aten.topk.default|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|tensor_cast.init_routing_v2.default|1|7.447|—|58.51|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.916|—|42.90|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.730|30.28|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.984|28.17|75.79|
|tensor_cast.unpermute_tokens.default|1|11.676|—|66.30|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|33.010|—|70.31|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|409.443|63.40|9.95|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.307|—|2.95|
|aten.silu.default|3|6.604|—|7.32|
|tensor_cast.hc_gated_stream_mean.default|2|14.875|—|58.49|
|aten.sigmoid.default|4|10.422|—|18.59|
|aten.mul.Tensor|8|37.004|—|45.41|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.417|—|43.77|
|aten.cat.default|2|4.151|—|2.91|
|tensor_cast.qsa_qk_norm_rope.default|1|4.757|—|46.36|
|tensor_cast.reshape_and_cache.default|1|2.605|—|18.59|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.340|—|11.62|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.048|—|1.89|
|tensor_cast.qsa_indexer.default|1|36.720|37.58|57.60|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|217.452|100.00|16.30|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|22.312|—|58.49|
|aten._to_copy.default|2|4.234|—|4.41|
|aten._softmax.default|1|2.302|—|10.50|
|aten.topk.default|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|tensor_cast.init_routing_v2.default|1|7.447|—|58.51|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.916|—|42.90|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.730|30.28|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.984|28.17|75.79|
|tensor_cast.unpermute_tokens.default|1|11.676|—|66.30|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|39.999|—|44.00|
|aten.pow.Tensor_Scalar|3|20.500|—|56.59|
|aten.mean.dim|4|18.274|—|44.98|
|aten.add_.Scalar|2|4.002|—|0.05|
|aten.rsqrt.default|3|6.007|—|0.09|
|aten.mul.Tensor|15|87.270|—|52.50|
|aten.cat.default|3|8.568|—|23.98|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|524.766|64.76|10.00|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|5.021|—|48.13|
|tensor_cast.grouped_rmsnorm.default|2|33.010|—|70.31|
|aten.div.Tensor|5|10.458|—|3.50|
|aten.silu.default|4|8.755|—|6.90|
|tensor_cast.hc_gated_stream_mean.default|2|14.875|—|58.49|
|aten.sigmoid.default|5|17.255|—|33.64|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.417|—|43.77|
|tensor_cast.qsa_qk_norm_rope.default|1|4.757|—|46.36|
|tensor_cast.reshape_and_cache.default|1|2.605|—|18.59|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.340|—|11.62|
|tensor_cast.qsa_indexer.default|1|36.720|37.58|57.60|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|217.452|100.00|16.30|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|26.338|—|49.63|
|aten._softmax.default|1|2.302|—|10.50|
|aten.topk.default|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|tensor_cast.init_routing_v2.default|1|7.447|—|58.51|
|tensor_cast.dynamic_quantize_symmetric.default|2|16.916|—|42.90|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|176.730|30.28|77.74|
|tensor_cast.grouped_matmul_fp8.default|1|94.984|28.17|75.79|
|tensor_cast.unpermute_tokens.default|1|11.676|—|66.30|

</details>
