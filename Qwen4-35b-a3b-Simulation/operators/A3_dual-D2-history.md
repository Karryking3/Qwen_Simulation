
# A3_dual-D2 分层耗时


MTP3 · TP2 · 每副本 BS 33 · 1 个采样步 · 平均时延 13.326 ms


[索引](README.md) · [逐次调用与完整 shape](A3_dual-D2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.6169|0.7493|0.6169|0.9634|2.9465|
|2|5–8|0.6169|0.6169|0.6169|0.9634|2.8141|
|3|9–12|0.6169|0.6169|0.6169|0.9634|2.8141|
|4|13–16|0.6169|0.6169|0.6169|0.9634|2.8141|
|5|17–20|0.6169|0.6169|0.6169|0.9634|2.8141|
|6|21–24|0.6169|0.6169|0.6169|0.9634|2.8141|
|7|25–28|0.6169|0.6169|0.6169|0.9634|2.8141|
|8|29–32|0.6169|0.6169|0.6169|0.9634|2.8141|
|9|33–36|0.6169|0.6169|0.6169|0.9634|2.8141|
|10|37–40|0.6169|0.6169|0.6169|0.9634|2.8141|

未标层事件（含输入输出） 2.6664 ms，附加层 5.1284 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 5.408737 | 14.9958% | 2.1779% | 57.7814% |
| tensor_cast.qsa_indexer.default | 10 | 3.182383 | 8.8232% | 0.9290% | 59.0573% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 2.996922 | 8.3090% | 1.9653% | 55.9959% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.980167 | 5.4901% | 8.4301% | 19.0944% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 1.554709 | 4.3105% | 1.2075% | 59.4211% |
| aten.mm.default | 3 | 1.484087 | 4.1147% | 9.5860% | 59.3936% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.287808 | 3.5705% | — | 51.6137% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.125612 | 3.1208% | 65.2761% | 46.4998% |
| aten.mm.default | 74 | 1.033909 | 2.8665% | 22.3941% | 38.5281% |
| aten.mm.default | 90 | 0.997792 | 2.7664% | 14.1109% | 32.9403% |
| aten.mm.default | 90 | 0.997792 | 2.7664% | 14.1109% | 32.9403% |
| tensor_cast.qsa_indexer.default | 3 | 0.954715 | 2.6470% | 1.9741% | 59.0573% |
| tensor_cast.grouped_matmul.default | 3 | 0.79177 | 2.1952% | 1.1855% | 58.8633% |
| aten.mm.default | 33 | 0.740231 | 2.0523% | 27.8971% | 46.6258% |
| aten.add.Tensor | 88 | 0.716912 | 1.9877% | — | 45.2702% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|12.102|—|20.34|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.03|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.004|—|0.06|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|13.861|—|8.05|
|aten.repeat.default|1|4.561|—|33.69|
|tensor_cast.grouped_rmsnorm.default|1|14.309|—|51.61|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|2024.631|16.55|59.11|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.128|—|3.61|
|aten.silu.default|1|2.128|—|3.61|
|tensor_cast.hc_gated_stream_mean.default|1|6.610|—|41.85|
|aten._to_copy.default|7|14.104|—|0.44|
|tensor_cast.all_gather.default|4|406.629|—|24.06|
|aten.alias.default|4|0.000|—|—|
|aten.argmax.default|5|118.690|—|54.94|
|aten.cat.default|3|6.130|—|1.27|
|aten.empty.memory_format|1|2.001|—|0.03|
|aten.copy_.default|8|16.066|—|0.25|
|aten.mul.Tensor|3|6.242|—|2.32|
|aten.cos.default|1|2.096|—|2.75|
|aten.sin.default|1|2.096|—|2.75|
|tensor_cast.shift_and_update_input_ids.default|3|6.008|—|0.08|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|28.618|—|51.61|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|155.069|13.94|29.05|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.260|—|1.89|
|aten.silu.default|3|6.512|—|4.72|
|tensor_cast.hc_gated_stream_mean.default|2|13.220|—|41.85|
|aten.sigmoid.default|3|6.005|—|0.04|
|aten.mul.Tensor|7|28.735|—|30.77|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|4.080|—|30.59|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.557|—|26.26|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|66.006|8.43|19.09|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.537|—|26.07|
|tensor_cast.all_reduce.default|1|13.848|—|4.44|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|19.830|—|41.85|
|aten._to_copy.default|2|4.198|—|2.83|
|aten._softmax.default|1|2.256|—|6.81|
|aten.topk.default|1|2.140|—|3.93|
|aten.sum.dim_IntList|2|8.615|—|32.14|
|aten.div_.Tensor|1|2.009|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.618|—|41.87|
|tensor_cast.dynamic_quantize_symmetric.default|2|13.451|—|30.88|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|135.218|2.18|57.78|
|tensor_cast.grouped_matmul_quant_int4.default|1|74.923|1.97|56.00|
|tensor_cast.unpermute_tokens.default|1|10.204|—|48.24|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.017|—|0.51|
|aten.embedding.default|1|3.040|—|20.53|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|208.391|17.88|34.09|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|71.545|—|51.61|
|tensor_cast.qwen4_ple_gate.default|1|8.659|—|46.14|
|tensor_cast.qwen4_ple_short_conv.default|1|6.160|—|40.52|
|aten.add.Tensor|5|36.124|—|43.39|
|aten.div.Tensor|4|8.260|—|1.89|
|aten.silu.default|3|6.512|—|4.72|
|tensor_cast.hc_gated_stream_mean.default|2|13.220|—|41.85|
|aten.sigmoid.default|3|6.005|—|0.04|
|aten.mul.Tensor|7|28.735|—|30.77|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|4.080|—|30.59|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.557|—|26.26|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|66.006|8.43|19.09|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.537|—|26.07|
|tensor_cast.all_reduce.default|1|13.848|—|4.44|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.198|—|2.83|
|aten._softmax.default|1|2.256|—|6.81|
|aten.topk.default|1|2.140|—|3.93|
|aten.sum.dim_IntList|2|8.615|—|32.14|
|aten.div_.Tensor|1|2.009|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.618|—|41.87|
|tensor_cast.dynamic_quantize_symmetric.default|2|13.451|—|30.88|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|135.218|2.18|57.78|
|tensor_cast.grouped_matmul_quant_int4.default|1|74.923|1.97|56.00|
|tensor_cast.unpermute_tokens.default|1|10.204|—|48.24|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|28.618|—|51.61|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|107.509|11.32|26.51|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.260|—|1.89|
|aten.silu.default|3|6.512|—|4.72|
|tensor_cast.hc_gated_stream_mean.default|2|13.220|—|41.85|
|aten.sigmoid.default|4|9.029|—|6.84|
|aten.mul.Tensor|8|32.271|—|30.25|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|24.524|—|24.46|
|tensor_cast.static_quant_linear.default|4|31.959|11.23|22.45|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.024|—|20.32|
|aten.cat.default|2|4.128|—|1.86|
|tensor_cast.qsa_qk_norm_rope.default|1|3.185|—|22.33|
|tensor_cast.reshape_and_cache.default|1|2.257|—|6.83|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.160|—|4.45|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.041|—|1.21|
|tensor_cast.qsa_indexer.default|1|318.238|0.93|59.06|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|86.586|65.28|46.50|
|tensor_cast.all_reduce.default|1|13.848|—|4.44|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|19.830|—|41.85|
|aten._to_copy.default|2|4.198|—|2.83|
|aten._softmax.default|1|2.256|—|6.81|
|aten.topk.default|1|2.140|—|3.93|
|aten.sum.dim_IntList|2|8.615|—|32.14|
|aten.div_.Tensor|1|2.009|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.618|—|41.87|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|135.218|2.18|57.78|
|tensor_cast.grouped_matmul_quant_int4.default|1|74.923|1.97|56.00|
|tensor_cast.unpermute_tokens.default|1|10.204|—|48.24|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|36.685|—|30.56|
|aten.pow.Tensor_Scalar|3|18.293|—|40.32|
|aten.mean.dim|4|16.711|—|31.28|
|aten.add_.Scalar|2|4.002|—|0.03|
|aten.rsqrt.default|3|6.006|—|0.06|
|aten.mul.Tensor|15|77.047|—|36.64|
|aten.cat.default|3|8.177|—|15.97|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|194.783|14.98|30.74|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|4.561|—|33.69|
|tensor_cast.grouped_rmsnorm.default|2|28.618|—|51.61|
|aten.div.Tensor|5|10.388|—|2.24|
|aten.silu.default|4|8.640|—|4.45|
|tensor_cast.hc_gated_stream_mean.default|2|13.220|—|41.85|
|aten.sigmoid.default|5|15.127|—|20.34|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.024|—|20.32|
|tensor_cast.qsa_qk_norm_rope.default|1|3.185|—|22.33|
|tensor_cast.reshape_and_cache.default|1|2.257|—|6.83|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.160|—|4.45|
|tensor_cast.qsa_indexer.default|1|318.238|1.97|59.06|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|86.586|65.28|46.50|
|tensor_cast.all_reduce.default|1|13.848|—|4.44|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|23.896|—|34.89|
|aten._softmax.default|1|2.256|—|6.81|
|aten.topk.default|1|2.140|—|3.93|
|aten.sum.dim_IntList|2|8.615|—|32.14|
|aten.div_.Tensor|1|2.009|—|0.25|
|tensor_cast.init_routing_v2.default|1|6.618|—|41.87|
|tensor_cast.grouped_matmul_swiglu.default|1|518.236|1.21|59.42|
|tensor_cast.grouped_matmul.default|1|263.923|1.19|58.86|
|tensor_cast.unpermute_tokens.default|1|10.204|—|48.24|

</details>
