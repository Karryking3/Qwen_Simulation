
# A3_single-D2 分层耗时


MTP3 · A3_single · 每副本 BS 13 · 1 个采样步 · 平均时延 15.559 ms


[索引](README.md) · [逐次调用与完整 shape](A3_single-D2.zip) · [部署校准](../部署校准.md)


原仿真边界点。A3 双 die 和 950 的部署配置另见校准表，不能将本页算子耗时直接用于校准后的 BS。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.7499|0.8432|0.7499|0.8917|3.2347|
|2|5–8|0.7499|0.7499|0.7499|0.8917|3.1414|
|3|9–12|0.7499|0.7499|0.7499|0.8917|3.1414|
|4|13–16|0.7499|0.7499|0.7499|0.8917|3.1414|
|5|17–20|0.7499|0.7499|0.7499|0.8917|3.1414|
|6|21–24|0.7499|0.7499|0.7499|0.8917|3.1414|
|7|25–28|0.7499|0.7499|0.7499|0.8917|3.1414|
|8|29–32|0.7499|0.7499|0.7499|0.8917|3.1414|
|9|33–36|0.7499|0.7499|0.7499|0.8917|3.1414|
|10|37–40|0.7499|0.7499|0.7499|0.8917|3.1414|

未标层事件（含输入输出） 4.0905 ms，附加层 6.5183 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_quant_int4_swiglu.default | 40 | 10.460754 | 24.8379% | 0.8872% | 58.8529% |
| tensor_cast.grouped_matmul_quant_int4.default | 40 | 5.438442 | 12.9130% | 0.8533% | 57.7935% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 3.072811 | 7.2961% | 0.4813% | 59.7071% |
| aten.mm.default | 3 | 2.924327 | 6.9435% | 3.8329% | 59.6922% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.817342 | 4.3151% | 6.1236% | 15.4294% |
| tensor_cast.grouped_matmul.default | 3 | 1.546933 | 3.6730% | 0.4781% | 59.4182% |
| tensor_cast.qsa_indexer.default | 10 | 1.413873 | 3.3571% | 1.6475% | 57.8782% |
| aten.mm.default | 34 | 1.285135 | 3.0514% | 13.0438% | 52.0631% |
| aten.mm.default | 1 | 0.993277 | 2.3584% | 15.0461% | 59.6980% |
| aten.mm.default | 46 | 0.988997 | 2.3483% | 11.4658% | 46.0465% |
| tensor_cast.qsa_sparse_attention.default | 13 | 0.900634 | 2.1385% | 64.2767% | 45.6126% |
| aten.mm.default | 90 | 0.882541 | 2.0955% | 6.2848% | 29.4065% |
| aten.mm.default | 90 | 0.882541 | 2.0955% | 6.2848% | 29.4065% |
| aten.mm.default | 92 | 0.665993 | 1.5813% | 4.2567% | 18.5581% |
| aten.mm.default | 30 | 0.644998 | 1.5315% | 11.4658% | 46.0465% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|9.616|—|10.08|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.01|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.002|—|0.02|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.733|—|3.45|
|aten.repeat.default|1|3.009|—|20.12|
|tensor_cast.grouped_rmsnorm.default|1|6.858|—|42.50|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|3937.215|6.67|59.54|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.050|—|1.48|
|aten.silu.default|1|2.050|—|1.48|
|tensor_cast.hc_gated_stream_mean.default|1|3.816|—|28.55|
|aten._to_copy.default|7|14.041|—|0.18|
|aten.argmax.default|5|52.817|—|48.64|
|aten.cat.default|3|6.051|—|0.51|
|aten.empty.memory_format|1|2.000|—|0.01|
|aten.copy_.default|8|16.026|—|0.10|
|aten.mul.Tensor|3|6.095|—|0.94|
|aten.cos.default|1|2.038|—|1.11|
|aten.sin.default|1|2.038|—|1.11|
|tensor_cast.shift_and_update_input_ids.default|3|6.003|—|0.03|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|13.717|—|42.50|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|175.563|7.67|32.66|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.102|—|0.76|
|aten.silu.default|3|6.202|—|1.95|
|tensor_cast.hc_gated_stream_mean.default|2|7.632|—|28.55|
|aten.sigmoid.default|3|6.002|—|0.02|
|aten.mul.Tensor|7|19.805|—|17.59|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.676|—|27.36|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.227|—|22.81|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|60.578|6.12|15.43|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.211|—|22.63|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|11.448|—|28.55|
|aten._to_copy.default|2|4.078|—|1.15|
|aten._softmax.default|1|2.101|—|2.88|
|aten.topk.default|1|2.055|—|1.61|
|aten.sum.dim_IntList|2|5.818|—|18.75|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.819|—|28.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|8.136|—|22.34|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|261.519|0.89|58.85|
|tensor_cast.grouped_matmul_quant_int4.default|1|135.961|0.85|57.79|
|tensor_cast.unpermute_tokens.default|1|5.232|—|37.06|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.007|—|0.21|
|aten.embedding.default|1|2.410|—|10.20|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|226.712|8.66|36.18|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|34.292|—|42.50|
|tensor_cast.qwen4_ple_gate.default|1|4.623|—|34.04|
|tensor_cast.qwen4_ple_short_conv.default|1|3.676|—|27.36|
|aten.add.Tensor|5|20.291|—|30.43|
|aten.div.Tensor|4|8.102|—|0.76|
|aten.silu.default|3|6.202|—|1.95|
|tensor_cast.hc_gated_stream_mean.default|2|7.632|—|28.55|
|aten.sigmoid.default|3|6.002|—|0.02|
|aten.mul.Tensor|7|19.805|—|17.59|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|3.676|—|27.36|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|3.227|—|22.81|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|60.578|6.12|15.43|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|3.211|—|22.63|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.078|—|1.15|
|aten._softmax.default|1|2.101|—|2.88|
|aten.topk.default|1|2.055|—|1.61|
|aten.sum.dim_IntList|2|5.818|—|18.75|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.819|—|28.58|
|tensor_cast.dynamic_quantize_symmetric.default|2|8.136|—|22.34|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|261.519|0.89|58.85|
|tensor_cast.grouped_matmul_quant_int4.default|1|135.961|0.85|57.79|
|tensor_cast.unpermute_tokens.default|1|5.232|—|37.06|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|13.717|—|42.50|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|105.607|5.71|25.91|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.102|—|0.76|
|aten.silu.default|3|6.202|—|1.95|
|tensor_cast.hc_gated_stream_mean.default|2|7.632|—|28.55|
|aten.sigmoid.default|4|8.809|—|5.51|
|aten.mul.Tensor|8|23.015|—|18.29|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|6|17.347|—|14.67|
|tensor_cast.static_quant_linear.default|4|40.498|6.89|30.37|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.807|—|17.25|
|aten.cat.default|2|4.050|—|0.75|
|tensor_cast.qsa_qk_norm_rope.default|1|2.922|—|18.93|
|tensor_cast.reshape_and_cache.default|1|2.202|—|5.51|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.114|—|3.23|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.016|—|0.48|
|tensor_cast.qsa_indexer.default|1|141.387|1.65|57.88|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|69.280|64.28|45.61|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|11.448|—|28.55|
|aten._to_copy.default|2|4.078|—|1.15|
|aten._softmax.default|1|2.101|—|2.88|
|aten.topk.default|1|2.055|—|1.61|
|aten.sum.dim_IntList|2|5.818|—|18.75|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.819|—|28.58|
|tensor_cast.grouped_matmul_quant_int4_swiglu.default|1|261.519|0.89|58.85|
|tensor_cast.grouped_matmul_quant_int4.default|1|135.961|0.85|57.79|
|tensor_cast.unpermute_tokens.default|1|5.232|—|37.06|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|25.389|—|17.46|
|aten.pow.Tensor_Scalar|3|10.843|—|26.80|
|aten.mean.dim|4|11.432|—|18.01|
|aten.add_.Scalar|2|4.001|—|0.01|
|aten.rsqrt.default|3|6.002|—|0.02|
|aten.mul.Tensor|15|49.163|—|23.39|
|aten.cat.default|3|6.858|—|7.50|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|206.743|7.57|32.43|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|3.009|—|20.12|
|tensor_cast.grouped_rmsnorm.default|2|13.717|—|42.50|
|aten.div.Tensor|5|10.153|—|0.90|
|aten.silu.default|4|8.252|—|1.83|
|tensor_cast.hc_gated_stream_mean.default|2|7.632|—|28.55|
|aten.sigmoid.default|5|12.423|—|11.70|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.807|—|17.25|
|tensor_cast.qsa_qk_norm_rope.default|1|2.922|—|18.93|
|tensor_cast.reshape_and_cache.default|1|2.202|—|5.51|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.114|—|3.23|
|tensor_cast.qsa_indexer.default|1|141.387|3.50|57.88|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|69.280|64.28|45.61|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|15.512|—|21.32|
|aten._softmax.default|1|2.101|—|2.88|
|aten.topk.default|1|2.055|—|1.61|
|aten.sum.dim_IntList|2|5.818|—|18.75|
|aten.div_.Tensor|1|2.003|—|0.10|
|tensor_cast.init_routing_v2.default|1|3.819|—|28.58|
|tensor_cast.grouped_matmul_swiglu.default|1|1024.270|0.48|59.71|
|tensor_cast.grouped_matmul.default|1|515.644|0.48|59.42|
|tensor_cast.unpermute_tokens.default|1|5.232|—|37.06|

</details>
