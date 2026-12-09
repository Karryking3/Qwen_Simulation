# A3-BF16-D1-relaxed

[结果](../README.md) · [逐次调用、shape 和 dtype](A3-BF16-D1-relaxed.zip)

总并发 134，每副本 67，平均 TPOT 18.3125 ms。展示中间步，上下文 16896。

事件按调用时长累加。量化组的时长和利用率按流量模型折算，shape 与 dtype 保留底图。DDR 链路和额外写缓存预算在回放中另计。— 表示无可用计数。

## 每四层耗时（ms）

|循环|层|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---|---|---|---|---|
|1|1–4|0.9095|1.1085|0.9095|1.1607|4.0883|
|2|5–8|0.9095|0.9095|0.9095|1.1607|3.8893|
|3|9–12|0.9095|0.9095|0.9095|1.1607|3.8893|
|4|13–16|0.9095|0.9095|0.9095|1.1607|3.8893|
|5|17–20|0.9095|0.9095|0.9095|1.1607|3.8893|
|6|21–24|0.9095|0.9095|0.9095|1.1607|3.8893|
|7|25–28|0.9095|0.9095|0.9095|1.1607|3.8893|
|8|29–32|0.9095|0.9095|0.9095|1.1607|3.8893|
|9|33–36|0.9095|0.9095|0.9095|1.1607|3.8893|
|10|37–40|0.9095|0.9095|0.9095|1.1607|3.8893|

## Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.mm|665|12639.002|31.81|44.17|
|grouped_matmul_quant_int4_swiglu|40|5569.572|9.05|57.85|
|qsa_sparse_attention|13|3587.773|18.71|58.91|
|linear_attn_chunk_gated_delta_rule|30|3455.786|16.10|36.56|
|all_to_all|86|3415.780|—|25.82|
|grouped_matmul_quant_int4|40|3177.858|7.93|56.22|
|grouped_rmsnorm|90|2427.747|—|55.55|
|aten.mul.Tensor|338|2231.331|—|41.82|
|grouped_matmul_swiglu|3|1573.766|5.11|59.43|
|aten.add.Tensor|139|1510.591|—|48.96|
|qsa_indexer|13|1247.452|2.02|56.87|
|dynamic_quantize_symmetric|120|1201.271|—|36.00|
|hc_gated_stream_mean|87|988.302|—|49.44|
|grouped_matmul|3|810.827|4.96|58.89|
|unpermute_tokens|43|802.203|—|53.57|

## 各层算子

<details><summary>层外事件</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.embedding|4|16.328|—|30.60|
|aten.unsqueeze|2|0.000|—|—|
|aten.expand|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.002|—|0.06|
|aten.detach|2|0.000|—|—|
|aten.add.Tensor|2|4.008|—|0.12|
|aten.select.int|19|0.000|—|—|
|aten.view|17|0.000|—|—|
|aten.index_select|6|15.778|—|14.37|
|aten.repeat|1|7.200|—|43.33|
|grouped_rmsnorm|1|26.975|—|55.55|
|aten.t|6|0.000|—|—|
|aten.mm|6|4133.048|32.77|59.43|
|aten._unsafe_view|2|0.000|—|—|
|aten.div.Tensor|1|2.260|—|6.90|
|aten.silu|1|2.260|—|6.90|
|hc_gated_stream_mean|1|11.360|—|49.44|
|aten._to_copy|7|14.211|—|0.89|
|aten.argmax|5|230.674|—|57.40|
|aten.cat|3|6.264|—|2.53|
|aten.empty.memory_format|1|2.002|—|0.06|
|aten.copy_|8|16.134|—|0.50|
|aten.mul.Tensor|3|6.491|—|4.54|
|aten.cos|1|2.195|—|5.33|
|aten.sin|1|2.195|—|5.33|
|shift_and_update_input_ids|3|6.017|—|0.17|

</details>

<details><summary>1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|53.950|—|55.55|
|aten.t|16|0.000|—|—|
|aten.view|24|0.000|—|—|
|aten.mm|16|211.949|32.74|37.35|
|aten._unsafe_view|14|0.000|—|—|
|aten.div.Tensor|4|8.528|—|3.72|
|aten.silu|3|7.040|—|8.86|
|hc_gated_stream_mean|2|22.720|—|49.44|
|aten.sigmoid|3|6.009|—|0.09|
|aten.mul.Tensor|7|43.916|—|40.87|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|10.382|—|48.44|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|8.321|—|45.58|
|linear_attn_chunk_gated_delta_rule|1|115.193|16.10|36.56|
|linear_attn_gated_rmsnorm|1|8.240|—|45.44|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|34.079|—|49.44|
|aten._to_copy|2|4.402|—|5.48|
|aten._softmax|1|2.520|—|12.38|
|aten.topk|1|2.284|—|7.47|
|aten.sum.dim_IntList|2|13.369|—|42.05|
|aten.div_.Tensor|1|2.017|—|0.51|
|init_routing_v2|1|11.376|—|49.45|
|all_to_all|2|79.437|—|25.82|
|dynamic_quantize_symmetric|2|26.472|—|37.31|
|grouped_matmul_quant_int4_swiglu|1|139.239|9.05|57.85|
|grouped_matmul_quant_int4|1|79.446|7.93|56.22|
|unpermute_tokens|1|18.656|—|53.57|

</details>

<details><summary>2</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|qwen4_ngram_hash|1|2.035|—|1.03|
|aten.embedding|1|4.112|—|30.82|
|aten.view|29|0.000|—|—|
|aten.t|18|0.000|—|—|
|aten.mm|18|268.965|37.61|39.92|
|aten._unsafe_view|16|0.000|—|—|
|grouped_rmsnorm|5|134.875|—|55.55|
|qwen4_ple_gate|1|15.520|—|52.27|
|qwen4_ple_short_conv|1|10.382|—|48.44|
|aten.add.Tensor|5|63.039|—|50.48|
|aten.div.Tensor|4|8.528|—|3.72|
|aten.silu|3|7.040|—|8.86|
|hc_gated_stream_mean|2|22.720|—|49.44|
|aten.sigmoid|3|6.009|—|0.09|
|aten.mul.Tensor|7|43.916|—|40.87|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|10.382|—|48.44|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|8.321|—|45.58|
|linear_attn_chunk_gated_delta_rule|1|115.193|16.10|36.56|
|linear_attn_gated_rmsnorm|1|8.240|—|45.44|
|aten.unsqueeze|5|0.000|—|—|
|aten._to_copy|2|4.402|—|5.48|
|aten._softmax|1|2.520|—|12.38|
|aten.topk|1|2.284|—|7.47|
|aten.sum.dim_IntList|2|13.369|—|42.05|
|aten.div_.Tensor|1|2.017|—|0.51|
|init_routing_v2|1|11.376|—|49.45|
|all_to_all|2|79.437|—|25.82|
|dynamic_quantize_symmetric|2|26.472|—|37.31|
|grouped_matmul_quant_int4_swiglu|1|139.239|9.05|57.85|
|grouped_matmul_quant_int4|1|79.446|7.93|56.22|
|unpermute_tokens|1|18.656|—|53.57|

</details>

<details><summary>4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|53.950|—|55.55|
|aten.t|12|0.000|—|—|
|aten.view|44|0.000|—|—|
|aten.mm|12|133.585|23.26|33.05|
|aten._unsafe_view|12|0.000|—|—|
|aten.div.Tensor|4|8.528|—|3.72|
|aten.silu|3|7.040|—|8.86|
|hc_gated_stream_mean|2|22.720|—|49.44|
|aten.sigmoid|4|12.169|—|20.56|
|aten.mul.Tensor|8|52.156|—|41.59|
|aten.transpose.int|4|0.000|—|—|
|dynamic_quantize_symmetric|6|40.712|—|33.46|
|static_quant_linear|4|46.208|31.14|34.03|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|6.160|—|40.52|
|aten.cat|2|4.260|—|3.66|
|qsa_qk_norm_rope|1|6.746|—|42.21|
|reshape_and_cache|1|3.042|—|20.55|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.585|—|13.58|
|qsa_indexer_k_pool_cache|1|2.083|—|2.40|
|qsa_indexer|1|95.958|1.61|56.87|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|275.983|18.71|58.91|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|34.079|—|49.44|
|aten._to_copy|2|4.402|—|5.48|
|aten._softmax|1|2.520|—|12.38|
|aten.topk|1|2.284|—|7.47|
|aten.sum.dim_IntList|2|13.369|—|42.05|
|aten.div_.Tensor|1|2.017|—|0.51|
|init_routing_v2|1|11.376|—|49.45|
|all_to_all|2|79.437|—|25.82|
|grouped_matmul_quant_int4_swiglu|1|139.239|9.05|57.85|
|grouped_matmul_quant_int4|1|79.446|7.93|56.22|
|unpermute_tokens|1|18.656|—|53.57|

</details>

<details><summary>41、42、43</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten._to_copy|9|55.888|—|40.68|
|aten.pow.Tensor_Scalar|3|30.959|—|48.37|
|aten.mean.dim|4|25.686|—|41.31|
|aten.add_.Scalar|2|4.004|—|0.06|
|aten.rsqrt|3|6.012|—|0.12|
|aten.mul.Tensor|15|128.599|—|46.00|
|aten.cat|3|10.420|—|25.45|
|aten.t|19|0.000|—|—|
|aten.view|47|0.000|—|—|
|aten.mm|19|251.538|32.08|37.34|
|aten._unsafe_view|19|0.000|—|—|
|aten.repeat|1|7.200|—|43.33|
|grouped_rmsnorm|2|53.950|—|55.55|
|aten.div.Tensor|5|10.788|—|4.38|
|aten.silu|4|9.300|—|8.39|
|hc_gated_stream_mean|2|22.720|—|49.44|
|aten.sigmoid|5|22.489|—|33.32|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|6.160|—|40.52|
|qsa_qk_norm_rope|1|6.746|—|42.21|
|reshape_and_cache|1|3.042|—|20.55|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.585|—|13.58|
|qsa_indexer|1|95.958|3.41|56.87|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|275.983|18.71|58.91|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|5|38.150|—|44.27|
|aten._softmax|1|2.520|—|12.38|
|aten.topk|1|2.284|—|7.47|
|aten.sum.dim_IntList|2|13.369|—|42.05|
|aten.div_.Tensor|1|2.017|—|0.51|
|init_routing_v2|1|11.376|—|49.45|
|all_to_all|2|79.437|—|25.82|
|grouped_matmul_swiglu|1|524.589|5.11|59.43|
|grouped_matmul|1|270.276|4.96|58.89|
|unpermute_tokens|1|18.656|—|53.57|

</details>
