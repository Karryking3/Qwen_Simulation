
# A5_950DT_C8-D1 分层耗时


MTP3 · TP1 · 每副本 BS 121 · 展示中间步 · 平均 TPOT 11.242 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT_C8-D1.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../kv_review.md)。表中为中间步，时延来自三点回放。C4/C8 按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.5970|0.7443|0.5970|0.6331|2.5714|
|2|5–8|0.5970|0.5970|0.5970|0.6331|2.4241|
|3|9–12|0.5970|0.5970|0.5970|0.6331|2.4241|
|4|13–16|0.5970|0.5970|0.5970|0.6331|2.4241|
|5|17–20|0.5970|0.5970|0.5970|0.6331|2.4241|
|6|21–24|0.5970|0.5970|0.5970|0.6331|2.4241|
|7|25–28|0.5970|0.5970|0.5970|0.6331|2.4241|
|8|29–32|0.5970|0.5970|0.5970|0.6331|2.4241|
|9|33–36|0.5970|0.5970|0.5970|0.6331|2.4241|
|10|37–40|0.5970|0.5970|0.5970|0.6331|2.4241|

未标层事件（含输入输出） 2.5049 ms，附加层 3.5331 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.502359 | 11.5111% | 10.7213% | 75.4317% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.365561 | 7.7748% | 17.3367% | 34.3449% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 2.013524 | 6.6178% | 9.3244% | 72.0537% |
| aten.mm.default | 34 | 1.590195 | 5.2264% | 80.3785% | 21.1313% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.397471 | 4.5930% | — | 69.6957% |
| aten.mm.default | 1 | 1.271166 | 4.1779% | 89.6460% | 22.5282% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.234209 | 4.0564% | 80.4636% | 63.8050% |
| aten.mm.default | 46 | 1.19072 | 3.9135% | 72.6156% | 19.9611% |
| aten.mm.default | 3 | 0.964625 | 3.1704% | 88.6005% | 76.2086% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.947431 | 3.1139% | 11.9038% | 78.7334% |
| aten.mm.default | 90 | 0.919917 | 3.0235% | 45.9743% | 27.5215% |
| aten.mm.default | 90 | 0.919917 | 3.0235% | 45.9743% | 27.5215% |
| aten.mm.default | 30 | 0.776557 | 2.5523% | 72.6156% | 19.9611% |
| aten.add.Tensor | 88 | 0.771003 | 2.5340% | — | 61.7381% |
| aten.mm.default | 92 | 0.70018 | 2.3013% | 30.8723% | 13.6688% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|12.512|—|28.85|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.04|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.004|—|0.09|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|14.047|—|11.66|
|aten.repeat.default|1|4.817|—|46.79|
|tensor_cast.grouped_rmsnorm.default|1|15.527|—|69.70|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|2256.234|88.80|45.52|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.141|—|5.26|
|aten.silu.default|1|2.141|—|5.26|
|tensor_cast.hc_gated_stream_mean.default|1|7.071|—|57.37|
|aten._to_copy.default|7|14.114|—|0.65|
|aten.argmax.default|5|129.559|—|73.83|
|aten.cat.default|3|6.143|—|1.86|
|aten.empty.memory_format|1|2.001|—|0.04|
|aten.copy_.default|8|16.073|—|0.36|
|aten.mul.Tensor|3|6.266|—|3.39|
|aten.cos.default|1|2.106|—|4.01|
|aten.sin.default|1|2.106|—|4.01|
|tensor_cast.shift_and_update_input_ids.default|3|6.009|—|0.12|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|31.055|—|69.70|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|199.894|51.35|20.21|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.286|—|2.76|
|aten.silu.default|3|6.563|—|6.87|
|tensor_cast.hc_gated_stream_mean.default|2|14.142|—|57.37|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|30.208|—|42.92|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.526|—|55.48|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.425|—|50.51|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|78.852|17.34|34.34|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.381|—|50.26|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|21.213|—|57.37|
|aten._to_copy.default|2|4.218|—|4.13|
|aten._softmax.default|1|2.282|—|9.88|
|aten.topk.default|1|2.154|—|5.72|
|aten.sum.dim_IntList|2|9.076|—|44.74|
|aten.div_.Tensor|1|2.009|—|0.37|
|tensor_cast.init_routing_v2.default|1|7.080|—|57.40|
|tensor_cast.dynamic_quantize_mxfp4.default|1|7.705|—|59.23|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.559|10.72|75.43|
|tensor_cast.grouped_matmul_mxfp4.default|1|50.338|9.32|72.05|
|tensor_cast.unpermute_tokens.default|1|11.024|—|65.49|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.019|—|0.74|
|aten.embedding.default|1|3.145|—|29.12|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|262.107|57.09|20.26|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|77.637|—|69.70|
|tensor_cast.qwen4_ple_gate.default|1|9.325|—|62.84|
|tensor_cast.qwen4_ple_short_conv.default|1|6.526|—|55.48|
|aten.add.Tensor|5|38.736|—|59.35|
|aten.div.Tensor|4|8.286|—|2.76|
|aten.silu.default|3|6.563|—|6.87|
|tensor_cast.hc_gated_stream_mean.default|2|14.142|—|57.37|
|aten.sigmoid.default|3|6.005|—|0.07|
|aten.mul.Tensor|7|30.208|—|42.92|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|6.526|—|55.48|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|5.425|—|50.51|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|78.852|17.34|34.34|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|5.381|—|50.26|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.218|—|4.13|
|aten._softmax.default|1|2.282|—|9.88|
|aten.topk.default|1|2.154|—|5.72|
|aten.sum.dim_IntList|2|9.076|—|44.74|
|aten.div_.Tensor|1|2.009|—|0.37|
|tensor_cast.init_routing_v2.default|1|7.080|—|57.40|
|tensor_cast.dynamic_quantize_mxfp4.default|1|7.705|—|59.23|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.559|10.72|75.43|
|tensor_cast.grouped_matmul_mxfp4.default|1|50.338|9.32|72.05|
|tensor_cast.unpermute_tokens.default|1|11.024|—|65.49|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|31.055|—|69.70|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|116.020|39.62|21.01|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.286|—|2.76|
|aten.silu.default|3|6.563|—|6.87|
|tensor_cast.hc_gated_stream_mean.default|2|14.142|—|57.37|
|aten.sigmoid.default|4|10.259|—|17.61|
|aten.mul.Tensor|8|35.589|—|44.03|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|11.381|—|23.76|
|tensor_cast.fp8_linear.default|4|45.098|50.09|16.99|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.254|—|42.39|
|aten.cat.default|2|4.141|—|2.72|
|tensor_cast.qsa_qk_norm_rope.default|1|4.571|—|45.00|
|tensor_cast.reshape_and_cache.default|1|2.565|—|17.61|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.317|—|10.95|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.045|—|1.76|
|tensor_cast.qsa_indexer.default|1|35.198|6.88|57.79|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|94.939|80.46|63.81|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|21.213|—|57.37|
|aten._to_copy.default|2|4.218|—|4.13|
|aten._softmax.default|1|2.282|—|9.88|
|aten.topk.default|1|2.154|—|5.72|
|aten.sum.dim_IntList|2|9.076|—|44.74|
|aten.div_.Tensor|1|2.009|—|0.37|
|tensor_cast.init_routing_v2.default|1|7.080|—|57.40|
|tensor_cast.dynamic_quantize_mxfp4.default|1|7.705|—|59.23|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.559|10.72|75.43|
|tensor_cast.grouped_matmul_mxfp4.default|1|50.338|9.32|72.05|
|tensor_cast.unpermute_tokens.default|1|11.024|—|65.49|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|38.516|—|42.61|
|aten.pow.Tensor_Scalar|3|19.523|—|55.41|
|aten.mean.dim|4|17.582|—|43.60|
|aten.add_.Scalar|2|4.002|—|0.04|
|aten.rsqrt.default|3|6.007|—|0.09|
|aten.mul.Tensor|15|83.411|—|51.23|
|aten.cat.default|3|8.395|—|22.82|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|232.603|51.33|20.77|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|4.817|—|46.79|
|tensor_cast.grouped_rmsnorm.default|2|31.055|—|69.70|
|aten.div.Tensor|5|10.427|—|3.28|
|aten.silu.default|4|8.704|—|6.47|
|tensor_cast.hc_gated_stream_mean.default|2|14.142|—|57.37|
|aten.sigmoid.default|5|16.766|—|32.29|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|4.254|—|42.39|
|tensor_cast.qsa_qk_norm_rope.default|1|4.571|—|45.00|
|tensor_cast.reshape_and_cache.default|1|2.565|—|17.61|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.317|—|10.95|
|tensor_cast.qsa_indexer.default|1|35.198|13.77|57.79|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|94.939|80.46|63.81|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|25.236|—|48.30|
|aten._softmax.default|1|2.282|—|9.88|
|aten.topk.default|1|2.154|—|5.72|
|aten.sum.dim_IntList|2|9.076|—|44.74|
|aten.div_.Tensor|1|2.009|—|0.37|
|tensor_cast.init_routing_v2.default|1|7.080|—|57.40|
|tensor_cast.grouped_matmul_swiglu.default|1|315.810|11.90|78.73|
|tensor_cast.grouped_matmul.default|1|163.222|11.52|77.55|
|tensor_cast.unpermute_tokens.default|1|11.024|—|65.49|

</details>
