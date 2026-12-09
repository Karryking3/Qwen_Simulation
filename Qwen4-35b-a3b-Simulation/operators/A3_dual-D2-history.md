
# A3_dual-D2 分层耗时


MTP3 · DP2+EP2 · 每副本 BS 9 · 展示中间步 · 平均 TPOT 11.842 ms


[索引](README.md) · [逐次调用与完整 shape](A3_dual-D2.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.5758|0.6612|0.5758|0.6562|2.4690|
|2|5–8|0.5758|0.5758|0.5758|0.6562|2.3835|
|3|9–12|0.5758|0.5758|0.5758|0.6562|2.3835|
|4|13–16|0.5758|0.5758|0.5758|0.6562|2.3835|
|5|17–20|0.5758|0.5758|0.5758|0.6562|2.3835|
|6|21–24|0.5758|0.5758|0.5758|0.6562|2.3835|
|7|25–28|0.5758|0.5758|0.5758|0.6562|2.3835|
|8|29–32|0.5758|0.5758|0.5758|0.6562|2.3835|
|9|33–36|0.5758|0.5758|0.5758|0.6562|2.3835|
|10|37–40|0.5758|0.5758|0.5758|0.6562|2.3835|

未标层事件（含输入输出） 4.0603 ms，附加层 4.0688 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 5.357654 | 16.7168% | 1.8406% | 57.7602% |
| aten.mm.default | 3 | 2.918634 | 9.1066% | 2.6587% | 59.6916% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 2.860118 | 8.9240% | 1.7239% | 55.8044% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.802354 | 5.6236% | 6.1745% | 15.0588% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 1.547311 | 4.8279% | 1.0157% | 59.4183% |
| aten.mm.default | 34 | 1.27458 | 3.9769% | 9.1051% | 51.9974% |
| tensor_cast.qsa_indexer.default | 10 | 0.99422 | 3.1021% | 1.6220% | 56.9826% |
| aten.mm.default | 1 | 0.985687 | 3.0755% | 10.4967% | 59.6956% |
| aten.mm.default | 46 | 0.980429 | 3.0591% | 8.0073% | 45.9245% |
| aten.mm.default | 90 | 0.859491 | 2.6818% | 4.4677% | 28.5861% |
| aten.mm.default | 90 | 0.859491 | 2.6818% | 4.4677% | 28.5861% |
| tensor_cast.grouped_matmul.default | 3 | 0.784371 | 2.4474% | 1.0018% | 58.8526% |
| tensor_cast.all_to_all.default | 43 | 0.686842 | 2.1431% | — | 10.6408% |
| tensor_cast.all_to_all.default | 43 | 0.686842 | 2.1431% | — | 10.6408% |
| aten.mm.default | 92 | 0.658853 | 2.0557% | 2.9789% | 18.1090% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|9.119|—|7.36|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.02|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.507|—|2.43|
|aten.repeat.default|1|2.698|—|15.53|
|tensor_cast.grouped_rmsnorm.default|1|5.368|—|37.65|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|3923.420|4.64|59.54|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.035|—|1.03|
|aten.silu.default|1|2.035|—|1.03|
|tensor_cast.hc_gated_stream_mean.default|1|3.257|—|23.16|
|aten._to_copy.default|7|14.028|—|0.12|
|aten.argmax.default|5|39.643|—|44.86|
|aten.cat.default|3|6.035|—|0.35|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.018|—|0.07|
|aten.mul.Tensor|3|6.066|—|0.65|
|aten.cos.default|1|2.026|—|0.78|
|aten.sin.default|1|2.026|—|0.78|
|tensor_cast.shift_and_update_input_ids.default|3|6.002|—|0.02|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|10.737|—|37.65|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|172.868|5.39|32.23|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.071|—|0.53|
|aten.silu.default|3|6.140|—|1.37|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|23.16|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|18.019|—|13.38|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.180|—|22.26|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.849|—|17.88|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|60.078|6.17|15.06|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.838|—|17.72|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|9.772|—|23.16|
|aten._to_copy.default|2|4.054|—|0.80|
|aten._softmax.default|1|2.070|—|2.02|
|aten.topk.default|1|2.038|—|1.12|
|aten.sum.dim_IntList|2|5.259|—|14.36|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.259|—|23.18|
|tensor_cast.all_to_all.default|2|31.946|—|10.64|
|tensor_cast.dynamic_quantize_symmetric.default|2|8.395|—|23.01|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|133.941|1.84|57.76|
|tensor_cast.grouped_matmul_quant_int4.default|1|71.503|1.72|55.80|
|tensor_cast.unpermute_tokens.default|1|4.237|—|31.68|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.005|—|0.15|
|aten.embedding.default|1|2.284|—|7.46|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|223.582|6.08|35.85|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|26.841|—|37.65|
|tensor_cast.qwen4_ple_gate.default|1|3.816|—|28.55|
|tensor_cast.qwen4_ple_short_conv.default|1|3.180|—|22.26|
|aten.add.Tensor|5|17.125|—|24.96|
|aten.div.Tensor|4|8.071|—|0.53|
|aten.silu.default|3|6.140|—|1.37|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|23.16|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|18.019|—|13.38|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.180|—|22.26|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.849|—|17.88|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|60.078|6.17|15.06|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.838|—|17.72|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.054|—|0.80|
|aten._softmax.default|1|2.070|—|2.02|
|aten.topk.default|1|2.038|—|1.12|
|aten.sum.dim_IntList|2|5.259|—|14.36|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.259|—|23.18|
|tensor_cast.all_to_all.default|2|31.946|—|10.64|
|tensor_cast.dynamic_quantize_symmetric.default|2|8.395|—|23.01|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|133.941|1.84|57.76|
|tensor_cast.grouped_matmul_quant_int4.default|1|71.503|1.72|55.80|
|tensor_cast.unpermute_tokens.default|1|4.237|—|31.68|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|10.737|—|37.65|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|103.534|4.03|25.23|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.071|—|0.53|
|aten.silu.default|3|6.140|—|1.37|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|23.16|
|aten.sigmoid.default|4|8.560|—|3.93|
|aten.mul.Tensor|8|20.857|—|13.97|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|17.233|—|14.13|
|tensor_cast.static_quant_linear.default|4|40.075|4.82|30.06|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.559|—|13.10|
|aten.cat.default|2|4.035|—|0.52|
|tensor_cast.qsa_qk_norm_rope.default|1|2.638|—|14.52|
|tensor_cast.reshape_and_cache.default|1|2.140|—|3.92|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.079|—|2.28|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.011|—|0.33|
|tensor_cast.qsa_indexer.default|1|99.422|1.62|56.98|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|49.501|62.28|44.19|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|9.772|—|23.16|
|aten._to_copy.default|2|4.054|—|0.80|
|aten._softmax.default|1|2.070|—|2.02|
|aten.topk.default|1|2.038|—|1.12|
|aten.sum.dim_IntList|2|5.259|—|14.36|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.259|—|23.18|
|tensor_cast.all_to_all.default|2|31.946|—|10.64|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|133.941|1.84|57.76|
|tensor_cast.grouped_matmul_quant_int4.default|1|71.503|1.72|55.80|
|tensor_cast.unpermute_tokens.default|1|4.237|—|31.68|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|23.130|—|13.31|
|aten.pow.Tensor_Scalar|3|9.353|—|21.51|
|aten.mean.dim|4|10.376|—|13.74|
|aten.add_.Scalar|2|4.001|—|0.01|
|aten.rsqrt.default|3|6.002|—|0.02|
|aten.mul.Tensor|15|43.278|—|18.41|
|aten.cat.default|3|6.594|—|5.40|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|203.425|5.33|31.98|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.698|—|15.53|
|tensor_cast.grouped_rmsnorm.default|2|10.737|—|37.65|
|aten.div.Tensor|5|10.106|—|0.63|
|aten.silu.default|4|8.175|—|1.28|
|tensor_cast.hc_gated_stream_mean.default|2|6.515|—|23.16|
|aten.sigmoid.default|5|11.678|—|8.62|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.559|—|13.10|
|tensor_cast.qsa_qk_norm_rope.default|1|2.638|—|14.52|
|tensor_cast.reshape_and_cache.default|1|2.140|—|3.92|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.079|—|2.28|
|tensor_cast.qsa_indexer.default|1|99.422|3.45|56.98|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|49.501|62.28|44.19|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|13.835|—|16.63|
|aten._softmax.default|1|2.070|—|2.02|
|aten.topk.default|1|2.038|—|1.12|
|aten.sum.dim_IntList|2|5.259|—|14.36|
|aten.div_.Tensor|1|2.002|—|0.07|
|tensor_cast.init_routing_v2.default|1|3.259|—|23.18|
|tensor_cast.all_to_all.default|2|31.946|—|10.64|
|tensor_cast.grouped_matmul_swiglu.default|1|515.770|1.02|59.42|
|tensor_cast.grouped_matmul.default|1|261.457|1.00|58.85|
|tensor_cast.unpermute_tokens.default|1|4.237|—|31.68|

</details>
