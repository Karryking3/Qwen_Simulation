
# A3_dual_C8-D2 分层耗时


MTP3 · DP2+EP2 · 每副本 BS 15 · 展示中间步 · 平均 TPOT 12.403 ms


[索引](README.md) · [逐次调用与完整 shape](A3_dual_C8-D2.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../kv_review.md)。表中为中间步，时延来自三点回放。C4/C8 按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.6000|0.6972|0.6000|0.7092|2.6063|
|2|5–8|0.6000|0.6000|0.6000|0.7092|2.5091|
|3|9–12|0.6000|0.6000|0.6000|0.7092|2.5091|
|4|13–16|0.6000|0.6000|0.6000|0.7092|2.5091|
|5|17–20|0.6000|0.6000|0.6000|0.7092|2.5091|
|6|21–24|0.6000|0.6000|0.6000|0.7092|2.5091|
|7|25–28|0.6000|0.6000|0.6000|0.7092|2.5091|
|8|29–32|0.6000|0.6000|0.6000|0.7092|2.5091|
|9|33–36|0.6000|0.6000|0.6000|0.7092|2.5091|
|10|37–40|0.6000|0.6000|0.6000|0.7092|2.5091|

未标层事件（含输入输出） 4.1055 ms，附加层 4.2717 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 5.365114 | 15.9839% | 2.1041% | 57.7633% |
| aten.mm.default | 3 | 2.927173 | 8.7207% | 4.4183% | 59.6925% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 2.871304 | 8.5543% | 1.9658% | 55.8207% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.824836 | 5.4366% | 6.0984% | 15.6125% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 1.548242 | 4.6126% | 1.1620% | 59.4187% |
| aten.mm.default | 34 | 1.290412 | 3.8444% | 14.9889% | 52.0955% |
| tensor_cast.qsa_indexer.default | 10 | 1.166684 | 3.4758% | 2.3038% | 41.7597% |
| aten.mm.default | 1 | 0.997072 | 2.9705% | 17.2948% | 59.6991% |
| aten.mm.default | 46 | 0.993281 | 2.9592% | 13.1727% | 46.1067% |
| aten.mm.default | 90 | 0.894066 | 2.6636% | 7.1582% | 29.8009% |
| aten.mm.default | 90 | 0.894066 | 2.6636% | 7.1582% | 29.8009% |
| tensor_cast.qsa_sparse_attention.default | 13 | 0.800041 | 2.3835% | 83.4907% | 30.6048% |
| tensor_cast.grouped_matmul.default | 3 | 0.785303 | 2.3396% | 1.1455% | 58.8539% |
| tensor_cast.all_to_all.default | 43 | 0.722786 | 2.1533% | — | 13.6576% |
| tensor_cast.all_to_all.default | 43 | 0.722786 | 2.1533% | — | 13.6576% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|9.864|—|11.34|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.002|—|0.03|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.846|—|3.95|
|aten.repeat.default|1|3.164|—|22.08|
|tensor_cast.grouped_rmsnorm.default|1|7.603|—|44.22|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|3944.113|7.69|59.54|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.058|—|1.70|
|aten.silu.default|1|2.058|—|1.70|
|tensor_cast.hc_gated_stream_mean.default|1|4.095|—|30.70|
|aten._to_copy.default|7|14.047|—|0.20|
|aten.argmax.default|5|59.405|—|49.90|
|aten.cat.default|3|6.059|—|0.59|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.030|—|0.11|
|aten.mul.Tensor|3|6.110|—|1.08|
|aten.cos.default|1|2.044|—|1.28|
|aten.sin.default|1|2.044|—|1.28|
|tensor_cast.shift_and_update_input_ids.default|3|6.004|—|0.04|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|15.207|—|44.22|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|176.910|8.78|32.87|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.118|—|0.87|
|aten.silu.default|3|6.233|—|2.24|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|30.70|
|aten.sigmoid.default|3|6.002|—|0.02|
|aten.mul.Tensor|7|20.698|—|19.42|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.925|—|29.42|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.415|—|24.86|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|60.828|6.10|15.61|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.397|—|24.68|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|12.286|—|30.70|
|aten._to_copy.default|2|4.090|—|1.32|
|aten._softmax.default|1|2.116|—|3.30|
|aten.topk.default|1|2.064|—|1.85|
|aten.sum.dim_IntList|2|6.098|—|20.64|
|aten.div_.Tensor|1|2.004|—|0.12|
|tensor_cast.init_routing_v2.default|1|4.099|—|30.73|
|tensor_cast.all_to_all.default|2|33.618|—|13.66|
|tensor_cast.dynamic_quantize_symmetric.default|2|9.031|—|24.48|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|134.128|2.10|57.76|
|tensor_cast.grouped_matmul_quant_int4.default|1|71.783|1.97|55.82|
|tensor_cast.unpermute_tokens.default|1|5.729|—|39.05|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.008|—|0.24|
|aten.embedding.default|1|2.473|—|11.47|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|228.277|9.92|36.34|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|38.017|—|44.22|
|tensor_cast.qwen4_ple_gate.default|1|5.027|—|36.13|
|tensor_cast.qwen4_ple_short_conv.default|1|3.925|—|29.42|
|aten.add.Tensor|5|21.874|—|32.57|
|aten.div.Tensor|4|8.118|—|0.87|
|aten.silu.default|3|6.233|—|2.24|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|30.70|
|aten.sigmoid.default|3|6.002|—|0.02|
|aten.mul.Tensor|7|20.698|—|19.42|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.925|—|29.42|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.415|—|24.86|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|60.828|6.10|15.61|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.397|—|24.68|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.090|—|1.32|
|aten._softmax.default|1|2.116|—|3.30|
|aten.topk.default|1|2.064|—|1.85|
|aten.sum.dim_IntList|2|6.098|—|20.64|
|aten.div_.Tensor|1|2.004|—|0.12|
|tensor_cast.init_routing_v2.default|1|4.099|—|30.73|
|tensor_cast.all_to_all.default|2|33.618|—|13.66|
|tensor_cast.dynamic_quantize_symmetric.default|2|9.031|—|24.48|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|134.128|2.10|57.76|
|tensor_cast.grouped_matmul_quant_int4.default|1|71.783|1.97|55.82|
|tensor_cast.unpermute_tokens.default|1|5.729|—|39.05|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|15.207|—|44.22|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|106.643|6.52|26.24|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.118|—|0.87|
|aten.silu.default|3|6.233|—|2.24|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|30.70|
|aten.sigmoid.default|4|8.933|—|6.27|
|aten.mul.Tensor|8|24.095|—|20.16|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|18.428|—|16.55|
|tensor_cast.static_quant_linear.default|4|40.709|7.91|30.52|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.931|—|19.06|
|aten.cat.default|2|4.058|—|0.86|
|tensor_cast.qsa_qk_norm_rope.default|1|3.063|—|20.83|
|tensor_cast.reshape_and_cache.default|1|2.233|—|6.27|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.131|—|3.69|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.019|—|0.55|
|tensor_cast.qsa_indexer.default|1|116.668|2.30|41.76|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|61.542|83.49|30.60|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|12.286|—|30.70|
|aten._to_copy.default|2|4.090|—|1.32|
|aten._softmax.default|1|2.116|—|3.30|
|aten.topk.default|1|2.064|—|1.85|
|aten.sum.dim_IntList|2|6.098|—|20.64|
|aten.div_.Tensor|1|2.004|—|0.12|
|tensor_cast.init_routing_v2.default|1|4.099|—|30.73|
|tensor_cast.all_to_all.default|2|33.618|—|13.66|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|134.128|2.10|57.76|
|tensor_cast.grouped_matmul_quant_int4.default|1|71.783|1.97|55.82|
|tensor_cast.unpermute_tokens.default|1|5.729|—|39.05|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|26.519|—|19.27|
|aten.pow.Tensor_Scalar|3|11.588|—|28.93|
|aten.mean.dim|4|11.959|—|19.86|
|aten.add_.Scalar|2|4.001|—|0.01|
|aten.rsqrt.default|3|6.003|—|0.03|
|aten.mul.Tensor|15|52.105|—|25.45|
|aten.cat.default|3|6.990|—|8.49|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|208.402|8.67|32.65|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|3.164|—|22.08|
|tensor_cast.grouped_rmsnorm.default|2|15.207|—|44.22|
|aten.div.Tensor|5|10.176|—|1.04|
|aten.silu.default|4|8.291|—|2.11|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|30.70|
|aten.sigmoid.default|5|12.796|—|13.11|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.931|—|19.06|
|tensor_cast.qsa_qk_norm_rope.default|1|3.063|—|20.83|
|tensor_cast.reshape_and_cache.default|1|2.233|—|6.27|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.131|—|3.69|
|tensor_cast.qsa_indexer.default|1|116.668|4.90|41.76|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|61.542|83.49|30.60|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|16.350|—|23.30|
|aten._softmax.default|1|2.116|—|3.30|
|aten.topk.default|1|2.064|—|1.85|
|aten.sum.dim_IntList|2|6.098|—|20.64|
|aten.div_.Tensor|1|2.004|—|0.12|
|tensor_cast.init_routing_v2.default|1|4.099|—|30.73|
|tensor_cast.all_to_all.default|2|33.618|—|13.66|
|tensor_cast.grouped_matmul_swiglu.default|1|516.081|1.16|59.42|
|tensor_cast.grouped_matmul.default|1|261.768|1.15|58.85|
|tensor_cast.unpermute_tokens.default|1|5.729|—|39.05|

</details>
