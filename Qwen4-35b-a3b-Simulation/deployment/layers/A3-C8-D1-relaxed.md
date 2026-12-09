# A3-C8-D1-relaxed

[结果](../README.md) · [逐次调用、shape 和 dtype](A3-C8-D1-relaxed.zip)

总并发 168，每副本 84，平均 TPOT 19.9424 ms。展示中间步，上下文 16896。

事件按调用时长累加。量化组的时长和利用率按流量模型折算，shape 与 dtype 保留底图。DDR 链路和额外写缓存预算在回放中另计。— 表示无可用计数。

## 每四层耗时（ms）

|循环|层|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---|---|---|---|---|
|1|1–4|1.0180|1.2583|1.0180|1.2058|4.5001|
|2|5–8|1.0180|1.0180|1.0180|1.2058|4.2599|
|3|9–12|1.0180|1.0180|1.0180|1.2058|4.2599|
|4|13–16|1.0180|1.0180|1.0180|1.2058|4.2599|
|5|17–20|1.0180|1.0180|1.0180|1.2058|4.2599|
|6|21–24|1.0180|1.0180|1.0180|1.2058|4.2599|
|7|25–28|1.0180|1.0180|1.0180|1.2058|4.2599|
|8|29–32|1.0180|1.0180|1.0180|1.2058|4.2599|
|9|33–36|1.0180|1.0180|1.0180|1.2058|4.2599|
|10|37–40|1.0180|1.0180|1.0180|1.2058|4.2599|

## Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.mm|665|13890.265|36.29|42.50|
|grouped_matmul_quant_int4_swiglu|40|5630.653|11.03|57.87|
|all_to_all|86|4004.371|—|27.36|
|linear_attn_chunk_gated_delta_rule|30|3878.512|17.22|39.12|
|grouped_matmul_quant_int4|40|3269.440|9.50|56.33|
|qsa_sparse_attention|13|3198.358|26.31|42.73|
|grouped_rmsnorm|90|2997.716|—|56.40|
|aten.mul.Tensor|338|2625.938|—|44.55|
|aten.add.Tensor|139|1823.291|—|50.85|
|grouped_matmul_swiglu|3|1581.391|6.26|59.43|
|dynamic_quantize_symmetric|120|1425.514|—|37.43|
|hc_gated_stream_mean|87|1194.916|—|51.26|
|qsa_indexer|13|1116.957|2.83|41.09|
|unpermute_tokens|43|983.926|—|54.76|
|grouped_matmul|3|818.452|6.05|58.90|

## 各层算子

<details><summary>层外事件</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.embedding|4|18.441|—|33.97|
|aten.unsqueeze|2|0.000|—|—|
|aten.expand|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.003|—|0.08|
|aten.detach|2|0.000|—|—|
|aten.add.Tensor|2|4.010|—|0.15|
|aten.select.int|19|0.000|—|—|
|aten.view|17|0.000|—|—|
|aten.index_select|6|16.736|—|16.98|
|aten.repeat|1|8.519|—|45.91|
|grouped_rmsnorm|1|33.308|—|56.40|
|aten.t|6|0.000|—|—|
|aten.mm|6|4438.610|38.25|56.13|
|aten._unsafe_view|2|0.000|—|—|
|aten.div.Tensor|1|2.326|—|8.41|
|aten.silu|1|2.326|—|8.41|
|hc_gated_stream_mean|1|13.735|—|51.26|
|aten._to_copy|7|14.265|—|1.11|
|aten.argmax|5|286.665|—|57.91|
|aten.cat|3|6.331|—|3.14|
|aten.empty.memory_format|1|2.003|—|0.08|
|aten.copy_|8|16.168|—|0.62|
|aten.mul.Tensor|3|6.615|—|5.58|
|aten.cos|1|2.244|—|6.54|
|aten.sin|1|2.244|—|6.54|
|shift_and_update_input_ids|3|6.021|—|0.21|

</details>

<details><summary>1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|66.616|—|56.40|
|aten.t|16|0.000|—|—|
|aten.view|24|0.000|—|—|
|aten.mm|16|236.504|36.78|36.38|
|aten._unsafe_view|14|0.000|—|—|
|aten.div.Tensor|4|8.662|—|4.59|
|aten.silu|3|7.304|—|10.71|
|hc_gated_stream_mean|2|27.469|—|51.26|
|aten.sigmoid|3|6.011|—|0.11|
|aten.mul.Tensor|7|51.507|—|43.69|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|12.493|—|50.39|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|9.925|—|47.91|
|linear_attn_chunk_gated_delta_rule|1|129.284|17.22|39.12|
|linear_attn_gated_rmsnorm|1|9.823|—|47.78|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|41.204|—|51.26|
|aten._to_copy|2|4.504|—|6.72|
|aten._softmax|1|2.652|—|14.75|
|aten.topk|1|2.357|—|9.08|
|aten.sum.dim_IntList|2|15.746|—|44.76|
|aten.div_.Tensor|1|2.022|—|0.64|
|init_routing_v2|1|13.755|—|51.28|
|all_to_all|2|93.125|—|27.36|
|dynamic_quantize_symmetric|2|31.682|—|38.40|
|grouped_matmul_quant_int4_swiglu|1|140.766|11.03|57.87|
|grouped_matmul_quant_int4|1|81.736|9.50|56.33|
|unpermute_tokens|1|22.882|—|54.76|

</details>

<details><summary>2</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|qwen4_ngram_hash|1|2.044|—|1.28|
|aten.embedding|1|4.648|—|34.18|
|aten.view|29|0.000|—|—|
|aten.t|18|0.000|—|—|
|aten.mm|18|303.392|41.80|38.02|
|aten._unsafe_view|16|0.000|—|—|
|grouped_rmsnorm|5|166.540|—|56.40|
|qwen4_ple_gate|1|18.950|—|53.67|
|qwen4_ple_short_conv|1|12.493|—|50.39|
|aten.add.Tensor|5|76.496|—|52.16|
|aten.div.Tensor|4|8.662|—|4.59|
|aten.silu|3|7.304|—|10.71|
|hc_gated_stream_mean|2|27.469|—|51.26|
|aten.sigmoid|3|6.011|—|0.11|
|aten.mul.Tensor|7|51.507|—|43.69|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|12.493|—|50.39|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|9.925|—|47.91|
|linear_attn_chunk_gated_delta_rule|1|129.284|17.22|39.12|
|linear_attn_gated_rmsnorm|1|9.823|—|47.78|
|aten.unsqueeze|5|0.000|—|—|
|aten._to_copy|2|4.504|—|6.72|
|aten._softmax|1|2.652|—|14.75|
|aten.topk|1|2.357|—|9.08|
|aten.sum.dim_IntList|2|15.746|—|44.76|
|aten.div_.Tensor|1|2.022|—|0.64|
|init_routing_v2|1|13.755|—|51.28|
|all_to_all|2|93.125|—|27.36|
|dynamic_quantize_symmetric|2|31.682|—|38.40|
|grouped_matmul_quant_int4_swiglu|1|140.766|11.03|57.87|
|grouped_matmul_quant_int4|1|81.736|9.50|56.33|
|unpermute_tokens|1|22.882|—|54.76|

</details>

<details><summary>4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|66.616|—|56.40|
|aten.t|12|0.000|—|—|
|aten.view|44|0.000|—|—|
|aten.mm|12|145.342|26.80|34.01|
|aten._unsafe_view|12|0.000|—|—|
|aten.div.Tensor|4|8.662|—|4.59|
|aten.silu|3|7.304|—|10.71|
|hc_gated_stream_mean|2|27.469|—|51.26|
|aten.sigmoid|4|13.227|—|23.71|
|aten.mul.Tensor|8|61.330|—|44.35|
|aten.transpose.int|4|0.000|—|—|
|dynamic_quantize_symmetric|6|47.505|—|35.49|
|static_quant_linear|4|48.006|37.57|35.00|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|7.215|—|43.37|
|aten.cat|2|4.326|—|4.52|
|qsa_qk_norm_rope|1|7.950|—|44.91|
|reshape_and_cache|1|3.306|—|23.71|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.734|—|16.10|
|qsa_indexer_k_pool_cache|1|2.104|—|2.98|
|qsa_indexer|1|85.920|2.25|41.09|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|246.028|26.31|42.73|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|41.204|—|51.26|
|aten._to_copy|2|4.504|—|6.72|
|aten._softmax|1|2.652|—|14.75|
|aten.topk|1|2.357|—|9.08|
|aten.sum.dim_IntList|2|15.746|—|44.76|
|aten.div_.Tensor|1|2.022|—|0.64|
|init_routing_v2|1|13.755|—|51.28|
|all_to_all|2|93.125|—|27.36|
|grouped_matmul_quant_int4_swiglu|1|140.766|11.03|57.87|
|grouped_matmul_quant_int4|1|81.736|9.50|56.33|
|unpermute_tokens|1|22.882|—|54.76|

</details>

<details><summary>41、42、43</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten._to_copy|9|65.489|—|43.51|
|aten.pow.Tensor_Scalar|3|37.292|—|50.35|
|aten.mean.dim|4|30.173|—|44.09|
|aten.add_.Scalar|2|4.005|—|0.08|
|aten.rsqrt|3|6.015|—|0.15|
|aten.mul.Tensor|15|153.607|—|48.28|
|aten.cat|3|11.541|—|28.81|
|aten.t|19|0.000|—|—|
|aten.view|47|0.000|—|—|
|aten.mm|19|278.740|36.30|36.73|
|aten._unsafe_view|19|0.000|—|—|
|aten.repeat|1|8.519|—|45.91|
|grouped_rmsnorm|2|66.616|—|56.40|
|aten.div.Tensor|5|10.988|—|5.40|
|aten.silu|4|9.630|—|10.15|
|hc_gated_stream_mean|2|27.469|—|51.26|
|aten.sigmoid|5|25.658|—|36.62|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|7.215|—|43.37|
|qsa_qk_norm_rope|1|7.950|—|44.91|
|reshape_and_cache|1|3.306|—|23.71|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.734|—|16.10|
|qsa_indexer|1|85.920|4.78|41.09|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|246.028|26.31|42.73|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|5|45.276|—|46.75|
|aten._softmax|1|2.652|—|14.75|
|aten.topk|1|2.357|—|9.08|
|aten.sum.dim_IntList|2|15.746|—|44.76|
|aten.div_.Tensor|1|2.022|—|0.64|
|init_routing_v2|1|13.755|—|51.28|
|all_to_all|2|93.125|—|27.36|
|grouped_matmul_swiglu|1|527.130|6.26|59.43|
|grouped_matmul|1|272.817|6.05|58.90|
|unpermute_tokens|1|22.882|—|54.76|

</details>
