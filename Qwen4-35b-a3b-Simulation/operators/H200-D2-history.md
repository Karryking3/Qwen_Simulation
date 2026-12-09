
# H200-D2 分层耗时


MTP3 · H200 · 每副本 BS 35 · 1 个采样步 · 平均时延 9.434 ms


[索引](README.md) · [逐次调用与完整 shape](H200-D2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.5140|0.5738|0.5140|0.6448|2.2466|
|2|5–8|0.5140|0.5140|0.5140|0.6448|2.1869|
|3|9–12|0.5140|0.5140|0.5140|0.6448|2.1869|
|4|13–16|0.5140|0.5140|0.5140|0.6448|2.1869|
|5|17–20|0.5140|0.5140|0.5140|0.6448|2.1869|
|6|21–24|0.5140|0.5140|0.5140|0.6448|2.1869|
|7|25–28|0.5140|0.5140|0.5140|0.6448|2.1869|
|8|29–32|0.5140|0.5140|0.5140|0.6448|2.1869|
|9|33–36|0.5140|0.5140|0.5140|0.6448|2.1869|
|10|37–40|0.5140|0.5140|0.5140|0.6448|2.1869|

未标层事件（含输入输出） 1.3399 ms，附加层 2.2718 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 6.681299 | 26.1599% | 1.5277% | 72.5865% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.50806 | 13.7354% | 1.4548% | 70.4034% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.721731 | 6.7413% | 3.8978% | 16.1929% |
| tensor_cast.qsa_indexer.default | 10 | 1.126632 | 4.4112% | 4.2304% | 71.6715% |
| aten.mm.default | 3 | 0.877204 | 3.4346% | 12.3040% | 73.7175% |
| tensor_cast.qsa_sparse_attention.default | 13 | 0.865148 | 3.3874% | 64.4319% | 46.8539% |
| aten.mm.default | 44 | 0.665153 | 2.6043% | 31.4046% | 50.1937% |
| aten.mm.default | 112 | 0.647545 | 2.5354% | 5.1320% | 10.1397% |
| aten.mm.default | 90 | 0.613994 | 2.4040% | 8.6986% | 20.0320% |
| aten.mm.default | 90 | 0.613994 | 2.4040% | 8.6986% | 20.0320% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.524474 | 2.0535% | — | 49.2599% |
| aten.mm.default | 86 | 0.486388 | 1.9044% | 0.1639% | 8.6949% |
| aten.mm.default | 46 | 0.466357 | 1.8260% | 23.4138% | 38.0112% |
| aten.add.Tensor | 88 | 0.344209 | 1.3477% | — | 36.6512% |
| tensor_cast.qsa_indexer.default | 3 | 0.33799 | 1.3234% | 4.2304% | 71.6715% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|9.276|—|10.31|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.02|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.579|—|3.45|
|aten.repeat.default|1|2.796|—|21.36|
|tensor_cast.grouped_rmsnorm.default|1|5.827|—|49.26|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1197.854|21.12|73.12|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.040|—|1.46|
|aten.silu.default|1|2.040|—|1.46|
|tensor_cast.hc_gated_stream_mean.default|1|3.434|—|31.31|
|aten._to_copy.default|7|14.032|—|0.17|
|aten.argmax.default|5|43.800|—|57.88|
|aten.cat.default|3|6.040|—|0.50|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.021|—|0.10|
|aten.mul.Tensor|3|6.075|—|0.93|
|aten.cos.default|1|2.030|—|1.10|
|aten.sin.default|1|2.030|—|1.10|
|tensor_cast.shift_and_update_input_ids.default|3|6.003|—|0.03|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|11.655|—|49.26|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|112.366|11.54|21.60|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.081|—|0.75|
|aten.silu.default|3|6.159|—|1.94|
|tensor_cast.hc_gated_stream_mean.default|2|6.867|—|31.31|
|aten.sigmoid.default|3|6.001|—|0.02|
|aten.mul.Tensor|7|18.582|—|18.49|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.293|—|29.44|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.968|—|24.46|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|57.391|3.90|16.19|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.956|—|24.25|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|10.301|—|31.31|
|aten._to_copy.default|2|4.062|—|1.14|
|aten._softmax.default|1|2.080|—|2.87|
|aten.topk.default|1|2.044|—|1.60|
|aten.sum.dim_IntList|2|5.435|—|19.80|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.436|—|31.35|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.820|—|26.30|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|155.379|1.53|72.59|
|tensor_cast.grouped_matmul_fp8.default|1|81.583|1.45|70.40|
|tensor_cast.unpermute_tokens.default|1|4.551|—|42.04|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.005|—|0.20|
|aten.embedding.default|1|2.324|—|10.44|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|135.132|13.98|25.05|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|29.137|—|49.26|
|tensor_cast.qwen4_ple_gate.default|1|4.071|—|38.15|
|tensor_cast.qwen4_ple_short_conv.default|1|3.293|—|29.44|
|aten.add.Tensor|5|18.124|—|33.62|
|aten.div.Tensor|4|8.081|—|0.75|
|aten.silu.default|3|6.159|—|1.94|
|tensor_cast.hc_gated_stream_mean.default|2|6.867|—|31.31|
|aten.sigmoid.default|3|6.001|—|0.02|
|aten.mul.Tensor|7|18.582|—|18.49|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.293|—|29.44|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.968|—|24.46|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|57.391|3.90|16.19|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.956|—|24.25|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.062|—|1.14|
|aten._softmax.default|1|2.080|—|2.87|
|aten.topk.default|1|2.044|—|1.60|
|aten.sum.dim_IntList|2|5.435|—|19.80|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.436|—|31.35|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.820|—|26.30|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|155.379|1.53|72.59|
|tensor_cast.grouped_matmul_fp8.default|1|81.583|1.45|70.40|
|tensor_cast.unpermute_tokens.default|1|4.551|—|42.04|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|11.655|—|49.26|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|109.332|10.53|20.12|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.081|—|0.75|
|aten.silu.default|3|6.159|—|1.94|
|tensor_cast.hc_gated_stream_mean.default|2|6.867|—|31.31|
|aten.sigmoid.default|4|8.639|—|5.54|
|aten.mul.Tensor|8|21.538|—|19.28|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.637|—|18.12|
|aten.cat.default|2|4.040|—|0.74|
|tensor_cast.qsa_qk_norm_rope.default|1|2.727|—|20.00|
|tensor_cast.reshape_and_cache.default|1|2.160|—|5.54|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.090|—|3.22|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.013|—|0.48|
|tensor_cast.qsa_indexer.default|1|112.663|4.23|71.67|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|66.550|64.43|46.85|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|10.301|—|31.31|
|aten._to_copy.default|2|4.062|—|1.14|
|aten._softmax.default|1|2.080|—|2.87|
|aten.topk.default|1|2.044|—|1.60|
|aten.sum.dim_IntList|2|5.435|—|19.80|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.436|—|31.35|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.820|—|26.30|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|155.379|1.53|72.59|
|tensor_cast.grouped_matmul_fp8.default|1|81.583|1.45|70.40|
|tensor_cast.unpermute_tokens.default|1|4.551|—|42.04|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|23.810|—|18.30|
|aten.pow.Tensor_Scalar|3|9.823|—|29.19|
|aten.mean.dim|4|10.709|—|18.97|
|aten.add_.Scalar|2|4.001|—|0.01|
|aten.rsqrt.default|3|6.002|—|0.02|
|aten.mul.Tensor|15|45.108|—|25.12|
|aten.cat.default|3|6.677|—|7.60|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|133.114|11.33|21.47|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.796|—|21.36|
|tensor_cast.grouped_rmsnorm.default|2|11.655|—|49.26|
|aten.div.Tensor|5|10.121|—|0.89|
|aten.silu.default|4|8.199|—|1.82|
|tensor_cast.hc_gated_stream_mean.default|2|6.867|—|31.31|
|aten.sigmoid.default|5|11.913|—|12.04|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.637|—|18.12|
|tensor_cast.qsa_qk_norm_rope.default|1|2.727|—|20.00|
|tensor_cast.reshape_and_cache.default|1|2.160|—|5.54|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.090|—|3.22|
|tensor_cast.qsa_indexer.default|1|112.663|4.23|71.67|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|66.550|64.43|46.85|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|14.320|—|22.63|
|aten._softmax.default|1|2.080|—|2.87|
|aten.topk.default|1|2.044|—|1.60|
|aten.sum.dim_IntList|2|5.435|—|19.80|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.436|—|31.35|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.820|—|26.30|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|155.379|1.53|72.59|
|tensor_cast.grouped_matmul_fp8.default|1|81.583|1.45|70.40|
|tensor_cast.unpermute_tokens.default|1|4.551|—|42.04|

</details>
