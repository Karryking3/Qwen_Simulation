
# A5_950DT_C4-D2 分层耗时


MTP3 · TP1 · 每副本 BS 50 · 展示中间步 · 平均 TPOT 9.071 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT_C4-D2.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../kv_review.md)。表中为中间步，时延来自三点回放。C4/C8 按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.4436|0.5210|0.4436|0.6289|2.0371|
|2|5–8|0.4436|0.4436|0.4436|0.6289|1.9598|
|3|9–12|0.4436|0.4436|0.4436|0.6289|1.9598|
|4|13–16|0.4436|0.4436|0.4436|0.6289|1.9598|
|5|17–20|0.4436|0.4436|0.4436|0.6289|1.9598|
|6|21–24|0.4436|0.4436|0.4436|0.6289|1.9598|
|7|25–28|0.4436|0.4436|0.4436|0.6289|1.9598|
|8|29–32|0.4436|0.4436|0.4436|0.6289|1.9598|
|9|33–36|0.4436|0.4436|0.4436|0.6289|1.9598|
|10|37–40|0.4436|0.4436|0.4436|0.6289|1.9598|

未标层事件（含输入输出） 1.6075 ms，附加层 3.2752 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.467231 | 14.1185% | 4.4752% | 75.3854% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 1.9007 | 7.7396% | 4.0818% | 71.5820% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.854918 | 7.5532% | 11.0547% | 21.7764% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.824003 | 7.4273% | 100.0000% | 9.2528% |
| tensor_cast.qsa_indexer.default | 10 | 1.014345 | 4.1304% | 7.6786% | 64.0418% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.937512 | 3.8175% | 4.9710% | 78.7200% |
| aten.mm.default | 3 | 0.903595 | 3.6794% | 39.0846% | 78.6720% |
| aten.mm.default | 34 | 0.756857 | 3.0819% | 69.7848% | 38.4570% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.683333 | 2.7825% | — | 58.9268% |
| aten.mm.default | 90 | 0.644181 | 2.6231% | 27.1294% | 24.0587% |
| aten.mm.default | 90 | 0.644181 | 2.6231% | 27.1294% | 24.0587% |
| aten.mm.default | 46 | 0.626992 | 2.5531% | 56.9852% | 32.0866% |
| aten.mm.default | 92 | 0.559248 | 2.2772% | 15.9720% | 11.6745% |
| aten.mm.default | 1 | 0.528209 | 2.1509% | 89.1481% | 48.0940% |
| aten.mm.default | 86 | 0.511735 | 2.0838% | 0.5099% | 12.7777% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|9.864|—|15.12|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.02|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.002|—|0.04|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.846|—|5.27|
|aten.repeat.default|1|3.164|—|29.43|
|tensor_cast.grouped_rmsnorm.default|1|7.593|—|58.93|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1446.120|57.25|66.96|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.058|—|2.26|
|aten.silu.default|1|2.058|—|2.26|
|tensor_cast.hc_gated_stream_mean.default|1|4.095|—|40.93|
|aten._to_copy.default|7|14.047|—|0.27|
|aten.argmax.default|5|59.405|—|66.53|
|aten.cat.default|3|6.059|—|0.78|
|aten.empty.memory_format|1|2.000|—|0.02|
|aten.copy_.default|8|16.030|—|0.15|
|aten.mul.Tensor|3|6.110|—|1.44|
|aten.cos.default|1|2.044|—|1.71|
|aten.sin.default|1|2.044|—|1.71|
|tensor_cast.shift_and_update_input_ids.default|3|6.004|—|0.05|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|15.185|—|58.93|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|129.630|32.72|22.31|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.118|—|1.17|
|aten.silu.default|3|6.233|—|2.99|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|40.93|
|aten.sigmoid.default|3|6.002|—|0.03|
|aten.mul.Tensor|7|20.698|—|25.89|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.881|—|38.78|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.415|—|33.15|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|61.831|11.05|21.78|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.397|—|32.90|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|12.286|—|40.93|
|aten._to_copy.default|2|4.090|—|1.76|
|aten._softmax.default|1|2.116|—|4.40|
|aten.topk.default|1|2.064|—|2.47|
|aten.sum.dim_IntList|2|6.098|—|27.52|
|aten.div_.Tensor|1|2.004|—|0.15|
|tensor_cast.init_routing_v2.default|1|4.099|—|40.97|
|tensor_cast.dynamic_quantize_mxfp4.default|1|4.357|—|43.28|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.681|4.48|75.39|
|tensor_cast.grouped_matmul_mxfp4.default|1|47.517|4.08|71.58|
|tensor_cast.unpermute_tokens.default|1|5.729|—|52.07|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.008|—|0.31|
|aten.embedding.default|1|2.473|—|15.30|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|161.206|38.36|24.66|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|37.963|—|58.93|
|tensor_cast.qwen4_ple_gate.default|1|5.027|—|48.17|
|tensor_cast.qwen4_ple_short_conv.default|1|3.881|—|38.78|
|aten.add.Tensor|5|21.874|—|43.43|
|aten.div.Tensor|4|8.118|—|1.17|
|aten.silu.default|3|6.233|—|2.99|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|40.93|
|aten.sigmoid.default|3|6.002|—|0.03|
|aten.mul.Tensor|7|20.698|—|25.89|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.881|—|38.78|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.415|—|33.15|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|61.831|11.05|21.78|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.397|—|32.90|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.090|—|1.76|
|aten._softmax.default|1|2.116|—|4.40|
|aten.topk.default|1|2.064|—|2.47|
|aten.sum.dim_IntList|2|6.098|—|27.52|
|aten.div_.Tensor|1|2.004|—|0.15|
|tensor_cast.init_routing_v2.default|1|4.099|—|40.97|
|tensor_cast.dynamic_quantize_mxfp4.default|1|4.357|—|43.28|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.681|4.48|75.39|
|tensor_cast.grouped_matmul_mxfp4.default|1|47.517|4.08|71.58|
|tensor_cast.unpermute_tokens.default|1|5.729|—|52.07|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|15.185|—|58.93|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|83.192|22.83|18.69|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.118|—|1.17|
|aten.silu.default|3|6.233|—|2.99|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|40.93|
|aten.sigmoid.default|4|8.933|—|8.36|
|aten.mul.Tensor|8|24.095|—|26.88|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|9.397|—|11.89|
|tensor_cast.fp8_linear.default|4|30.371|30.73|19.29|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.931|—|25.42|
|aten.cat.default|2|4.058|—|1.15|
|tensor_cast.qsa_qk_norm_rope.default|1|3.063|—|27.76|
|tensor_cast.reshape_and_cache.default|1|2.233|—|8.36|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.131|—|4.92|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.019|—|0.74|
|tensor_cast.qsa_indexer.default|1|101.435|7.68|64.04|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|140.308|100.00|9.25|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|12.286|—|40.93|
|aten._to_copy.default|2|4.090|—|1.76|
|aten._softmax.default|1|2.116|—|4.40|
|aten.topk.default|1|2.064|—|2.47|
|aten.sum.dim_IntList|2|6.098|—|27.52|
|aten.div_.Tensor|1|2.004|—|0.15|
|tensor_cast.init_routing_v2.default|1|4.099|—|40.97|
|tensor_cast.dynamic_quantize_mxfp4.default|1|4.357|—|43.28|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|86.681|4.48|75.39|
|tensor_cast.grouped_matmul_mxfp4.default|1|47.517|4.08|71.58|
|tensor_cast.unpermute_tokens.default|1|5.729|—|52.07|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|26.486|—|25.63|
|aten.pow.Tensor_Scalar|3|11.588|—|38.58|
|aten.mean.dim|4|11.959|—|26.49|
|aten.add_.Scalar|2|4.001|—|0.02|
|aten.rsqrt.default|3|6.003|—|0.04|
|aten.mul.Tensor|15|52.077|—|33.91|
|aten.cat.default|3|6.990|—|11.33|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|151.904|32.48|22.50|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|3.164|—|29.43|
|tensor_cast.grouped_rmsnorm.default|2|15.185|—|58.93|
|aten.div.Tensor|5|10.176|—|1.39|
|aten.silu.default|4|8.291|—|2.81|
|tensor_cast.hc_gated_stream_mean.default|2|8.191|—|40.93|
|aten.sigmoid.default|5|12.796|—|17.48|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.931|—|25.42|
|tensor_cast.qsa_qk_norm_rope.default|1|3.063|—|27.76|
|tensor_cast.reshape_and_cache.default|1|2.233|—|8.36|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.131|—|4.92|
|tensor_cast.qsa_indexer.default|1|101.435|15.38|64.04|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|140.308|100.00|9.25|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|16.307|—|30.94|
|aten._softmax.default|1|2.116|—|4.40|
|aten.topk.default|1|2.064|—|2.47|
|aten.sum.dim_IntList|2|6.098|—|27.52|
|aten.div_.Tensor|1|2.004|—|0.15|
|tensor_cast.init_routing_v2.default|1|4.099|—|40.97|
|tensor_cast.grouped_matmul_swiglu.default|1|312.504|4.97|78.72|
|tensor_cast.grouped_matmul.default|1|159.916|4.86|77.50|
|tensor_cast.unpermute_tokens.default|1|5.729|—|52.07|

</details>
