
# H20-D2 分层耗时


MTP3 · H20 · 每副本 BS 19 · 1 个采样步 · 平均时延 10.701 ms


[索引](README.md) · [逐次调用与完整 shape](H20-D2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.5579|0.6244|0.5579|0.7754|2.5156|
|2|5–8|0.5579|0.5579|0.5579|0.7754|2.4491|
|3|9–12|0.5579|0.5579|0.5579|0.7754|2.4491|
|4|13–16|0.5579|0.5579|0.5579|0.7754|2.4491|
|5|17–20|0.5579|0.5579|0.5579|0.7754|2.4491|
|6|21–24|0.5579|0.5579|0.5579|0.7754|2.4491|
|7|25–28|0.5579|0.5579|0.5579|0.7754|2.4491|
|8|29–32|0.5579|0.5579|0.5579|0.7754|2.4491|
|9|33–36|0.5579|0.5579|0.5579|0.7754|2.4491|
|10|37–40|0.5579|0.5579|0.5579|0.7754|2.4491|

未标层事件（含输入输出） 1.7764 ms，附加层 2.6569 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 7.468424 | 25.7617% | 4.9603% | 77.6970% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 3.887962 | 13.4112% | 4.7642% | 75.5761% |
| tensor_cast.qsa_sparse_attention.default | 13 | 2.599478 | 8.9667% | 77.8296% | 10.1582% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.756468 | 6.0588% | 17.0381% | 12.7527% |
| aten.mm.default | 44 | 1.167686 | 4.0278% | 64.9275% | 33.0757% |
| aten.mm.default | 3 | 0.977468 | 3.3717% | 40.0758% | 78.7723% |
| aten.mm.default | 46 | 0.725381 | 2.5021% | 54.6340% | 28.0787% |
| aten.mm.default | 112 | 0.710768 | 2.4517% | 16.9696% | 9.7944% |
| tensor_cast.qsa_indexer.default | 10 | 0.707514 | 2.4405% | 24.4497% | 74.3464% |
| aten.mm.default | 90 | 0.692306 | 2.3881% | 27.9999% | 17.8048% |
| aten.mm.default | 90 | 0.692306 | 2.3881% | 27.9999% | 17.8048% |
| aten.mm.default | 1 | 0.65788 | 2.2693% | 79.3920% | 40.0975% |
| aten.mm.default | 30 | 0.473075 | 1.6318% | 54.6340% | 28.0787% |
| aten.mm.default | 86 | 0.465242 | 1.6048% | 0.6221% | 6.0600% |
| tensor_cast.grouped_rmsnorm.default | 90 | 0.390586 | 1.3473% | — | 43.1323% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|8.779|—|7.10|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.001|—|0.02|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.353|—|2.29|
|aten.repeat.default|1|2.486|—|15.65|
|tensor_cast.grouped_rmsnorm.default|1|4.340|—|43.13|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1650.733|55.63|62.79|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.024|—|0.96|
|aten.silu.default|1|2.024|—|0.96|
|tensor_cast.hc_gated_stream_mean.default|1|2.876|—|24.36|
|aten._to_copy.default|7|14.020|—|0.11|
|aten.argmax.default|5|30.642|—|53.89|
|aten.cat.default|3|6.025|—|0.33|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.013|—|0.06|
|aten.mul.Tensor|3|6.046|—|0.61|
|aten.cos.default|1|2.018|—|0.72|
|aten.sin.default|1|2.018|—|0.72|
|tensor_cast.shift_and_update_input_ids.default|3|6.002|—|0.02|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|8.680|—|43.13|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|139.755|33.67|18.81|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.049|—|0.49|
|aten.silu.default|3|6.097|—|1.28|
|tensor_cast.hc_gated_stream_mean.default|2|5.751|—|24.36|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|16.798|—|13.33|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.799|—|22.83|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.591|—|18.26|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|58.549|17.04|12.75|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.584|—|18.07|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|8.627|—|24.36|
|aten._to_copy.default|2|4.038|—|0.75|
|aten._softmax.default|1|2.049|—|1.90|
|aten.topk.default|1|2.027|—|1.05|
|aten.sum.dim_IntList|2|4.876|—|14.38|
|aten.div_.Tensor|1|2.002|—|0.06|
|tensor_cast.init_routing_v2.default|1|2.877|—|24.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.080|—|19.22|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.684|4.96|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.418|4.76|75.58|
|tensor_cast.unpermute_tokens.default|1|3.558|—|35.03|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.003|—|0.13|
|aten.embedding.default|1|2.198|—|7.19|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|176.678|38.82|21.12|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|21.699|—|43.13|
|tensor_cast.qwen4_ple_gate.default|1|3.265|—|30.99|
|tensor_cast.qwen4_ple_short_conv.default|1|2.799|—|22.83|
|aten.add.Tensor|5|14.961|—|26.53|
|aten.div.Tensor|4|8.049|—|0.49|
|aten.silu.default|3|6.097|—|1.28|
|tensor_cast.hc_gated_stream_mean.default|2|5.751|—|24.36|
|aten.sigmoid.default|3|6.001|—|0.01|
|aten.mul.Tensor|7|16.798|—|13.33|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.799|—|22.83|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.591|—|18.26|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|58.549|17.04|12.75|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.584|—|18.07|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.038|—|0.75|
|aten._softmax.default|1|2.049|—|1.90|
|aten.topk.default|1|2.027|—|1.05|
|aten.sum.dim_IntList|2|4.876|—|14.38|
|aten.div_.Tensor|1|2.002|—|0.06|
|tensor_cast.init_routing_v2.default|1|2.877|—|24.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.080|—|19.22|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.684|4.96|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.418|4.76|75.58|
|tensor_cast.unpermute_tokens.default|1|3.558|—|35.03|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|8.680|—|43.13|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|133.081|31.41|17.76|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.049|—|0.49|
|aten.silu.default|3|6.097|—|1.28|
|tensor_cast.hc_gated_stream_mean.default|2|5.751|—|24.36|
|aten.sigmoid.default|4|8.390|—|3.72|
|aten.mul.Tensor|8|19.382|—|13.96|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.389|—|13.03|
|aten.cat.default|2|4.024|—|0.48|
|tensor_cast.qsa_qk_norm_rope.default|1|2.444|—|14.54|
|tensor_cast.reshape_and_cache.default|1|2.097|—|3.72|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.055|—|2.13|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.008|—|0.31|
|tensor_cast.qsa_indexer.default|1|70.751|24.45|74.35|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|199.960|77.83|10.16|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|8.627|—|24.36|
|aten._to_copy.default|2|4.038|—|0.75|
|aten._softmax.default|1|2.049|—|1.90|
|aten.topk.default|1|2.027|—|1.05|
|aten.sum.dim_IntList|2|4.876|—|14.38|
|aten.div_.Tensor|1|2.002|—|0.06|
|tensor_cast.init_routing_v2.default|1|2.877|—|24.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.080|—|19.22|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.684|4.96|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.418|4.76|75.58|
|tensor_cast.unpermute_tokens.default|1|3.558|—|35.03|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|21.555|—|13.19|
|aten.pow.Tensor_Scalar|3|8.335|—|22.41|
|aten.mean.dim|4|9.654|—|13.71|
|aten.add_.Scalar|2|4.000|—|0.01|
|aten.rsqrt.default|3|6.001|—|0.02|
|aten.mul.Tensor|15|39.232|—|18.83|
|aten.cat.default|3|6.413|—|5.16|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|164.235|33.32|18.75|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.486|—|15.65|
|tensor_cast.grouped_rmsnorm.default|2|8.680|—|43.13|
|aten.div.Tensor|5|10.074|—|0.59|
|aten.silu.default|4|8.122|—|1.20|
|tensor_cast.hc_gated_stream_mean.default|2|5.751|—|24.36|
|aten.sigmoid.default|5|11.168|—|8.37|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.389|—|13.03|
|tensor_cast.qsa_qk_norm_rope.default|1|2.444|—|14.54|
|tensor_cast.reshape_and_cache.default|1|2.097|—|3.72|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.055|—|2.13|
|tensor_cast.qsa_indexer.default|1|70.751|24.45|74.35|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|199.960|77.83|10.16|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|12.648|—|16.75|
|aten._softmax.default|1|2.049|—|1.90|
|aten.topk.default|1|2.027|—|1.05|
|aten.sum.dim_IntList|2|4.876|—|14.38|
|aten.div_.Tensor|1|2.002|—|0.06|
|tensor_cast.init_routing_v2.default|1|2.877|—|24.39|
|tensor_cast.dynamic_quantize_symmetric.default|2|6.080|—|19.22|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|173.684|4.96|77.70|
|tensor_cast.grouped_matmul_fp8.default|1|90.418|4.76|75.58|
|tensor_cast.unpermute_tokens.default|1|3.558|—|35.03|

</details>
