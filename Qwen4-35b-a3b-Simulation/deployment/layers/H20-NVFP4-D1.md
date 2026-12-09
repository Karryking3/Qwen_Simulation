# H20-NVFP4-D1

[结果](../README.md) · [逐次调用、shape 和 dtype](H20-NVFP4-D1.zip)

总并发 118，每副本 118，平均 TPOT 19.9255 ms。展示中间步，上下文 16896。

事件按调用时长累加。量化组的时长和利用率按流量模型折算，shape 与 dtype 保留底图。DDR 链路和额外写缓存预算在回放中另计。— 表示无可用计数。

## 每四层耗时（ms）

|循环|层|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---|---|---|---|---|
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

## Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.mm|705|26519.043|68.70|11.40|
|grouped_matmul_fp8_swiglu|43|7599.369|30.28|77.74|
|grouped_matmul_fp8|43|4084.295|28.17|75.79|
|linear_attn_chunk_gated_delta_rule|30|2980.565|40.16|29.87|
|qsa_sparse_attention|13|2826.874|100.00|16.30|
|aten.mul.Tensor|338|1579.519|—|45.76|
|grouped_rmsnorm|90|1485.446|—|70.31|
|aten.add.Tensor|139|994.010|—|57.63|
|dynamic_quantize_symmetric|86|727.409|—|42.90|
|hc_gated_stream_mean|87|647.057|—|58.49|
|unpermute_tokens|43|502.068|—|66.30|
|qsa_indexer|13|477.365|37.58|57.60|
|aten.sum.dim_IntList|86|406.038|—|46.11|
|aten.div.Tensor|176|365.797|—|3.02|
|aten.sigmoid|145|336.144|—|10.98|

## 各层算子

<details><summary>层外事件</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.embedding|4|12.838|—|30.15|
|aten.unsqueeze|2|0.000|—|—|
|aten.expand|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.05|
|aten.detach|2|0.000|—|—|
|aten.add.Tensor|2|4.005|—|0.09|
|aten.select.int|19|0.000|—|—|
|aten.view|17|0.000|—|—|
|aten.index_select|6|14.195|—|12.37|
|aten.repeat|1|5.021|—|48.13|
|grouped_rmsnorm|1|16.505|—|70.31|
|aten.t|6|0.000|—|—|
|aten.mm|6|7159.219|79.66|15.74|
|aten._unsafe_view|2|0.000|—|—|
|aten.div.Tensor|1|2.151|—|5.62|
|aten.silu|1|2.151|—|5.62|
|hc_gated_stream_mean|1|7.437|—|58.49|
|aten._to_copy|7|14.123|—|0.70|
|aten.argmax|5|138.197|—|74.21|
|aten.cat|3|6.153|—|1.99|
|aten.empty.memory_format|1|2.001|—|0.05|
|aten.copy_|8|16.078|—|0.39|
|aten.mul.Tensor|3|6.285|—|3.63|
|aten.cos|1|2.113|—|4.29|
|aten.sin|1|2.113|—|4.29|
|shift_and_update_input_ids|3|6.010|—|0.13|

</details>

<details><summary>1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|33.010|—|70.31|
|aten.t|16|0.000|—|—|
|aten.view|24|0.000|—|—|
|aten.mm|16|450.463|64.87|9.74|
|aten._unsafe_view|14|0.000|—|—|
|aten.div.Tensor|4|8.307|—|2.95|
|aten.silu|3|6.604|—|7.32|
|hc_gated_stream_mean|2|14.875|—|58.49|
|aten.sigmoid|3|6.005|—|0.07|
|aten.mul.Tensor|7|31.379|—|44.31|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|6.854|—|56.66|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|5.672|—|51.79|
|linear_attn_chunk_gated_delta_rule|1|99.352|40.16|29.87|
|linear_attn_gated_rmsnorm|1|5.625|—|51.56|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|22.312|—|58.49|
|aten._to_copy|2|4.234|—|4.41|
|aten._softmax|1|2.302|—|10.50|
|aten.topk|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|init_routing_v2|1|7.447|—|58.51|
|dynamic_quantize_symmetric|2|16.916|—|42.90|
|grouped_matmul_fp8_swiglu|1|176.730|30.28|77.74|
|grouped_matmul_fp8|1|94.984|28.17|75.79|
|unpermute_tokens|1|11.676|—|66.30|

</details>

<details><summary>2</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|qwen4_ngram_hash|1|2.020|—|0.80|
|aten.embedding|1|3.227|—|30.42|
|aten.view|29|0.000|—|—|
|aten.t|18|0.000|—|—|
|aten.mm|18|627.668|67.87|9.20|
|aten._unsafe_view|16|0.000|—|—|
|grouped_rmsnorm|5|82.525|—|70.31|
|qwen4_ple_gate|1|9.854|—|63.76|
|qwen4_ple_short_conv|1|6.854|—|56.66|
|aten.add.Tensor|5|40.812|—|60.40|
|aten.div.Tensor|4|8.307|—|2.95|
|aten.silu|3|6.604|—|7.32|
|hc_gated_stream_mean|2|14.875|—|58.49|
|aten.sigmoid|3|6.005|—|0.07|
|aten.mul.Tensor|7|31.379|—|44.31|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|6.854|—|56.66|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|5.672|—|51.79|
|linear_attn_chunk_gated_delta_rule|1|99.352|40.16|29.87|
|linear_attn_gated_rmsnorm|1|5.625|—|51.56|
|aten.unsqueeze|5|0.000|—|—|
|aten._to_copy|2|4.234|—|4.41|
|aten._softmax|1|2.302|—|10.50|
|aten.topk|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|init_routing_v2|1|7.447|—|58.51|
|dynamic_quantize_symmetric|2|16.916|—|42.90|
|grouped_matmul_fp8_swiglu|1|176.730|30.28|77.74|
|grouped_matmul_fp8|1|94.984|28.17|75.79|
|unpermute_tokens|1|11.676|—|66.30|

</details>

<details><summary>4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|33.010|—|70.31|
|aten.t|16|0.000|—|—|
|aten.view|40|0.000|—|—|
|aten.mm|16|409.443|63.40|9.95|
|aten._unsafe_view|16|0.000|—|—|
|aten.div.Tensor|4|8.307|—|2.95|
|aten.silu|3|6.604|—|7.32|
|hc_gated_stream_mean|2|14.875|—|58.49|
|aten.sigmoid|4|10.422|—|18.59|
|aten.mul.Tensor|8|37.004|—|45.41|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|4.417|—|43.77|
|aten.cat|2|4.151|—|2.91|
|qsa_qk_norm_rope|1|4.757|—|46.36|
|reshape_and_cache|1|2.605|—|18.59|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.340|—|11.62|
|qsa_indexer_k_pool_cache|1|2.048|—|1.89|
|qsa_indexer|1|36.720|37.58|57.60|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|217.452|100.00|16.30|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|22.312|—|58.49|
|aten._to_copy|2|4.234|—|4.41|
|aten._softmax|1|2.302|—|10.50|
|aten.topk|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|init_routing_v2|1|7.447|—|58.51|
|dynamic_quantize_symmetric|2|16.916|—|42.90|
|grouped_matmul_fp8_swiglu|1|176.730|30.28|77.74|
|grouped_matmul_fp8|1|94.984|28.17|75.79|
|unpermute_tokens|1|11.676|—|66.30|

</details>

<details><summary>41、42、43</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten._to_copy|9|39.999|—|44.00|
|aten.pow.Tensor_Scalar|3|20.500|—|56.59|
|aten.mean.dim|4|18.274|—|44.98|
|aten.add_.Scalar|2|4.002|—|0.05|
|aten.rsqrt|3|6.007|—|0.09|
|aten.mul.Tensor|15|87.270|—|52.50|
|aten.cat|3|8.568|—|23.98|
|aten.t|19|0.000|—|—|
|aten.view|47|0.000|—|—|
|aten.mm|19|524.766|64.76|10.00|
|aten._unsafe_view|19|0.000|—|—|
|aten.repeat|1|5.021|—|48.13|
|grouped_rmsnorm|2|33.010|—|70.31|
|aten.div.Tensor|5|10.458|—|3.50|
|aten.silu|4|8.755|—|6.90|
|hc_gated_stream_mean|2|14.875|—|58.49|
|aten.sigmoid|5|17.255|—|33.64|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|4.417|—|43.77|
|qsa_qk_norm_rope|1|4.757|—|46.36|
|reshape_and_cache|1|2.605|—|18.59|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.340|—|11.62|
|qsa_indexer|1|36.720|37.58|57.60|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|217.452|100.00|16.30|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|5|26.338|—|49.63|
|aten._softmax|1|2.302|—|10.50|
|aten.topk|1|2.165|—|6.10|
|aten.sum.dim_IntList|2|9.443|—|46.11|
|aten.div_.Tensor|1|2.010|—|0.40|
|init_routing_v2|1|7.447|—|58.51|
|dynamic_quantize_symmetric|2|16.916|—|42.90|
|grouped_matmul_fp8_swiglu|1|176.730|30.28|77.74|
|grouped_matmul_fp8|1|94.984|28.17|75.79|
|unpermute_tokens|1|11.676|—|66.30|

</details>
