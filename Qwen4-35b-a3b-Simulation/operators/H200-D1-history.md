
# H200-D1 分层耗时


MTP3 · H200 · 每副本 BS 231 · 1 个采样步 · 平均时延 16.252 ms


[索引](README.md) · [逐次调用与完整 shape](H200-D1.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.8529|1.0621|0.8529|1.1190|3.8868|
|2|5–8|0.8529|0.8529|0.8529|1.1190|3.6777|
|3|9–12|0.8529|0.8529|0.8529|1.1190|3.6777|
|4|13–16|0.8529|0.8529|0.8529|1.1190|3.6777|
|5|17–20|0.8529|0.8529|0.8529|1.1190|3.6777|
|6|21–24|0.8529|0.8529|0.8529|1.1190|3.6777|
|7|25–28|0.8529|0.8529|0.8529|1.1190|3.6777|
|8|29–32|0.8529|0.8529|0.8529|1.1190|3.6777|
|9|33–36|0.8529|0.8529|0.8529|1.1190|3.6777|
|10|37–40|0.8529|0.8529|0.8529|1.1190|3.6777|

未标层事件（含输入输出） 2.7930 ms，附加层 4.1819 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 6.91174 | 15.7225% | 9.7467% | 72.6670% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.853571 | 8.7659% | 8.7408% | 70.8156% |
| tensor_cast.qsa_sparse_attention.default | 13 | 3.626151 | 8.2486% | 22.8264% | 73.6556% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 3.200276 | 7.2799% | 10.4849% | 43.3621% |
| tensor_cast.grouped_rmsnorm.default | 90 | 2.451232 | 5.5760% | — | 69.4926% |
| aten.mm.default | 44 | 2.189521 | 4.9806% | 62.9665% | 21.9705% |
| aten.mm.default | 1 | 1.361844 | 3.0979% | 69.7430% | 22.6378% |
| aten.add.Tensor | 88 | 1.28618 | 2.9257% | — | 64.7370% |
| aten.mm.default | 46 | 1.259523 | 2.8651% | 57.2174% | 21.4043% |
| aten.mm.default | 3 | 1.032633 | 2.3490% | 68.9832% | 68.5619% |
| tensor_cast.hc_gated_stream_mean.default | 87 | 0.997173 | 2.2683% | — | 61.9130% |
| tensor_cast.qsa_indexer.default | 10 | 0.969488 | 2.2053% | 4.1672% | 71.1320% |
| aten.mm.default | 90 | 0.953571 | 2.1691% | 36.9663% | 38.9448% |
| aten.mm.default | 90 | 0.953571 | 2.1691% | 36.9663% | 38.9448% |
| aten.mm.default | 112 | 0.873333 | 1.9866% | 25.1145% | 18.2428% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|16.419|—|38.46|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.002|—|0.08|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.008|—|0.15|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|15.819|—|18.11|
|aten.repeat.default|1|7.257|—|54.33|
|tensor_cast.grouped_rmsnorm.default|1|27.236|—|69.49|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|2415.667|69.13|42.41|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.263|—|8.71|
|aten.silu.default|1|2.263|—|8.71|
|tensor_cast.hc_gated_stream_mean.default|1|11.462|—|61.91|
|aten._to_copy.default|7|14.214|—|1.13|
|aten.argmax.default|5|233.078|—|71.78|
|aten.cat.default|3|6.267|—|3.19|
|aten.empty.memory_format|1|2.002|—|0.08|
|aten.copy_.default|8|16.136|—|0.63|
|aten.mul.Tensor|3|6.496|—|5.73|
|aten.cos.default|1|2.197|—|6.73|
|aten.sin.default|1|2.197|—|6.73|
|tensor_cast.shift_and_update_input_ids.default|3|6.017|—|0.21|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|54.472|—|69.49|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|213.484|40.08|24.97|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.534|—|4.69|
|aten.silu.default|3|7.051|—|11.18|
|tensor_cast.hc_gated_stream_mean.default|2|22.924|—|61.91|
|aten.sigmoid.default|3|6.009|—|0.12|
|aten.mul.Tensor|7|44.242|—|51.27|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|10.429|—|60.62|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|8.390|—|57.12|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|106.676|10.48|43.36|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|8.308|—|56.94|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|34.385|—|61.91|
|aten._to_copy.default|2|4.407|—|6.92|
|aten._softmax.default|1|2.526|—|15.61|
|aten.topk.default|1|2.287|—|9.43|
|aten.sum.dim_IntList|2|13.471|—|52.73|
|aten.div_.Tensor|1|2.017|—|0.65|
|tensor_cast.init_routing_v2.default|1|11.478|—|61.93|
|tensor_cast.dynamic_quantize_symmetric.default|2|22.610|—|52.36|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|160.738|9.75|72.67|
|tensor_cast.grouped_matmul_fp8.default|1|89.618|8.74|70.82|
|tensor_cast.unpermute_tokens.default|1|18.837|—|67.04|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.035|—|1.29|
|aten.embedding.default|1|4.135|—|38.73|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|279.436|44.63|24.18|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|136.180|—|69.49|
|tensor_cast.qwen4_ple_gate.default|1|15.667|—|65.43|
|tensor_cast.qwen4_ple_short_conv.default|1|10.429|—|60.62|
|aten.add.Tensor|5|63.617|—|63.21|
|aten.div.Tensor|4|8.534|—|4.69|
|aten.silu.default|3|7.051|—|11.18|
|tensor_cast.hc_gated_stream_mean.default|2|22.924|—|61.91|
|aten.sigmoid.default|3|6.009|—|0.12|
|aten.mul.Tensor|7|44.242|—|51.27|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|10.429|—|60.62|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|8.390|—|57.12|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|106.676|10.48|43.36|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|8.308|—|56.94|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.407|—|6.92|
|aten._softmax.default|1|2.526|—|15.61|
|aten.topk.default|1|2.287|—|9.43|
|aten.sum.dim_IntList|2|13.471|—|52.73|
|aten.div_.Tensor|1|2.017|—|0.65|
|tensor_cast.init_routing_v2.default|1|11.478|—|61.93|
|tensor_cast.dynamic_quantize_symmetric.default|2|22.610|—|52.36|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|160.738|9.75|72.67|
|tensor_cast.grouped_matmul_fp8.default|1|89.618|8.74|70.82|
|tensor_cast.unpermute_tokens.default|1|18.837|—|67.04|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|54.472|—|69.49|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|197.987|38.39|25.37|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.534|—|4.69|
|aten.silu.default|3|7.051|—|11.18|
|tensor_cast.hc_gated_stream_mean.default|2|22.924|—|61.91|
|aten.sigmoid.default|4|12.214|—|25.88|
|aten.mul.Tensor|8|52.550|—|52.16|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|6.205|—|50.83|
|aten.cat.default|2|4.263|—|4.62|
|tensor_cast.qsa_qk_norm_rope.default|1|6.797|—|52.93|
|tensor_cast.reshape_and_cache.default|1|3.053|—|25.87|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.591|—|17.12|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.084|—|3.03|
|tensor_cast.qsa_indexer.default|1|96.949|4.17|71.13|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|278.935|22.83|73.66|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|34.385|—|61.91|
|aten._to_copy.default|2|4.407|—|6.92|
|aten._softmax.default|1|2.526|—|15.61|
|aten.topk.default|1|2.287|—|9.43|
|aten.sum.dim_IntList|2|13.471|—|52.73|
|aten.div_.Tensor|1|2.017|—|0.65|
|tensor_cast.init_routing_v2.default|1|11.478|—|61.93|
|tensor_cast.dynamic_quantize_symmetric.default|2|22.610|—|52.36|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|160.738|9.75|72.67|
|tensor_cast.grouped_matmul_fp8.default|1|89.618|8.74|70.82|
|tensor_cast.unpermute_tokens.default|1|18.837|—|67.04|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|56.267|—|51.01|
|aten.pow.Tensor_Scalar|3|31.231|—|60.59|
|aten.mean.dim|4|25.878|—|51.81|
|aten.add_.Scalar|2|4.004|—|0.08|
|aten.rsqrt.default|3|6.012|—|0.15|
|aten.mul.Tensor|15|129.646|—|57.65|
|aten.cat.default|3|10.468|—|32.01|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|246.558|40.36|26.09|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|7.257|—|54.33|
|tensor_cast.grouped_rmsnorm.default|2|54.472|—|69.49|
|aten.div.Tensor|5|10.797|—|5.53|
|aten.silu.default|4|9.314|—|10.58|
|tensor_cast.hc_gated_stream_mean.default|2|22.924|—|61.91|
|aten.sigmoid.default|5|22.625|—|41.85|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|6.205|—|50.83|
|tensor_cast.qsa_qk_norm_rope.default|1|6.797|—|52.93|
|tensor_cast.reshape_and_cache.default|1|3.053|—|25.87|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.591|—|17.12|
|tensor_cast.qsa_indexer.default|1|96.949|4.17|71.13|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|278.935|22.83|73.66|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|38.412|—|55.47|
|aten._softmax.default|1|2.526|—|15.61|
|aten.topk.default|1|2.287|—|9.43|
|aten.sum.dim_IntList|2|13.471|—|52.73|
|aten.div_.Tensor|1|2.017|—|0.65|
|tensor_cast.init_routing_v2.default|1|11.478|—|61.93|
|tensor_cast.dynamic_quantize_symmetric.default|2|22.610|—|52.36|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|160.738|9.75|72.67|
|tensor_cast.grouped_matmul_fp8.default|1|89.618|8.74|70.82|
|tensor_cast.unpermute_tokens.default|1|18.837|—|67.04|

</details>
