# H20-NVFP4-P1

[结果](../README.md) · [逐次调用、shape 和 dtype](H20-NVFP4-P1.zip)

满载窗口 2，平均 TTFT 1.86303 秒。展示代表性满块，单步 BS 2，每路 4096 tokens，已有上下文 8192。

事件按调用时长累加。量化组的时长和利用率按流量模型折算，shape 与 dtype 保留底图。DDR 链路和额外写缓存预算在回放中另计。— 表示无可用计数。

## 每四层耗时（ms）

|循环|层|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---|---|---|---|---|
|1|1–4|11.3535|15.5321|11.3535|12.1682|50.4074|
|2|5–8|11.3535|11.3535|11.3535|12.1682|46.2288|
|3|9–12|11.3535|11.3535|11.3535|12.1682|46.2288|
|4|13–16|11.3535|11.3535|11.3535|12.1682|46.2288|
|5|17–20|11.3535|11.3535|11.3535|12.1682|46.2288|
|6|21–24|11.3535|11.3535|11.3535|12.1682|46.2288|
|7|25–28|11.3535|11.3535|11.3535|12.1682|46.2288|
|8|29–32|11.3535|11.3535|11.3535|12.1682|46.2288|
|9|33–36|11.3535|11.3535|11.3535|12.1682|46.2288|
|10|37–40|11.3535|11.3535|11.3535|12.1682|46.2288|

## Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.mm|645|257027.576|77.81|6.13|
|grouped_matmul_fp8_swiglu|40|46898.989|79.20|15.77|
|linear_attn_chunk_gated_delta_rule|30|27456.917|69.76|51.60|
|grouped_matmul_fp8|40|23416.039|79.32|24.46|
|qsa_sparse_attention|10|22504.577|82.59|2.15|
|grouped_rmsnorm|84|21307.722|—|79.37|
|aten.mul.Tensor|290|13274.528|—|76.50|
|aten.add.Tensor|124|11824.361|—|78.32|
|dynamic_quantize_symmetric|80|9127.112|—|55.20|
|hc_gated_stream_mean|81|7806.119|—|78.34|
|unpermute_tokens|40|6797.440|—|79.06|
|aten.sum.dim_IntList|80|3938.560|—|76.75|
|init_routing_v2|40|3861.427|—|78.34|
|linear_attn_causal_conv|30|2577.197|—|78.14|
|linear_attn_fused_gdn_gating|30|1972.014|—|77.57|

## 各层算子

<details><summary>层外事件</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.embedding|1|22.992|—|73.04|
|aten.unsqueeze|1|0.000|—|—|
|aten.expand|2|0.000|—|—|
|aten.slice.Tensor|1|0.000|—|—|
|aten.arange.start|1|2.020|—|0.81|
|aten.detach|1|0.000|—|—|
|aten.add.Tensor|2|4.082|—|1.61|
|aten.select.int|1|0.000|—|—|
|aten.view|6|0.000|—|—|
|aten.index_select|3|7.357|—|14.75|
|aten.repeat|1|54.429|—|77.06|
|grouped_rmsnorm|1|253.663|—|79.37|
|aten.t|3|0.000|—|—|
|aten.mm|3|913.564|52.33|35.67|
|aten._unsafe_view|3|0.000|—|—|
|aten.div.Tensor|1|4.621|—|45.38|
|aten.silu|1|4.621|—|45.38|
|hc_gated_stream_mean|1|96.372|—|78.34|

</details>

<details><summary>1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|507.327|—|79.37|
|aten.t|16|0.000|—|—|
|aten.view|24|0.000|—|—|
|aten.mm|16|6507.702|77.93|5.95|
|aten._unsafe_view|14|0.000|—|—|
|aten.div.Tensor|4|13.325|—|31.97|
|aten.silu|3|16.486|—|50.88|
|hc_gated_stream_mean|2|192.744|—|78.34|
|aten.sigmoid|3|6.092|—|1.21|
|aten.mul.Tensor|7|315.635|—|76.45|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|85.907|—|78.14|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|65.734|—|77.57|
|linear_attn_chunk_gated_delta_rule|1|915.231|69.76|51.60|
|linear_attn_gated_rmsnorm|1|64.915|—|77.54|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|289.116|—|78.34|
|aten._to_copy|2|8.055|—|40.27|
|aten._softmax|1|7.243|—|57.91|
|aten.topk|1|4.867|—|47.13|
|aten.sum.dim_IntList|2|98.464|—|76.75|
|aten.div_.Tensor|1|2.174|—|6.41|
|init_routing_v2|1|96.536|—|78.34|
|dynamic_quantize_symmetric|2|228.178|—|55.20|
|grouped_matmul_fp8_swiglu|1|1172.475|79.20|15.77|
|grouped_matmul_fp8|1|585.401|79.32|24.46|
|unpermute_tokens|1|169.936|—|79.06|

</details>

<details><summary>2</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|qwen4_ngram_hash|1|2.348|—|11.86|
|aten.embedding|1|23.299|—|73.13|
|aten.view|29|0.000|—|—|
|aten.t|18|0.000|—|—|
|aten.mm|18|9419.707|78.49|4.84|
|aten._unsafe_view|16|0.000|—|—|
|grouped_rmsnorm|5|1268.317|—|79.37|
|qwen4_ple_gate|1|138.315|—|78.84|
|qwen4_ple_short_conv|1|85.907|—|78.14|
|aten.add.Tensor|5|544.774|—|78.53|
|aten.div.Tensor|4|13.325|—|31.97|
|aten.silu|3|16.486|—|50.88|
|hc_gated_stream_mean|2|192.744|—|78.34|
|aten.sigmoid|3|6.092|—|1.21|
|aten.mul.Tensor|7|315.635|—|76.45|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|85.907|—|78.14|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|65.734|—|77.57|
|linear_attn_chunk_gated_delta_rule|1|915.231|69.76|51.60|
|linear_attn_gated_rmsnorm|1|64.915|—|77.54|
|aten.unsqueeze|5|0.000|—|—|
|aten._to_copy|2|8.055|—|40.27|
|aten._softmax|1|7.243|—|57.91|
|aten.topk|1|4.867|—|47.13|
|aten.sum.dim_IntList|2|98.464|—|76.75|
|aten.div_.Tensor|1|2.174|—|6.41|
|init_routing_v2|1|96.536|—|78.34|
|dynamic_quantize_symmetric|2|228.178|—|55.20|
|grouped_matmul_fp8_swiglu|1|1172.475|79.20|15.77|
|grouped_matmul_fp8|1|585.401|79.32|24.46|
|unpermute_tokens|1|169.936|—|79.06|

</details>

<details><summary>4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|507.327|—|79.37|
|aten.t|16|0.000|—|—|
|aten.view|40|0.000|—|—|
|aten.mm|16|5797.095|77.72|6.46|
|aten._unsafe_view|16|0.000|—|—|
|aten.div.Tensor|4|13.325|—|31.97|
|aten.silu|3|16.486|—|50.88|
|hc_gated_stream_mean|2|192.744|—|78.34|
|aten.sigmoid|4|50.035|—|67.21|
|aten.mul.Tensor|8|380.549|—|76.64|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|43.943|—|76.36|
|aten.cat|2|6.621|—|31.67|
|qsa_qk_norm_rope|1|49.842|—|76.79|
|reshape_and_cache|1|12.506|—|67.21|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|7.898|—|59.74|
|qsa_indexer_k_pool_cache|1|2.840|—|23.66|
|qsa_indexer|1|174.120|100.00|38.05|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|2250.458|82.59|2.15|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|289.116|—|78.34|
|aten._to_copy|2|8.055|—|40.27|
|aten._softmax|1|7.243|—|57.91|
|aten.topk|1|4.867|—|47.13|
|aten.sum.dim_IntList|2|98.464|—|76.75|
|aten.div_.Tensor|1|2.174|—|6.41|
|init_routing_v2|1|96.536|—|78.34|
|dynamic_quantize_symmetric|2|228.178|—|55.20|
|grouped_matmul_fp8_swiglu|1|1172.475|79.20|15.77|
|grouped_matmul_fp8|1|585.401|79.32|24.46|
|unpermute_tokens|1|169.936|—|79.06|

</details>
