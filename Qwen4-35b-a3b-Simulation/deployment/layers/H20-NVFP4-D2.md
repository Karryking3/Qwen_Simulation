# H20-NVFP4-D2

[结果](../README.md) · [逐次调用、shape 和 dtype](H20-NVFP4-D2.zip)

总并发 55，每副本 55，平均 TPOT 15.7657 ms。展示中间步，上下文 131584。

事件按调用时长累加。量化组的时长和利用率按流量模型折算，shape 与 dtype 保留底图。DDR 链路和额外写缓存预算在回放中另计。— 表示无可用计数。

## 每四层耗时（ms）

|循环|层|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---|---|---|---|---|
|1|1–4|0.7241|0.8636|0.7241|1.2913|3.6031|
|2|5–8|0.7241|0.7241|0.7241|1.2913|3.4636|
|3|9–12|0.7241|0.7241|0.7241|1.2913|3.4636|
|4|13–16|0.7241|0.7241|0.7241|1.2913|3.4636|
|5|17–20|0.7241|0.7241|0.7241|1.2913|3.4636|
|6|21–24|0.7241|0.7241|0.7241|1.2913|3.4636|
|7|25–28|0.7241|0.7241|0.7241|1.2913|3.4636|
|8|29–32|0.7241|0.7241|0.7241|1.2913|3.4636|
|9|33–36|0.7241|0.7241|0.7241|1.2913|3.4636|
|10|37–40|0.7241|0.7241|0.7241|1.2913|3.4636|

## Top 15

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.mm|705|14244.844|59.61|17.39|
|grouped_matmul_fp8_swiglu|43|7516.041|14.27|77.71|
|qsa_sparse_attention|13|6853.304|85.46|3.15|
|grouped_matmul_fp8|43|3959.356|13.54|75.66|
|linear_attn_chunk_gated_delta_rule|30|2164.836|27.65|20.74|
|qsa_indexer|13|1550.336|41.99|63.89|
|aten.mul.Tensor|338|1097.152|—|30.71|
|grouped_rmsnorm|90|788.717|—|61.74|
|aten.add.Tensor|139|611.766|—|43.65|
|dynamic_quantize_symmetric|86|430.877|—|33.76|
|hc_gated_stream_mean|87|394.493|—|44.71|
|aten.div.Tensor|176|358.431|—|1.44|
|aten.sigmoid|145|311.508|—|5.52|
|aten.sum.dim_IntList|86|281.086|—|31.05|
|unpermute_tokens|43|279.930|—|55.42|

## 各层算子

<details><summary>层外事件</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten.embedding|4|10.255|—|17.59|
|aten.unsqueeze|2|0.000|—|—|
|aten.expand|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.02|
|aten.detach|2|0.000|—|—|
|aten.add.Tensor|2|4.002|—|0.04|
|aten.select.int|19|0.000|—|—|
|aten.view|17|0.000|—|—|
|aten.index_select|6|13.023|—|6.28|
|aten.repeat|1|3.408|—|33.05|
|grouped_rmsnorm|1|8.764|—|61.74|
|aten.t|6|0.000|—|—|
|aten.mm|6|3352.941|79.28|31.89|
|aten._unsafe_view|2|0.000|—|—|
|aten.div.Tensor|1|2.070|—|2.72|
|aten.silu|1|2.070|—|2.72|
|hc_gated_stream_mean|1|4.534|—|44.71|
|aten._to_copy|7|14.057|—|0.33|
|aten.argmax|5|69.753|—|68.53|
|aten.cat|3|6.072|—|0.94|
|aten.empty.memory_format|1|2.001|—|0.02|
|aten.copy_|8|16.036|—|0.18|
|aten.mul.Tensor|3|6.133|—|1.73|
|aten.cos|1|2.053|—|2.06|
|aten.sin|1|2.053|—|2.06|
|shift_and_update_input_ids|3|6.005|—|0.06|

</details>

<details><summary>1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|17.527|—|61.74|
|aten.t|16|0.000|—|—|
|aten.view|24|0.000|—|—|
|aten.mm|16|252.740|53.89|12.93|
|aten._unsafe_view|14|0.000|—|—|
|aten.div.Tensor|4|8.143|—|1.40|
|aten.silu|3|6.282|—|3.59|
|hc_gated_stream_mean|2|9.069|—|44.71|
|aten.sigmoid|3|6.002|—|0.03|
|aten.mul.Tensor|7|22.101|—|29.32|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|4.273|—|42.56|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|3.712|—|36.89|
|linear_attn_chunk_gated_delta_rule|1|72.161|27.65|20.74|
|linear_attn_gated_rmsnorm|1|3.690|—|36.64|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|13.603|—|44.71|
|aten._to_copy|2|4.109|—|2.12|
|aten._softmax|1|2.141|—|5.26|
|aten.topk|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|init_routing_v2|1|4.539|—|44.75|
|dynamic_quantize_symmetric|2|10.020|—|33.76|
|grouped_matmul_fp8_swiglu|1|174.792|14.27|77.71|
|grouped_matmul_fp8|1|92.078|13.54|75.66|
|unpermute_tokens|1|6.510|—|55.42|

</details>

<details><summary>2</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|qwen4_ngram_hash|1|2.009|—|0.38|
|aten.embedding|1|2.572|—|17.79|
|aten.view|29|0.000|—|—|
|aten.t|18|0.000|—|—|
|aten.mm|18|340.674|58.28|13.14|
|aten._unsafe_view|16|0.000|—|—|
|grouped_rmsnorm|5|43.818|—|61.74|
|qwen4_ple_gate|1|5.661|—|51.74|
|qwen4_ple_short_conv|1|4.273|—|42.56|
|aten.add.Tensor|5|24.362|—|47.16|
|aten.div.Tensor|4|8.143|—|1.40|
|aten.silu|3|6.282|—|3.59|
|hc_gated_stream_mean|2|9.069|—|44.71|
|aten.sigmoid|3|6.002|—|0.03|
|aten.mul.Tensor|7|22.101|—|29.32|
|aten.transpose.int|2|0.000|—|—|
|linear_attn_causal_conv|1|4.273|—|42.56|
|aten.split_with_sizes|1|0.000|—|—|
|linear_attn_fused_gdn_gating|1|3.712|—|36.89|
|linear_attn_chunk_gated_delta_rule|1|72.161|27.65|20.74|
|linear_attn_gated_rmsnorm|1|3.690|—|36.64|
|aten.unsqueeze|5|0.000|—|—|
|aten._to_copy|2|4.109|—|2.12|
|aten._softmax|1|2.141|—|5.26|
|aten.topk|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|init_routing_v2|1|4.539|—|44.75|
|dynamic_quantize_symmetric|2|10.020|—|33.76|
|grouped_matmul_fp8_swiglu|1|174.792|14.27|77.71|
|grouped_matmul_fp8|1|92.078|13.54|75.66|
|unpermute_tokens|1|6.510|—|55.42|

</details>

<details><summary>4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|grouped_rmsnorm|2|17.527|—|61.74|
|aten.t|16|0.000|—|—|
|aten.view|40|0.000|—|—|
|aten.mm|16|233.576|51.80|12.78|
|aten._unsafe_view|16|0.000|—|—|
|aten.div.Tensor|4|8.143|—|1.40|
|aten.silu|3|6.282|—|3.59|
|hc_gated_stream_mean|2|9.069|—|44.71|
|aten.sigmoid|4|9.129|—|9.89|
|aten.mul.Tensor|8|25.790|—|30.37|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|3.126|—|28.82|
|aten.cat|2|4.070|—|1.38|
|qsa_qk_norm_rope|1|3.285|—|31.30|
|reshape_and_cache|1|2.282|—|9.89|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.158|—|5.87|
|qsa_indexer_k_pool_cache|1|2.023|—|0.89|
|qsa_indexer|1|119.257|41.99|63.89|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|527.177|85.46|3.15|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|3|13.603|—|44.71|
|aten._to_copy|2|4.109|—|2.12|
|aten._softmax|1|2.141|—|5.26|
|aten.topk|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|init_routing_v2|1|4.539|—|44.75|
|dynamic_quantize_symmetric|2|10.020|—|33.76|
|grouped_matmul_fp8_swiglu|1|174.792|14.27|77.71|
|grouped_matmul_fp8|1|92.078|13.54|75.66|
|unpermute_tokens|1|6.510|—|55.42|

</details>

<details><summary>41、42、43</summary>

|算子|次数|累计 µs|MFU %|MBU %|
|---|---|---|---|---|
|aten._to_copy|9|28.262|—|29.05|
|aten.pow.Tensor_Scalar|3|12.758|—|42.38|
|aten.mean.dim|4|12.789|—|29.96|
|aten.add_.Scalar|2|4.001|—|0.02|
|aten.rsqrt|3|6.003|—|0.04|
|aten.mul.Tensor|15|56.701|—|37.67|
|aten.cat|3|7.197|—|13.30|
|aten.t|19|0.000|—|—|
|aten.view|47|0.000|—|—|
|aten.mm|19|295.337|53.64|13.10|
|aten._unsafe_view|19|0.000|—|—|
|aten.repeat|1|3.408|—|33.05|
|grouped_rmsnorm|2|17.527|—|61.74|
|aten.div.Tensor|5|10.213|—|1.67|
|aten.silu|4|8.352|—|3.37|
|hc_gated_stream_mean|2|9.069|—|44.71|
|aten.sigmoid|5|13.382|—|20.22|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone|1|3.126|—|28.82|
|qsa_qk_norm_rope|1|3.285|—|31.30|
|reshape_and_cache|1|2.282|—|9.89|
|aten.slice.Tensor|2|0.000|—|—|
|qsa_indexer_q_norm_rope|1|2.158|—|5.87|
|qsa_indexer|1|119.257|41.99|63.89|
|aten.select.int|2|0.000|—|—|
|qsa_sparse_attention|1|527.177|85.46|3.15|
|aten.unsqueeze|5|0.000|—|—|
|aten.add.Tensor|5|17.626|—|34.61|
|aten._softmax|1|2.141|—|5.26|
|aten.topk|1|2.077|—|2.97|
|aten.sum.dim_IntList|2|6.537|—|31.05|
|aten.div_.Tensor|1|2.005|—|0.19|
|init_routing_v2|1|4.539|—|44.75|
|dynamic_quantize_symmetric|2|10.020|—|33.76|
|grouped_matmul_fp8_swiglu|1|174.792|14.27|77.71|
|grouped_matmul_fp8|1|92.078|13.54|75.66|
|unpermute_tokens|1|6.510|—|55.42|

</details>
