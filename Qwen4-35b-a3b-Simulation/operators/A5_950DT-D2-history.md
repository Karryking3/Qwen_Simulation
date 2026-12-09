
# A5_950DT-D2 分层耗时


MTP3 · A5_950DT · 每副本 BS 24 · 1 个采样步 · 平均时延 7.803 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-D2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.3925|0.4466|0.3925|0.5113|1.7429|
|2|5–8|0.3925|0.3925|0.3925|0.5113|1.6889|
|3|9–12|0.3925|0.3925|0.3925|0.5113|1.6889|
|4|13–16|0.3925|0.3925|0.3925|0.5113|1.6889|
|5|17–20|0.3925|0.3925|0.3925|0.5113|1.6889|
|6|21–24|0.3925|0.3925|0.3925|0.5113|1.6889|
|7|25–28|0.3925|0.3925|0.3925|0.5113|1.6889|
|8|29–32|0.3925|0.3925|0.3925|0.5113|1.6889|
|9|33–36|0.3925|0.3925|0.3925|0.5113|1.6889|
|10|37–40|0.3925|0.3925|0.3925|0.5113|1.6889|

未标层事件（含输入输出） 1.3430 ms，附加层 2.8420 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.454367 | 16.3497% | 2.1561% | 75.3682% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 1.859384 | 8.8006% | 2.0028% | 71.3950% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.610276 | 7.6215% | 6.3671% | 12.9307% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.042854 | 4.9359% | 83.9544% | 29.0896% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.93388 | 4.4201% | 2.3953% | 78.7150% |
| aten.mm.default | 3 | 0.892494 | 4.2242% | 18.9939% | 78.6555% |
| tensor_cast.qsa_indexer.default | 10 | 0.805376 | 3.8119% | 4.6421% | 75.0334% |
| aten.mm.default | 90 | 0.598779 | 2.8341% | 14.0095% | 19.8776% |
| aten.mm.default | 90 | 0.598779 | 2.8341% | 14.0095% | 19.8776% |
| aten.mm.default | 92 | 0.527689 | 2.4976% | 8.1251% | 10.2619% |
| aten.mm.default | 34 | 0.513248 | 2.4292% | 49.3957% | 53.5021% |
| tensor_cast.grouped_matmul.default | 3 | 0.476116 | 2.2535% | 2.3492% | 77.4796% |
| aten.mm.default | 86 | 0.470066 | 2.2248% | 0.2664% | 6.8187% |
| aten.mm.default | 46 | 0.464768 | 2.1998% | 36.9002% | 40.4103% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.421818 | 1.9965% | — | 45.8620% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|8.895|—|8.05|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.02|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.406|—|2.62|
|aten.repeat.default|1|2.559|—|17.47|
|tensor_cast.grouped_rmsnorm.default|1|4.687|—|45.86|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1213.546|32.75|78.02|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.028|—|1.10|
|aten.silu.default|1|2.028|—|1.10|
|tensor_cast.hc_gated_stream_mean.default|1|3.006|—|26.77|
|aten._to_copy.default|7|14.023|—|0.13|
|aten.argmax.default|5|33.714|—|56.27|
|aten.cat.default|3|6.028|—|0.38|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.014|—|0.07|
|aten.mul.Tensor|3|6.053|—|0.70|
|aten.cos.default|1|2.021|—|0.83|
|aten.sin.default|1|2.021|—|0.83|
|tensor_cast.shift_and_update_input_ids.default|3|6.002|—|0.02|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|9.374|—|45.86|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|110.892|18.36|22.29|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.057|—|0.56|
|aten.silu.default|3|6.112|—|1.46|
|tensor_cast.hc_gated_stream_mean.default|2|6.012|—|26.77|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|17.215|—|14.94|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.913|—|25.07|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.679|—|20.28|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|53.676|6.37|12.93|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.671|—|20.09|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|9.017|—|26.77|
|aten._to_copy.default|2|4.043|—|0.86|
|aten._softmax.default|1|2.056|—|2.17|
|aten.topk.default|1|2.031|—|1.20|
|aten.sum.dim_IntList|2|5.007|—|16.09|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.008|—|26.80|
|tensor_cast.dynamic_quantize_mxfp4.default|1|3.132|—|28.91|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.359|2.16|75.37|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.485|2.00|71.39|
|tensor_cast.unpermute_tokens.default|1|3.790|—|37.78|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.004|—|0.15|
|aten.embedding.default|1|2.227|—|8.15|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|133.596|22.22|26.11|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|23.434|—|45.86|
|tensor_cast.qwen4_ple_gate.default|1|3.453|—|33.66|
|tensor_cast.qwen4_ple_short_conv.default|1|2.913|—|25.07|
|aten.add.Tensor|5|15.700|—|29.04|
|aten.div.Tensor|4|8.057|—|0.56|
|aten.silu.default|3|6.112|—|1.46|
|tensor_cast.hc_gated_stream_mean.default|2|6.012|—|26.77|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|17.215|—|14.94|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.913|—|25.07|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.679|—|20.28|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|53.676|6.37|12.93|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.671|—|20.09|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.043|—|0.86|
|aten._softmax.default|1|2.056|—|2.17|
|aten.topk.default|1|2.031|—|1.20|
|aten.sum.dim_IntList|2|5.007|—|16.09|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.008|—|26.80|
|tensor_cast.dynamic_quantize_mxfp4.default|1|3.132|—|28.91|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.359|2.16|75.37|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.485|2.00|71.39|
|tensor_cast.unpermute_tokens.default|1|3.790|—|37.78|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|9.374|—|45.86|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|75.392|12.09|16.33|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.057|—|0.56|
|aten.silu.default|3|6.112|—|1.46|
|tensor_cast.hc_gated_stream_mean.default|2|6.012|—|26.77|
|aten.sigmoid.default|4|8.448|—|4.24|
|aten.mul.Tensor|8|19.885|—|15.63|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|8.671|—|6.19|
|tensor_cast.fp8_linear.default|4|26.498|16.91|19.62|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.447|—|14.61|
|aten.cat.default|2|4.028|—|0.55|
|tensor_cast.qsa_qk_norm_rope.default|1|2.510|—|16.26|
|tensor_cast.reshape_and_cache.default|1|2.112|—|4.24|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.063|—|2.44|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.009|—|0.36|
|tensor_cast.qsa_indexer.default|1|80.538|4.64|75.03|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|80.220|83.95|29.09|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|9.017|—|26.77|
|aten._to_copy.default|2|4.043|—|0.86|
|aten._softmax.default|1|2.056|—|2.17|
|aten.topk.default|1|2.031|—|1.20|
|aten.sum.dim_IntList|2|5.007|—|16.09|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.008|—|26.80|
|tensor_cast.dynamic_quantize_mxfp4.default|1|3.132|—|28.91|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.359|2.16|75.37|
|tensor_cast.grouped_matmul_mxfp4.default|1|46.485|2.00|71.39|
|tensor_cast.unpermute_tokens.default|1|3.790|—|37.78|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|22.081|—|14.78|
|aten.pow.Tensor_Scalar|3|8.682|—|24.71|
|aten.mean.dim|4|9.901|—|15.36|
|aten.add_.Scalar|2|4.000|—|0.01|
|aten.rsqrt.default|3|6.001|—|0.02|
|aten.mul.Tensor|15|40.603|—|20.89|
|aten.cat.default|3|6.475|—|5.87|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|131.260|18.04|22.10|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.559|—|17.47|
|tensor_cast.grouped_rmsnorm.default|2|9.374|—|45.86|
|aten.div.Tensor|5|10.085|—|0.67|
|aten.silu.default|4|8.140|—|1.37|
|tensor_cast.hc_gated_stream_mean.default|2|6.012|—|26.77|
|aten.sigmoid.default|5|11.342|—|9.47|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.447|—|14.61|
|tensor_cast.qsa_qk_norm_rope.default|1|2.510|—|16.26|
|tensor_cast.reshape_and_cache.default|1|2.112|—|4.24|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.063|—|2.44|
|tensor_cast.qsa_indexer.default|1|80.538|9.29|75.03|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|80.220|83.95|29.09|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|13.037|—|18.64|
|aten._softmax.default|1|2.056|—|2.17|
|aten.topk.default|1|2.031|—|1.20|
|aten.sum.dim_IntList|2|5.007|—|16.09|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.008|—|26.80|
|tensor_cast.grouped_matmul_swiglu.default|1|311.293|2.40|78.72|
|tensor_cast.grouped_matmul.default|1|158.705|2.35|77.48|
|tensor_cast.unpermute_tokens.default|1|3.790|—|37.78|

</details>
