
# A5_950DT-D1 分层耗时


MTP3 · TP1 · 每副本 BS 85 · 展示中间步 · 平均 TPOT 9.949 ms


[索引](README.md) · [逐次调用与完整 shape](A5_950DT-D1.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.5193|0.6312|0.5193|0.5920|2.2618|
|2|5–8|0.5193|0.5193|0.5193|0.5920|2.1500|
|3|9–12|0.5193|0.5193|0.5193|0.5920|2.1500|
|4|13–16|0.5193|0.5193|0.5193|0.5920|2.1500|
|5|17–20|0.5193|0.5193|0.5193|0.5920|2.1500|
|6|21–24|0.5193|0.5193|0.5193|0.5920|2.1500|
|7|25–28|0.5193|0.5193|0.5193|0.5920|2.1500|
|8|29–32|0.5193|0.5193|0.5193|0.5920|2.1500|
|9|33–36|0.5193|0.5193|0.5193|0.5920|2.1500|
|10|37–40|0.5193|0.5193|0.5193|0.5920|2.1500|

未标层事件（含输入输出） 2.0347 ms，附加层 3.2854 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default | 40 | 3.484548 | 12.9385% | 7.5700% | 75.4083% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 2.109678 | 7.8335% | 14.5796% | 28.8073% |
| tensor_cast.grouped_matmul_mxfp4.default | 40 | 1.956317 | 7.2640% | 6.7418% | 71.8214% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.405757 | 5.2197% | 49.6262% | 76.3009% |
| aten.mm.default | 34 | 1.167657 | 4.3357% | 76.8968% | 26.8255% |
| tensor_cast.grouped_rmsnorm.default | 90 | 1.035373 | 3.8445% | — | 66.0920% |
| tensor_cast.grouped_matmul_swiglu.default | 3 | 0.942402 | 3.4993% | 8.4068% | 78.7267% |
| aten.mm.default | 3 | 0.918539 | 3.4106% | 65.3628% | 78.6936% |
| aten.mm.default | 46 | 0.904886 | 3.3599% | 67.1242% | 24.2211% |
| aten.mm.default | 1 | 0.894456 | 3.3212% | 89.4969% | 30.1833% |
| aten.mm.default | 90 | 0.780107 | 2.8966% | 38.0841% | 26.0717% |
| aten.mm.default | 90 | 0.780107 | 2.8966% | 38.0841% | 26.0717% |
| aten.mm.default | 92 | 0.628721 | 2.3345% | 24.1521% | 12.7694% |
| aten.add.Tensor | 88 | 0.593978 | 2.2055% | — | 56.2954% |
| aten.mm.default | 30 | 0.590143 | 2.1913% | 67.1242% | 24.2211% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|11.170|—|22.70|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.001|—|0.03|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.003|—|0.06|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|13.438|—|8.56|
|aten.repeat.default|1|3.979|—|39.79|
|tensor_cast.grouped_rmsnorm.default|1|11.504|—|66.09|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1830.330|76.90|54.49|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.099|—|3.77|
|aten.silu.default|1|2.099|—|3.77|
|tensor_cast.hc_gated_stream_mean.default|1|5.562|—|51.23|
|aten._to_copy.default|7|14.080|—|0.46|
|aten.argmax.default|5|93.988|—|71.49|
|aten.cat.default|3|6.100|—|1.32|
|aten.empty.memory_format|1|2.001|—|0.03|
|aten.copy_.default|8|16.051|—|0.25|
|aten.mul.Tensor|3|6.187|—|2.41|
|aten.cos.default|1|2.074|—|2.86|
|aten.sin.default|1|2.074|—|2.86|
|tensor_cast.shift_and_update_input_ids.default|3|6.006|—|0.09|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|23.008|—|66.09|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|164.257|43.90|21.05|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.201|—|1.96|
|aten.silu.default|3|6.396|—|4.95|
|tensor_cast.hc_gated_stream_mean.default|2|11.125|—|51.23|
|aten.sigmoid.default|3|6.003|—|0.05|
|aten.mul.Tensor|7|25.386|—|35.88|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|5.185|—|49.14|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|4.406|—|43.68|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|70.323|14.58|28.81|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|4.375|—|43.43|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|16.687|—|51.23|
|aten._to_copy.default|2|4.153|—|2.95|
|aten._softmax.default|1|2.198|—|7.20|
|aten.topk.default|1|2.108|—|4.11|
|aten.sum.dim_IntList|2|7.566|—|37.70|
|aten.div_.Tensor|1|2.007|—|0.26|
|tensor_cast.init_routing_v2.default|1|5.568|—|51.27|
|tensor_cast.dynamic_quantize_mxfp4.default|1|6.008|—|53.37|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.114|7.57|75.41|
|tensor_cast.grouped_matmul_mxfp4.default|1|48.908|6.74|71.82|
|tensor_cast.unpermute_tokens.default|1|8.339|—|60.81|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.013|—|0.53|
|aten.embedding.default|1|2.804|—|22.94|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|210.935|49.84|21.97|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|57.521|—|66.09|
|tensor_cast.qwen4_ple_gate.default|1|7.146|—|57.61|
|tensor_cast.qwen4_ple_short_conv.default|1|5.185|—|49.14|
|aten.add.Tensor|5|30.186|—|53.50|
|aten.div.Tensor|4|8.201|—|1.96|
|aten.silu.default|3|6.396|—|4.95|
|tensor_cast.hc_gated_stream_mean.default|2|11.125|—|51.23|
|aten.sigmoid.default|3|6.003|—|0.05|
|aten.mul.Tensor|7|25.386|—|35.88|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|5.185|—|49.14|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|4.406|—|43.68|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|70.323|14.58|28.81|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|4.375|—|43.43|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.153|—|2.95|
|aten._softmax.default|1|2.198|—|7.20|
|aten.topk.default|1|2.108|—|4.11|
|aten.sum.dim_IntList|2|7.566|—|37.70|
|aten.div_.Tensor|1|2.007|—|0.26|
|tensor_cast.init_routing_v2.default|1|5.568|—|51.27|
|tensor_cast.dynamic_quantize_mxfp4.default|1|6.008|—|53.37|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.114|7.57|75.41|
|tensor_cast.grouped_matmul_mxfp4.default|1|48.908|6.74|71.82|
|tensor_cast.unpermute_tokens.default|1|8.339|—|60.81|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|23.008|—|66.09|
|aten.t.default|12|0.000|—|—|
|aten.view.default|44|0.000|—|—|
|aten.mm.default|12|99.364|32.50|20.03|
|aten._unsafe_view.default|12|0.000|—|—|
|aten.div.Tensor|4|8.201|—|1.96|
|aten.silu.default|3|6.396|—|4.95|
|tensor_cast.hc_gated_stream_mean.default|2|11.125|—|51.23|
|aten.sigmoid.default|4|9.587|—|13.24|
|aten.mul.Tensor|8|29.761|—|36.99|
|aten.transpose.int|4|0.000|—|—|
|tensor_cast.dynamic_quantize_symmetric.default|4|10.375|—|18.31|
|tensor_cast.fp8_linear.default|4|37.631|42.17|17.93|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.583|—|35.35|
|aten.cat.default|2|4.099|—|1.93|
|tensor_cast.qsa_qk_norm_rope.default|1|3.806|—|37.96|
|tensor_cast.reshape_and_cache.default|1|2.397|—|13.24|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.223|—|8.02|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.032|—|1.25|
|tensor_cast.qsa_indexer.default|1|39.618|4.29|69.90|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|108.135|49.63|76.30|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|16.687|—|51.23|
|aten._to_copy.default|2|4.153|—|2.95|
|aten._softmax.default|1|2.198|—|7.20|
|aten.topk.default|1|2.108|—|4.11|
|aten.sum.dim_IntList|2|7.566|—|37.70|
|aten.div_.Tensor|1|2.007|—|0.26|
|tensor_cast.init_routing_v2.default|1|5.568|—|51.27|
|tensor_cast.dynamic_quantize_mxfp4.default|1|6.008|—|53.37|
|tensor_cast.grouped_matmul_mxfp4_swiglu_quant.default|1|87.114|7.57|75.41|
|tensor_cast.grouped_matmul_mxfp4.default|1|48.908|6.74|71.82|
|tensor_cast.unpermute_tokens.default|1|8.339|—|60.81|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|32.416|—|35.58|
|aten.pow.Tensor_Scalar|3|15.499|—|49.03|
|aten.mean.dim|4|14.731|—|36.55|
|aten.add_.Scalar|2|4.002|—|0.03|
|aten.rsqrt.default|3|6.005|—|0.06|
|aten.mul.Tensor|15|67.524|—|44.46|
|aten.cat.default|3|7.682|—|17.52|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|191.674|43.76|21.47|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|3.979|—|39.79|
|tensor_cast.grouped_rmsnorm.default|2|23.008|—|66.09|
|aten.div.Tensor|5|10.300|—|2.33|
|aten.silu.default|4|8.495|—|4.66|
|tensor_cast.hc_gated_stream_mean.default|2|11.125|—|51.23|
|aten.sigmoid.default|5|14.753|—|25.77|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|3.583|—|35.35|
|tensor_cast.qsa_qk_norm_rope.default|1|3.806|—|37.96|
|tensor_cast.reshape_and_cache.default|1|2.397|—|13.24|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.223|—|8.02|
|tensor_cast.qsa_indexer.default|1|39.618|8.59|69.90|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|108.135|49.63|76.30|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|20.709|—|41.37|
|aten._softmax.default|1|2.198|—|7.20|
|aten.topk.default|1|2.108|—|4.11|
|aten.sum.dim_IntList|2|7.566|—|37.70|
|aten.div_.Tensor|1|2.007|—|0.26|
|tensor_cast.init_routing_v2.default|1|5.568|—|51.27|
|tensor_cast.grouped_matmul_swiglu.default|1|314.134|8.41|78.73|
|tensor_cast.grouped_matmul.default|1|161.546|8.17|77.52|
|tensor_cast.unpermute_tokens.default|1|8.339|—|60.81|

</details>
