
# H20_BF16-1M 分层耗时


MTP3 · TP1 · 每副本 BS 2 · 展示中间步 · 平均 TPOT 6.391 ms


[索引](README.md) · [逐次调用与完整 shape](H20_BF16-1M.zip) · [部署校准](../部署校准.md)


[最新部署仿真](../decode.md)。表中为中间步，时延来自三点回放。NVFP4 页按流量近似，附件 shape 与 dtype 来自底层 BF16 图。


## 循环与各层耗时（ms）

|循环|层号|GDN ①|GDN ②|GDN ③|QSA ④|合计|
|---|---|---:|---:|---:|---:|---:|
|1|1–4|0.3122|0.3546|0.3122|0.4817|1.4607|
|2|5–8|0.3122|0.3122|0.3122|0.4817|1.4183|
|3|9–12|0.3122|0.3122|0.3122|0.4817|1.4183|
|4|13–16|0.3122|0.3122|0.3122|0.4817|1.4183|
|5|17–20|0.3122|0.3122|0.3122|0.4817|1.4183|
|6|21–24|0.3122|0.3122|0.3122|0.4817|1.4183|
|7|25–28|0.3122|0.3122|0.3122|0.4817|1.4183|
|8|29–32|0.3122|0.3122|0.3122|0.4817|1.4183|
|9|33–36|0.3122|0.3122|0.3122|0.4817|1.4183|
|10|37–40|0.3122|0.3122|0.3122|0.4817|1.4183|

未标层事件（含输入输出） 1.4090 ms，附加层 1.7108 ms。


## 全程 Top 15

|算子|次数|合计 ms|占比|MFU|MBU|
|---|---:|---:|---:|---:|---:|
| tensor_cast.grouped_matmul_fp8_swiglu.default | 43 | 2.024719 | 11.6730% | 1.9260% | 71.5050% |
| tensor_cast.qsa_sparse_attention.default | 13 | 1.98046 | 11.4178% | 77.3509% | 1.4223% |
| tensor_cast.linear_attn_chunk_gated_delta_rule.default | 30 | 1.552396 | 8.9499% | 9.6389% | 7.2434% |
| tensor_cast.grouped_matmul_fp8.default | 43 | 1.127787 | 6.5020% | 1.7289% | 64.7489% |
| aten.mm.default | 3 | 0.969488 | 5.5893% | 4.2532% | 78.7622% |
| aten.mm.default | 44 | 0.683626 | 3.9413% | 11.6738% | 54.2549% |
| aten.mm.default | 112 | 0.634834 | 3.6600% | 1.9999% | 9.4304% |
| tensor_cast.qsa_indexer.default | 10 | 0.600722 | 3.4633% | 24.1426% | 73.3413% |
| aten.mm.default | 90 | 0.571766 | 3.2964% | 3.5687% | 17.0372% |
| aten.mm.default | 90 | 0.571766 | 3.2964% | 3.5687% | 17.0372% |
| aten.mm.default | 46 | 0.472586 | 2.7246% | 8.8273% | 41.0653% |
| aten.mm.default | 86 | 0.435286 | 2.5095% | 0.0700% | 0.9714% |
| aten.mm.default | 1 | 0.324101 | 1.8685% | 16.9636% | 78.7658% |
| aten.mm.default | 30 | 0.308208 | 1.7769% | 8.8273% | 41.0653% |
| aten.mm.default | 60 | 0.303082 | 1.7473% | 0.1403% | 0.8134% |

## 各层调用


展开查看按首次调用排序的算子汇总。利用率按耗时加权，缺失项显示 —。完全相同的层合并。


<details><summary>层 未标层</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten.embedding.default|4|8.082|—|0.81|
|aten.unsqueeze.default|2|0.000|—|—|
|aten.expand.default|3|0.000|—|—|
|aten.slice.Tensor|10|0.000|—|—|
|aten.arange.start|1|2.000|—|0.00|
|aten.detach.default|2|0.000|—|—|
|aten.add.Tensor|2|4.000|—|0.00|
|aten.select.int|19|0.000|—|—|
|aten.view.default|17|0.000|—|—|
|aten.index_select.default|6|12.037|—|0.25|
|aten.repeat.default|1|2.051|—|2.00|
|tensor_cast.grouped_rmsnorm.default|1|2.251|—|8.92|
|aten.t.default|6|0.000|—|—|
|aten.mm.default|6|1306.295|7.40|78.16|
|aten._unsafe_view.default|2|0.000|—|—|
|aten.div.Tensor|1|2.003|—|0.10|
|aten.silu.default|1|2.003|—|0.10|
|tensor_cast.hc_gated_stream_mean.default|1|2.092|—|3.52|
|aten._to_copy.default|7|14.002|—|0.01|
|aten.argmax.default|5|12.173|—|14.28|
|aten.cat.default|3|6.003|—|0.03|
|aten.empty.memory_format|1|2.000|—|0.00|
|aten.copy_.default|8|16.001|—|0.01|
|aten.mul.Tensor|3|6.005|—|0.06|
|aten.cos.default|1|2.002|—|0.08|
|aten.sin.default|1|2.002|—|0.08|
|tensor_cast.shift_and_update_input_ids.default|3|6.000|—|0.00|

</details>


<details><summary>层 1、3、5、6、7、9、10、11、13、14、15、17、18、19、21、22、23、25、26、27、29、30、31、33、34、35、37、38、39</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|4.502|—|8.92|
|aten.t.default|16|0.000|—|—|
|aten.view.default|24|0.000|—|—|
|aten.mm.default|16|109.077|4.54|21.33|
|aten._unsafe_view.default|14|0.000|—|—|
|aten.div.Tensor|4|8.005|—|0.05|
|aten.silu.default|3|6.010|—|0.14|
|tensor_cast.hc_gated_stream_mean.default|2|4.184|—|3.52|
|aten.sigmoid.default|3|6.000|—|0.00|
|aten.mul.Tensor|7|14.295|—|1.65|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.102|—|3.90|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.062|—|2.42|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|51.747|9.64|7.24|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.062|—|2.39|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|6.276|—|3.52|
|aten._to_copy.default|2|4.004|—|0.08|
|aten._softmax.default|1|2.005|—|0.20|
|aten.topk.default|1|2.003|—|0.11|
|aten.sum.dim_IntList|2|4.092|—|1.80|
|aten.div_.Tensor|1|2.000|—|0.01|
|tensor_cast.init_routing_v2.default|1|2.092|—|3.53|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.219|—|2.92|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|47.086|1.93|71.50|
|tensor_cast.grouped_matmul_fp8.default|1|26.228|1.73|64.75|
|tensor_cast.unpermute_tokens.default|1|2.164|—|6.06|

</details>


<details><summary>层 2</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.qwen4_ngram_hash.default|1|2.000|—|0.02|
|aten.embedding.default|1|2.021|—|0.82|
|aten.view.default|29|0.000|—|—|
|aten.t.default|18|0.000|—|—|
|aten.mm.default|18|132.256|5.46|25.56|
|aten._unsafe_view.default|16|0.000|—|—|
|tensor_cast.grouped_rmsnorm.default|5|11.254|—|8.92|
|tensor_cast.qwen4_ple_gate.default|1|2.133|—|4.99|
|tensor_cast.qwen4_ple_short_conv.default|1|2.102|—|3.90|
|aten.add.Tensor|5|10.522|—|3.97|
|aten.div.Tensor|4|8.005|—|0.05|
|aten.silu.default|3|6.010|—|0.14|
|tensor_cast.hc_gated_stream_mean.default|2|4.184|—|3.52|
|aten.sigmoid.default|3|6.000|—|0.00|
|aten.mul.Tensor|7|14.295|—|1.65|
|aten.transpose.int|2|0.000|—|—|
|tensor_cast.linear_attn_causal_conv.default|1|2.102|—|3.90|
|aten.split_with_sizes.default|1|0.000|—|—|
|tensor_cast.linear_attn_fused_gdn_gating.default|1|2.062|—|2.42|
|tensor_cast.linear_attn_chunk_gated_delta_rule.default|1|51.747|9.64|7.24|
|tensor_cast.linear_attn_gated_rmsnorm.default|1|2.062|—|2.39|
|aten.unsqueeze.default|5|0.000|—|—|
|aten._to_copy.default|2|4.004|—|0.08|
|aten._softmax.default|1|2.005|—|0.20|
|aten.topk.default|1|2.003|—|0.11|
|aten.sum.dim_IntList|2|4.092|—|1.80|
|aten.div_.Tensor|1|2.000|—|0.01|
|tensor_cast.init_routing_v2.default|1|2.092|—|3.53|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.219|—|2.92|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|47.086|1.93|71.50|
|tensor_cast.grouped_matmul_fp8.default|1|26.228|1.73|64.75|
|tensor_cast.unpermute_tokens.default|1|2.164|—|6.06|

</details>


<details><summary>层 4、8、12、16、20、24、28、32、36、40</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|tensor_cast.grouped_rmsnorm.default|2|4.502|—|8.92|
|aten.t.default|16|0.000|—|—|
|aten.view.default|40|0.000|—|—|
|aten.mm.default|16|105.869|4.16|19.55|
|aten._unsafe_view.default|16|0.000|—|—|
|aten.div.Tensor|4|8.005|—|0.05|
|aten.silu.default|3|6.010|—|0.14|
|tensor_cast.hc_gated_stream_mean.default|2|4.184|—|3.52|
|aten.sigmoid.default|4|8.041|—|0.41|
|aten.mul.Tensor|8|16.356|—|1.74|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.041|—|1.61|
|aten.cat.default|2|4.003|—|0.05|
|tensor_cast.qsa_qk_norm_rope.default|1|2.047|—|1.84|
|tensor_cast.reshape_and_cache.default|1|2.010|—|0.41|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.006|—|0.23|
|tensor_cast.qsa_indexer_k_pool_cache.default|1|2.001|—|0.03|
|tensor_cast.qsa_indexer.default|1|60.072|24.14|73.34|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|152.343|77.35|1.42|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|3|6.276|—|3.52|
|aten._to_copy.default|2|4.004|—|0.08|
|aten._softmax.default|1|2.005|—|0.20|
|aten.topk.default|1|2.003|—|0.11|
|aten.sum.dim_IntList|2|4.092|—|1.80|
|aten.div_.Tensor|1|2.000|—|0.01|
|tensor_cast.init_routing_v2.default|1|2.092|—|3.53|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.219|—|2.92|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|47.086|1.93|71.50|
|tensor_cast.grouped_matmul_fp8.default|1|26.228|1.73|64.75|
|tensor_cast.unpermute_tokens.default|1|2.164|—|6.06|

</details>


<details><summary>层 41、42、43</summary>

|算子|次数|合计 µs|MFU %|MBU %|
|---|---:|---:|---:|---:|
|aten._to_copy.default|9|18.388|—|1.69|
|aten.pow.Tensor_Scalar|3|6.246|—|3.15|
|aten.mean.dim|4|8.174|—|1.70|
|aten.add_.Scalar|2|4.000|—|0.00|
|aten.rsqrt.default|3|6.000|—|0.00|
|aten.mul.Tensor|15|30.983|—|2.54|
|aten.cat.default|3|6.044|—|0.58|
|aten.t.default|19|0.000|—|—|
|aten.view.default|47|0.000|—|—|
|aten.mm.default|19|128.849|4.47|21.02|
|aten._unsafe_view.default|19|0.000|—|—|
|aten.repeat.default|1|2.051|—|2.00|
|tensor_cast.grouped_rmsnorm.default|2|4.502|—|8.92|
|aten.div.Tensor|5|10.008|—|0.06|
|aten.silu.default|4|8.013|—|0.13|
|tensor_cast.hc_gated_stream_mean.default|2|4.184|—|3.52|
|aten.sigmoid.default|5|10.123|—|0.97|
|aten.split.Tensor|1|0.000|—|—|
|aten.clone.default|1|2.041|—|1.61|
|tensor_cast.qsa_qk_norm_rope.default|1|2.047|—|1.84|
|tensor_cast.reshape_and_cache.default|1|2.010|—|0.41|
|aten.slice.Tensor|2|0.000|—|—|
|tensor_cast.qsa_indexer_q_norm_rope.default|1|2.006|—|0.23|
|tensor_cast.qsa_indexer.default|1|60.072|24.14|73.34|
|aten.select.int|2|0.000|—|—|
|tensor_cast.qsa_sparse_attention.default|1|152.343|77.35|1.42|
|aten.unsqueeze.default|5|0.000|—|—|
|aten.add.Tensor|5|10.297|—|2.31|
|aten._softmax.default|1|2.005|—|0.20|
|aten.topk.default|1|2.003|—|0.11|
|aten.sum.dim_IntList|2|4.092|—|1.80|
|aten.div_.Tensor|1|2.000|—|0.01|
|tensor_cast.init_routing_v2.default|1|2.092|—|3.53|
|tensor_cast.dynamic_quantize_symmetric.default|2|4.219|—|2.92|
|tensor_cast.grouped_matmul_fp8_swiglu.default|1|47.086|1.93|71.50|
|tensor_cast.grouped_matmul_fp8.default|1|26.228|1.73|64.75|
|tensor_cast.unpermute_tokens.default|1|2.164|—|6.06|

</details>
