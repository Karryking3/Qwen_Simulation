# 950-C4-D1-relaxed

[结果](../README.md) · [逐次调用、shape 和 dtype](950-C4-D1-relaxed.zip)

总并发 149，每副本 149，平均 TPOT 12.425 ms。展示中间步，上下文 16896。

事件按调用时长累加。量化组的时长和利用率按流量模型折算，shape 与 dtype 保留底图。DDR 链路和额外写缓存预算在回放中另计。— 表示无可用计数。

## 每四层耗时（ms）

|循环|层|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---|---|---|---|---|
|1|1–4|0.6590|0.8339|0.6590|0.6849|2.8368|
|2|5–8|0.6590|0.6590|0.6590|0.6849|2.6619|
|3|9–12|0.6590|0.6590|0.6590|0.6849|2.6619|
|4|13–16|0.6590|0.6590|0.6590|0.6849|2.6619|
|5|17–20|0.6590|0.6590|0.6590|0.6849|2.6619|
|6|21–24|0.6590|0.6590|0.6590|0.6849|2.6619|
|7|25–28|0.6590|0.6590|0.6590|0.6849|2.6619|
|8|29–32|0.6590|0.6590|0.6590|0.6849|2.6619|
|9|33–36|0.6590|0.6590|0.6590|0.6849|2.6619|
|10|37–40|0.6590|0.6590|0.6590|0.6849|2.6619|

## Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.mm|665|11757.107|62.30|24.26|
|grouped_matmul_mxfp4_swiglu_quant|40|3516.213|13.15|75.45|
|linear_attn_chunk_gated_delta_rule|30|2612.452|19.62|38.66|
|grouped_matmul_mxfp4|40|2058.018|11.23|72.23|
|aten.mul.Tensor|338|1713.619|—|48.44|
|grouped_rmsnorm|90|1679.103|—|71.42|
|qsa_sparse_attention|13|1222.894|100.00|40.87|
|aten.add.Tensor|139|1100.272|—|59.79|
|grouped_matmul_swiglu|3|951.342|14.60|78.74|
|hc_gated_stream_mean|87|717.273|—|60.59|
|unpermute_tokens|43|563.825|—|67.80|
|qsa_indexer|13|548.425|8.70|59.38|
|fp8_linear|40|509.064|54.64|16.44|
|grouped_matmul|3|493.579|14.07|77.57|
|aten.sum.dim_IntList|86|440.776|—|48.78|

## 各层算子

<details><summary>层外事件</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.embedding|4|13.556|—|32.79|
|aten.unsqueeze|2|0.000|—|—|
|aten.expand|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.05|
|aten.detach|2|0.000|—|—|
|aten.add.Tensor|2|4.005|—|0.11|
|aten.select.int|19|0.000|—|—|
|aten.view|17|0.000|—|—|
|aten.index_select|6|14.520|—|13.89|
|aten.repeat|1|5.469|—|50.75|
|grouped_rmsnorm|1|18.657|—|71.42|
|aten.t|6|0.000|—|—|
|aten.mm|6|2771.395|89.03|37.90|
|aten._unsafe_view|2|0.000|—|—|
|aten.div.Tensor|1|2.173|—|6.38|
|aten.silu|1|2.173|—|6.38|
|hc_gated_stream_mean|1|8.245|—|60.59|
|aten._to_copy|7|14.141|—|0.80|
|aten.argmax|5|157.226|—|74.91|
|aten.cat|3|6.176|—|2.28|
|aten.empty.memory_format|1|2.001|—|0.05|
|aten.copy_|8|16.089|—|0.44|
|aten.mul.Tensor|3|6.327|—|4.14|
|aten.cos|1|2.130|—|4.89|
|aten.sin|1|2.130|—|4.89|
|shift_and_update_input_ids|3|6.011|—|0.15|

</details>

<details><summary>1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|37.313|—|71.42|
|aten.t|16|0.000|—|—|
|aten.view|24|0.000|—|—|
|aten.mm|16|227.612|55.54|19.74|
|aten._unsafe_view|14|0.000|—|—|
|aten.div.Tensor|4|8.352|—|3.37|
|aten.silu|3|6.694|—|8.29|
|hc_gated_stream_mean|2|16.489|—|60.59|
|aten.sigmoid|3|6.006|—|0.08|
|aten.mul.Tensor|7|33.959|—|47.02|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|7.569|—|58.86|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|6.217|—|54.27|
|linear_attn_chunk_gated_delta_rule|1|87.082|19.62|38.66|
|linear_attn_gated_rmsnorm|1|6.163|—|54.04|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|24.734|—|60.59|
|aten._to_copy|2|4.268|—|5.03|
|aten._softmax|1|2.347|—|11.83|
|aten.topk|1|2.190|—|6.93|
|aten.sum.dim_IntList|2|10.251|—|48.78|
|aten.div_.Tensor|1|2.012|—|0.46|
|init_routing_v2|1|8.255|—|60.62|
|dynamic_quantize_mxfp4|1|9.025|—|62.27|
|grouped_matmul_mxfp4_swiglu_quant|1|87.905|13.15|75.45|
|grouped_matmul_mxfp4|1|51.450|11.23|72.23|
|unpermute_tokens|1|13.112|—|67.80|

</details>

<details><summary>2</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|qwen4_ngram_hash|1|2.023|—|0.91|
|aten.embedding|1|3.409|—|33.07|
|aten.view|29|0.000|—|—|
|aten.t|18|0.000|—|—|
|aten.mm|18|301.908|61.04|19.33|
|aten._unsafe_view|16|0.000|—|—|
|grouped_rmsnorm|5|93.284|—|71.42|
|qwen4_ple_gate|1|11.020|—|65.48|
|qwen4_ple_short_conv|1|7.569|—|58.86|
|aten.add.Tensor|5|45.386|—|62.37|
|aten.div.Tensor|4|8.352|—|3.37|
|aten.silu|3|6.694|—|8.29|
|hc_gated_stream_mean|2|16.489|—|60.59|
|aten.sigmoid|3|6.006|—|0.08|
|aten.mul.Tensor|7|33.959|—|47.02|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|7.569|—|58.86|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|6.217|—|54.27|
|linear_attn_chunk_gated_delta_rule|1|87.082|19.62|38.66|
|linear_attn_gated_rmsnorm|1|6.163|—|54.04|
|aten.unsqueeze|5|0.000|—|—|
|aten._to_copy|2|4.268|—|5.03|
|aten._softmax|1|2.347|—|11.83|
|aten.topk|1|2.190|—|6.93|
|aten.sum.dim_IntList|2|10.251|—|48.78|
|aten.div_.Tensor|1|2.012|—|0.46|
|init_routing_v2|1|8.255|—|60.62|
|dynamic_quantize_mxfp4|1|9.025|—|62.27|
|grouped_matmul_mxfp4_swiglu_quant|1|87.905|13.15|75.45|
|grouped_matmul_mxfp4|1|51.450|11.23|72.23|
|unpermute_tokens|1|13.112|—|67.80|

</details>

<details><summary>4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|37.313|—|71.42|
|aten.t|12|0.000|—|—|
|aten.view|44|0.000|—|—|
|aten.mm|12|128.974|43.89|21.60|
|aten._unsafe_view|12|0.000|—|—|
|aten.div.Tensor|4|8.352|—|3.37|
|aten.silu|3|6.694|—|8.29|
|hc_gated_stream_mean|2|16.489|—|60.59|
|aten.sigmoid|4|10.781|—|20.64|
|aten.mul.Tensor|8|40.122|—|48.10|
|aten.transpose.int|4|0.000|—|—|
|dynamic_quantize_symmetric|4|12.163|—|27.38|
|fp8_linear|4|50.906|54.64|16.44|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|4.775|—|46.49|
|aten.cat|2|4.173|—|3.32|
|qsa_qk_norm_rope|1|5.166|—|49.03|
|reshape_and_cache|1|2.695|—|20.63|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.390|—|13.06|
|qsa_indexer_k_pool_cache|1|2.056|—|2.16|
|qsa_indexer|1|42.187|7.07|59.38|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|94.069|100.00|40.87|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|24.734|—|60.59|
|aten._to_copy|2|4.268|—|5.03|
|aten._softmax|1|2.347|—|11.83|
|aten.topk|1|2.190|—|6.93|
|aten.sum.dim_IntList|2|10.251|—|48.78|
|aten.div_.Tensor|1|2.012|—|0.46|
|init_routing_v2|1|8.255|—|60.62|
|dynamic_quantize_mxfp4|1|9.025|—|62.27|
|grouped_matmul_mxfp4_swiglu_quant|1|87.905|13.15|75.45|
|grouped_matmul_mxfp4|1|51.450|11.23|72.23|
|unpermute_tokens|1|13.112|—|67.80|

</details>

<details><summary>41、42、43</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten._to_copy|9|43.260|—|46.71|
|aten.pow.Tensor_Scalar|3|22.652|—|58.81|
|aten.mean.dim|4|19.799|—|47.68|
|aten.add_.Scalar|2|4.003|—|0.05|
|aten.rsqrt|3|6.008|—|0.11|
|aten.mul.Tensor|15|95.768|—|54.94|
|aten.cat|3|8.949|—|26.36|
|aten.t|19|0.000|—|—|
|aten.view|47|0.000|—|—|
|aten.mm|19|264.436|55.60|20.38|
|aten._unsafe_view|19|0.000|—|—|
|aten.repeat|1|5.469|—|50.75|
|grouped_rmsnorm|2|37.313|—|71.42|
|aten.div.Tensor|5|10.526|—|4.00|
|aten.silu|4|8.867|—|7.82|
|hc_gated_stream_mean|2|16.489|—|60.59|
|aten.sigmoid|5|18.332|—|36.36|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|4.775|—|46.49|
|qsa_qk_norm_rope|1|5.166|—|49.03|
|reshape_and_cache|1|2.695|—|20.63|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.390|—|13.06|
|qsa_indexer|1|42.187|14.15|59.38|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|94.069|100.00|40.87|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|5|28.758|—|52.18|
|aten._softmax|1|2.347|—|11.83|
|aten.topk|1|2.190|—|6.93|
|aten.sum.dim_IntList|2|10.251|—|48.78|
|aten.div_.Tensor|1|2.012|—|0.46|
|init_routing_v2|1|8.255|—|60.62|
|grouped_matmul_swiglu|1|317.114|14.60|78.74|
|grouped_matmul|1|164.526|14.07|77.57|
|unpermute_tokens|1|13.112|—|67.80|

</details>
