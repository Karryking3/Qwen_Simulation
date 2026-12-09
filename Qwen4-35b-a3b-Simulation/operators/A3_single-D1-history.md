
# A3_single-D1 分层耗时


MTP3 · A3_single · 每副本 BS 61 · 1 个采样步 · 平均时延 19.985 ms


[索引](README.md) · [逐次调用与完整 shape](A3_single-D1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.9836|1.1708|0.9836|1.2148|4.3529|
|2|5–8|0.9836|0.9836|0.9836|1.2148|4.1657|
|3|9–12|0.9836|0.9836|0.9836|1.2148|4.1657|
|4|13–16|0.9836|0.9836|0.9836|1.2148|4.1657|
|5|17–20|0.9836|0.9836|0.9836|1.2148|4.1657|
|6|21–24|0.9836|0.9836|0.9836|1.2148|4.1657|
|7|25–28|0.9836|0.9836|0.9836|1.2148|4.1657|
|8|29–32|0.9836|0.9836|0.9836|1.2148|4.1657|
|9|33–36|0.9836|0.9836|0.9836|1.2148|4.1657|
|10|37–40|0.9836|0.9836|0.9836|1.2148|4.1657|

未标层事件（含输入输出） 4.4525 ms，附加层 7.8143 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 10.639801 | 19.6628% | 4.0931% | 58.8722% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 5.706896 | 10.5466% | 3.8155% | 57.8973% |
| tensor_cast.qsa_sparse_attention.default | 13 | 3.272301 | 6.0473% | 18.6759% | 58.8082% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 3.095163 | 5.7200% | 2.2423% | 59.7092% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 3.074278 | 5.6814% | 14.4796% | 33.6524% |
| aten.mm.default | 3 | 2.992639 | 5.5305% | 17.5747% | 59.6993% |
| tensor_cast.grouped_rmsnorm.default | 90 | 2.226581 | 4.1148% | — | 55.1495% |
| tensor_cast.grouped_matmul.default | 3 | 1.569284 | 2.9001% | 2.2113% | 59.4265% |
| aten.mm.default | 34 | 1.411794 | 2.6091% | 55.7143% | 52.7752% |
| aten.add.Tensor | 88 | 1.175868 | 2.1731% | — | 51.0194% |
| aten.mm.default | 90 | 1.159144 | 2.1421% | 22.4530% | 36.7069% |
| aten.mm.default | 90 | 1.159144 | 2.1421% | 22.4530% | 36.7069% |
| aten.mm.default | 46 | 1.091815 | 2.0177% | 48.7347% | 47.3605% |
| aten.mm.default | 1 | 1.08436 | 2.0039% | 64.6707% | 59.7233% |
| tensor_cast.hc_gated_stream_mean.default | 87 | 0.915379 | 1.6917% | — | 48.5949% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|15.582|—|29.20|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.002|—|0.06|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.007|—|0.11|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|15.439|—|13.37|
|aten.repeat.default|1|6.734|—|42.18|
|tensor_cast.grouped_rmsnorm.default|1|24.740|—|55.15|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|4102.758|30.05|59.56|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.237|—|6.35|
|aten.silu.default|1|2.237|—|6.35|
|tensor_cast.hc_gated_stream_mean.default|1|10.522|—|48.59|
|aten._to_copy.default|7|14.192|—|0.81|
|aten.argmax.default|5|210.912|—|57.16|
|aten.cat.default|3|6.240|—|2.31|
|aten.empty.memory_format|1|2.002|—|0.06|
|aten.copy_.default|8|16.122|—|0.45|
|aten.mul.Tensor|3|6.447|—|4.16|
|aten.cos.default|1|2.178|—|4.89|
|aten.sin.default|1|2.178|—|4.89|
|tensor_cast.shift_and_update_input_ids.default|3|6.015|—|0.15|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|49.480|—|55.15|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|207.906|30.38|36.91|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.481|—|3.40|
|aten.silu.default|3|6.947|—|8.18|
|tensor_cast.hc_gated_stream_mean.default|2|21.043|—|48.59|
|aten.sigmoid.default|3|6.008|—|0.08|
|aten.mul.Tensor|7|41.237|—|39.63|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|9.637|—|47.55|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|7.755|—|44.53|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|102.476|14.48|33.65|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|7.681|—|44.38|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|31.565|—|48.59|
|aten._to_copy.default|2|4.366|—|5.03|
|aten._softmax.default|1|2.473|—|11.48|
|aten.topk.default|1|2.259|—|6.88|
|aten.sum.dim_IntList|2|12.530|—|40.85|
|aten.div_.Tensor|1|2.016|—|0.47|
|tensor_cast.init_routing_v2.default|1|10.536|—|48.61|
|tensor_cast.dynamic_quantize_symmetric.default|2|23.409|—|36.44|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|265.995|4.09|58.87|
|tensor_cast.grouped_matmul_quant_int4.default|1|142.672|3.82|57.90|
|tensor_cast.unpermute_tokens.default|1|17.164|—|53.01|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.032|—|0.94|
|aten.embedding.default|1|3.923|—|29.41|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|264.271|34.85|39.57|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|123.699|—|55.15|
|tensor_cast.qwen4_ple_gate.default|1|14.309|—|51.61|
|tensor_cast.qwen4_ple_short_conv.default|1|9.637|—|47.55|
|aten.add.Tensor|5|58.289|—|49.71|
|aten.div.Tensor|4|8.481|—|3.40|
|aten.silu.default|3|6.947|—|8.18|
|tensor_cast.hc_gated_stream_mean.default|2|21.043|—|48.59|
|aten.sigmoid.default|3|6.008|—|0.08|
|aten.mul.Tensor|7|41.237|—|39.63|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|9.637|—|47.55|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|7.755|—|44.53|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|102.476|14.48|33.65|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|7.681|—|44.38|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.366|—|5.03|
|aten._softmax.default|1|2.473|—|11.48|
|aten.topk.default|1|2.259|—|6.88|
|aten.sum.dim_IntList|2|12.530|—|40.85|
|aten.div_.Tensor|1|2.016|—|0.47|
|tensor_cast.init_routing_v2.default|1|10.536|—|48.61|
|tensor_cast.dynamic_quantize_symmetric.default|2|23.409|—|36.44|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|265.995|4.09|58.87|
|tensor_cast.grouped_matmul_quant_int4.default|1|142.672|3.82|57.90|
|tensor_cast.unpermute_tokens.default|1|17.164|—|53.01|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|49.480|—|55.15|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|130.476|21.68|32.41|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.481|—|3.40|
|aten.silu.default|3|6.947|—|8.18|
|tensor_cast.hc_gated_stream_mean.default|2|21.043|—|48.59|
|aten.sigmoid.default|4|11.796|—|19.31|
|aten.mul.Tensor|8|48.918|—|40.38|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|37.090|—|32.19|
|tensor_cast.static_quant_linear.default|4|45.574|28.74|33.67|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|5.787|—|39.27|
|aten.cat.default|2|4.237|—|3.35|
|tensor_cast.qsa_qk_norm_rope.default|1|6.321|—|41.02|
|tensor_cast.reshape_and_cache.default|1|2.949|—|19.30|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.533|—|12.62|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.076|—|2.19|
|tensor_cast.qsa_indexer.default|1|87.812|1.60|56.58|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|251.715|18.68|58.81|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|31.565|—|48.59|
|aten._to_copy.default|2|4.366|—|5.03|
|aten._softmax.default|1|2.473|—|11.48|
|aten.topk.default|1|2.259|—|6.88|
|aten.sum.dim_IntList|2|12.530|—|40.85|
|aten.div_.Tensor|1|2.016|—|0.47|
|tensor_cast.init_routing_v2.default|1|10.536|—|48.61|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|265.995|4.09|58.87|
|tensor_cast.grouped_matmul_quant_int4.default|1|142.672|3.82|57.90|
|tensor_cast.unpermute_tokens.default|1|17.164|—|53.01|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|52.499|—|39.43|
|aten.pow.Tensor_Scalar|3|28.724|—|47.47|
|aten.mean.dim|4|24.102|—|40.08|
|aten.add_.Scalar|2|4.004|—|0.06|
|aten.rsqrt.default|3|6.011|—|0.11|
|aten.mul.Tensor|15|119.773|—|44.97|
|aten.cat.default|3|10.024|—|24.09|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|246.560|29.80|36.88|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|6.734|—|42.18|
|tensor_cast.grouped_rmsnorm.default|2|49.480|—|55.15|
|aten.div.Tensor|5|10.718|—|4.02|
|aten.silu.default|4|9.184|—|7.73|
|tensor_cast.hc_gated_stream_mean.default|2|21.043|—|48.59|
|aten.sigmoid.default|5|21.370|—|31.92|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|5.787|—|39.27|
|tensor_cast.qsa_qk_norm_rope.default|1|6.321|—|41.02|
|tensor_cast.reshape_and_cache.default|1|2.949|—|19.30|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.533|—|12.62|
|tensor_cast.qsa_indexer.default|1|87.812|3.40|56.58|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|251.715|18.68|58.81|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|35.634|—|43.16|
|aten._softmax.default|1|2.473|—|11.48|
|aten.topk.default|1|2.259|—|6.88|
|aten.sum.dim_IntList|2|12.530|—|40.85|
|aten.div_.Tensor|1|2.016|—|0.47|
|tensor_cast.init_routing_v2.default|1|10.536|—|48.61|
|tensor_cast.grouped_matmul_swiglu.default|1|1031.721|2.24|59.71|
|tensor_cast.grouped_matmul.default|1|523.095|2.21|59.43|
|tensor_cast.unpermute_tokens.default|1|17.164|—|53.01|

</details>
